"""Simulated annealing with growing penalties (Part 2, Sections 5.2 and 6).

    score J = sum_j w_j Q_j - lambda(t) V      (objective/terms.py)

At step t of n (f = t / n):
    temperature  T(f)      = T0 * ratio^f            (geometric cooling, A56)
    penalty      lambda(f) = lambda0 * (lambda1 / lambda0)^f   (grows, A56)
    nudge size   sigma(f)  = sigma0 + (sigma1 - sigma0) f      (shrinks, A58)
A move that raises J is accepted; one that lowers it by |dJ| with probability
exp(dJ / T). T0 is set so that about half of worse moves are accepted at the start
(Part 2, 6.1): T0 = -median(dJ of worse moves) / ln 2, from 100 trial moves that are
measured and undone. The best valid map seen (V = 0, highest quality) is kept.
"""
import math

import numpy as np

from ..objective.terms import score, summarize
from .moves import propose


def evaluate_J(state, weights, lam, ctx):
    m = summarize(state)
    J, q, V, terms, viol = score(m, state.S, weights, lam, ctx)
    return J, q, V, m


def try_move(state, rng, sigma, p_trail):
    ch = propose(state, rng, sigma, p_trail)
    if ch is None:
        return None
    full, why = state.evaluate(ch)
    if full is None:
        return None
    return state.apply(full)


def start_temperature(state, rng, weights, ctx, A, M, p_trail, n=100):
    J0 = evaluate_J(state, weights, A["lambda_start"], ctx)[0]
    worse = []
    for _ in range(n * 5):
        undo = try_move(state, rng, M["nudge_start_m"], p_trail)
        if undo is None:
            continue
        d = evaluate_J(state, weights, A["lambda_start"], ctx)[0] - J0
        state.apply(undo)
        if d < 0:
            worse.append(d)
        if len(worse) >= n:
            break
    if not worse:
        return 1e-3
    return -float(np.median(worse)) / math.log(1 / A["t_start_accept"])


def anneal(state, weights, ctx, rng, trace_every=100):
    S = state.S
    A, M = S.ANNEAL, S.MOVES
    p_trail = M["p_trail"]
    T0 = start_temperature(state, rng, weights, ctx, A, M, p_trail)
    n = A["steps"]
    J, q, V, m = evaluate_J(state, weights, A["lambda_start"], ctx)
    best = (q if V == 0 else -np.inf, state.snapshot() if V == 0 else None)
    trace, acc, tried = [], 0, 0
    for t in range(n):
        f = t / n
        T = T0 * A["t_end_ratio"] ** f
        lam = A["lambda_start"] * (A["lambda_end"] / A["lambda_start"]) ** f
        sigma = M["nudge_start_m"] + (M["nudge_end_m"] - M["nudge_start_m"]) * f
        Jc = q - lam * V                          # current map's score at this lambda
        undo = try_move(state, rng, sigma, p_trail)
        if undo is not None:
            tried += 1
            Jn, qn, Vn, mn = evaluate_J(state, weights, lam, ctx)
            d = Jn - Jc
            if d >= 0 or rng.random() < math.exp(d / T):
                q, V, m = qn, Vn, mn
                acc += 1
                if V == 0 and q > best[0]:
                    best = (q, state.snapshot())
            else:
                state.apply(undo)
        if t % trace_every == 0 or t == n - 1:
            trace.append(dict(step=t, temperature=T, penalty_weight=lam, score=q - lam * V,
                              quality=q, violation=V, n_trails=m.n_trails,
                              total_km=m.total_m / 1000, accepted_share=acc / max(tried, 1)))
            acc = tried = 0
    return best, trace, T0
