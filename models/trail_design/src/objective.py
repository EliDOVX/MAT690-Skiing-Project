"""Step 3 - objective terms for a design (a chosen subset of trails).

Every term is oriented so that LOWER IS BETTER:

  n_trails   -(number of trails)                  "plenty of trails"
  len_std    -(std-dev of trail lengths, km)      "main slopes of varying lengths"
  split_mse  mean squared error between the green/blue/black share of total
             length and the target 20/40/40
  fail_160   1 if total length < 160 km else 0    (binary)
  fail_oly   1 if the Olympic alpine events cannot all be placed else 0 (binary)

Before weighting, each term is divided by its largest possible size, so it
lies in [0, 1] for ANY design (see fixed_scale). The scale is fixed, so the
weighted score S_w(d) is one function that an optimiser can minimise.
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


def fixed_scale(pool, n_ref):
    """(lo, span) so that (raw - lo) / span lies in [0, 1] for any design.

    n_trails   in [-n_ref, 0]: n_ref = most trails any design can hold (we use
               the largest count reached by the random designs)
    len_std    in [-s_max, 0]: a std-dev can't exceed half the spread of the
               pool's trail lengths, s_max = (L_max - L_min) / 2
    split_mse  in [0, m_max]: worst case is all length in one rating;
               the largest such error is m_max (all green, = 0.32)
    fail_*     in [0, 1]
    """
    L = np.array([t.length_m for t in pool]) / 1000.0
    s_max = (L.max() - L.min()) / 2
    target = np.array(C.TARGET_SPLIT)
    m_max = max(np.mean((np.eye(3)[c] - target) ** 2) for c in range(3))
    lo = np.array([-n_ref, -s_max, 0.0, 0.0, 0.0])
    span = np.array([n_ref, s_max, m_max, 1.0, 1.0])
    return lo, span
