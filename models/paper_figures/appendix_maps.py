"""Grade-band map for the paper's Appendix A (Appendix B before the 2026-12-12 relettering).

    python3 -m models.paper_figures.appendix_maps

Grade at every point of the 10 m USGS grid (data/elevation_10m_grid.csv), from the
elevation differences to the neighbouring points (numpy.gradient), sorted into the
problem's bands: under 6 % (too flat), 6-25 % green, 25-40 % blue, over 40 % black.
Shares are of the points inside the property: the three main pieces of
data/ranch_boundary_geopdf.csv minus the outparcel (paper Section 3). Drawn in the
model's local coordinates (km east and north of the average boundary point) to
figures/paper/grade_bands.png; shares written to models/paper_figures/results.md.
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


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    shapes = boundary()
    to_km = local_km(shapes)
    lines = ["# Appendix map: results", "",
             "Written by `python3 -m models.paper_figures.appendix_maps` "
             "(models/paper_figures/appendix_maps.py, whose docstring explains the method).", ""]
    grade_bands(shapes, to_km, lines)
    (Path(__file__).parent / "results.md").write_text("\n".join(lines))
    print("\n".join(lines))


if __name__ == "__main__":
    main()
