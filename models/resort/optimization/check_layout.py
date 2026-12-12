"""Check a layout before running the search (A52).

    python3 -m models.resort.optimization.check_layout --dev [--layout FILE]

For every platform and terminal, draws a route on the empty map for each target grade
(optimization/search.py, draw) and records the easiest color of any route that passes
the built-in checks. From that it reports:
- the easiest route color from each platform to each terminal;
- for each lift, the easiest way back down from its top to its own bottom ("none"
  means the lift can't have one);
- access: the hardest color on the easiest way from the base to each platform and
  terminal, using lifts and those routes. Under A60 a pod reachable only over black
  makes every trail in it count as black in the mix.
The routes are drawn one at a time on an empty map, so this shows what the terrain
allows, not what fits together. Writes results[/dev]/layout_check.md.
"""
import argparse
import heapq

from ..common.layout import Layout
from ..common.terrain import load_terrain
from ..config import Settings
from .network import Grid, Network
from .search import draw

LEVEL = {"green": 1, "blue": 2, "black": 3}
NAME = {0: "lift only", 1: "green", 2: "blue", 3: "black", 9: "none"}


def easiest_routes(net):
    S, L, G = net.S, net.L, net.G
    easy = {}
    for p in range(len(L.platforms)):
        for k in range(len(L.terminals)):
            best = 9
            for g in S.MOVES["target_grades"]:
                r = draw(net, None, G.platform_node[p], ("platform", p), S.W_MAIN, g,
                         ("terminal", k), tid=-1)
                if r is not None:
                    best = min(best, LEVEL[r[1].color])
            easy[(p, k)] = best
    return easy


def access(L, easy):
    """Minimax search from the base: lifts cost nothing, a route costs its color."""
    dist = {("t", L.base): 0}
    pq = [(0, ("t", L.base))]
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist.get(u, 99):
            continue
        if u[0] == "t":
            nxt = [(("p", p), d) for p in L.terminals[u[1]][3]]
        else:
            nxt = [(("t", k), max(d, easy[(u[1], k)])) for k in range(len(L.terminals))
                   if easy[(u[1], k)] < 9]
        for v, dv in nxt:
            if dv < dist.get(v, 99):
                dist[v] = dv
                heapq.heappush(pq, (dv, v))
    return dist


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dev", action="store_true")
    ap.add_argument("--layout")
    a = ap.parse_args()
    S = Settings(dev=a.dev)
    S.require("ELEVATION_SOURCE", "GRID_M", "BOUNDARY_SOURCE", "LAYOUT_FILE", "SKI_AREA_MIN_Y", "MOVES")
    T = load_terrain(S)
    T.restrict(S.SKI_AREA_MIN_Y)
    path = a.layout or (S.MODEL / S.LAYOUT_FILE)
    L = Layout.from_csv(path)
    net = Network(Grid(T, L, S))
    easy = easiest_routes(net)
    dist = access(L, easy)
    tn = [t[0] for t in L.terminals]
    lines = ([f"> **{S.stamp}**", ""] if S.stamp else []) + [
        f"# Layout check: `{path.name if hasattr(path, 'name') else path}`", "",
        "Made by `python3 -m models.resort.optimization.check_layout"
        + (" --dev" if a.dev else "") + "`. Routes drawn one at a time on the empty map.", "",
        "## Easiest route color, platform to terminal", "",
        "| platform | " + " | ".join(tn) + " |", "|---|" + "---|" * len(tn)]
    for p, pl in enumerate(L.platforms):
        lines.append(f"| {pl[0]} | " + " | ".join(NAME[easy[(p, k)]] for k in range(len(tn))) + " |")
    lines += ["", "## Each lift's way back down to its own bottom", "",
              "| lift | easiest way back down |", "|---|---|"]
    lines += [f"| {tn[k]} to {L.platforms[p][0]} | {NAME[easy[(p, k)]]} |" for k, p in L.lifts]
    lines += ["", "## Access from the base (hardest color on the easiest way there)", "",
              "| place | access |", "|---|---|"]
    lines += [f"| {pl[0]} | {NAME[dist.get(('p', p), 9)]} |" for p, pl in enumerate(L.platforms)]
    lines += [f"| {t} | {NAME[dist.get(('t', k), 9)]} |" for k, t in enumerate(tn)]
    out = S.out_dir / "layout_check.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
