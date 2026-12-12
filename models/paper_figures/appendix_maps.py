"""Two maps for the paper's appendix: grade bands and land cover on the property.

    python3 -m models.paper_figures.appendix_maps

1. Grade bands (figures/paper/grade_bands.png). Grade at every point of the 10 m USGS
   grid (data/elevation_10m_grid.csv), from the elevation differences to the
   neighbouring points (numpy.gradient), sorted into the problem's bands: under 6 %
   (too flat), 6-25 % green, 25-40 % blue, over 40 % black. Shares are of the points
   inside the property: the three main pieces of data/ranch_boundary_geopdf.csv minus
   the outparcel (paper Section 3).
2. Land cover (figures/paper/land_cover.png). ESA WorldCover 2021, 10 m (Zanaga et al.,
   2022), read once for the area around the ranch and sampled at the centre of every
   30 m cell of the model's grid inside the property. Saved to
   data/land_cover_30m.csv so the map can be redrawn without the download. "Trees" is
   WorldCover class 10 (tree cover); every other class (mostly grassland and
   shrubland) is "open".

Both maps use the model's local coordinates: km east and north of the average
boundary point (paper Section 1.2). Shares are written to
models/paper_figures/results.md.
"""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch
from matplotlib.path import Path as MPath
import numpy as np

REPO = Path(__file__).resolve().parents[2]
DATA, OUT = REPO / "data", REPO / "figures" / "paper"
R_EARTH = 6371008.8
FT = 0.3048
WORLDCOVER = ("https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/"
              "ESA_WorldCover_10m_2021_v200_N39W114_Map.tif")


def boundary():
    """Main pieces and the outparcel as (lon, lat) arrays; detached parcels left out."""
    shapes = {}
    with open(DATA / "ranch_boundary_geopdf.csv") as f:
        for r in csv.DictReader(f):
            shapes.setdefault(r["shape"], []).append((float(r["lon"]), float(r["lat"])))
    return {k: np.array(v) for k, v in shapes.items() if not k.startswith("detached")}


def inside(shapes, lon, lat):
    pts = np.column_stack([np.ravel(lon), np.ravel(lat)])
    ins = np.zeros(len(pts), bool)
    for name, ll in shapes.items():
        hit = MPath(ll).contains_points(pts)
        ins = ins & ~hit if name == "outparcel" else ins | hit
    return ins.reshape(np.shape(lon))


def local_km(shapes):
    """Functions from (lon, lat) to km east and north of the average boundary point."""
    allpts = np.vstack(list(shapes.values()))
    lon0, lat0 = allpts.mean(axis=0)
    ky = np.radians(1) * R_EARTH / 1000
    kx = ky * np.cos(np.radians(lat0))
    return lambda lon, lat: ((np.asarray(lon) - lon0) * kx, (np.asarray(lat) - lat0) * ky)


def draw_outline(ax, shapes, to_km):
    for name, ll in shapes.items():
        x, y = to_km(ll[:, 0], ll[:, 1])
        ax.plot(np.append(x, x[0]), np.append(y, y[0]), color="black", lw=0.9)


def grade_bands(shapes, to_km, lines):
    with open(DATA / "elevation_10m_grid.csv") as f:
        lons = np.array(f.readline().strip().split(",")[1:], float)
    arr = np.loadtxt(DATA / "elevation_10m_grid.csv", delimiter=",", skiprows=1)
    lats, z = arr[:, 0], arr[:, 1:]
    lat0 = lats.mean()
    dy = np.radians(lats[1] - lats[0]) * R_EARTH                 # negative: rows run south
    dx = np.radians(lons[1] - lons[0]) * R_EARTH * np.cos(np.radians(lat0))
    gy, gx = np.gradient(z, dy, dx)
    g = 100 * np.hypot(gx, gy)                                    # grade, %
    LON, LAT = np.meshgrid(lons, lats)
    m = inside(shapes, LON, LAT)
    band = np.digitize(g, [6, 25, 40]).astype(float)              # 0 flat, 1 green, 2 blue, 3 black
    band[~m] = np.nan
    names = ["under 6 % (too flat)", "6-25 % green", "25-40 % blue", "over 40 % black"]
    colors = ["#d9d9d9", "#2e9e48", "#2364c9", "#2b2b2b"]
    shares = [100 * np.mean(band[m] == k) for k in range(4)]
    lines += ["## Grade bands (figures/paper/grade_bands.png)", "",
              "| Band | Share of the property |", "|---|---|"]
    lines += [f"| {n} | {s:.1f} % |" for n, s in zip(names, shares)] + [""]

    (x0, y0), (x1, y1) = to_km(lons[0], lats[-1]), to_km(lons[-1], lats[0])
    fig, ax = plt.subplots(figsize=(6, 8.5))
    ax.imshow(band, cmap=ListedColormap(colors), vmin=-0.5, vmax=3.5,
              extent=[x0 - dx / 2000, x1 + dx / 2000, y0 + dy / 2000, y1 - dy / 2000],
              origin="upper", interpolation="nearest")
    draw_outline(ax, shapes, to_km)
    ax.legend(handles=[Patch(color=c, label=f"{n}: {s:.0f} %")
                       for c, n, s in zip(colors, names, shares)],
              loc="lower left", fontsize=8, title="Grade (share of property)",
              title_fontsize=8)
    ax.set_xlabel("km east")
    ax.set_ylabel("km north")
    ax.set_aspect("equal")
    ax.set_title("Grade bands inside the property (10 m elevation grid)", fontsize=10)
    fig.tight_layout()
    fig.savefig(OUT / "grade_bands.png", dpi=200)
    plt.close(fig)


def land_cover_csv(shapes, to_km):
    """WorldCover class and elevation at every 30 m cell centre inside the property."""
    path = DATA / "land_cover_30m.csv"
    if path.exists():
        return path
    import rasterio                                               # only for the download
    from rasterio.windows import from_bounds
    from scipy.ndimage import map_coordinates
    allpts = np.vstack(list(shapes.values()))
    (lomin, lamin), (lomax, lamax) = allpts.min(0) - 0.002, allpts.max(0) + 0.002
    with rasterio.open(WORLDCOVER) as r:
        win = from_bounds(lomin, lamin, lomax, lamax, r.transform)
        lc = r.read(1, window=win)
        tr = r.window_transform(win)
    with open(DATA / "elevation_10m_grid.csv") as f:
        lons = np.array(f.readline().strip().split(",")[1:], float)
    arr = np.loadtxt(DATA / "elevation_10m_grid.csv", delimiter=",", skiprows=1)
    lats, z = arr[:, 0], arr[:, 1:]
    lon0, lat0 = allpts.mean(axis=0)
    ky = np.radians(1) * R_EARTH
    kx = ky * np.cos(np.radians(lat0))
    xs = np.arange(np.ceil((lomin - lon0) * kx / 30) * 30, (lomax - lon0) * kx, 30)
    ys = np.arange(np.ceil((lamin - lat0) * ky / 30) * 30, (lamax - lat0) * ky, 30)
    X, Y = np.meshgrid(xs, ys)
    LON, LAT = lon0 + X / kx, lat0 + Y / ky
    m = inside(shapes, LON, LAT)
    col = ((LON[m] - tr.c) / tr.a).astype(int)
    row = ((LAT[m] - tr.f) / tr.e).astype(int)
    cls = lc[row, col]
    elev = map_coordinates(z, [(LAT[m] - lats[0]) / (lats[1] - lats[0]),
                               (LON[m] - lons[0]) / (lons[1] - lons[0])], order=1)
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["x_m", "y_m", "elevation_m", "worldcover_class"])
        for x, y, e, c in zip(X[m], Y[m], elev, cls):
            w.writerow([int(x), int(y), round(float(e), 1), int(c)])
    return path


def land_cover(shapes, to_km, lines):
    d = np.loadtxt(land_cover_csv(shapes, to_km), delimiter=",", skiprows=1)
    x, y, elev, cls = d[:, 0] / 1000, d[:, 1] / 1000, d[:, 2], d[:, 3].astype(int)
    tree = cls == 10
    high = elev >= 8000 * FT
    names = {10: "tree cover", 20: "shrubland", 30: "grassland", 40: "cropland",
             50: "built-up", 60: "bare or sparse", 80: "water", 90: "wetland"}
    lines += ["## Land cover (figures/paper/land_cover.png)", "",
              "| Part of the property | Cells (30 m) | Trees | Open |", "|---|---|---|---|"]
    for label, sel in [("all", np.ones_like(tree)), ("below 8,000 ft", ~high),
                       ("8,000 ft and above", high)]:
        lines.append(f"| {label} | {sel.sum():,} | {100 * tree[sel].mean():.0f} % | "
                     f"{100 * (~tree[sel]).mean():.0f} % |")
    lines += ["", "Open ground by WorldCover class: " + ", ".join(
        f"{names.get(c, c)} {100 * np.mean(cls == c):.1f} %" for c in sorted(set(cls)) if c != 10)
        + " (shares of all cells).", ""]

    # back onto a 30 m raster for drawing: 0 open, 1 trees, NaN outside
    j = np.round((x - x.min()) / 0.03).astype(int)
    i = np.round((y - y.min()) / 0.03).astype(int)
    img = np.full((i.max() + 1, j.max() + 1), np.nan)
    zimg = np.full(img.shape, np.nan)
    img[i, j], zimg[i, j] = tree, elev
    ext = [x.min() - 0.015, x.max() + 0.015, y.min() - 0.015, y.max() + 0.015]
    fig, ax = plt.subplots(figsize=(6, 8.5))
    ax.imshow(img, cmap=ListedColormap(["#e3cf8a", "#3f7f3f"]), vmin=0, vmax=1,
              extent=ext, origin="lower", interpolation="nearest")
    ax.contour(np.linspace(ext[0], ext[1], img.shape[1]), np.linspace(ext[2], ext[3], img.shape[0]),
               np.nan_to_num(zimg, nan=0.0), levels=[8000 * FT], colors="#c0392b", linewidths=0.9)
    draw_outline(ax, shapes, to_km)
    ax.legend(handles=[Patch(color="#3f7f3f", label=f"trees: {100 * tree.mean():.0f} %"),
                       Patch(color="#e3cf8a", label=f"open: {100 * (~tree).mean():.0f} %"),
                       plt.Line2D([], [], color="#c0392b", lw=0.9, label="8,000 ft contour")],
              loc="lower left", fontsize=8, title="Land cover (share of property)",
              title_fontsize=8)
    ax.set_xlabel("km east")
    ax.set_ylabel("km north")
    ax.set_aspect("equal")
    ax.set_title("Land cover inside the property (ESA WorldCover 2021)", fontsize=10)
    fig.tight_layout()
    fig.savefig(OUT / "land_cover.png", dpi=200)
    plt.close(fig)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    shapes = boundary()
    to_km = local_km(shapes)
    lines = ["# Appendix maps: results", "",
             "Written by `python3 -m models.paper_figures.appendix_maps` "
             "(models/paper_figures/appendix_maps.py, whose docstring explains the method).", ""]
    grade_bands(shapes, to_km, lines)
    land_cover(shapes, to_km, lines)
    (Path(__file__).parent / "results.md").write_text("\n".join(lines))
    print("\n".join(lines))


if __name__ == "__main__":
    main()
