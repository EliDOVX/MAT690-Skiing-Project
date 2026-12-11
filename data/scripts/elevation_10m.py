"""Build the 10 m elevation grid for the ranch and check it against the provided topo map.

Run from the repository root:

    python3 data/scripts/elevation_10m.py

Needs: numpy, scipy, matplotlib, shapely, pyproj, rasterio, pypdf, Pillow, and network
access to prd-tnm.s3.amazonaws.com (USGS). Takes about a minute.

What it does, in order:

1. Reads the map's own georeference. WasatchPeaksTopoMap.pdf is a GeoPDF exported
   from Esri ArcMap: its page carries a /Measure dictionary that gives the latitude and
   longitude of the page corners in Web Mercator. So every point on the page has an
   exact ground position, with no tracing or fitting.
2. Reads the ranch boundary from the PDF's vector drawing (the red outlines) and
   converts it to lat/lon with that georeference.
3. Downloads the USGS 3DEP 1/3 arc-second (about 10 m) elevation model for the map's
   extent, from two pinned, dated USGS tiles, and writes the part around the ranch as
   a CSV grid.
4. Checks that the elevation data and the map line up:
   a. contour test: the map's contour lines (50 m interval) should sit on multiples of
      50 m in the elevation data, and the best fit should need no shift;
   b. spot heights: elevations printed on the map against the elevation data;
   c. the ranch's area and vertical drop against the problem statement;
   d. the new grid against the older 30 m grid in data/.
5. Writes the results to CSV and figures, which docs/notes/elevation_data.md explains.
"""

import csv
import math
import os
import re

import numpy as np
from PIL import Image
from pypdf import PdfReader

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PDF = os.path.join(ROOT, "WasatchPeaksTopoMap.pdf")
DATA = os.path.join(ROOT, "data")
CACHE = os.path.join(DATA, "cache")
FIG = os.path.join(ROOT, "figures", "inputs")

# The two USGS 3DEP 1/3 arc-second tiles that cover the map. The map straddles 41 deg N,
# and USGS names each 1 x 1 degree tile after its north-west corner, so n41w112 covers
# 40-41 N and n42w112 covers 41-42 N. Dated ("historical") files are used instead of
# the "current" folder so that the data can't change under us. Each is the latest dated
# version listed by the USGS National Map API (tnmaccess.nationalmap.gov) on 2026-12-11.
TILES = [
    "https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/13/TIFF/historical/n41w112/USGS_13_n41w112_20260519.tif",
    "https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/13/TIFF/historical/n42w112/USGS_13_n42w112_20240130.tif",
]

R_MERC = 6378137.0          # Web Mercator sphere radius (m)
M_PER_DEG_LAT = 111_320.0   # metres per degree of latitude, for small shifts only
CONTOUR_INTERVAL_M = 50     # the map's contour interval (checked in step 4a)
CROP_BUFFER_M = 1000        # margin around the ranch kept in the output grid


# ----------------------------------------------------------------------------------
# 1. The map's georeference
# ----------------------------------------------------------------------------------

def merc_y(lat):
    return R_MERC * math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))


def merc_lat(y):
    return math.degrees(2 * math.atan(math.exp(y / R_MERC)) - math.pi / 2)


class MapGeoref:
    """Page coordinates (PDF points, origin bottom-left) <-> lon/lat, from the GeoPDF."""

    def __init__(self, pdf_path):
        page = PdfReader(pdf_path).pages[0]
        vp = page["/VP"][0].get_object()
        meas = vp["/Measure"].get_object()
        self.bbox = [float(v) for v in vp["/BBox"]]            # x0, y0, x1, y1
        g = [float(v) for v in meas["/GPTS"]]                  # lat, lon pairs
        l = [float(v) for v in meas["/LPTS"]]                  # unit-square pairs
        self.wkt = str(meas["/GCS"].get_object()["/WKT"])
        assert "Mercator_Auxiliary_Sphere" in self.wkt
        lats, lons = g[0::2], g[1::2]
        us, vs = l[0::2], l[1::2]
        # Corners are axis-aligned (checked here), so the map is north-up and the
        # transform is a separate linear map in Mercator x and Mercator y.
        self.lat_s, self.lat_n = min(lats), max(lats)
        self.lon_w, self.lon_e = min(lons), max(lons)
        for lat, lon, u, v in zip(lats, lons, us, vs):
            assert (lon == self.lon_w) == (u == 0) and (lat == self.lat_s) == (v == 1)
        self.gpts, self.lpts = g, l

    def page_to_lonlat(self, X, Y):
        x0, y0, x1, y1 = self.bbox
        u = (np.asarray(X) - x0) / (x1 - x0)                   # 0 at west edge
        v = (np.asarray(Y) - y0) / (y1 - y0)                   # 0 at north edge
        lon = self.lon_w + u * (self.lon_e - self.lon_w)
        my = merc_y(self.lat_n) + v * (merc_y(self.lat_s) - merc_y(self.lat_n))
        lat = np.degrees(2 * np.arctan(np.exp(my / R_MERC)) - np.pi / 2)
        return lon, lat


# ----------------------------------------------------------------------------------
# 2. Ranch boundary from the PDF's vector drawing
# ----------------------------------------------------------------------------------

def pdf_paths(pdf_path):
    """Return [(line width, stroke colour, [(X, Y), ...]), ...] for the map overlay.

    A small reader for the PDF operators ArcMap used here: q/Q (save/restore),
    cm (translation only), w (line width), RG (stroke colour), m/l (path points).
    """
    content = PdfReader(pdf_path).pages[0].get_contents().get_data().decode("latin1")
    content = content[content.find("/Im16 Do"):]          # vector layers follow the raster
    toks = re.findall(r"/\w+|-?\d*\.?\d+|[A-Za-z*]+", content)
    stack, gs, paths = [], [], []
    width = color = cur = None
    tx = ty = 0.0
    for t in toks:
        if re.fullmatch(r"-?\d*\.?\d+", t):
            stack.append(float(t))
            continue
        n = len(stack)
        if t == "w" and n >= 1:
            width = stack[-1]
        elif t == "RG" and n >= 3:
            color = tuple(stack[-3:])
        elif t == "q":
            gs.append((tx, ty, width, color))
        elif t == "Q":
            tx, ty, width, color = gs.pop() if gs else (0.0, 0.0, None, None)
        elif t == "cm" and n >= 6:
            tx, ty = tx + stack[-2], ty + stack[-1]
        elif t == "m" and n >= 2:
            cur = [(stack[-2] + tx, stack[-1] + ty)]
            paths.append((width, color, cur))
        elif t == "l" and n >= 2:
            cur.append((stack[-2] + tx, stack[-1] + ty))
        stack = []
    return paths


def boundary_shapes(pdf_path):
    """Name the red outlines. Thick (3.12 pt) red lines are parcel edges; the thin
    (0.48 pt) closed red square is the outparcel's outline (its hatching is ignored).
    The legend's sample square (bottom right, X > 440) is left out. Exact duplicates
    (ArcMap drew one small parcel twice) are dropped."""
    shapes, seen = [], set()
    for w, col, pts in pdf_paths(pdf_path):
        if col != (1.0, 0.0, 0.0) or len(pts) < 4:
            continue
        xs = [p[0] for p in pts]
        if min(xs) > 440 and max(p[1] for p in pts) < 70:
            continue                                        # legend sample
        key = tuple(round(v, 1) for p in pts for v in p)
        if key in seen:
            continue
        seen.add(key)
        if w > 3:
            shapes.append(["parcel", pts])
        elif w < 1 and len(pts) == 5:
            shapes.append(["outparcel", pts])
    # Name the parcels by size. The three largest pieces form the main ranch: the big
    # south-and-centre parcel, the block at its north-west corner (drawn as a separate
    # outline about 14 m away) and the strip along the Weber River at the top (about
    # 70 m away). The three small squares are the detached parcels.
    from shapely.geometry import Polygon
    parcels = [s for s in shapes if s[0] == "parcel"]
    parcels.sort(key=lambda s: -Polygon(s[1]).area)
    names = ["main_south_and_centre", "main_northwest_block", "main_north_strip",
             "detached_1", "detached_2", "detached_3"]
    assert len(parcels) == len(names), len(parcels)
    for s, nm in zip(parcels, names):
        s[0] = nm
    return parcels + [s for s in shapes if s[0] == "outparcel"]


# ----------------------------------------------------------------------------------
# 3. Elevation data
# ----------------------------------------------------------------------------------

def load_dem(lon_w, lat_s, lon_e, lat_n):
    """Mosaic of the two USGS tiles over the given box. Returns (z, lon0, lat0, step):
    z[r, c] is the elevation (m, NAVD88) at lon0 + (c + 0.5) * step, lat0 - (r + 0.5) * step,
    with (lon0, lat0) the north-west corner of the grid, in NAD83 degrees."""
    import rasterio
    from rasterio.merge import merge
    os.makedirs(CACHE, exist_ok=True)
    path = os.path.join(CACHE, "usgs_3dep_13_mapextent.tif")
    if not os.path.exists(path):
        srcs = [rasterio.open("/vsicurl/" + u) for u in TILES]
        pad = 5 * srcs[0].res[0]                       # a few cells of margin
        z, tr = merge(srcs, bounds=(lon_w - pad, lat_s - pad, lon_e + pad, lat_n + pad), nodata=-999999.0)
        prof = srcs[0].profile
        prof.update(height=z.shape[1], width=z.shape[2], transform=tr, tiled=False,
                    compress="deflate")
        with rasterio.open(path, "w", **prof) as dst:
            dst.write(z)
    with rasterio.open(path) as s:
        z = s.read(1).astype(np.float64)
        tr = s.transform
        assert s.crs.to_epsg() == 4269                        # NAD83 geographic
        assert abs(tr.a + tr.e) < 1e-12 and tr.b == tr.d == 0
    # rasterio's merge can add one partial row or column past the requested edge with no
    # data; the request is padded by 5 cells, so trimming empty edge rows is harmless.
    while (z[-1] < -1000).all():
        z = z[:-1]
    while (z[:, -1] < -1000).all():
        z = z[:, :-1]
    assert (z > -1000).all(), "missing cells in the mosaic"
    return z, tr.c, tr.f, tr.a


class Dem:
    def __init__(self, z, lon0, lat0, step):
        self.z, self.lon0, self.lat0, self.step = z, lon0, lat0, step

    def at(self, lon, lat):
        """Bilinear interpolation at lon/lat (arrays)."""
        from scipy.ndimage import map_coordinates
        c = (np.asarray(lon) - self.lon0) / self.step - 0.5
        r = (self.lat0 - np.asarray(lat)) / self.step - 0.5
        return map_coordinates(self.z, [r, c], order=1, mode="nearest")

    def lonlat_grid(self):
        n_r, n_c = self.z.shape
        lons = self.lon0 + (np.arange(n_c) + 0.5) * self.step
        lats = self.lat0 - (np.arange(n_r) + 0.5) * self.step
        return lons, lats


# ----------------------------------------------------------------------------------
# 4a. Contour test
# ----------------------------------------------------------------------------------

def map_raster(pdf_path, dpi=150):
    """The whole page rendered by poppler's pdftoppm at the scan's own resolution
    (150 dpi: one pixel is 0.48 pt). Returns (rgb, top, px_w, px_h): pixel (row, col)
    has its centre at page X = (col + 0.5) * px_w, Y = top - (row + 0.5) * px_h.

    The renderer is used, rather than reading the 17 image strips out of the PDF,
    because the strips are not simply stacked: each is drawn flipped and overlaps the
    next by half a pixel, and the renderer places them exactly as a PDF viewer does.
    The red boundary drawn on the page is in this image too; the contour test ignores
    red pixels, and the figures draw the extracted boundary on top of it as a check."""
    import subprocess
    os.makedirs(CACHE, exist_ok=True)
    stem = os.path.join(CACHE, f"topo_{dpi}dpi")
    if not os.path.exists(stem + "-1.png"):
        subprocess.run(["pdftoppm", "-r", str(dpi), "-png", pdf_path, stem], check=True)
    rgb = np.asarray(Image.open(stem + "-1.png").convert("RGB")).astype(np.float64)
    return rgb, 792.0, 72.0 / dpi, 72.0 / dpi


def contour_pixels(rgb):
    """Brown/olive contour-line pixels: darker than their surroundings, red >= green,
    clearly less blue, and not the pink-red section lines."""
    from scipy.ndimage import median_filter
    R, G, B = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    L = rgb.sum(-1)
    return (R >= G) & (R - B > 22) & (R < 170) & (R - G < 35) & (L < median_filter(L, 7) - 25)


def contour_score(z, interval):
    """Mean of cos(2 pi z / interval): 1 if every pixel is exactly on a multiple of the
    interval, about 0 if elevations bear no relation to it."""
    return float(np.mean(np.cos(2 * np.pi * z / interval)))


# ----------------------------------------------------------------------------------
# 4b. Spot heights printed on the map
# ----------------------------------------------------------------------------------

# Spot heights printed on the map (metres). Positions are the dot's pixel position on a
# 400 dpi rendering of the page, located by eye (about +/- 2 pt, 50 m on the ground) and
# then snapped to the darkest pixel within 17 px. The scan is only 150 dpi, so some digits
# are hard to read:
#   - "clear": every digit is legible. These are the real test.
#   - "unclear": one digit could be read two ways, so both readings are listed. These
#     can't count as independent evidence, because the reading that matches the
#     elevation data would be picked by looking at the data.
# Other spot heights on the map (for example 1733, 1909, 2019, 2023, 2678) were left out
# because a digit or the dot can't be read at all.
SPOT_HEIGHTS = [
    # name,                  readings,      legibility, X400,   Y400 (origin top-left)
    ("Middle Peak",          [2287],        "clear",    953.0,  67.0),
    ("unnamed, east (1998)", [1998],        "clear",    2480.5, 3740.5),
    ("unnamed, east (1736)", [1736],        "clear",    2933.0, 2908.5),
    ("Nielsons Peak",        [1836, 1886],  "unclear",  2216.0, 1967.5),
    ("unnamed, west",        [2095, 2025],  "unclear",  526.0,  3296.0),
]


def snap_dot(gray400, x, y, r=17):
    """Darkest pixel (after a light blur) within r pixels of (x, y), at 400 dpi."""
    from scipy.ndimage import gaussian_filter
    x, y = int(round(x)), int(round(y))
    win = gaussian_filter(gray400[y - r:y + r + 1, x - r:x + r + 1], 1.5)
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    win = np.where(xx ** 2 + yy ** 2 <= r * r, win, np.inf)
    j, i = np.unravel_index(np.argmin(win), win.shape)
    return x + i - r, y + j - r


# ----------------------------------------------------------------------------------
# Main
# ----------------------------------------------------------------------------------

def write_csv(path, header, rows):
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def main():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from pyproj import Geod, Transformer
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    from shapely import transform as shp_transform

    os.makedirs(FIG, exist_ok=True)
    geo = MapGeoref(PDF)
    checks = []   # (check, value, unit, note)

    # --- 1. georeference, compared with the earlier hand fit ------------------------
    write_csv(os.path.join(DATA, "topo_map_geopdf_georeference.csv"),
              ["quantity", "value", "note"],
              [["source", "WasatchPeaksTopoMap.pdf", "page /VP /Measure dictionary (GeoPDF)"],
               ["projection", "WGS 84 / Web Mercator (auxiliary sphere)", geo.wkt[:60] + "..."],
               ["page_bbox_pt", " ".join(f"{v:g}" for v in geo.bbox), "x0 y0 x1 y1 of the georeferenced area"],
               ["lat_south", geo.lat_s, "degrees, bottom edge"],
               ["lat_north", geo.lat_n, "degrees, top edge"],
               ["lon_west", geo.lon_w, "degrees, left edge"],
               ["lon_east", geo.lon_e, "degrees, right edge"]])
    old = {r["quantity"]: r["value"] for r in csv.DictReader(open(os.path.join(DATA, "georeference.csv")))}
    if "map_top_left_lat" in old:
        dn = (geo.lat_n - float(old["map_top_left_lat"])) * M_PER_DEG_LAT
        de = (geo.lon_w - float(old["map_top_left_lon"])) * M_PER_DEG_LAT * math.cos(math.radians(geo.lat_n))
        checks.append(("hand-fitted map corner (data/georeference.csv) minus GeoPDF corner",
                       f"{-de:.0f} E, {-dn:.0f} N", "m",
                       "the earlier fit from section lines and streams, compared with the map's own georeference"))

    # --- 2. boundary ------------------------------------------------------------------
    shapes = boundary_shapes(PDF)
    rows, polys = [], {}
    for name, pts in shapes:
        lon, lat = geo.page_to_lonlat([p[0] for p in pts], [p[1] for p in pts])
        polys[name] = Polygon(list(zip(lon, lat)))
        for k, (X, Y, a, b) in enumerate(zip([p[0] for p in pts], [p[1] for p in pts], lon, lat)):
            rows.append([name, k, f"{a:.6f}", f"{b:.6f}", f"{X:.3f}", f"{Y:.3f}"])
    write_csv(os.path.join(DATA, "ranch_boundary_geopdf.csv"),
              ["shape", "vertex", "lon", "lat", "page_x_pt", "page_y_pt"], rows)
    main_parts = [p for n, p in polys.items() if n.startswith("main")]
    ranch = unary_union(main_parts).difference(polys["outparcel"])
    geod = Geod(ellps="WGS84")
    acres = lambda g: abs(geod.geometry_area_perimeter(g)[0]) / 4046.8564224
    checks.append(("ranch area: main parcel minus outparcel", f"{acres(ranch):.0f}", "acres",
                   "problem: 'almost 13,000 acre ranch'"))
    det = sum(acres(p) for n, p in polys.items() if n.startswith("detached"))
    checks.append(("three detached parcels, total", f"{det:.0f}", "acres", ""))
    checks.append(("outparcel", f"{acres(polys['outparcel']):.0f}", "acres", ""))
    # overlap with the earlier traced outline
    tr_rows = list(csv.DictReader(open(os.path.join(DATA, "bounded_area_outline.csv"))))
    rings = {}
    for r in tr_rows:
        rings.setdefault(int(r["ring"]), []).append((float(r["lon"]), float(r["lat"])))
    traced = Polygon(rings[0], [rings[k] for k in rings if k > 0])
    to_m = Transformer.from_crs("EPSG:4326", "EPSG:32612", always_xy=True).transform
    proj = lambda g: shp_transform(g, lambda xy: np.column_stack(to_m(xy[:, 0], xy[:, 1])))
    a_m, b_m = proj(ranch), proj(traced.buffer(0))
    jac = a_m.intersection(b_m).area / a_m.union(b_m).area
    checks.append(("overlap with the earlier traced outline (data/bounded_area_outline.csv), Jaccard index",
                   f"{jac:.3f}", "", "1 = identical"))
    hd = a_m.boundary.hausdorff_distance(b_m.boundary)
    checks.append(("largest distance between the two outlines' edges (Hausdorff)", f"{hd:.0f}", "m", ""))

    # --- 3. elevation data --------------------------------------------------------------
    z, lon0, lat0, step = load_dem(geo.lon_w, geo.lat_s, geo.lon_e, geo.lat_n)
    dem = Dem(z, lon0, lat0, step)
    lons, lats = dem.lonlat_grid()
    checks.append(("elevation grid spacing", f"{step * 3600:.4f} arc-seconds = "
                   f"{step * M_PER_DEG_LAT:.1f} m N-S x {step * M_PER_DEG_LAT * math.cos(math.radians(41.07)):.1f} m E-W",
                   "", "USGS 3DEP 1/3 arc-second"))

    # write the grid around the ranch (all parcels) with a buffer
    allp = unary_union(list(polys.values()))
    bw, bs, be, bn = allp.bounds
    dlat = CROP_BUFFER_M / M_PER_DEG_LAT
    dlon = dlat / math.cos(math.radians((bs + bn) / 2))
    ci = np.where((lons >= bw - dlon) & (lons <= be + dlon))[0]
    ri = np.where((lats >= bs - dlat) & (lats <= bn + dlat))[0]
    sub = z[np.ix_(ri, ci)]
    with open(os.path.join(DATA, "elevation_10m_grid.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["lat \\ lon"] + [f"{v:.6f}" for v in lons[ci]])
        for la, row in zip(lats[ri], sub):
            w.writerow([f"{la:.6f}"] + [f"{v:.1f}" for v in row])
    checks.append(("output grid size (data/elevation_10m_grid.csv)", f"{len(ri)} rows x {len(ci)} columns", "",
                   f"ranch bounding box plus {CROP_BUFFER_M} m"))

    # relief inside the ranch
    LON, LAT = np.meshgrid(lons[ci], lats[ri])
    from shapely import contains_xy
    inside = contains_xy(ranch, LON, LAT)
    zin = sub[inside]
    checks.append(("lowest point in the ranch", f"{zin.min():.0f}", "m", ""))
    checks.append(("highest point in the ranch", f"{zin.max():.0f}", "m", ""))
    checks.append(("vertical drop in the ranch", f"{(zin.max() - zin.min()) / 0.3048:.0f}", "ft",
                   "problem: 'a 4750 foot drop'"))

    # --- 4a. contour test ---------------------------------------------------------------
    rgb, top, px_w, px_h = map_raster(PDF)
    mask = contour_pixels(rgb)
    rr, cc = np.nonzero(mask)
    X = (cc + 0.5) * px_w
    Y = top - (rr + 0.5) * px_h
    # leave out the title block (top right) and legend (bottom right)
    keep = ~(((X > 460) & (Y > 655)) | ((X > 438) & (Y < 70)))
    X, Y = X[keep], Y[keep]
    plon, plat = geo.page_to_lonlat(X, Y)
    coslat = math.cos(math.radians(41.07))
    shifts = np.arange(-300, 301, 10)
    S = np.zeros((len(shifts), len(shifts)))
    for i, dy in enumerate(shifts):
        for j, dx in enumerate(shifts):
            zz = dem.at(plon + dx / (M_PER_DEG_LAT * coslat), plat + dy / M_PER_DEG_LAT)
            S[i, j] = contour_score(zz, CONTOUR_INTERVAL_M)
    bi, bj = np.unravel_index(np.argmax(S), S.shape)
    z0 = dem.at(plon, plat)
    s0 = contour_score(z0, CONTOUR_INTERVAL_M)
    checks.append(("contour pixels used", f"{len(X)}", "", "brown contour lines on the map raster"))
    checks.append(("contour score with no shift", f"{s0:.3f}", "",
                   "mean cos(2 pi z / 50 m); 1 = every pixel on a 50 m contour, 0 = no relation"))
    checks.append(("shift that gives the best contour score", f"{shifts[bj]} E, {shifts[bi]} N", "m",
                   f"best score {S[bi, bj]:.3f}; searched +/-300 m in 10 m steps"))
    # same test with other intervals, to confirm the map's interval
    interval_rows = []
    for iv in (10, 20, 25, 40, 50, 100):
        sc = contour_score(z0, iv)
        interval_rows.append([iv, f"{sc:.3f}"])
    # random-placement baseline: shift every pixel by a large random offset
    rng = np.random.default_rng(0)
    zr = dem.at(plon + rng.uniform(-0.03, 0.03, len(plon)), plat + rng.uniform(-0.03, 0.03, len(plat)))
    checks.append(("contour score if the map were placed at random", f"{contour_score(zr, CONTOUR_INTERVAL_M):.3f}",
                   "", "baseline: pixels moved by up to 2.5 km at random"))
    # mean distance from a contour pixel to the nearest 50 m level, in elevation terms
    resid = (z0 + CONTOUR_INTERVAL_M / 2) % CONTOUR_INTERVAL_M - CONTOUR_INTERVAL_M / 2
    checks.append(("median |elevation - nearest 50 m level| at contour pixels", f"{np.median(np.abs(resid)):.1f}",
                   "m", "uniform random would give 12.5 m"))
    # the best shift in each quarter of the map, to see whether the offset is uniform
    quarter_rows = []
    qsh = np.arange(-150, 151, 5)
    for qname, sel in [("north-west", (X < 306) & (Y > 395)), ("north-east", (X >= 306) & (Y > 395)),
                       ("south-west", (X < 306) & (Y <= 395)), ("south-east", (X >= 306) & (Y <= 395))]:
        Q = np.array([[contour_score(dem.at(plon[sel] + dx / (M_PER_DEG_LAT * coslat),
                                             plat[sel] + dy / M_PER_DEG_LAT), CONTOUR_INTERVAL_M)
                       for dx in qsh] for dy in qsh])
        qi, qj = np.unravel_index(np.argmax(Q), Q.shape)
        quarter_rows.append([qname, int(sel.sum()), f"{Q[len(qsh) // 2, len(qsh) // 2]:.3f}",
                             int(qsh[qj]), int(qsh[qi]), f"{Q[qi, qj]:.3f}"])
    write_csv(os.path.join(DATA, "elevation_10m_contour_shift_by_quarter.csv"),
              ["quarter", "contour_pixels", "score_no_shift", "best_shift_east_m", "best_shift_north_m",
               "best_score"], quarter_rows)
    write_csv(os.path.join(DATA, "elevation_10m_contour_intervals.csv"),
              ["interval_m", "contour_score_no_shift"], interval_rows)
    write_csv(os.path.join(DATA, "elevation_10m_contour_shift_search.csv"),
              ["shift_east_m", "shift_north_m", "contour_score"],
              [[int(dx), int(dy), f"{S[i, j]:.4f}"] for i, dy in enumerate(shifts) for j, dx in enumerate(shifts)])

    # --- 4b. spot heights -----------------------------------------------------------------
    import subprocess
    png400 = os.path.join(CACHE, "topo_400dpi")
    if not os.path.exists(png400 + "-1.png"):
        subprocess.run(["pdftoppm", "-r", "400", "-png", PDF, png400], check=True)
    gray = np.asarray(Image.open(png400 + "-1.png").convert("L")).astype(float)
    spot_rows = []
    for name, readings, legib, x4, y4 in SPOT_HEIGHTS:
        sx, sy = snap_dot(gray, x4, y4)
        Xp, Yp = (sx + 0.5) * 72 / 400, 792 - (sy + 0.5) * 72 / 400
        lo, la = geo.page_to_lonlat(Xp, Yp)
        lo, la = float(lo), float(la)
        z_at = float(dem.at([lo], [la])[0])
        # highest elevation within 100 m (spot heights mark summits; the dot is placed
        # to about +/- 50 m at this scale)
        r_m = 100
        rr_ = np.where(np.abs(lats - la) <= r_m / M_PER_DEG_LAT)[0]
        cc_ = np.where(np.abs(lons - lo) <= r_m / (M_PER_DEG_LAT * coslat))[0]
        LO, LA = np.meshgrid(lons[cc_], lats[rr_])
        dd = np.hypot((LO - lo) * M_PER_DEG_LAT * coslat, (LA - la) * M_PER_DEG_LAT)
        zz = np.where(dd <= r_m, z[np.ix_(rr_, cc_)], -np.inf)
        k = np.unravel_index(np.argmax(zz), zz.shape)
        spot_rows.append([name, " or ".join(str(v) for v in readings), legib, f"{lo:.6f}", f"{la:.6f}",
                          f"{z_at:.1f}", f"{zz[k]:.1f}", f"{dd[k]:.0f}",
                          " or ".join(f"{zz[k] - v:+.1f}" for v in readings)])
    write_csv(os.path.join(DATA, "topo_map_spot_heights.csv"),
              ["name", "map_elev_m", "legibility", "lon", "lat", "dem_elev_at_dot_m", "dem_max_within_100m_m",
               "distance_dot_to_dem_max_m", "dem_max_minus_map_m"], spot_rows)

    # --- 4d. against the older 30 m grid ----------------------------------------------
    old_path = os.path.join(DATA, "wasatch_elevation_30m.csv")
    if os.path.exists(old_path):
        ol = np.loadtxt(old_path, delimiter=",", skiprows=1, usecols=(0, 1, 4))
        m = ((ol[:, 1] > geo.lon_w) & (ol[:, 1] < geo.lon_e) & (ol[:, 0] > geo.lat_s) & (ol[:, 0] < geo.lat_n))
        d = ol[m, 2] - dem.at(ol[m, 1], ol[m, 0])
        checks.append(("older 30 m grid minus this grid, at the 30 m grid's points",
                       f"mean {d.mean():+.1f}, median |diff| {np.median(np.abs(d)):.1f}, 99th pct |diff| {np.percentile(np.abs(d), 99):.1f}",
                       "m", f"{m.sum()} points; data/wasatch_elevation_30m.csv"))

    write_csv(os.path.join(DATA, "elevation_10m_checks.csv"), ["check", "value", "unit", "note"], checks)

    # --- figures ------------------------------------------------------------------------
    H, W = rgb.shape[:2]
    # page extent of the raster, then lon/lat extent (Mercator rows -> use page coords for plotting)
    def to_px(lon, lat):
        """lon/lat -> raster pixel (col, row), the inverse of the GeoPDF transform."""
        x0, y0, x1, y1 = geo.bbox
        u = (np.asarray(lon) - geo.lon_w) / (geo.lon_e - geo.lon_w)
        my = np.array([merc_y(v) for v in np.atleast_1d(lat)])
        v = (my - merc_y(geo.lat_n)) / (merc_y(geo.lat_s) - merc_y(geo.lat_n))
        Xp, Yp = x0 + u * (x1 - x0), y0 + v * (y1 - y0)
        return Xp / px_w, (top - Yp) / px_h

    # contour lines of the 10 m data, drawn in map pixel coordinates
    cs_lons, cs_lats = lons, lats
    gx, _ = to_px(cs_lons, np.full(len(cs_lons), lats[0]))
    _, gy = to_px(np.full(len(cs_lats), lons[0]), cs_lats)

    fig, axes = plt.subplots(1, 2, figsize=(13, 8.6), gridspec_kw={"width_ratios": [1.0, 1.0]})
    ax = axes[0]
    ax.imshow(rgb.astype(np.uint8))
    ax.contour(gx, gy, z, levels=np.arange(1250, 3001, 250), colors="blue", linewidths=0.5)
    for name, pts in shapes:
        xs, ys = [p[0] / px_w for p in pts], [(top - p[1]) / px_h for p in pts]
        ax.plot(xs, ys, color="red", lw=0.8)
    ax.set_title("Whole map: 10 m data contours every 250 m (blue)")
    ax.set_xticks([]); ax.set_yticks([])
    ax = axes[1]
    c0, c1, r0, r1 = 520, 760, 560, 800
    ax.imshow(rgb.astype(np.uint8)[r0:r1, c0:c1], extent=(c0, c1, r1, r0))
    ax.contour(gx, gy, z, levels=np.arange(1250, 3001, 50), colors="blue", linewidths=0.6)
    ax.set_xlim(c0, c1); ax.set_ylim(r1, r0)
    ax.set_title("Zoom (about 3 x 3 km): 10 m data contours every 50 m (blue)\n"
                 "over the map's own 50 m contours (brown)")
    ax.set_xticks([]); ax.set_yticks([])
    rect = plt.Rectangle((c0, r0), c1 - c0, r1 - r0, fill=False, color="black", lw=1.2)
    axes[0].add_patch(rect)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "topo_map_with_10m_contours.png"), dpi=110)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(6.2, 5.2))
    im = ax.imshow(S, origin="lower", extent=(shifts[0] - 5, shifts[-1] + 5, shifts[0] - 5, shifts[-1] + 5),
                   cmap="viridis")
    ax.plot(shifts[bj], shifts[bi], "r+", ms=14, mew=2, label=f"best: {shifts[bj]} m E, {shifts[bi]} m N")
    ax.plot(0, 0, "wo", mfc="none", ms=10, label="no shift (the map's own georeference)")
    ax.set_xlabel("shift east (m)"); ax.set_ylabel("shift north (m)")
    ax.set_title("Contour score for each shift of the map")
    ax.legend(loc="lower left", fontsize=8)
    fig.colorbar(im, ax=ax, label="contour score")
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "contour_shift_search.png"), dpi=150)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(6.2, 3.6))
    ax.hist(resid, bins=np.arange(-25, 25.1, 2.5), color="tab:brown", edgecolor="white", label="contour pixels on the map")
    ax.hist((zr + 25) % 50 - 25, bins=np.arange(-25, 25.1, 2.5), histtype="step", color="k", density=False,
            weights=np.full(len(zr), len(resid) / len(zr)), label="same pixels, placed at random")
    ax.set_xlabel("elevation in the 10 m data minus the nearest multiple of 50 m (m)")
    ax.set_ylabel("pixels")
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "contour_residuals.png"), dpi=150)
    plt.close(fig)

    # hillshade of the output grid with the boundary and spot heights
    from matplotlib.colors import LightSource
    ls = LightSource(azdeg=315, altdeg=45)
    dx_m = step * M_PER_DEG_LAT * coslat
    dy_m = step * M_PER_DEG_LAT
    shade = ls.hillshade(sub, vert_exag=1, dx=dx_m, dy=dy_m)
    fig, ax = plt.subplots(figsize=(6.4, 9.2))
    ext = (lons[ci][0], lons[ci][-1], lats[ri][-1], lats[ri][0])
    ax.imshow(shade, cmap="gray", extent=ext, aspect=1 / coslat)
    zim = ax.imshow(sub, cmap="terrain", alpha=0.45, extent=ext, aspect=1 / coslat)
    for name, p in polys.items():
        xs, ys = p.exterior.xy
        ax.plot(xs, ys, color="red" if not name.startswith("detached") else "orange", lw=1.2)
    for r in spot_rows:
        ax.plot(float(r[3]), float(r[4]), "k^", ms=6)
        ax.annotate(f"{r[1]}", (float(r[3]), float(r[4])), xytext=(4, 4), textcoords="offset points", fontsize=7)
    ax.set_xlabel("longitude"); ax.set_ylabel("latitude")
    fig.colorbar(zim, ax=ax, label="elevation (m)", shrink=0.6)
    ax.set_title("USGS 10 m elevation data with the map's ranch boundary")
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "elevation_10m_ranch.png"), dpi=150)
    plt.close(fig)

    for c in checks:
        print(" | ".join(str(v) for v in c))
    for r in spot_rows:
        print(r)
    print(interval_rows)
    for r in quarter_rows:
        print(r)


if __name__ == "__main__":
    main()
