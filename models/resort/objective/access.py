"""Effective colors (A60): who can reach each trail from the base.

Colors are levels 1, 2, 3 (green, blue, black). The map is a network: lifts carry
skiers up from a terminal to a platform (no ski ability needed), trails carry them
down. The access level a(t) of trail t is the hardest color on the easiest route from
the base to the point where t starts (0 if lifts alone get there); its effective
color is the harder of its own color and a(t).

reachable_starts(state, L) finds the trails whose start a skier who skis only colors
up to L can reach:
1. Start at the base. From a terminal, ride any of its lifts to that platform.
2. Every trail that starts at a reached platform has a reachable start. A skier can
   ski it if its own color is at most L, entering at its top.
3. On a trail skied from plan distance e, every branch leaving at or below e has a
   reachable start. At the trail's end the skier reaches its terminal, or joins the
   trail it ends on at the joining point (and skis on if that one is at most L).
4. Repeat until nothing new is reached.
a(t) is then the smallest L in 0, 1, 2, 3 whose search reaches t's start. A trail no
search reaches (no route from the base at all) gets level 4.

As A60 states, a route's trails count at their whole-trail color, so a(t) can be one
color too hard (conservative).
"""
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


def reachable_starts(state, L, links=None, seen_plat=None):
    """Trails whose start a skier of level L reaches. If a set is given as seen_plat,
    the platforms reached are added to it."""
    tr, pr, Lay = state.trails, state.prof, state.L
    skiable = {t for t in tr if LEVEL[pr[t].color] <= L}
    leaving, from_plat, joins = links or _links(state)

    starts, entry = set(), {}
    seen_term = set()
    seen_plat = set() if seen_plat is None else seen_plat
    stack_term, stack_trail = [Lay.base], []

    def enter(u, e):
        if u in skiable and e < entry.get(u, float("inf")):
            entry[u] = e
            stack_trail.append(u)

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
            u = stack_trail.pop()
            e = entry[u]
            end = tr[u].end
            if end[0] == "terminal":
                stack_term.append(end[1])
            else:
                enter(end[1], joins[u])
            for s, v in leaving.get(u, []):
                if s >= e - 1e-9:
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
    """c*(t) = max(own color, a(t), x(t)): the hardest of the trail's own color, the
    way to it from the base, and the way from it back down to a terminal (A60, as
    extended 2026-12-12; IMPLEMENTATION_PLAN.md Section 8, item 14). A trail nothing
    reaches counts as black. Returns (c*, a)."""
    a, x = access_levels(state), exit_levels(state)
    return {t: COLOR[min(3, max(LEVEL[state.prof[t].color], a[t], x[t]))]
            for t in state.trails}, a


def platform_levels(state):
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
    to a terminal (any terminal; lifts then carry the skier on). Trails count at their
    whole-trail color, as in a(t). 4 if no way down exists (cannot happen on a valid
    map, where every trail ends at a terminal or on a trail).

    For a level L, m(u) is the furthest plan distance down trail u from which a skier
    of level L can still get out: infinity if u ends at a terminal, or joins trail w at
    a point at or above m(w); otherwise the lowest branch leaving u that the skier can
    take and get out from. Entering lower only removes options, so the points of u
    from which the skier gets out are [0, m(u)]. m starts at -infinity and only
    rises, so repeating the update until nothing changes finds it."""
    tr, pr = state.trails, state.prof
    leaving, _, joins = _links(state)
    x = {}
    for L in (1, 2, 3):
        ok = {t for t in tr if LEVEL[pr[t].color] <= L}
        m = {t: float("-inf") for t in ok}
        changed = True
        while changed:
            changed = False
            for u in ok:
                e = tr[u].end
                if e[0] == "terminal":
                    best = float("inf")
                elif e[1] in ok and joins[u] <= m[e[1]] + 1e-9:
                    best = float("inf")
                else:
                    best = max([s for s, v in leaving.get(u, []) if v in ok and m[v] >= 0],
                               default=float("-inf"))
                if best > m[u]:
                    m[u], changed = best, True
        for t in ok:
            if m[t] >= 0:
                x.setdefault(t, L)
    return {t: x.get(t, 4) for t in tr}
