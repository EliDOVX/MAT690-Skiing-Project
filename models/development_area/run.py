"""Candidate development area: which part of the ranch to build on, with one main base.

Run from the repo root:  python models/development_area/run.py   (about 1 minute)
Uses the team's two data files through terrain.py: elevation A37 (data/elevation_10m_grid.csv)
and boundary A38 (data/ranch_boundary_geopdf.csv).

Steps, for each minimum width D in DS (assumption A70):
 1. Narrow parts. Keep a ranch cell only if some disk of diameter D that lies entirely inside the
    ranch covers it (a morphological opening). Keep the largest connected piece. Everything else
    is "too narrow": peninsulas and strips too thin to hold a lift with trails beside it.
 2. Main base. The largest connected patch of gentle ground (grade < 15 %) inside the kept piece.
 3. Below the base. Drop kept terrain lower than the base's median elevation minus TOL (A71),
    and anything that is not connected to the base through terrain at or above that level,
    because skiers can't ski from there to the base.
Outputs (all readable without running anything):
  results/summary.csv            one row per D: acres kept and dropped, vertical, slope mix
  results/base_candidates.csv    the 8 largest gentle patches for D = 800 m (base comparison)
  results/dropped_land.csv       what the dropped land is like (D = 800 m)
  results/tolerance_sensitivity.csv   D = 800 m with the tolerance below the base at 0 to 100 m (A71)
  results/valid_area_outline.csv  outline of the kept area for D = 800 m (the valid area for phase 1)
  figures/development_area/development_area_D800.png   main map
  figures/development_area/development_area_by_D.png   the same for every D (sensitivity)
"""
import csv
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import terrain  # noqa: E402

OUT = Path(__file__).resolve().parent / "results"
FIG = REPO / "figures" / "development_area"
DS = (600, 800, 1000, 1200)   # minimum width D, metres (A70); 800 m is the main case
MAIN_D = 800
GENTLE = 0.15                 # grade below which ground counts as flat enough for a base
TOL = 30.0                    # metres a kept cell may lie below the base's median elevation (A71)
M2_PER_ACRE = 4046.86

d = terrain.load()
z, mask, x, y, grade = d["z"], d["mask"], d["x"], d["y"], d["grade"]
X, Y = np.meshgrid(x, y)
acres = lambda m: float(m.sum()) * d["cell_m2"] / M2_PER_ACRE
EXT = [x[0], x[-1], y[0], y[-1]]
# The three main shapes of A38 are drawn 14 m and 70 m apart (about one line width) but count
# as one property. For deciding what is connected, close those gaps with a 50 m disk.
BRIDGE = ndi.binary_closing(mask, structure=terrain.ellipse(50, d["dx"], d["dy"]))


def largest(m, bridge=False):
    """The biggest connected piece of m. With bridge=True, pieces that touch across the A38
    line gaps count as one piece."""
    lab, n = ndi.label(m | (BRIDGE & ndi.binary_dilation(m, iterations=8)) if bridge else m)
    lab = np.where(m, lab, 0)
    if n == 0:
        return m
    return lab == 1 + int(np.argmax(ndi.sum(m, lab, range(1, n + 1))))


def develop(D, tol=TOL):
    """Return body (wide enough), base patch, kept area, base median elevation, base point."""
    body = largest(ndi.binary_opening(mask, structure=terrain.ellipse(D / 2, d["dx"], d["dy"])), bridge=True)
    base = largest(body & (grade < GENTLE))
    zb = float(np.median(z[base]))
    ii, jj = np.nonzero(base)
    c = np.argmin((ii - ii.mean()) ** 2 + (jj - jj.mean()) ** 2)   # base cell nearest the patch centre
    hi = body & (z >= zb - tol)
    lab, _ = ndi.label(hi | (BRIDGE & ndi.binary_dilation(hi, iterations=8)))
    keep = (lab == lab[ii[c], jj[c]]) & hi
    return body, base, keep, zb, (ii[c], jj[c])


def shares(m):
    g = grade[m]
    return (g < 0.25).mean(), ((g >= 0.25) & (g < 0.40)).mean(), (g >= 0.40).mean()


def draw(ax, D, body, base, keep, zb, bp, legend=True):
    narrow, below = mask & ~body, body & ~keep
    ax.imshow(np.where(mask, z, np.nan), origin="lower", cmap="Greys", alpha=0.55, extent=EXT)
    for m, col in ((keep, "#4a90d9"), (narrow, "#e02020"), (below, "#ff9a9a")):
        ax.imshow(np.where(m, 1.0, np.nan), origin="lower", cmap=ListedColormap([col]), alpha=0.6,
                  extent=EXT, interpolation="nearest")
    ax.contour(x, y, z, levels=np.arange(1400, 3000, 100), colors="0.35", linewidths=0.3)
    ax.contour(x, y, mask.astype(float), levels=[0.5], colors="k", linewidths=0.8)
    ax.contour(x, y, base.astype(float), levels=[0.5], colors="gold", linewidths=1.5)
    ax.plot(x[bp[1]], y[bp[0]], "*", color="gold", mec="k", ms=16)
    ys_, xs_ = np.nonzero(mask)
    ax.set_xlim(x[xs_.min()] - 300, x[xs_.max()] + 300)
    ax.set_ylim(y[ys_.min()] - 300, y[ys_.max()] + 300)
    ax.set_aspect("equal")
    ax.set_xlabel("east (m)")
    if legend:
        for col, txt in (("#4a90d9", f"keep: {acres(keep):,.0f} acres"),
                         ("#e02020", f"delete, narrower than {D} m: {acres(narrow):,.0f} ac"),
                         ("#ff9a9a", f"delete, below the base: {acres(below):,.0f} ac")):
            ax.plot([], [], "s", color=col, alpha=0.7, ms=10, label=txt)
        ax.plot([], [], "*", color="gold", mec="k", ms=12, label=f"main base (~{zb:.0f} m), gentle patch outlined")
        ax.legend(loc="lower left", fontsize=8)


OUT.mkdir(parents=True, exist_ok=True)
FIG.mkdir(parents=True, exist_ok=True)
rows, runs = [], {}
for D in DS:
    body, base, keep, zb, bp = develop(D)
    runs[D] = (body, base, keep, zb, bp)
    g1, g2, g3 = shares(keep)
    rows.append([D, round(acres(mask)), round(acres(mask & ~body)), round(acres(body & ~keep)), round(acres(keep)),
                 round(acres(base)), round(zb), round(float(x[bp[1]])), round(float(y[bp[0]])),
                 round(float(z[keep].min())), round(float(z[keep].max())), round(float(z[keep].max() - zb)),
                 round(g1, 3), round(g2, 3), round(g3, 3)])
with open(OUT / "summary.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["D_m", "ranch_acres", "drop_narrow_acres", "drop_below_base_acres", "keep_acres",
                "base_gentle_acres", "base_elev_m", "base_x_m", "base_y_m", "keep_elev_min_m", "keep_elev_max_m",
                "vertical_above_base_m", "keep_share_grade_lt25", "keep_share_grade_25_40", "keep_share_grade_ge40"])
    w.writerows(rows)

# Base comparison for the main case: the 8 largest gentle patches inside the wide-enough piece.
body = runs[MAIN_D][0]
g = body & (grade < GENTLE)
lab, n = ndi.label(g)
sz = ndi.sum(g, lab, range(1, n + 1))
with open(OUT / "base_candidates.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["rank", "gentle_acres", "elev_m", "x_m", "y_m", "vertical_above_m",
                "share_of_area_above_base", "median_dist_km", "p90_dist_km"])
    for r, k in enumerate(np.argsort(sz)[::-1][:8], 1):
        c = lab == k + 1
        zb, cx, cy = float(np.median(z[c])), float(X[c].mean()), float(Y[c].mean())
        dist = np.hypot(X[body] - cx, Y[body] - cy) / 1000
        w.writerow([r, round(sz[k] * d["cell_m2"] / M2_PER_ACRE), round(zb), round(cx), round(cy),
                    round(float(z[body].max()) - zb), round(float((z[body] >= zb - TOL).mean()), 2),
                    round(float(np.median(dist)), 1), round(float(np.percentile(dist, 90)), 1)])

# What the dropped land is like, for the main case.
body, base, keep, zb, bp = runs[MAIN_D]
# Hand-off to phase 1 (models/layout/): binary cache of the main case, plus its outline as CSV.
np.savez_compressed(terrain.CACHE.parent / "development_area_main.npz", keep=keep, base=base,
                    base_point=np.array(bp), base_elev=zb)
cs = plt.contour(d["lon"], d["lat"], keep.astype(float), levels=[0.5])
plt.close()
with open(OUT / "valid_area_outline.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["ring", "vertex", "lon", "lat"])
    for ring, seg in enumerate(cs.allsegs[0]):
        for k, (lo, la) in enumerate(seg):
            w.writerow([ring, k, round(float(lo), 6), round(float(la), 6)])
with open(OUT / "dropped_land.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["part", "acres", "elev_min_m", "elev_max_m", "mean_grade", "share_grade_ge40"])
    for name, m in (("too_narrow", mask & ~body), ("below_base", body & ~keep), ("kept", keep)):
        w.writerow([name, round(acres(m)), round(float(z[m].min())), round(float(z[m].max())),
                    round(float(grade[m].mean()), 3), round(float((grade[m] >= 0.40).mean()), 3)])

# Sensitivity to the tolerance below the base (A71), main D only.
with open(OUT / "tolerance_sensitivity.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["tol_m", "drop_below_base_acres", "keep_acres", "keep_share_grade_lt25",
                "keep_share_grade_25_40", "keep_share_grade_ge40"])
    for tol in (0, 30, 60, 100):
        b_, _, k_, _, _ = develop(MAIN_D, tol)
        w.writerow([tol, round(acres(b_ & ~k_)), round(acres(k_)), *(round(float(v), 3) for v in shares(k_))])

fig, ax = plt.subplots(figsize=(7.5, 10))
draw(ax, MAIN_D, *runs[MAIN_D])
ax.set_ylabel("north (m)")
ax.set_title(f"Candidate development area, D = {MAIN_D} m (100 m contours)")
fig.tight_layout()
fig.savefig(FIG / f"development_area_D{MAIN_D}.png", dpi=130)
plt.close(fig)

fig, axes = plt.subplots(1, len(DS), figsize=(4.2 * len(DS), 7.5), sharey=True)
for ax, D, r in zip(axes, DS, rows):
    draw(ax, D, *runs[D], legend=False)
    ax.set_title(f"D = {D} m: keep {r[4]:,} ac\ndrop {r[2]:,} narrow + {r[3]:,} below base", fontsize=10)
axes[0].set_ylabel("north (m)")
for col, txt in (("#4a90d9", "keep"), ("#e02020", "delete: too narrow"), ("#ff9a9a", "delete: below base")):
    axes[0].plot([], [], "s", color=col, alpha=0.7, ms=10, label=txt)
axes[0].plot([], [], "*", color="gold", mec="k", ms=12, label="main base")
axes[0].legend(loc="lower left", fontsize=8)
fig.tight_layout()
fig.savefig(FIG / "development_area_by_D.png", dpi=110)
plt.close(fig)

for r in rows:
    print(dict(zip(["D", "ranch", "narrow", "below", "keep", "base_ac", "base_z"], r[:7])), "vertical", r[11], "mix", r[12:])
