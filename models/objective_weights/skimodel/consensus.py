"""
Aggregation: turning MANY optimal designs (one per weighting) into ONE recommended design.

Why not "average the configurations"?
-------------------------------------
A design is a set of discrete choices (this lift yes/no, this trail yes/no). The average
of 0/1 vectors is a vector of fractions such as "0.37 of a chairlift"; rounding it does
not give a connected network, a 20/40/40 mix, or 160 km. So the average of designs is
generally not a design.

What IS sound to average is the SCORE, because J(design; w) is linear in w:

        E_w[ J(D; w) ]  =  J(D; E[w])

so the design with the best AVERAGE score over all admissible weightings is simply the
optimal design for the MEAN admissible weight vector. We compute that ("mean-weight design").

Because the greedy optimiser is approximate, and because a client may care more about
"never terrible" than "best on average", we then pick the final design by MINIMAX REGRET
from a pool = {every admissible sampled optimum} + {mean-weight design}:

        regret(D, w) = (best score any pool design gets under w - J(D; w)) / that best score
        final design = argmin_D  max_w regret(D, w)      (over admissible w)

We also report TRAIL FREQUENCY: the share of admissible optimal designs that contain each
candidate trail/lift. It is a map of which parts of the mountain are robustly worth
developing whatever the weights, which is the useful content of the "average" idea.
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def frequencies(designs: list, n_trails: int, n_lifts: int) -> tuple[np.ndarray, np.ndarray]:
    ft, fl = np.zeros(n_trails), np.zeros(n_lifts)
    for d in designs:
        ft[d.trails] += 1
        fl[d.lifts] += 1
    n = max(len(designs), 1)
    return ft / n, fl / n


def regret_matrix(S_pool: np.ndarray, W: np.ndarray) -> np.ndarray:
    """(n_weights, n_pool) relative regret of each pool design under each weighting."""
    J = W @ S_pool.T
    best = J.max(axis=1, keepdims=True)
    return (best - J) / best


def choose_minimax_regret(S_pool: np.ndarray, W: np.ndarray, labels: list) -> tuple[int, pd.DataFrame]:
    R = regret_matrix(S_pool, W)
    J = W @ S_pool.T
    table = pd.DataFrame({
        "design": labels,
        "max_regret": R.max(0),
        "p90_regret": np.percentile(R, 90, axis=0),
        "mean_regret": R.mean(0),
        "mean_score": J.mean(0),
    })
    best = int(np.argmin(table.max_regret.to_numpy()))
    return best, table.sort_values("max_regret").reset_index(drop=True)
