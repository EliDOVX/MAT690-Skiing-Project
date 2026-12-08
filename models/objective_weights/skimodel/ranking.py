"""
Part II: rank the designed resort against real North American resorts.

Why the design objective isn't applied to other resorts directly
----------------------------------------------------------------
Several design-objective terms (snow index from aspect, run-length variety, lift cost)
need trail-by-trail geometry that is not published for real resorts. So the ranking uses
a RANKING SCORE with the same structure as the design objective (a weighted sum of 0..1
scores, weights on the simplex), built only from features every resort publishes.

Each data source is first converted to one CANONICAL table (one row per resort):

    name, vertical_m, skiable_acres, slopes_km, lifts, peak_elev_m, mix_deviation,
    n_runs, snowfall_in          (a column is NaN when the source lacks it)

mix_deviation = (1/2) * sum_k |share_k - target_k|, shares of green/blue/black.
It is 0 for an exact 20/40/40 split and at most 1.

Weight uncertainty -> rank distribution
---------------------------------------
We sample thousands of weight vectors uniformly from the simplex and rank every resort
under each, then report per resort: rank under equal weights, median rank, 90 % rank
interval, P(top 5). We also report Pareto dominance: whether some real resort is at least
as good as ours on EVERY feature (a statement that needs no weights).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .config import Config, FT_PER_M

OURS = "Wasatch Peaks (our design)"
CANONICAL = ["name", "vertical_m", "skiable_acres", "slopes_km", "lifts", "peak_elev_m",
             "mix_deviation", "n_runs", "snowfall_in"]


def _mix_deviation(green, blue, black, cfg: Config) -> np.ndarray:
    m = np.column_stack([green, blue, black]).astype(float)
    m = m / m.sum(1, keepdims=True)
    return np.abs(m - np.array(cfg.problem.target_mix)).sum(1) / 2


def load_official(cfg: Config) -> pd.DataFrame:
    """North American rows of the problem's SkiSlopeComparison spreadsheet (exported CSV)."""
    d = pd.read_csv(cfg.ranking.official_csv)
    d = d[d.group == "north_america"].copy()
    d["name"] = d.name + " (" + d.region + ")"   # two rows are both called "Breckenridge"
    d["vertical_m"] = d.peak_elev_m - d.base_elev_m
    d["slopes_km"] = d.slopes_total_km
    d["mix_deviation"] = _mix_deviation(d.green_km, d.blue_km, d.black_km, cfg)
    d["n_runs"] = np.nan
    d["snowfall_in"] = np.nan
    return d[CANONICAL].reset_index(drop=True)


def load_wikipedia(cfg: Config) -> pd.DataFrame:
    """35-resort table from Wikipedia; difficulty % columns are estimates (see data/README.md)."""
    d = pd.read_csv(cfg.ranking.wikipedia_csv)
    d["vertical_m"] = d.vertical_ft / FT_PER_M
    d["peak_elev_m"] = d.top_elev_ft / FT_PER_M
    d["lifts"] = d.n_lifts
    d["slopes_km"] = np.nan
    d["mix_deviation"] = _mix_deviation(d.pct_beginner, d.pct_intermediate, d.pct_advanced, cfg)
    return d[CANONICAL].reset_index(drop=True)


def design_row(metrics: dict, cfg: Config) -> dict:
    return {
        "name": OURS,
        "vertical_m": metrics["vertical_m"],
        "skiable_acres": metrics["skiable_acres"],
        "slopes_km": metrics["km"],
        "lifts": metrics["n_lifts"],
        "peak_elev_m": metrics["top_elev_ft"] / FT_PER_M,
        "mix_deviation": float(np.abs(metrics["mix"] - np.array(cfg.problem.target_mix)).sum() / 2),
        "n_runs": metrics["n_runs"],
        "snowfall_in": cfg.objective.site_snowfall_in,
    }


def _normalise(df: pd.DataFrame, features: dict) -> np.ndarray:
    """Min-max scale each feature over the comparison set; flip lower-is-better ones."""
    X = []
    for f, sign in features.items():
        v = df[f].to_numpy(float)
        z = (v - v.min()) / (v.max() - v.min())
        X.append(z if sign > 0 else 1 - z)
    return np.column_stack(X)


def rank_resorts(resorts: pd.DataFrame, metrics: dict, features: dict, cfg: Config):
    """Return (rank table, raw feature table) for the given comparison set + our design."""
    df = pd.concat([resorts, pd.DataFrame([design_row(metrics, cfg)])], ignore_index=True)
    X = _normalise(df, features)
    rng = np.random.default_rng(cfg.ranking.seed)
    W = rng.dirichlet(np.ones(X.shape[1]), size=cfg.ranking.n_samples)
    ranks = (-(W @ X.T)).argsort(1).argsort(1) + 1       # (samples, resorts), 1 = best
    eq = X.mean(1)
    ours = len(df) - 1
    dominates = np.all(X >= X[ours], 1) & np.any(X > X[ours], 1)
    table = pd.DataFrame({
        "name": df.name,
        "equal_weight_score": eq.round(3),
        "equal_weight_rank": (-eq).argsort().argsort() + 1,
        "median_rank": np.median(ranks, 0),
        "rank_p05": np.percentile(ranks, 5, axis=0),
        "rank_p95": np.percentile(ranks, 95, axis=0),
        "p_top5": (ranks <= 5).mean(0).round(3),
        "dominates_ours": dominates,
    }).sort_values(["median_rank", "equal_weight_rank"]).reset_index(drop=True)
    return table, df[["name"] + list(features)]
