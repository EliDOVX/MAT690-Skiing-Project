"""Weightings of the quality terms (A36, A51; 1_objective.md, Section 5).

Draw from the uniform distribution on the simplex (Dirichlet(1, ..., 1)) and keep only
draws with every weight inside [w_min, w_max]. The seed fixes the draws, so weighting
number k is the same in every run.
"""
import numpy as np


def sample_weights(names, n, bounds, seed=0, min_problem=None, problem_terms=("Q1", "Q2", "Q3")):
    lo, hi = bounds
    rng = np.random.default_rng(seed)
    out = []
    tries = 0
    while len(out) < n:
        tries += 1
        if tries > 1_000_000:
            raise RuntimeError("bounds leave almost no room on the simplex")
        w = rng.dirichlet(np.ones(len(names)))
        if w.min() < lo or w.max() > hi:
            continue
        d = dict(zip(names, w))
        if min_problem is not None and sum(d[k] for k in problem_terms) < min_problem:
            continue
        out.append(d)
    return out
