"""Output 1 - the bounded area, traced from the provided topographic map.

WasatchPeaksTopoMap.pdf (provided by COMAP) outlines the ranch in thick red.
We turn that outline into a mask on the 15 m DEM grid in three steps.

1. Trace. Render the PDF at MAP_DPI, keep strongly red pixels, remove thin
   lines (section lines, outparcel hatching) with a 5x5 morphological
   opening, fill the closed outline, keep the largest connected piece (the
   main ranch; three detached ~17-acre squares are dropped as too small to
   ski), and cut out the hatched outparcel, which is not ranch land.

2. Scale. The map's thin red lines are the Public Land Survey section grid,
   exactly 1 mile apart. Their spacing in pixels is the peak of the
   autocorrelation of the column (and row) red-pixel counts, so
       s = 1609.344 m / spacing_px      (metres per map pixel)

3. Offset. The map is north-up. Its offset is found by sliding the map's
   blue stream lines over the DEM and choosing the shift where streams sit
   deepest in DEM valleys (valley index = 300 m local mean elevation minus
   elevation). The search starts at Francis Peak, a surveyed summit marked on
   the map, and covers +-3 km.

Writes data/bounded_area_outline.csv and data/georeference.csv (readable),
and data/cache/mask.npy (binary cache used by the model).
"""
import csv

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

from . import config as C

MILE_M = 1609.344


def render_map():
    import pypdfium2 as pdfium
    page = pdfium.PdfDocument(str(C.TOPO_PDF))[0]
    img = page.render(scale=C.MAP_DPI / 72).to_pil().convert("RGB")
    return np.asarray(img).astype(int)


def trace_parcel(a):
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    red = (R > 180) & (G < 90) & (B < 90)
    thick = ndi.binary_opening(red, structure=np.ones((5, 5)))
    thick[C.LEGEND_PX[1]:, C.LEGEND_PX[0]:] = False
    filled = ndi.binary_fill_holes(thick)
    lab, n = ndi.label(filled)
    sizes = ndi.sum(filled, lab, range(1, n + 1))
    parcel = lab == (1 + int(np.argmax(sizes)))
    c0, r0, c1, r1 = C.OUTPARCEL_PX
    parcel[r0:r1 + 1, c0:c1 + 1] = False
    return parcel


def section_spacing(a):
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    red = (R > 150) & (R - G > 60) & (R - B > 60)
    lags = []
    for prof in (red.sum(0), red.sum(1)):
        p = prof - np.convolve(prof, np.ones(61) / 61, "same")
        p = p - p.mean()
        ac = np.correlate(p, p, "full")[len(p) - 1:]
        lo, hi = int(0.4 * C.MAP_DPI), int(3 * C.MAP_DPI)   # plausible range
        lags.append(lo + int(np.argmax(ac[lo:hi])))
    return float(np.mean(lags)), lags


def fit_offset(a, dem, s):
    from .terrain import Terrain
    T = Terrain(dict(dem, mask=np.ones_like(dem["z"], bool)))
    valley = ndi.uniform_filter(T.z, 21) - T.z
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    v, u = np.nonzero((B > 150) & (G > 130) & (R < 110) & (B - R > 70))
    pick = np.random.default_rng(0).choice(len(u), min(20000, len(u)), replace=False)
    u, v = u[pick], v[pick]
    lon0, lat0, kx, ky = (float(dem[k]) for k in ("lon0", "lat0", "kx", "ky"))
    fx = (C.FRANCIS_PEAK[0] - lon0) * kx
    fy = (C.FRANCIS_PEAK[1] - lat0) * ky
    gx, gy = fx - s * C.FRANCIS_PEAK_PX[0], fy + s * C.FRANCIS_PEAK_PX[1]

    def score(x0, y0):
        return float(np.mean(T.nearest(valley, x0 + s * u, y0 - s * v)))

    best = (-np.inf, 0.0, 0.0)
    for step, span in ((100, 3000), (15, 150)):     # coarse, then fine
        cx, cy = best[1], best[2]
        for dx in np.arange(cx - span, cx + span + 1, step):
            for dy in np.arange(cy - span, cy + span + 1, step):
                sc = score(gx + dx, gy + dy)
                if sc > best[0]:
                    best = (sc, dx, dy)
    return gx + best[1], gy + best[2], best, score(gx, gy)


def build_boundary(dem):
    a = render_map()
    parcel = trace_parcel(a)
    spacing, lags = section_spacing(a)
    s = MILE_M / spacing
    x0, y0, best, base = fit_offset(a, dem, s)

    # DEM cell centre -> map pixel -> inside parcel?
    X, Y = np.meshgrid(dem["x"], dem["y"])
    u = np.round((X - x0) / s).astype(int)
    v = np.round((y0 - Y) / s).astype(int)
    ok = (u >= 0) & (v >= 0) & (u < parcel.shape[1]) & (v < parcel.shape[0])
    mask = np.zeros(X.shape, bool)
    mask[ok] = parcel[v[ok], u[ok]]
    C.CACHE.mkdir(parents=True, exist_ok=True)
    np.save(C.CACHE / "mask.npy", mask)

    lon0, lat0, kx, ky = (float(dem[k]) for k in ("lon0", "lat0", "kx", "ky"))
    acres = parcel.sum() * s * s / 4046.86
    z = dem["z"][mask]
    rows = [
        ("map_dpi", C.MAP_DPI, "render resolution of WasatchPeaksTopoMap.pdf"),
        ("section_spacing_px", round(spacing, 1), f"1 mile, from autocorrelation (cols, rows = {lags})"),
        ("metres_per_map_px", round(s, 3), "1609.344 / section_spacing_px"),
        ("map_scale_1_to", round(s / (0.0254 / C.MAP_DPI)), "implied paper map scale"),
        ("offset_shift_from_anchor_m", f"{best[1]:.0f} E, {best[2]:.0f} N", "stream fit vs Francis Peak anchor"),
        ("stream_valley_index_m", round(best[0], 2), f"mean depth of map streams below 300 m local mean (anchor only: {base:.2f})"),
        ("map_top_left_lat", round(lat0 + y0 / ky, 5), "north edge of map"),
        ("map_top_left_lon", round(lon0 + x0 / kx, 5), "west edge of map"),
        ("parcel_acres", round(acres), "traced main parcel minus outparcel"),
        ("elev_min_m", round(float(z.min())), "inside the bounded area"),
        ("elev_max_m", round(float(z.max())), "inside the bounded area"),
        ("relief_ft", round(float(z.max() - z.min()) * 3.2808), "brochure says 4750 ft"),
    ]
    with open(C.DATA / "georeference.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["quantity", "value", "note"])
        w.writerows(rows)

    # outline as lon/lat, from the map-resolution parcel edge
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    cs = plt.contour(parcel.astype(float), levels=[0.5])
    plt.close()
    with open(C.DATA / "bounded_area_outline.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["ring", "vertex", "lon", "lat"])
        for ring, seg in enumerate(cs.allsegs[0]):
            seg = seg[::4] if len(seg) > 40 else seg
            for k, (uu, vv) in enumerate(seg):
                w.writerow([ring, k, round(lon0 + (x0 + s * uu) / kx, 6),
                            round(lat0 + (y0 - s * vv) / ky, 6)])
    for q, v, _ in rows:
        print(f"{q:28s} {v}")
    return mask
