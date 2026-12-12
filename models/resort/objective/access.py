"""Beginner access (A60): the share of green trail length beginners can use.

The map is a network. Lifts carry skiers up from a terminal to a platform (anyone can
ride a lift); trails carry them down. A beginner skis only green trails.

1. Start at the base. From a terminal, ride any of its lifts to that lift's platform.
2. From a platform, ski any green trail that starts there (entered at its top).
3. On a green trail entered at plan distance e, a beginner can take any green branch
   that leaves at or below e, and at the trail's end either reach its terminal or
   continue on the green trail it ends on, from the point where it joins.
4. Repeat until nothing new is reached.

A reached green trail counts only if it also has a green way out: it ends at a
terminal, or on a green trail that has a green way out. The usable length is the part
below where the beginner enters: length x (1 - e / plan length).

rho = usable green length / all green length (0 if there is no green).
"""


def beginner_share(state):
    tr, pr, L = state.trails, state.prof, state.L
    green = {t for t in tr if pr[t].color == "green"}
    total = sum(pr[t].length for t in green)
    if total <= 0:
        return 0.0

    def pos(tid, pid):
        t = tr[tid]
        return float(pr[tid].vertex_s[t.index_of(pid)])

    # branches leaving each trail, and trails starting at each platform
    leaving, from_plat = {}, {}
    for u, t in tr.items():
        if t.start[0] == "trail":
            leaving.setdefault(t.start[1], []).append((pos(t.start[1], t.start[2]), u))
        else:
            from_plat.setdefault(t.start[1], []).append(u)

    way = {}

    def way_out(tid):
        if tid not in way:
            way[tid] = False                    # trails only descend, so no cycles
            e = tr[tid].end
            way[tid] = tid in green and (e[0] == "terminal" or way_out(e[1]))
        return way[tid]

    entry = {}
    seen_term, seen_plat = set(), set()
    stack_term = [L.base]
    stack_trail = []
    while stack_term or stack_trail:
        while stack_term:
            k = stack_term.pop()
            if k in seen_term:
                continue
            seen_term.add(k)
            for p in L.terminals[k][3]:
                if p in seen_plat:
                    continue
                seen_plat.add(p)
                for u in from_plat.get(p, []):
                    if u in green and entry.get(u, 1e18) > 0:
                        entry[u] = 0.0
                        stack_trail.append(u)
        while stack_trail:
            u = stack_trail.pop()
            e = entry[u]
            end = tr[u].end
            if end[0] == "terminal":
                stack_term.append(end[1])
            elif end[1] in green:
                q = pos(end[1], end[2])
                if q < entry.get(end[1], 1e18):
                    entry[end[1]] = q
                    stack_trail.append(end[1])
            for s, v in leaving.get(u, []):
                if s >= e - 1e-9 and v in green and entry.get(v, 1e18) > 0:
                    entry[v] = 0.0
                    stack_trail.append(v)
    usable = sum(pr[u].length * (1 - e / pr[u].plan_length) for u, e in entry.items() if way_out(u))
    return usable / total
