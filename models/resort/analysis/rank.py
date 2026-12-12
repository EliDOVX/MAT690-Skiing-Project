"""Problem Part 2: rank the design against the 16 North American resorts in the problem's spreadsheet,
one category at a time (no single combined rank).

Categories (each one depends on the design, and each uses only spreadsheet columns plus the map):
  1. Vertical (m): resorts: peak_elev_m - base_elev_m. Map: highest minus lowest point of its trails.
  2. Skiable acres: resorts: the spreadsheet's skiable_acres. Map: the area within w/2 of any trail
     center line (overlaps counted once), with w the median "skiable width per km of trail" of the 16
     resorts, w_i = skiable_acres_i * 4046.86 / (slopes_total_km_i * 1000) (89 m). So the map's trails
     are counted the way the resorts' acreage relates to their trails, while overlaps and gaps between
     its own trails still count. Sensitivity: the 25th and 75th percentile widths.
  3. Terrain per lift (km of trail per lift): slopes_total_km / lifts.
Higher is better in all three. Rank 1 = highest of the 17 (16 resorts + the map); ties share a rank.

Run from the repo root:
    python models/resort/analysis/rank.py --run <run folder> --lifts <number of lifts> --name <label>
        [--other-runs <folder> <folder> ...]
--other-runs ranks other valid maps too (for example the other weightings), as a check that the ranks
don't depend on which map was chosen.
Outputs: results/rank_<name>.csv (all 17 rows and their ranks), results/rank_<name>_acres_sensitivity.csv
(the map's acres and rank for the 25th, 50th, 75th percentile widths), results/rank_<name>_other_runs.csv
(if --other-runs), figures/resort/rank_<name>.png.
"""
import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy import ndimage as ndi  # noqa: E402

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
COLORS = ("green", "blue", "black")
M2_PER_ACRE = 4046.86
CATS = {"vertical_m": "Vertical (m)", "skiable_acres": "Skiable acres",
        "km_per_lift": "Terrain per lift (km)"}

ap = argparse.ArgumentParser()
ap.add_argument("--run", required=True, help="run folder with trails.csv and trail_points.csv")
ap.add_argument("--lifts", type=int, required=True, help="number of lifts on the map")
ap.add_argument("--name", required=True)
ap.add_argument("--other-runs", nargs="*", default=[], help="other run folders (same lifts) to rank as a check")
args = ap.parse_args()


def footprint_acres(run, width, cell=5.0):
    """Acres within width/2 of any trail center line of a run (union, so overlaps count once)."""
    p = pd.read_csv(Path(run) / "trail_points.csv", comment="#")
    x0, y0 = p.x_m.min() - width, p.y_m.min() - width
    grid = np.zeros((int((p.y_m.max() + width - y0) / cell) + 1, int((p.x_m.max() + width - x0) / cell) + 1), bool)
    for _, t in p.groupby("trail_id"):
        a = t.sort_values("order")[["x_m", "y_m"]].to_numpy()
        for (xa, ya), (xb, yb) in zip(a[:-1], a[1:]):       # mark the center line every ~2 m
            s_ = np.linspace(0, 1, int(np.hypot(xb - xa, yb - ya) / 2) + 2)
            grid[((ya + s_ * (yb - ya) - y0) / cell).astype(int), ((xa + s_ * (xb - xa) - x0) / cell).astype(int)] = True
    dist = ndi.distance_transform_edt(~grid) * cell
    return float((dist <= width / 2).sum() * cell * cell / M2_PER_ACRE)


def map_row(run, name):
    t = pd.read_csv(Path(run) / "trails.csv", comment="#")
    z = pd.read_csv(Path(run) / "trail_points.csv", comment="#").elevation_m
    km = (t.groupby("effective_color").length_m.sum() / 1000).to_dict()
    km = {c: km.get(c, 0.0) for c in COLORS}
    return {"name": name, "peak_elev_m": round(z.max()), "base_elev_m": round(z.min()),
            "skiable_acres": round(footprint_acres(run, WIDTH)),
            "slopes_total_km": round(sum(km.values()), 1), **{f"{c}_km": round(km[c], 1) for c in COLORS},
            "lifts": args.lifts}


resorts = pd.read_csv(REPO / "data" / "ski_slope_comparison.csv")
resorts = resorts[resorts.group == "north_america"].drop(columns=["group", "country"])
# skiable width the resorts count per km of trail (m), and the width used for the map (the median)
implied = resorts.skiable_acres * M2_PER_ACRE / (resorts.slopes_total_km * 1000)
Q = implied.quantile([0.25, 0.5, 0.75])
WIDTH = float(Q[0.5])


def ranked(extra):
    df = pd.concat([resorts, pd.DataFrame([extra])], ignore_index=True)
    df["vertical_m"] = df.peak_elev_m - df.base_elev_m
    df["km_per_lift"] = (df.slopes_total_km / df.lifts).round(1)
    for c in CATS:
        df[f"{c}_rank"] = df[c].rank(ascending=False, method="min").astype(int)
    return df


ours = map_row(args.run, f"Wasatch Peaks design ({args.name})")
df = ranked(ours)
out = HERE / "results"
out.mkdir(exist_ok=True)
df.sort_values("vertical_m_rank").to_csv(out / f"rank_{args.name}.csv", index=False)
me = df.iloc[-1]
sens = []
for q, w in Q.items():                                       # sensitivity of the map's acres to the width
    a = footprint_acres(args.run, float(w))
    sens.append({"percentile": int(100 * q), "width_m": round(float(w)), "map_skiable_acres": round(a),
                 "rank_of_17": int((resorts.skiable_acres > a).sum() + 1)})
pd.DataFrame(sens).to_csv(out / f"rank_{args.name}_acres_sensitivity.csv", index=False)
print(pd.DataFrame(sens).to_string(index=False))
print(f"{me['name']}: " + ", ".join(f"{c} {me[c]} (#{me[c + '_rank']} of {len(df)})" for c in CATS))

if args.other_runs:
    rows = []
    for run in args.other_runs:
        r = ranked(map_row(run, Path(run).name)).iloc[-1]
        rows.append({"run": Path(run).name, **{c: r[c] for c in CATS}, **{f"{c}_rank": r[f"{c}_rank"] for c in CATS}})
    o = pd.DataFrame(rows)
    o.to_csv(out / f"rank_{args.name}_other_runs.csv", index=False)
    print(o[[f"{c}_rank" for c in CATS]].agg(["min", "median", "max"]).to_string())

# ---------------------------------------------------------------- figure: one panel per category
fig, axes = plt.subplots(1, 3, figsize=(13, 5.2))
for ax, (c, label) in zip(axes, CATS.items()):
    d = df.sort_values(c)
    colors = ["#d1495b" if n == ours["name"] else "#8da9c4" for n in d.name]
    ax.barh(range(len(d)), d[c], color=colors)
    ax.set_yticks(range(len(d)), [("OUR DESIGN" if n == ours["name"] else n) for n in d.name], fontsize=7.5)
    k = int(me[c + "_rank"])                                 # which third of the 17 the design falls in
    third = "top third" if k <= len(df) / 3 else ("middle third" if k <= 2 * len(df) / 3 else "bottom third")
    med = df[df.name != ours["name"]][c].median()            # the 16 resorts' median, dashed
    ax.axvline(med, color="#555555", ls="--", lw=1)
    ax.text(med, len(d) - 0.4, " resorts' median", fontsize=7, color="#555555", va="bottom")
    ax.set_title(f"{label}\nour rank: #{k} of {len(df)} ({third})", fontsize=9.5)
    ax.tick_params(axis="x", labelsize=8)
fig.suptitle("Wasatch Peaks design vs the 16 North American resorts in the problem's spreadsheet", fontsize=11)
fig.tight_layout()
(REPO / "figures" / "resort").mkdir(parents=True, exist_ok=True)
fig.savefig(REPO / "figures" / "resort" / f"rank_{args.name}.png", dpi=150)
