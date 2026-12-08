"""
Weights: where the objective's weights come from, and how real resorts bound them.

Why we can't just "read the weights off" real resorts
------------------------------------------------------
Weights express how much the owner values snow vs. cost vs. size... Public resort data
records *outcomes* (acres, lifts, runs, vertical), not preferences. So we use real data
the way a sanity check uses it: a weighting is ADMISSIBLE only if the design it produces
looks like a resort that actually exists.

Procedure
---------
1. Sample many weight vectors uniformly from the simplex (Dirichlet(alpha=1)).
2. Optimise a design for each one (optimize.py).
3. Compute scale-free shape ratios of each design: skiable acres per lift, km of slope
   per lift, and skiable acres per foot of vertical.
4. Keep the weighting only if every ratio lies inside the [5th, 95th] percentile band
   of the same ratio across the 16 North American resorts in the problem's
   SkiSlopeComparison spreadsheet (data/ski_slope_comparison.csv).
5. The surviving weights ARE the data-derived weight region. We report each weight's
   observed range among survivors as its "data-implied bounds".

This turns step 2 of the original plan ("use other mountains to bound the weights")
into something you can defend: the bounds are exactly the weightings that do not
produce an unrealistic mountain.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .config import FT_PER_M, Config


def sample_weights(cfg: Config) -> np.ndarray:
    k = len(cfg.objective.features)
    rng = np.random.default_rng(cfg.weights.seed)
    return rng.dirichlet(np.full(k, cfg.weights.dirichlet_alpha), size=cfg.weights.n_samples)


def resort_ratios(df: pd.DataFrame) -> pd.DataFrame:
    """Shape ratios for a canonical table (columns skiable_acres, lifts, slopes_km, vertical_m)."""
    return pd.DataFrame({
        "acres_per_lift": df.skiable_acres / df.lifts,
        "km_per_lift": df.slopes_km / df.lifts,
        "acres_per_vertical_ft": df.skiable_acres / (df.vertical_m * FT_PER_M),
    })


def resort_envelope(resorts: pd.DataFrame, cfg: Config) -> pd.DataFrame:
    """[lo, hi] percentile band of each shape ratio across the comparison resorts."""
    lo, hi = cfg.weights.envelope_percentiles
    r = resort_ratios(resorts)[list(cfg.weights.envelope_ratios)]
    return pd.DataFrame({"lo": r.quantile(lo / 100), "hi": r.quantile(hi / 100),
                         "median": r.median()})


def design_ratios(metrics: dict) -> pd.Series:
    row = pd.DataFrame([{"skiable_acres": metrics["skiable_acres"], "lifts": metrics["n_lifts"],
                         "slopes_km": metrics["km"], "vertical_m": metrics["vertical_m"]}])
    return resort_ratios(row).iloc[0]


def check_admissible(metrics: dict, envelope: pd.DataFrame) -> tuple[bool, list[str]]:
    """A design is admissible if it is feasible and all its shape ratios are in the envelope."""
    if not metrics["feasible"]:
        return False, ["infeasible"]
    r = design_ratios(metrics)
    bad = [name for name in envelope.index
           if not (envelope.at[name, "lo"] <= r[name] <= envelope.at[name, "hi"])]
    return not bad, bad


def weight_bounds(W: np.ndarray, admissible: np.ndarray, cfg: Config) -> pd.DataFrame:
    """Data-implied range of each weight: min / 5th pct / median / 95th pct / max over admissible samples."""
    Wa = W[admissible]
    return pd.DataFrame({
        "feature": cfg.objective.features,
        "min": Wa.min(0), "p05": np.percentile(Wa, 5, axis=0), "median": np.median(Wa, 0),
        "p95": np.percentile(Wa, 95, axis=0), "max": Wa.max(0),
        "max_if_unconstrained": W.max(0),
    })
