"""Share of skiing time each ability group spends on each trail color, measured on a map.

Why: a skier who rides a lift to ski one blue or black run must also ski from the lift top to that
run and from its end down to a lift bottom, often on easier trails. So intermediates and advanced
skiers don't spend all their time on their own color. skier_mix.py uses these shares.

Method (kept simple):
  1. On the map, every trail starts at a lift-top platform or on another trail, and ends at a lift
     bottom (terminal or base) or on another trail. So each trail X has one APPROACH (from the
     platform, down the trails it branches off, to X's start) and one EXIT (from X's end, down the
     trails it joins, to a lift bottom).
  2. One run on target X = approach + X + exit. Time is taken as proportional to length.
  3. For each target X, the share of that run's length on each color (effective color, A60).
  4. A group's time shares = the plain average of step 3 over all targets of its color:
     intermediates over blue trails, advanced over black trails. Beginners are taken as 100 % green
     (A63: beginners ski only green); the same average over green trails is reported as a check.

Run from the repo root:
    python models/resort/analysis/time_shares.py --run <run folder> --name <label>
The run folder holds trails.csv and trail_points.csv as written by models/resort/run.py.
Outputs: results/time_shares_<name>.csv (one row per group: targets, mean_share_on_target, time_green,
time_blue, time_black, runs_needing_harder_color) and time_share_runs_<name>.csv (one row per target
trail: trail_id, color, length_m, approach_m, exit_m, run_m, share_on_target, share_<color>).
"""
import argparse
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
COLORS = ("green", "blue", "black")
GROUP_OF = {"green": "beginner", "blue": "intermediate", "black": "advanced"}

ap = argparse.ArgumentParser()
ap.add_argument("--run", required=True, help="folder with trails.csv and trail_points.csv")
ap.add_argument("--name", required=True, help="label for the output files")
args = ap.parse_args()

t = pd.read_csv(Path(args.run) / "trails.csv", comment="#").set_index("trail_id")
pts = pd.read_csv(Path(args.run) / "trail_points.csv", comment="#")

# distance along each trail at each of its points (3-D), scaled so the end equals length_m
along, xy = {}, {}
for k, g in pts.groupby("trail_id"):
    a = g.sort_values("order")[["x_m", "y_m", "elevation_m"]].to_numpy()
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(a, axis=0), axis=1))]
    along[k], xy[k] = s * t.loc[k, "length_m"] / s[-1], a[:, :2]


def parent(v):
    """Trail id if v names a trail ('trail 12'), else None (a platform or a lift bottom)."""
    return int(v.split()[1]) if str(v).startswith("trail") else None


def position_on(q, k, which):
    """Distance along trail q where trail k starts (which=0) or ends (which=-1)."""
    pt = xy[k][which]
    return float(along[q][np.argmin(np.hypot(*(xy[q] - pt).T))])


@lru_cache(None)
def approach(k):
    """Metres of each color skied from the lift top to the start of trail k."""
    q = parent(t.loc[k, "start"])
    if q is None:
        return (0.0, 0.0, 0.0)
    m = list(approach(q))
    m[COLORS.index(t.loc[q, "effective_color"])] += position_on(q, k, 0)
    return tuple(m)


@lru_cache(None)
def exit_(k):
    """Metres of each color skied from the end of trail k to a lift bottom."""
    q = parent(t.loc[k, "end"])
    if q is None:
        return (0.0, 0.0, 0.0)
    m = list(exit_(q))
    m[COLORS.index(t.loc[q, "effective_color"])] += t.loc[q, "length_m"] - position_on(q, k, -1)
    return tuple(m)


rows = []
for k, r in t.iterrows():
    m = np.add(approach(k), exit_(k))
    m[COLORS.index(r.effective_color)] += r.length_m
    rows.append({"trail_id": k, "color": r.effective_color, "length_m": round(r.length_m),
                 "approach_m": round(sum(approach(k))), "exit_m": round(sum(exit_(k))),
                 "run_m": round(m.sum()), "share_on_target": round(r.length_m / m.sum(), 3),
                 **{f"share_{c}": round(m[i] / m.sum(), 3) for i, c in enumerate(COLORS)}})
runs = pd.DataFrame(rows)
out = HERE / "results"
out.mkdir(exist_ok=True)
runs.to_csv(out / f"time_share_runs_{args.name}.csv", index=False)

shares = []
for c in COLORS:
    sel = runs[runs.color == c]
    shares.append({"group": GROUP_OF[c], "from_targets": c, "targets": len(sel),
                   "mean_share_on_target": round(sel.share_on_target.mean(), 3),
                   **{f"time_{x}": round(sel[f"share_{x}"].mean(), 3) for x in COLORS},
                   # runs whose approach or exit uses a color harder than the target's
                   "runs_needing_harder_color": int((sel[[f"share_{x}" for x in COLORS[COLORS.index(c) + 1:]]]
                                                     .sum(axis=1) > 0).sum())})
shares = pd.DataFrame(shares)
shares.to_csv(out / f"time_shares_{args.name}.csv", index=False)
print(shares.to_string(index=False))
