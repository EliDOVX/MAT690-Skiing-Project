"""Trail width vs difficulty at 7 real ski resorts.

What it does
------------
Reads data/trail_widths_7_resorts.csv (per-trail rows copied from each resort's
master-plan terrain table), computes each trail's average width

    w = A / L        (A = slope area in m^2, L = slope length in m),

flags roads and cat-tracks (w < 15 m, or "Road", "TRV" or "Traverse" in the
name), and for each resort computes the Spearman rank correlation of width with
the trail's difficulty rating and with its maximum grade, using runs only
(roads removed). It also computes a pooled correlation on within-resort ranks.

Outputs (all written; nobody needs to run this to read them)
-------
- data/trail_width_correlations.csv   one row per resort, plus a POOLED row
- figures/trail_width/width_vs_rating_7_resorts.png

Run from the repo root:  python data/scripts/trail_widths_7_resorts.py
Needs: pandas, numpy, scipy, matplotlib.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[2]
ACRE_M2 = 4046.86          # square metres per acre
FT_M = 0.3048              # metres per foot
ROAD_MAX_WIDTH_M = 15.0    # narrower than this counts as a road / cat-track

# Rating order within each resort (0 = easiest). Tahoe Donner uses numeric
# skill classes 1-4, which are already in order.
RATING_RANK = {
    "Beginner": 0, "Novice": 0, "Low Intermediate": 1, "Intermediate": 2,
    "Adv. Intermediate": 3, "Advanced Intermediate": 3, "Advanced": 3,
    "Gladed Adv Inter": 3, "Expert": 4, "Gladed Expert": 4,
}


def load() -> pd.DataFrame:
    d = pd.read_csv(ROOT / "data" / "trail_widths_7_resorts.csv")
    d["rating_rank"] = [
        int(a) if a.isdigit() else RATING_RANK[a] for a in d["ability_level"].astype(str)
    ]
    # Average width in metres: area (acres -> m^2) divided by length (ft -> m).
    d["width_m"] = d["area_acres"] * ACRE_M2 / (d["slope_length_ft"] * FT_M)
    d["is_road"] = (d["width_m"] < ROAD_MAX_WIDTH_M) | d["trail"].str.contains(
        r"Road|TRV|Traverse", regex=True)
    return d


def correlations(d: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for resort, g in d.groupby("resort", sort=False):
        runs = g[~g["is_road"]]
        r_rat, p_rat = stats.spearmanr(runs["width_m"], runs["rating_rank"])
        r_max, p_max = stats.spearmanr(runs["width_m"], runs["max_grade_pct"])
        rows.append(dict(resort=resort, trails=len(g), roads=int(g["is_road"].sum()),
                         runs=len(runs), rs_width_rating=r_rat, p_rating=p_rat,
                         rs_width_max_grade=r_max, p_max_grade=p_max,
                         median_width_m=runs["width_m"].median(),
                         q25_width_m=runs["width_m"].quantile(0.25),
                         q75_width_m=runs["width_m"].quantile(0.75)))
    # Pooled: rank each variable within its own resort, then correlate.
    runs = d[~d["is_road"]].copy()
    for c in ["width_m", "rating_rank", "max_grade_pct"]:
        runs["r_" + c] = runs.groupby("resort")[c].rank(pct=True)
    r_rat, p_rat = stats.pearsonr(runs["r_width_m"], runs["r_rating_rank"])
    r_max, p_max = stats.pearsonr(runs["r_width_m"], runs["r_max_grade_pct"])
    rows.append(dict(resort="POOLED (within-resort ranks)", trails=len(d),
                     roads=int(d["is_road"].sum()), runs=len(runs),
                     rs_width_rating=r_rat, p_rating=p_rat,
                     rs_width_max_grade=r_max, p_max_grade=p_max,
                     median_width_m=runs["width_m"].median(),
                     q25_width_m=runs["width_m"].quantile(0.25),
                     q75_width_m=runs["width_m"].quantile(0.75)))
    return pd.DataFrame(rows)


def plot(t: pd.DataFrame, path: Path) -> None:
    pooled = t.iloc[-1]
    t = t.iloc[:-1].sort_values("rs_width_rating")
    y = np.arange(len(t))
    # 95 % interval from the Fisher z-transform, z = artanh(r), se = 1/sqrt(n - 3).
    z = np.arctanh(t["rs_width_rating"].clip(-0.99, 0.99))
    se = 1 / np.sqrt(t["runs"] - 3)
    lo, hi = np.tanh(z - 1.96 * se), np.tanh(z + 1.96 * se)
    fig, ax = plt.subplots(figsize=(7.5, 4), dpi=150)
    ax.hlines(y, lo, hi, color="#3a6fd8", lw=2)
    ax.plot(t["rs_width_rating"], y, "o", color="#3a6fd8", ms=7, mec="white")
    ax.axvline(0, color="#888", lw=1)
    ax.axvline(pooled["rs_width_rating"], color="#e07a1f", lw=1.2, ls="--")
    ax.text(pooled["rs_width_rating"] + 0.01, len(t) - 0.4,
            f"pooled $r_s \\approx {pooled['rs_width_rating']:+.2f}$", color="#e07a1f", fontsize=8)
    ax.set_yticks(y, [f"{r}  (n={n})" for r, n in zip(t["resort"], t["runs"])], fontsize=8.5)
    ax.set_xlim(-1, 1)
    ax.set_ylim(-1.2, len(t) - 0.3)
    ax.set_xlabel("Spearman $r_s$: trail width vs difficulty rating (roads removed), with 95% interval")
    ax.text(-0.98, -0.9, "← harder trails narrower", fontsize=7.5, color="#555")
    ax.text(0.45, -0.9, "harder trails wider →", fontsize=7.5, color="#555")
    ax.set_title("Width vs difficulty at 7 resorts", loc="left", fontsize=11)
    ax.spines[["top", "right"]].set_visible(False)
    fig.text(0.01, 0.01, "Source: per-trail terrain tables in each resort's master plan "
             "(data/trail_widths_7_resorts.csv). Width = area / length.", fontsize=7, color="#555")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path)


if __name__ == "__main__":
    d = load()
    t = correlations(d)
    t.round(3).to_csv(ROOT / "data" / "trail_width_correlations.csv", index=False)
    plot(t, ROOT / "figures" / "trail_width" / "width_vs_rating_7_resorts.png")
    print(t.round(3).to_string(index=False))
