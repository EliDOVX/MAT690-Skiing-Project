"""Building and searching maps (Part 2, simplified version).

Moves (each equally likely):
- add trail: a new route from a random platform (main slope) or from a random cell of
  a random trail (branch), drawn for a random target grade, ending at the cheapest
  terminal or (half the time) on a random nearby trail;
- remove trail: a random trail that is not an Olympic course or a lift's way back
  down, and has no trail anchored on it;
- reroute trail: such a trail redrawn between the same start and end for a different
  target grade.
A move that can't be made (no route, or the route breaks a built-in rule) is skipped.

Annealing (Sections 5.2, 6): score J = sum_j w_j Q_j - lambda V. At step t of n,
f = t / n, temperature T0 * ratio^f and penalty weight lambda0 (lambda1/lambda0)^f.
A move that lowers J by |dJ| is accepted with probability exp(dJ / T). T0 is set so
that about half of worse moves are accepted at the start: T0 = median(|dJ| of worse
moves) / ln 2, from trial moves that are measured and undone. The best map with
V = 0 is kept.

Ending a run (Section 7): repair (moves aimed at the broken condition, kept only if
V does not rise, until V = 0),
hill-climb (every free trail rerouted at every target grade, kept if the map stays
valid and quality rises), and a strict check that rebuilds the map from its trails.
"""
import dataclasses
import math

import numpy as np

from ..common.trail import COLORS, Trail, color_of, measure
from ..objective.access import LEVEL, effective_colors, platform_levels
from ..objective.terms import scale, raw_terms, summarize, violations
from .network import Network, disk_offsets


# ---------------------------------------------------------------------------------
# Drawing one route
# ---------------------------------------------------------------------------------

def _goals_near_cell(net, cell, dist, blocked):
    """Reached, unblocked nodes within JUNCTION_R of a cell, high enough above it that
    a straight connector into it falls at least GRADE_MIN."""
    G, T = net.G, net.T
    di, dj = disk_offsets(net.S.JUNCTION_R, T.h)
    i, j = divmod(int(cell), T.nx)
    I, J = i + di, j + dj
    m = (I >= 0) & (J >= 0) & (I < T.ny) & (J < T.nx)
    nodes = G.node[I[m] * T.nx + J[m]]
    nodes = nodes[nodes >= 0]
    z = T.z.ravel()
    cx, cy = T.cell_xy(cell)
    fall = z[G.cell[nodes]] - z[cell]
    run = np.hypot(G.x[nodes] - cx, G.y[nodes] - cy)
    # the straight connector into the cell must itself fall at A41's minimum grade
    ok = np.isfinite(dist[nodes]) & ~blocked[nodes] & (fall >= net.S.GRADE_MIN * run)
    return nodes[ok]


def draw(net, rng, src, start, w, target, end, parent=None, tid=None):
    """Draw a route from node src. end: ("terminal",) for the cheapest terminal,
    ("terminal", k), ("trail",) for a random nearby trail, or ("trail", tid, cell).
    ("trail_to", k) for a trail that leads to terminal k, ("trail_in", ids) for a
    random nearby trail among ids. Returns (Trail, Profile) or None."""
    G, S, L = net.G, net.S, net.L
    start_xy = (G.x[src], G.y[src])
    blocked = net.blocked(w, start_xy)
    dist, pred = G.route(src, target, blocked)
    if end[0] == "terminal":
        ks = range(len(L.terminals)) if len(end) == 1 else [end[1]]
        best = None
        for k in ks:
            g = G.terminal_goal[k]
            tx, ty = L.terminal_xy(k)
            fall = net.T.z.ravel()[G.cell[g]] - float(net.T.elev(tx, ty))
            run = np.hypot(G.x[g] - tx, G.y[g] - ty)
            # the straight connector into the terminal must fall at A41's minimum grade
            g = g[np.isfinite(dist[g]) & ~blocked[g] & (fall >= S.GRADE_MIN * run)]
            if len(g):
                n = g[np.argmin(dist[g])]
                if best is None or dist[n] < dist[best[0]]:
                    best = (n, k)
        if best is None:
            return None
        goal, anchor = best[0], ("terminal", best[1])
        end_xy = L.terminal_xy(best[1])
    else:
        if len(end) == 3:
            cands = [(end[1], end[2])]
        else:
            if len(end) == 1:
                ok = lambda t: True
            elif end[0] == "trail_in":
                ok = lambda t: t in end[1]
            else:
                ok = lambda t: end_terminal(net, t) == end[1]
            cells = [(t, c) for c, ts in net.on_cell.items() for t in ts if t != parent and ok(t)]
            if not cells:
                return None
            pick = (rng or np.random.default_rng(0)).choice(len(cells), size=min(40, len(cells)), replace=False)
            cands = [cells[i] for i in pick]
        options = []
        for t, c in cands:
            g = _goals_near_cell(net, c, dist, blocked)
            if len(g):
                n = g[np.argmin(dist[g])]
                options.append((n, t, c))
        if not options:
            return None
        if len(end) == 3:
            n, t, c = options[0]
        elif rng is None:
            n, t, c = min(options, key=lambda o: dist[o[0]])
        else:
            n, t, c = options[int(rng.integers(len(options)))]
        goal, anchor = n, ("trail", int(t), int(c))
        end_xy = net.T.cell_xy(c)
    nodes = G.path(pred, goal)
    if nodes[0] != src or len(nodes) < 2:
        return None
    pts = np.column_stack([G.x[nodes], G.y[nodes]])
    pts = np.vstack([pts, np.asarray(end_xy, float)[None, :]])
    trail = Trail(net.new_tid() if tid is None else tid, pts, G.cell[nodes], start, anchor,
                  float(target))
    prof = measure(pts, w, net.T, S)
    if not prof.ok or net.in_keepout(trail):
        return None
    # at least A44's minimum length of the trail must lie outside the junction zones,
    # where the no-overlap test applies; otherwise short trails could be stacked
    if len(net.core_of(trail)) * net.T.h < S.MIN_TRAIL_M:
        return None
    return trail, prof


# ---------------------------------------------------------------------------------
# Moves. Each changes the network and returns a function that undoes it, or None.
# ---------------------------------------------------------------------------------

def add_move(net, rng, target=None, reach=False):
    """Add one trail: a main slope from a random platform, or a branch from a random
    trail cell, drawn at `target` (random if None). With reach=True the start is
    restricted to places a skier of the target's color can get to from the base, and
    a joined trail to one such a skier can ski down (A60 with item 14), so the new
    trail counts at its own color: platforms of access level at most that color, and
    trails of effective color at most that color."""
    S, G = net.S, net.G
    targets = S.MOVES["target_grades"]
    target = float(rng.choice(targets)) if target is None else target
    plats = list(range(len(net.L.platforms)))
    branchable = [t for t in net.trails.values() if len(t.cells) >= 6]
    end = ("trail",) if (net.trails and rng.random() < 0.5) else ("terminal",)
    if reach:
        lv = LEVEL[color_of(target, S)]
        pl = platform_levels(net)
        eff = effective_colors(net)[0]
        plats = [p for p in plats if pl[p] <= lv]
        branchable = [t for t in branchable if LEVEL[eff[t.tid]] <= lv]
        if end[0] == "trail":   # join only trails a skier of this color can ski down
            end = ("trail_in", frozenset(t for t in net.trails if LEVEL[eff[t]] <= lv))
    if not plats and not branchable:
        return None
    if not branchable or (plats and rng.random() < 0.5):
        p = int(plats[int(rng.integers(len(plats)))])
        src, start, w, parent = G.platform_node[p], ("platform", p), S.W_MAIN, None
    else:
        n = np.array([len(t.cells) for t in branchable], float)
        t = branchable[int(rng.choice(len(branchable), p=n / n.sum()))]
        c = int(t.cells[int(rng.integers(2, len(t.cells) - 3))])
        src, start, w, parent = int(G.node[c]), ("trail", t.tid, c), S.W_SEC, t.tid
    r = draw(net, rng, src, start, w, target, end, parent)
    if r is None:
        return None
    net.add(*r)
    tid = r[0].tid
    return lambda: net.remove(tid)


def remove_move(net, rng):
    free = [t for t in net.free() if not net.trails[t].keep]
    if not free:
        return None
    t, p = net.remove(free[int(rng.integers(len(free)))])
    return lambda: net.add(t, p)


def reroute(net, tid, target, rng=None):
    t = net.trails[tid]
    old = net.remove(tid)
    src = int(net.G.node[t.cells[0]])
    parent = t.start[1] if t.is_branch else None
    r = draw(net, rng, src, t.start, t.width(net.S), target, t.end, parent, tid=tid)
    if r is None:
        net.add(*old)
        return None
    net.add(dataclasses.replace(r[0], keep=t.keep), r[1])

    def undo():
        net.remove(tid)
        net.add(*old)
    return undo


def reroute_move(net, rng):
    free = net.free()
    if not free:
        return None
    tid = free[int(rng.integers(len(free)))]
    others = [g for g in net.S.MOVES["target_grades"] if abs(g - net.trails[tid].target) > 1e-9]
    return reroute(net, tid, float(rng.choice(others)), rng)


MOVES = (add_move, remove_move, reroute_move)


def random_move(net, rng):
    return MOVES[int(rng.integers(len(MOVES)))](net, rng)


# ---------------------------------------------------------------------------------
# Olympic courses (Part 2, Section 4; A55, A83)
# ---------------------------------------------------------------------------------

def fall_line_routes(net):
    """From each platform, the steepest route to a terminal that passes the built-in
    checks: drawn for black ground, or for blue if no black route passes. Drawn on the
    empty map. Returns {platform: (Trail, Profile)}."""
    S, G = net.S, net.G
    out = {}
    for p in range(len(net.L.platforms)):
        for target in sorted(S.MOVES["target_grades"], reverse=True)[:2]:
            r = draw(net, None, G.platform_node[p], ("platform", p), S.W_MAIN,
                     float(target), ("terminal",), tid=-1)
            if r is not None:
                out[p] = r
                break
    return out


def choose_olympic(net, routes):
    """A83: an event's course is the top part of one platform's fall-line route, down to
    where its drop reaches the middle of the event's FIS range (A55). For each event,
    the route with the smallest total drop that is at least that middle."""
    drops = {p: r[1].drop for p, r in routes.items()}
    chosen, rows, missing = {}, [], []
    for ev, (lo, hi) in net.S.OLYMPIC_DROP_M.items():
        mid = (lo + hi) / 2
        ok = [p for p, d in drops.items() if d >= mid]
        if not ok:
            missing.append(ev)
            continue
        p = min(ok, key=lambda q: drops[q])
        chosen.setdefault(p, []).append(ev)
        rows.append(dict(event=ev, fis_min_drop_m=lo, fis_max_drop_m=hi,
                         platform=net.L.platforms[p][0], route_drop_m=round(drops[p], 1),
                         course_drop_m=mid))
    return chosen, rows, missing


def lock_olympic(net, routes, chosen):
    """Add the chosen routes as locked trails, each redrawn against the courses already
    added so they don't overlap. Returns events that could not be placed."""
    problems = []
    for p, events in chosen.items():
        t0 = routes[p][0]
        r = draw(net, None, net.G.platform_node[p], ("platform", p), net.S.W_MAIN,
                 t0.target, ("terminal", t0.end[1]))
        if r is None:
            problems.append((net.L.platforms[p][0], events))
            continue
        net.add(dataclasses.replace(r[0], olympic=tuple(events)), r[1])
    return problems


# ---------------------------------------------------------------------------------
# Lift returns: a way back down from a lift's top to its own bottom, wherever the
# terrain allows one (a lift without one is a transfer lift, which is allowed)
# ---------------------------------------------------------------------------------



def end_terminal(net, tid):
    """The terminal a trail leads to, on its own or through the trails it ends on."""
    e = net.trails[tid].end
    return e[1] if e[0] == "terminal" else end_terminal(net, e[1])


def has_return(net, k, p):
    """True if some trail starting at platform p leads to terminal k."""
    return any(t.start == ("platform", p) and end_terminal(net, tid) == k
               for tid, t in net.trails.items())


def seed_lift_returns(net):
    """For each lift without a way back down, draw one trail from its platform that
    ends at its bottom terminal or joins a trail leading there (target grades tried
    easiest color first, direct routes before joins), and mark it `keep`. Returns the lifts for
    which no route passes the built-in checks."""
    missing = []
    for k, p in net.L.lifts:
        if has_return(net, k, p):
            continue
        S = net.S
        order = [g for c in COLORS for g in S.MOVES["target_grades"]
                 if color_of(g, S) == c]       # easiest first: green, blue, black
        for end, g in [(e, g) for e in (("terminal", k), ("trail_to", k)) for g in order]:
            r = draw(net, None, net.G.platform_node[p], ("platform", p), net.S.W_MAIN, g, end)
            if r is not None:
                net.add(dataclasses.replace(r[0], keep=True), r[1])
                break
        else:
            missing.append((net.L.terminals[k][0], net.L.platforms[p][0]))
    return missing


# ---------------------------------------------------------------------------------
# Starting map, scoring, annealing, repair, hill-climb
# ---------------------------------------------------------------------------------

def starting_map(net, rng, stall):
    """Add trails until the map passes 160 km, or `stall` additions in a row fail.
    Colors are filled one at a time, scarcest ground first: green trails until green
    has its target share of 160 km (effective colors, A60), then blue the same way,
    then black for the rest. Each color's trails start, and join, only where a skier
    of that color can get to and ski down from (add_move with reach)."""
    S = net.S
    total = S.MIN_TOTAL_KM * 1000
    tries = 0
    for c in COLORS:
        grades = [g for g in S.MOVES["target_grades"] if color_of(g, S) == c]
        goal = total if c == COLORS[-1] else S.MIX_TARGET[c] * total
        fails = 0
        while fails < stall and net.total_m() < total and summarize(net).by_color[c] < goal:
            tries += 1
            ok = add_move(net, rng, float(rng.choice(grades)), reach=True) is not None
            fails = 0 if ok else fails + 1
    return tries


def evaluate(net, weights, lam, ctx):
    m = summarize(net)
    q = scale(raw_terms(m, net.S, ctx), net.S)
    v = violations(m, net.S)
    quality = sum(weights.get(k, 0.0) * x for k, x in q.items())
    V = sum(v.values())
    return quality - lam * V, quality, V, m, q, v


def anneal(net, weights, ctx, rng, trace_every=50):
    A = net.S.ANNEAL
    lam0, lam1, n = A["lambda_start"], A["lambda_end"], A["steps"]
    J0 = evaluate(net, weights, lam0, ctx)[0]
    worse = []
    for _ in range(300):
        undo = random_move(net, rng)
        if undo is None:
            continue
        d = evaluate(net, weights, lam0, ctx)[0] - J0
        undo()
        if d < 0:
            worse.append(-d)
        if len(worse) >= 50:
            break
    T0 = float(np.median(worse)) / math.log(1 / A["t_start_accept"]) if worse else 1e-3
    _, q, V, m, _, _ = evaluate(net, weights, lam0, ctx)
    best = (q, net.snapshot()) if V == 0 else (-np.inf, None)
    trace, acc, made = [], 0, 0
    for t in range(n):
        f = t / n
        T = T0 * A["t_end_ratio"] ** f
        lam = lam0 * (lam1 / lam0) ** f
        # while the map breaks a rule, half the moves aim at what is broken
        undo = repair_move(net, rng, m) if V > 0 and rng.random() < 0.5 else random_move(net, rng)
        if undo is not None:
            made += 1
            _, qn, Vn, mn, _, _ = evaluate(net, weights, lam, ctx)
            d = (qn - lam * Vn) - (q - lam * V)
            if d >= 0 or rng.random() < math.exp(d / T):
                q, V, m = qn, Vn, mn
                acc += 1
                if V == 0 and q > best[0]:
                    best = (q, net.snapshot())
            else:
                undo()
        if t % trace_every == 0 or t == n - 1:
            trace.append(dict(step=t, temperature=T, penalty_weight=lam,
                              score=q - lam * V, quality=q, violation=V,
                              n_trails=m.n_trails, total_km=m.total_m / 1000,
                              moves_made=made, moves_accepted=acc))
            acc = made = 0
    return best, trace, T0


def repair_move(net, rng, m):
    """A move aimed at what is broken. A color below its band: add a trail drawn for
    that color's grades where a skier of that color can get to, or reroute to them a
    free trail whose start such a skier reaches (A60). A color above its band, with
    length to spare: remove a free trail of that (effective) color. Otherwise, or
    otherwise unchosen, a random move."""
    S = net.S
    lo = {c: S.MIX_TARGET[c] - S.MIX_TOL for c in COLORS}
    hi = {c: S.MIX_TARGET[c] + S.MIX_TOL for c in COLORS}
    under = [c for c in COLORS if m.share[c] < lo[c]]
    over = [c for c in COLORS if m.share[c] > hi[c]]
    grades = {c: [g for g in S.MOVES["target_grades"] if color_of(g, S) == c] for c in COLORS}
    if m.total_m < S.MIN_TOTAL_KM * 1000:
        c = under[int(rng.integers(len(under)))] if under else None
        g = float(rng.choice(grades[c])) if c else None
        return add_move(net, rng, g, reach=c is not None)
    if under and rng.random() < 0.7:
        c = under[int(rng.integers(len(under)))]
        g = float(rng.choice(grades[c]))
        if rng.random() < 0.5:
            return add_move(net, rng, g, reach=True)
        a = effective_colors(net)[1]
        free = [t for t in net.free() if a[t] <= LEVEL[c]]
        return reroute(net, free[int(rng.integers(len(free)))], g, rng) if free else None
    if over and rng.random() < 0.7:
        eff = effective_colors(net)[0]
        c = over[int(rng.integers(len(over)))]
        cand = [t for t in net.free() if not net.trails[t].keep and eff[t] == c]
        if cand:
            t, p = net.remove(cand[int(rng.integers(len(cand)))])
            return lambda: net.add(t, p)
    return random_move(net, rng)


def repair(net, weights, ctx, rng, steps):
    """Penalty-only descent with moves aimed at what is broken (repair_move): keep a
    move only if V does not rise."""
    V = evaluate(net, weights, 1.0, ctx)[2]
    for _ in range(steps):
        if V == 0:
            break
        undo = repair_move(net, rng, summarize(net))
        if undo is None:
            continue
        Vn = evaluate(net, weights, 1.0, ctx)[2]
        if Vn <= V:
            V = Vn
        else:
            undo()
    return V


def hill_climb(net, weights, ctx):
    """Every free trail rerouted at every other target grade; a reroute is kept if the
    map stays valid and its weighted quality rises. Returns the number kept."""
    _, q, V, _, _, _ = evaluate(net, weights, 1.0, ctx)
    if V > 0:
        return 0
    kept = 0
    for tid in net.free():
        for g in net.S.MOVES["target_grades"]:
            if tid not in net.trails or abs(g - net.trails[tid].target) < 1e-9:
                continue
            undo = reroute(net, tid, g)
            if undo is None:
                continue
            _, qn, Vn, _, _, _ = evaluate(net, weights, 1.0, ctx)
            if Vn == 0 and qn > q + 1e-12:
                q, kept = qn, kept + 1
            else:
                undo()
    return kept


# ---------------------------------------------------------------------------------
# Strict check (Section 7)
# ---------------------------------------------------------------------------------

def strict_check(net, ctx):
    """Rebuild the map from its trails and check every requirement from scratch.
    Returns (passes, {check: value}, [problems])."""
    S, L, G = net.S, net.L, net.G
    fresh = Network(G)
    problems = []
    for tid in sorted(net.trails):
        t = net.trails[tid]
        p = measure(t.pts, t.width(S), net.T, S)
        if not p.ok:
            problems.append(f"trail {tid}: {p.why}")
            continue
        fresh.add(t, p)
    tr = fresh.trails
    for tid, t in tr.items():
        if t.start[0] == "platform":
            n = G.platform_node[t.start[1]]
            ok = np.allclose(t.pts[0], (G.x[n], G.y[n]))
        else:
            par = tr.get(t.start[1])
            ok = par is not None and t.start[2] in set(par.cells.tolist()) \
                and np.allclose(t.pts[0], net.T.cell_xy(t.start[2]))
        if not ok:
            problems.append(f"trail {tid}: start not on its anchor")
        if t.end[0] == "terminal":
            ok = np.allclose(t.pts[-1], L.terminal_xy(t.end[1]))
        else:
            par = tr.get(t.end[1])
            ok = par is not None and t.end[2] in set(par.cells.tolist()) \
                and np.allclose(t.pts[-1], net.T.cell_xy(t.end[2]))
        if not ok:
            problems.append(f"trail {tid}: end not on its anchor")
        if fresh.in_keepout(t):
            problems.append(f"trail {tid}: enters another terminal's keep-out zone")
        if len(fresh.core_of(t)) * net.T.h < S.MIN_TRAIL_M:
            problems.append(f"trail {tid}: less than the minimum length outside junction zones")
    # no overlap: each trail's core against every other trail's core
    for tid in list(tr):
        t, p = fresh.remove(tid)
        dm, ds = fresh.dist_fields()
        c = fresh.core_of(t)
        w = t.width(S)
        if len(c) and (dm[c].min() < (w + S.W_MAIN) / 2 - 1e-6 or ds[c].min() < (w + S.W_SEC) / 2 - 1e-6):
            problems.append(f"trail {tid}: corridor overlaps another trail")
        fresh.add(t, p)

    def reaches_terminal(tid, seen=()):
        e = tr[tid].end
        return e[0] == "terminal" or (e[1] in tr and e[1] not in seen
                                      and reaches_terminal(e[1], seen + (tid,)))
    m = summarize(fresh)
    v = violations(m, S)
    events = {e for t in tr.values() for e in t.olympic}
    checks = {
        "trails": len(tr),
        "total_km": round(m.total_m / 1000, 2),
        "share_green": round(m.share["green"], 3),
        "share_blue": round(m.share["blue"], 3),
        "share_black": round(m.share["black"], 3),
        "own_share_green": round(m.own_share["green"], 3),
        "trails_not_reachable_from_base": m.unreachable,
        # reported, not required: a lift with no way back down is a transfer lift
        "transfer_lifts_no_way_back_down": [f"{net.L.terminals[k][0]} to {net.L.platforms[p][0]}"
                                            for k, p in net.L.lifts if not has_return(fresh, k, p)],
        "olympic_events_missing": sorted(set(S.OLYMPIC_DROP_M) - events),
        "every_trail_reaches_a_terminal": all(reaches_terminal(t) for t in tr),
        **{f"violation_{k}": round(x, 4) for k, x in v.items()},
    }
    if sum(v.values()) > 0:
        problems.append("penalized conditions not met: "
                        + ", ".join(k for k, x in v.items() if x > 0))
    if checks["olympic_events_missing"]:
        problems.append("Olympic events missing")
    if not checks["every_trail_reaches_a_terminal"]:
        problems.append("a trail does not lead to a terminal")
    return not problems, checks, problems
