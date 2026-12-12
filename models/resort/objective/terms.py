"""Part 1: summary of a map, the quality terms Q1 to Q5, and the pass/fail violations.

docs/plan/1_objective.md, Sections 2 to 4. Every term is a function of the Summary, so
a term is added, removed or redefined by editing TERMS (Section 3: the objective is
provisional). Each term returns its raw value; scale() maps it to 0-1 (A49).

What counts (A80): every trail, Olympic courses and branches included, counts in the
mix (Q1), the trail count (Q3), spread (Q4) and consistency (Q5). Q2 counts main
slopes only: trails that start at a platform and end at a terminal (Part 2, 2.3).

Colors (A60): the mix (Q1, the mix tolerance) and per-color Q2 use each trail's
effective color (objective/access.py); Q5 and the grade rules use its own color.
"""
from dataclasses import dataclass

import numpy as np

from ..common.trail import COLORS
from .access import effective_colors, memo


@dataclass
class Summary:
    total_m: float
    by_color: dict          # effective color (A60) -> length (m)
    share: dict             # effective color -> share of total length (the mix, Q1)
    own_share: dict         # own color (A29) -> share of total length (reported only)
    n_trails: int
    main_lengths: list      # 3-D lengths of main slopes (m)
    main_colors: list       # effective colors of the main slopes (per-color Q2)
    by_platform: np.ndarray # length (m) per platform area (1_objective.md, 4.5)
    in_band_sum: float      # sum of L_i * C_i (m), own colors (A48)
    unreachable: int        # trails no route from the base reaches (counted as black)


def root_platform(state, tid, memo):
    if tid not in memo:
        t = state.trails[tid]
        memo[tid] = t.start[1] if t.start[0] == "platform" else root_platform(state, t.start[1], memo)
    return memo[tid]


def summarize(state):
    """Totals of the map (kept until the map changes; access.memo)."""
    return memo(state, "summarize", _summarize)


def _summarize(state):
    pr, tr = state.prof, state.trails
    eff, access = effective_colors(state)
    by_color = {c: 0.0 for c in COLORS}
    by_own = {c: 0.0 for c in COLORS}
    by_plat = np.zeros(len(state.L.platforms))
    main_l, main_c, inb = [], [], 0.0
    memo = {}
    for tid, p in pr.items():
        by_color[eff[tid]] += p.length
        by_own[p.color] += p.length
        inb += p.length * p.in_band
        by_plat[root_platform(state, tid, memo)] += p.length
        t = tr[tid]
        if t.start[0] == "platform" and t.end[0] == "terminal":
            main_l.append(p.length)
            main_c.append(eff[tid])
    total = sum(by_color.values())
    share = {c: (by_color[c] / total if total > 0 else 0.0) for c in COLORS}
    own = {c: (by_own[c] / total if total > 0 else 0.0) for c in COLORS}
    return Summary(total, by_color, share, own, len(pr), main_l, main_c, by_plat, inb,
                   sum(1 for v in access.values() if v == 4))


# ---------------------------------------------------------------------------------
# Quality terms (raw values)
# ---------------------------------------------------------------------------------

def q1_mix(m, S, ctx):
    """Q1 = 1 - D / delta, D = half the sum of |share - target| (already scaled by hand)."""
    D = 0.5 * sum(abs(m.share[c] - S.MIX_TARGET[c]) for c in COLORS)
    return 1.0 - D / S.MIX_TOL


def _evenness(counts, B):
    p = np.asarray(counts, float)
    if p.sum() == 0:
        return 0.0
    p = p[p > 0] / p.sum()
    return float(-(p * np.log(p)).sum() / np.log(B))


def q2_length_variety(m, S, ctx):
    """Shannon evenness of main-slope lengths over B equal bins from L_min to the
    longest run the terrain allows (A46, A82). Colors pooled unless every color has at
    least Q2_REVERT_PER_COLOR main slopes."""
    B, lo, hi = S.Q2_BINS, S.MIN_TRAIL_M, ctx["longest_run_m"]
    edges = np.linspace(lo, hi, B + 1)

    def counts(ls):
        idx = np.clip(np.searchsorted(edges, ls, side="right") - 1, 0, B - 1)
        return np.bincount(idx, minlength=B)
    ls = np.asarray(m.main_lengths)
    if len(ls) == 0:
        return 0.0
    per = {c: ls[np.asarray(m.main_colors) == c] for c in COLORS}
    if all(len(v) >= S.Q2_REVERT_PER_COLOR for v in per.values()):
        return float(np.mean([_evenness(counts(v), B) for v in per.values()]))
    return _evenness(counts(ls), B)


def q3_count(m, S, ctx):
    """Trapezoid in the number of trails (A47)."""
    n0, n25, n75, n1 = S.Q3_TRAPEZOID
    N = m.n_trails
    if N < n0 or N > n1:
        return 0.0
    if N < n25:
        return (N - n0) / (n25 - n0)
    if N <= n75:
        return 1.0
    return (n1 - N) / (n1 - n75)


def q4_spread(m, S, ctx):
    """Shannon evenness of trail length across platform areas (1_objective.md, Section 4.5)."""
    return _evenness(m.by_platform, len(m.by_platform))


def q5_consistency(m, S, ctx):
    """Length-weighted share of each trail's window grades inside its color's band."""
    return m.in_band_sum / m.total_m if m.total_m > 0 else 0.0


TERMS = {"Q1": q1_mix, "Q2": q2_length_variety, "Q3": q3_count,
         "Q4": q4_spread, "Q5": q5_consistency}


def raw_terms(m, S, ctx):
    return {k: f(m, S, ctx) for k, f in TERMS.items()}


def scale(raw, S):
    """Map each raw term to 0-1 over the range valid maps reach (A49). Q1 is already
    scaled by hand (1_objective.md, Section 4)."""
    out = {}
    for k, v in raw.items():
        if k == "Q1" or S.TERM_SCALE is None or k not in S.TERM_SCALE:
            out[k] = v
        else:
            lo, hi = S.TERM_SCALE[k]
            out[k] = (v - lo) / (hi - lo) if hi > lo else 0.0
    return out


# ---------------------------------------------------------------------------------
# Pass/fail conditions handled by penalty (Part 2, Section 5.1)
# ---------------------------------------------------------------------------------

def violations(m, S):
    """Amount by which the map breaks each penalized condition, each made unit-free.
    0 everywhere means the map passes them all. No overlap and the keep-out zones are
    not penalized: the route generator never breaks them (optimization/network.py)."""
    return {
        "km": max(0.0, S.MIN_TOTAL_KM * 1000 - m.total_m) / (S.MIN_TOTAL_KM * 1000),
        "mix": sum(max(0.0, abs(m.share[c] - S.MIX_TARGET[c]) - S.MIX_TOL) for c in COLORS),
    }


def score(m, S, weights, lam, ctx):
    """J = sum_j w_j Q_j - lambda V (1_objective.md, Section 4). Returns (J, quality, V,
    scaled terms, violations)."""
    q = scale(raw_terms(m, S, ctx), S)
    quality = sum(weights.get(k, 0.0) * v for k, v in q.items())
    v = violations(m, S)
    V = sum(v.values())
    return quality - lam * V, quality, V, q, v
