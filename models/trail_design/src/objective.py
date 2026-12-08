"""Step 3 - objective terms for a design (a chosen subset of trails).

Every term is oriented so that LOWER IS BETTER:

  n_trails   -(number of trails)                  "plenty of trails"
  len_std    -(std-dev of trail lengths, km)      "main slopes of varying lengths"
  split_mse  mean squared error between the green/blue/black share of total
             length and the target 20/40/40
  fail_160   1 if total length < 160 km else 0    (binary)
  fail_oly   1 if the Olympic alpine events cannot all be placed else 0 (binary)

Before weighting, each term is min-max scaled to [0, 1] across all candidate
designs, so a weight means "share of importance" independent of units.
"""
import numpy as np

from . import config as C
from .grading import RATINGS

TERMS = ["n_trails", "len_std", "split_mse", "fail_160", "fail_oly"]


def olympic_ok(trails):
    """Greedy matching: each event needs its own black trail whose vertical
    drop lies in the event's window. Events are matched narrowest-first."""
    free = [t for t in trails if t.rating == "black"]
    for lo, hi in sorted(C.OLYMPIC_EVENTS.values(), key=lambda w: w[1] - w[0]):
        fits = [t for t in free if lo <= t.drop_m <= hi]
        if not fits:
            return False
        free.remove(min(fits, key=lambda t: t.drop_m))   # keep long ones for later
    return True


def raw_terms(trails):
    L = np.array([t.length_m for t in trails]) / 1000.0
    share = np.array([sum(t.length_m for t in trails if t.rating == r) for r in RATINGS])
    share = share / share.sum()
    return {
        "n_trails": -len(trails),
        "len_std": -float(L.std()),
        "split_mse": float(np.mean((share - np.array(C.TARGET_SPLIT)) ** 2)),
        "fail_160": float(L.sum() < C.MIN_TOTAL_KM),
        "fail_oly": float(not olympic_ok(trails)),
        # reported, not scored
        "total_km": float(L.sum()),
        "share_green": share[0], "share_blue": share[1], "share_black": share[2],
    }


def normalise(M):
    """Min-max scale each column of the (designs x terms) matrix to [0, 1]."""
    lo, hi = M.min(0), M.max(0)
    span = np.where(hi > lo, hi - lo, 1.0)
    return (M - lo) / span
