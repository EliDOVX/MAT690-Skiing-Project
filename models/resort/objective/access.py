"""Effective colors (A60): who can reach each trail from the base, and get back down.

Colors are levels 1, 2, 3 (green, blue, black). The map is a network: lifts carry
skiers up from a terminal to a platform (no ski ability needed), trails carry them
down. The access level a(t) of trail t is the hardest color on the easiest route from
the base to the point where t starts (0 if lifts alone get there). The exit level x(t)
is the hardest color on the easiest way from that point back down to a terminal. The
effective color is the hardest of t's own color, a(t) and x(t).

A trail on such a route counts only over the stretch the skier skis on it, from where
they get on (its top, or the point where the trail they came down joins it) to where
they leave (a branch, or its end). A stretch's color is the hardest A40 grade window
that overlaps it, so a skier of level L can ski from e down to f on trail u if no
window of u steeper than level L overlaps (e, f). The trail's own color c(t) still
counts its whole length.

reachable_starts(state, L) finds the trails whose start a skier of level L reaches:
1. Start at the base. From a terminal, ride any of its lifts to that platform.
2. Every trail that starts at a reached platform has a reachable start; the skier
   enters it at its top.
3. A skier who enters trail u at e can ski down to stop(u, e): the start of the first
   window steeper than L that ends below e (u's end if there is none). Every branch
   leaving u between e and that point has a reachable start. If nothing steeper than L
   ends below e, the skier reaches u's end: its terminal, or the trail it ends on,
   entered at the joining point.
4. Repeat until nothing new is reached.
a(t) is then the smallest L in 0, 1, 2, 3 whose search reaches t's start. A trail no
search reaches (no route from the base at all) gets level 4.

Two entries on the same trail with the same stop point: the higher one reaches every
branch the lower one does, so only the highest is kept. Entries with different stop
points are kept separately (a steep window can cut a trail into skiable pieces).
"""
from bisect import bisect_right

import numpy as np

LEVEL = {"green": 1, "blue": 2, "black": 3}
COLOR = {1: "green", 2: "blue", 3: "black"}


def _links(state):
    """The map as lookup tables, built once and shared by the four searches:
    which trails leave each platform, which branches leave each trail (with the plan
    distance where they leave), and where each trail ending on a trail joins it."""
    tr, pr = state.trails, state.prof

    def pos(tid, cell):
        return float(pr[tid].vertex_s[tr[tid].index_of(cell)])

    leaving, from_plat, joins = {}, {}, {}
    for u, t in tr.items():
        if t.start[0] == "trail":
            leaving.setdefault(t.start[1], []).append((pos(t.start[1], t.start[2]), u))
        else:
            from_plat.setdefault(t.start[1], []).append(u)
        if t.end[0] == "trail":
            joins[u] = pos(t.end[1], t.end[2])
    return leaving, from_plat, joins


def memo(state, key, fn):
    """fn(state), computed once per version of the map. A map that counts its changes
    (optimization/network.py, Network.version) keeps the result until the next
    change; any other state is computed every time."""
    v = getattr(state, "version", None)
    if v is None:
        return fn(state)
    cache = state.__dict__.setdefault("_memo", {})
    if cache.get(key, (None,))[0] != v:
        cache[key] = (v, fn(state))
    return cache[key][1]


def _steep_of(p, S, L):
    """The (start, end) plan distances of the grade windows of profile p steeper than
    level L, as lists. Windows are in order along the trail, and both their starts and
    their ends increase. A profile never changes, so this is kept on it after the
    first call."""
    c = p.__dict__.get("_steep")
    if c is None:
        lv = np.where(p.win_g < S.GREEN_MAX, 1, np.where(p.win_g < S.BLUE_MAX, 2, 3))
        c = {}
        for k in (0, 1, 2, 3):
            i = np.flatnonzero(lv > k)
            c[k] = (p.win_s0[i].tolist(), p.win_s1[i].tolist())
        object.__setattr__(p, "_steep", c)
    return c[L]


def _steep(state, L):
    """For each trail, the (start, end) plan distances of its grade windows steeper
    than level L."""
    return {u: _steep_of(p, state.S, L) for u, p in state.prof.items()}


def _stop(steep_u, e):
    """How far down a skier who entered at e can ski: the start of the first steep
    window that ends below e (never above e itself); infinity if none, which means
    the skier reaches the trail's end. Window ends increase along the trail, so the
    windows that end below e are the ones from index k on, and the first of them
    starts highest."""
    s0, s1 = steep_u
    k = bisect_right(s1, e + 1e-9)
    return max(e, s0[k]) if k < len(s0) else float("inf")


def reachable_starts(state, L, links=None, seen_plat=None):
    """Trails whose start a skier of level L reaches. If a set is given as seen_plat,
    the platforms reached are added to it."""
    tr, Lay = state.trails, state.L
    leaving, from_plat, joins = links or _links(state)
    steep = _steep(state, L)

    starts, entry = set(), {}            # entry[(u, stop)] = highest entry point
    seen_term = set()
    seen_plat = set() if seen_plat is None else seen_plat
    stack_term, stack_trail = [Lay.base], []

    def enter(u, e):
        f = _stop(steep[u], e)
        if e < entry.get((u, f), float("inf")):
            entry[(u, f)] = e
            stack_trail.append((u, f))

    while stack_term or stack_trail:
        while stack_term:
            k = stack_term.pop()
            if k in seen_term:
                continue
            seen_term.add(k)
            for p in Lay.terminals[k][3]:
                if p not in seen_plat:
                    seen_plat.add(p)
                    for u in from_plat.get(p, []):
                        starts.add(u)
                        enter(u, 0.0)
        while stack_trail:
            u, f = stack_trail.pop()
            e = entry[(u, f)]
            if f == float("inf"):
                end = tr[u].end
                if end[0] == "terminal":
                    stack_term.append(end[1])
                else:
                    enter(end[1], joins[u])
            for s, v in leaving.get(u, []):
                if e - 1e-9 <= s <= f + 1e-9:
                    starts.add(v)
                    enter(v, 0.0)
    return starts


def access_levels(state):
    """a(t) for every trail: 0 to 3, or 4 if no route from the base reaches it."""
    a, links = {}, _links(state)
    for L in (0, 1, 2, 3):
        for t in reachable_starts(state, L, links):
            a.setdefault(t, L)
    return {t: a.get(t, 4) for t in state.trails}


def effective_colors(state):
    return memo(state, "effective_colors", _effective_colors)


def _effective_colors(state):
    """c*(t) = max(own color, a(t), x(t)): the hardest of the trail's own color, the
    way to it from the base, and the way from it back down to a terminal (A60, as
    extended 2026-12-12; IMPLEMENTATION_PLAN.md Section 8, item 14). A trail nothing
    reaches counts as black. Returns (c*, a)."""
    a, x = access_levels(state), exit_levels(state)
    return {t: COLOR[min(3, max(LEVEL[state.prof[t].color], a[t], x[t]))]
            for t in state.trails}, a


def platform_levels(state):
    return memo(state, "platform_levels", _platform_levels)


def _platform_levels(state):
    """For each platform, the hardest color on the easiest way to it from the base
    (0: lifts alone; 4: not reachable). Used by the search to start a trail meant to
    count as a given color where a skier of that color can get to."""
    out, links = {}, _links(state)
    for L in (0, 1, 2, 3):
        seen = set()
        reachable_starts(state, L, links, seen)
        for p in seen:
            out.setdefault(p, L)
    return {p: out.get(p, 4) for p in range(len(state.L.platforms))}


def exit_levels(state):
    """x(t): the hardest color on the easiest way from the start of trail t back down
    to a terminal (any terminal; lifts then carry the skier on). Route trails count
    over the stretch skied, as in a(t). 4 if no way down exists (cannot happen on a
    valid map, where every trail ends at a terminal or on a trail).

    For a level L, out(u, p) says whether a skier of level L standing at plan distance
    p on trail u can get down. With f = stop(u, p): true if f is infinity and u's end
    is a terminal, or joins trail w at q with out(w, q); or if some branch v leaves u
    between p and f with out(v, 0). Only the points (t, 0) and the joining points are
    ever asked about, so out is a true/false value on that finite set of points. It
    starts all false and only turns true, so repeating the update until nothing
    changes finds it: a point becomes true when its terminal is reached or when a
    point it can move on to turns true, so working back from the terminals (each point
    looked at once per point it waits on) gives the same set as repeated sweeps."""
    tr = state.trails
    leaving, _, joins = _links(state)
    pts = {(t, 0.0) for t in tr} | {(tr[u].end[1], q) for u, q in joins.items()}
    x = {}
    for L in (1, 2, 3):
        steep = _steep(state, L)
        waits = {}                       # point -> points that turn true if it does
        out, todo = set(), []
        for u, p in pts:
            f, end = _stop(steep[u], p), tr[u].end
            if f == float("inf"):
                if end[0] == "terminal":
                    out.add((u, p))
                    todo.append((u, p))
                    continue
                waits.setdefault((end[1], joins[u]), []).append((u, p))
            for s, v in leaving.get(u, []):
                if p - 1e-9 <= s <= f + 1e-9:
                    waits.setdefault((v, 0.0), []).append((u, p))
        while todo:
            for q in waits.get(todo.pop(), []):
                if q not in out:
                    out.add(q)
                    todo.append(q)
        for t in tr:
            if (t, 0.0) in out:
                x.setdefault(t, L)
    return {t: x.get(t, 4) for t in tr}
