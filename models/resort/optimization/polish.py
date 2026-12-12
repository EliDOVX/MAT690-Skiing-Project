"""Ending each run: repair, hill-climb, strict check (Part 2, Section 7).

Repair: while any penalized condition is broken (V > 0), try point moves on trails
that overlap or enter a keep-out zone, and removal of such trails, keeping a move only
if V does not rise. Stops when V = 0 or after `steps` tries.

Hill-climb ("polishing"), with strict rejection: for every guide point of every
movable trail (not first or last), try moving it `step` metres in each of 8 directions;
keep a move only if the map stays valid (V = 0) and the weighted quality rises. Repeat
while anything improves; then halve the step; stop below the smallest step (A59).

Strict check: rebuild the map from its trails alone, measure every trail again from
scratch, and check every requirement. A map that fails is discarded (Section 7).
"""
import numpy as np

from ..objective.terms import scale, raw_terms, summarize, violations
from .moves import point_move, remove_move
from .state import MapState


def quality_and_V(state, weights, ctx):
    m = summarize(state)
    q = scale(raw_terms(m, state.S, ctx), state.S)
    return sum(weights.get(k, 0) * v for k, v in q.items()), sum(violations(m, state.S).values())


def trouble_trails(state):
    """Trails with a cell covered twice, or a cell in another terminal's keep-out zone."""
    out = set()
    for tid, p in state.prof.items():
        if p.keepout > 0 or np.any(state.cover[p.ov_cells] > 1):
            out.add(tid)
    return out


def repair(state, weights, ctx, rng, steps=3000, sigma=10.0):
    q, V = quality_and_V(state, weights, ctx)
    for _ in range(steps):
        if V == 0:
            break
        bad = trouble_trails(state)
        if rng.random() < 0.3:
            ch = remove_move(state, rng, among=bad)
        else:
            ch = point_move(state, rng, sigma)
            if ch is not None and not (set(ch) & bad):
                ch = None
        if ch is None:
            continue
        full, _ = state.evaluate(ch)
        if full is None:
            continue
        undo = state.apply(full)
        qn, Vn = quality_and_V(state, weights, ctx)
        if Vn <= V:
            q, V = qn, Vn
        else:
            state.apply(undo)
    return V


def hill_climb(state, weights, ctx, step_start, step_min, max_evals=20000):
    q, V = quality_and_V(state, weights, ctx)
    if V > 0:
        return q, 0
    dirs = [(np.cos(a), np.sin(a)) for a in np.arange(8) * np.pi / 4]
    step, evals, gained = step_start, 0, 0
    while step >= step_min and evals < max_evals:
        improved = False
        for tid in [t for t, tr in state.trails.items() if not tr.locked]:
            if tid not in state.trails:
                continue
            for i in range(1, len(state.trails[tid].pts) - 1):
                for dx, dy in dirs:
                    t = state.trails.get(tid)
                    if t is None or i >= len(t.pts) - 1:
                        break
                    pts = t.pts.copy()
                    pts[i] += (step * dx, step * dy)
                    full, _ = state.evaluate({tid: t.with_pts(pts)})
                    evals += 1
                    if full is None:
                        continue
                    undo = state.apply(full)
                    qn, Vn = quality_and_V(state, weights, ctx)
                    if Vn == 0 and qn > q + 1e-12:
                        q, improved = qn, True
                        gained += 1
                    else:
                        state.apply(undo)
                    if evals >= max_evals:
                        break
        if not improved:
            step /= 2
    return q, gained


def strict_check(state, ctx):
    """Every requirement, from scratch. Returns (passes, {check: value})."""
    S = state.S
    fresh = MapState(state.T, state.L, S)
    fresh.router = state.router
    fresh.trails = dict(state.trails)
    bad = []
    for tid, t in fresh.trails.items():
        r = fresh.resolve(t)
        if not np.allclose(r.pts, t.pts):
            bad.append((tid, "not on its anchors"))
        p = fresh.measure(t)
        if not p.ok:
            bad.append((tid, p.why))
        fresh.prof[tid] = p
    if bad:
        return False, {"trail_failures": bad}
    fresh.recount()

    def ends_at_terminal(tid, seen=()):
        e = fresh.trails[tid].end
        return e[0] == "terminal" or (e[1] not in seen and ends_at_terminal(e[1], seen + (tid,)))
    m = summarize(fresh)
    v = violations(m, S)
    events = {e for t in fresh.trails.values() for e in t.olympic}
    checks = {
        "total_km": m.total_m / 1000,
        "share_green": m.share["green"], "share_blue": m.share["blue"], "share_black": m.share["black"],
        "overlap_m2": m.overlap_m2, "keepout_m2": m.keepout_m2, "beginner_share": m.beginner,
        "olympic_events_missing": sorted(set(S.OLYMPIC_DROP_M) - events),
        "all_trails_reach_a_terminal": all(ends_at_terminal(t) for t in fresh.trails),
        "counts_match_incremental": fresh.overlap == state.overlap,
    }
    ok = (sum(v.values()) == 0 and not checks["olympic_events_missing"]
          and checks["all_trails_reach_a_terminal"])
    return ok, checks
