"""Step 4 - build candidate designs and pick the one that wins most often
under randomly sampled weights.

Candidate designs
-----------------
A design is built greedily from the trail pool, driven by three knobs drawn
at random per design:
  n_max     how many trails to aim for
  mix       probability of drawing a green / blue / black trail next
  overlap   how much a new trail may run over already-used terrain
The builder repeatedly draws a rating from `mix`, then a random unused trail
of that rating, and keeps it if afterwards no kept trail has more than
`overlap` of its footprint (a strip as wide as the trail) shared with other
kept trails. Since overlap <= MAX_OVERLAP, every design obeys the search's
overlap rule and can be used as a starting point (search.py).

Weight sampling
---------------
Weights w are drawn uniformly from the simplex (Dirichlet(1,...,1)). For each
w, the score of design d is  S_d = sum_i w_i * term_i(d)  (normalised terms),
and the design with the smallest S wins. Repeating N_WEIGHT_SAMPLES times
gives each design a win share: the design that wins most often is the one
that is best across the widest range of priorities, i.e. the most robust
choice. (This is a simple form of Stochastic Multicriteria Acceptability
Analysis, SMAA.)
"""
import numpy as np

from . import config as C
from .grading import RATINGS
from .objective import TERMS, raw_terms


def footprint(terrain, t):
    """Flat grid indices of cells within width_m / 2 of the trail centreline."""
    r = t.width_m / 2
    i, j = terrain.to_ij(t.xy_fine[:, 0], t.xy_fine[:, 1])
    i0, j0 = np.round(i).astype(int), np.round(j).astype(int)
    k = int(np.ceil(r / terrain.h))
    nr, nc = terrain.z.shape
    cells = []
    for di in range(-k, k + 1):
        for dj in range(-k, k + 1):
            if (di * di + dj * dj) * terrain.h ** 2 <= r * r:
                ii = np.clip(i0 + di, 0, nr - 1)
                jj = np.clip(j0 + dj, 0, nc - 1)
                cells.append(ii * nc + jj)
    return np.unique(np.concatenate(cells))


def build_design(pool, feet, n_cells, rng):
    n_max = int(rng.integers(30, 200))
    mix = rng.dirichlet([2, 2, 2])
    overlap = rng.uniform(0.05, C.MAX_OVERLAP)
    by_rating = {r: list(rng.permutation([k for k, t in enumerate(pool) if t.rating == r]))
                 for r in RATINGS}
    from .search import Coverage
    cover = Coverage(feet, n_cells, overlap)
    chosen = []
    while len(chosen) < n_max and any(by_rating.values()):
        p = np.array([mix[q] if by_rating[r] else 0 for q, r in enumerate(RATINGS)])
        r = RATINGS[rng.choice(3, p=p / p.sum())]
        k = by_rating[r].pop()
        if cover.can_add(k):
            cover.add(k)
            chosen.append(k)
    return dict(trails=chosen, n_max=n_max, mix=mix, overlap=overlap)


def sample_designs(terrain, pool, n_designs, rng, feet=None):
    feet = feet if feet is not None else [footprint(terrain, t) for t in pool]
    designs = [build_design(pool, feet, terrain.z.size, rng) for _ in range(n_designs)]
    designs = [d for d in designs if len(d["trails"]) >= 2]
    for d in designs:
        d["terms"] = raw_terms([pool[k] for k in d["trails"]])
    return designs


def win_counts(designs, rng, lo, span, n_samples=None, feasible_only=False):
    """Draw n_samples weight vectors; count how often each design scores
    lowest. Terms are scaled with the fixed (lo, span) from fixed_scale."""
    n_samples = n_samples or C.N_WEIGHT_SAMPLES
    M = np.array([[d["terms"][t] for t in TERMS] for d in designs])
    idx = np.arange(len(designs))
    if feasible_only:   # optional: treat the two binaries as hard constraints
        keep = (M[:, TERMS.index("fail_160")] == 0) & (M[:, TERMS.index("fail_oly")] == 0)
        if keep.any():
            idx, M = idx[keep], M[keep]
    N = (M - lo) / span
    W = rng.dirichlet(np.ones(len(TERMS)), size=n_samples)   # (samples, terms)
    winners = np.argmin(W @ N.T, axis=1)
    wins = np.zeros(len(designs), dtype=int)
    np.add.at(wins, idx[winners], 1)
    return wins
