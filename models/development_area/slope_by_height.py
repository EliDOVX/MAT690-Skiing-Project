"""Where is the steep ground? Split the ranch into chunks of about 50 m x 50 m and color each chunk
by the steepest grade inside it, then count chunk colors by height.

Run from the repo root:  python models/development_area/slope_by_height.py
Uses elevation A37 and boundary A38 through terrain.py. Grade bands are the problem's
(green 6 to 25 %, blue 25 to 40 %, black over 40 %; under 6 % is "flat").
Outputs:
  figures/development_area/slope_by_height.png
  models/development_area/results/slope_by_height.csv
"""
import csv
import sys
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import terrain  # noqa: E402

d = terrain.load()
z, mask, grade, x, y = d["z"], d["mask"], d["grade"], d["x"], d["y"]
kj, ki = round(50 / d["dx"]), round(50 / d["dy"])          # 6 x 5 cells = 47 m x 51 m
nr, nc = z.shape[0] // ki, z.shape[1] // kj
cls = np.full((nr, nc), np.nan)
zmean = np.full((nr, nc), np.nan)
for i in range(nr):
    for j in range(nc):
        m = mask[i * ki:(i + 1) * ki, j * kj:(j + 1) * kj]
        if m.mean() < 0.5:                                   # chunk mostly off the property
            continue
        g = grade[i * ki:(i + 1) * ki, j * kj:(j + 1) * kj][m].max()
        cls[i, j] = 0 if g < 0.06 else 1 if g < 0.25 else 2 if g < 0.40 else 3
        zmean[i, j] = z[i * ki:(i + 1) * ki, j * kj:(j + 1) * kj][m].mean()

ok = ~np.isnan(cls)
z0, z1 = z[mask].min(), z[mask].max()
hrel = (zmean - z0) / (z1 - z0)                              # 0 = lowest point, 1 = summit
edges = np.linspace(0, 1, 11)
rows = []
for b in range(10):
    sel = ok & (hrel >= edges[b]) & ((hrel < edges[b + 1]) if b < 9 else (hrel <= 1))
    sh = [(cls[sel] == c).mean() if sel.any() else 0 for c in range(4)]
    rows.append([f"{int(edges[b] * 100)}-{int(edges[b + 1] * 100)}", round(z0 + edges[b] * (z1 - z0)),
                 round(z0 + edges[b + 1] * (z1 - z0)), int(sel.sum()), *(round(float(s), 3) for s in sh)])
with open(HERE / "results" / "slope_by_height.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["height_band_pct", "elev_from_m", "elev_to_m", "n_chunks",
                "share_flat", "share_green", "share_blue", "share_black"])
    w.writerows(rows)

cmap = ListedColormap(["#bdbdbd", "#2e9e44", "#1f5fd1", "#111111"])
fig, (ax, ax2) = plt.subplots(1, 2, figsize=(12, 9), gridspec_kw=dict(width_ratios=[1.1, 1]))
ext = [x[0], x[0] + nc * kj * d["dx"], y[0], y[0] + nr * ki * d["dy"]]
ax.imshow(cls, origin="lower", cmap=cmap, vmin=-0.5, vmax=3.5, extent=ext, interpolation="nearest")
ax.contour(x, y, z, levels=np.arange(1400, 3000, 200), colors="#e07b00", linewidths=0.5)
ax.contour(x, y, mask.astype(float), levels=[0.5], colors="red", linewidths=1)
ys_, xs_ = np.nonzero(mask)
ax.set_xlim(x[xs_.min()] - 300, x[xs_.max()] + 300)
ax.set_ylim(y[ys_.min()] - 300, y[ys_.max()] + 300)
ax.set_aspect("equal")
ax.set_xlabel("east (m)")
ax.set_ylabel("north (m)")
ax.set_title("Steepest grade in each 50 m chunk")
for c, lab in zip(cmap.colors, ["flat, under 6 %", "green, 6-25 %", "blue, 25-40 %", "black, over 40 %"]):
    ax.plot([], [], "s", color=c, label=lab, ms=9)
ax.plot([], [], color="#e07b00", label="200 m contours")
ax.plot([], [], color="red", label="ranch boundary (A38)")
ax.legend(loc="lower left", fontsize=8)
sh = np.array([r[4:] for r in rows], float)
left = np.zeros(10)
for c in range(4):
    ax2.barh(np.arange(10), sh[:, c], left=left, color=cmap.colors[c], height=0.85)
    left += sh[:, c]
ax2.set_yticks(np.arange(10))
ax2.set_yticklabels([f"{r[1]:,}-{r[2]:,} m\n(n = {r[3]})" for r in rows], fontsize=8)
ax2.set_xlabel("share of chunks")
ax2.set_title("Chunk color by height (tenths of the ranch's vertical)")
ax2.set_xlim(0, 1)
ax2.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(HERE.parents[1] / "figures" / "development_area" / "slope_by_height.png", dpi=110)
for r in rows:
    print(r)
