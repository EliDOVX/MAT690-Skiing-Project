"""Check the traced ranch outline (A2, A3) against WasatchPeaksTopoMap.pdf and compare it
with the objective-weights model's outline (A11).

Run from the repo root:  python models/development_area/verify_outline.py
Outputs:
  results/spot_heights.csv        map spot heights vs the elevation data
  results/outline_comparison.csv  acres in each outline, their overlap, red-line check
  figures/development_area/outline_check.png
"""
import csv
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import ndimage as ndi
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "models" / "trail_design"))
from src.dem import load_dem                          # noqa: E402
from src.boundary import render_map, trace_parcel     # noqa: E402

OUT = Path(__file__).resolve().parent / "results"
FIG = REPO / "figures" / "development_area"
geo = {r.quantity: r.value for r in pd.read_csv(REPO / "data" / "georeference.csv").itertuples()}
s = float(geo["metres_per_map_px"])                  # metres per map pixel at 220 dpi
d = load_dem()
lon0, lat0, kx, ky = (float(d[k]) for k in ("lon0", "lat0", "kx", "ky"))
x0 = (float(geo["map_top_left_lon"]) - lon0) * kx    # map pixel (0, 0) in the grid's metres
y0 = (float(geo["map_top_left_lat"]) - lat0) * ky
z, x, y = d["z"], d["x"], d["y"]
X, Y = np.meshgrid(x, y)
ACRE = 4046.86

# 1. Spot heights. Dot positions (map pixels at 220 dpi) and labels were read by eye from
#    the scanned map, so both carry some error. The map labels heights in metres.
spots = [("Middle Peak", 536, 44, 2289, "clear"), ("Nielsons Peak", 1222, 1082, 1886, "blurry, read as 1886"),
         ("spot SE of ranch", 1365, 2057, 1998, "blurry, read as 1998"),
         ("spot east of ranch", 1614, 1598, 1736, "clear"),
         ("spot west of ridge", 289, 1815, 2095, "unreadable, guessed 2095")]
with open(OUT / "spot_heights.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["name", "map_col_px", "map_row_px", "map_label_m", "label_quality",
                "dem_highest_within_100m_m", "horizontal_offset_m", "difference_m"])
    for name, u, v, zm, q in spots:
        px, py = x0 + s * u, y0 - s * v
        r = np.hypot(X - px, Y - py)
        k = np.unravel_index(np.argmax(np.where(r < 100, z, -1)), z.shape)
        w.writerow([name, u, v, zm, q, round(float(z[k])), round(float(r[k])), round(float(z[k]) - zm)])

# 2. Does the traced outline follow the map's thick red ranch line?
a = render_map()
parcel = trace_parcel(a)
R, G, B = a[..., 0], a[..., 1], a[..., 2]
thick = ndi.binary_opening((R > 180) & (G < 90) & (B < 90), np.ones((5, 5)))
thick[2180:, 1300:] = False                          # legend box
edge = parcel ^ ndi.binary_erosion(parcel)
on_edge = (thick & (ndi.distance_transform_edt(~edge) <= 14)).sum() / thick.sum()

# 3. The objective-weights outline (in_ranch_outline column), drawn onto the map's pixels.
e = pd.read_csv(REPO / "data" / "wasatch_elevation_30m.csv")
u = ((e.lon - lon0) * kx - x0) / s
v = (y0 - (e.lat - lat0) * ky) / s
ok = (u >= 2) & (v >= 2) & (u < parcel.shape[1] - 3) & (v < parcel.shape[0] - 3) & (e.in_ranch_outline == 1)
ev = np.zeros(parcel.shape, bool)
for du in range(-2, 3):                              # a 30 m cell covers about 3.5 map pixels
    for dv in range(-2, 3):
        ev[(v[ok] + dv).round().astype(int), (u[ok] + du).round().astype(int)] = True
ev = ndi.binary_closing(ev, np.ones((3, 3)))
A = lambda m: float(m.sum()) * s * s / ACRE
with open(OUT / "outline_comparison.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["quantity", "value", "note"])
    w.writerows([
        ["traced_outline_acres", round(A(parcel)), "A2: main parcel on the provided map, minus the outparcel"],
        ["objective_weights_outline_acres", round(A(ev)), "A11: approximate outline traced from the brochure"],
        ["overlap_acres", round(A(parcel & ev)), "inside both"],
        ["only_objective_weights_acres", round(A(ev & ~parcel)), "inside A11 only: outside the map's ranch line"],
        ["only_traced_acres", round(A(parcel & ~ev)), "inside A2 only: ranch land A11 leaves out"],
        ["overlap_over_union", round(A(parcel & ev) / A(parcel | ev), 2), ""],
        ["red_line_share_on_traced_edge", round(float(on_edge), 3),
         "share of the map's thick red pixels within 14 px (121 m) of the traced edge; the rest are the 3 detached squares"],
    ])

fig, ax = plt.subplots(figsize=(8, 10.4))
ax.imshow(a.astype("uint8"))
ax.contour(parcel.astype(float), [0.5], colors="#0050ff", linewidths=1.3)
ax.contour(ev.astype(float), [0.5], colors="#ff8c00", linewidths=1.6, linestyles="--")
ax.contourf(ev & ~parcel, [0.5, 1.5], colors=["#ff8c00"], alpha=0.30)
ax.contourf(parcel & ~ev, [0.5, 1.5], colors=["#0050ff"], alpha=0.22)
ax.plot([], [], color="#0050ff", lw=1.5, label=f"traced from this map, A2 ({A(parcel):,.0f} ac)")
ax.plot([], [], color="#ff8c00", lw=1.5, ls="--", label=f"objective-weights model, A11 ({A(ev):,.0f} ac)")
ax.legend(loc="lower left", fontsize=8, framealpha=0.95)
ax.set_xticks([]); ax.set_yticks([])
ax.set_title("Ranch outlines on WasatchPeaksTopoMap.pdf (red line = the map's own boundary)", fontsize=9)
fig.tight_layout()
fig.savefig(FIG / "outline_check.png", dpi=110)
print(open(OUT / "spot_heights.csv").read(), open(OUT / "outline_comparison.csv").read())
