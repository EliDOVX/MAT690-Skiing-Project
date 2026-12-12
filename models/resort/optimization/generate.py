"""Drawing new trails, the Olympic stage, and starting maps.

How a new trail is drawn (Part 2, Section 3.1, "Add trail")
-----------------------------------------------------------
A trail is drawn as a shortest route on a coarse grid of the terrain (`route_grid_m`,
A58), then thinned to guide points every `guide_spacing_m` (A58).

- Nodes: cells of the coarse grid inside the property, with the narrower corridor
  (W_SEC / 2) inside it. Edges join each node to its 16 neighbours (the 8 adjacent
  ones and the 8 a knight's move away, giving directions every 22.5 degrees).
- An edge may only go **downhill**, no steeper than A41's maximum (80 %). So every
  route descends and is skiable step by step. A41's 6 % minimum is checked over
  100 m windows on the finished trail (common/trail.py), because over a single short
  edge the data's small bumps would block most routes.
- An edge's cost is its length times (1 + K |g - g*|), with g its grade, g* the
  target grade and K = `grade_cost` (A58). So the cheapest route keeps close to the
  target grade, traversing where the ground is steeper and going straight down where
  it is gentler.
- Target grades are the middle of each color's band (A29, A41): green 15.5 %, blue
  32.5 %, black 60 %. The color is picked at random, so trails of every color are
  proposed. The color a trail gets is still computed from its steepest window.
- Destination: with probability 1/2 the nearest terminal (the base or a lift
  bottom), otherwise a random point of an existing trail the route can reach, at
  least L_min (A44) away, so trails of many lengths are proposed. A trail that ends on
  another trail joins it at the nearest point of its centre line (a guide point is
  inserted there; that trail's shape doesn't change).
- New trails keep clear of existing ones: stepping to within w / 2 of an existing
  corridor costs an extra AVOID_M, so a route enters one only where it ends (without this, routes from
  nearby starts all follow the same cheapest valley line and overlap for hundreds of
  metres).

Earlier versions drew trails by a step-by-step walk. It reached a terminal in only
about 12 % of tries on this terrain, because a walk that sees one step ahead runs into
valleys with no terminal. A shortest route always arrives if any downhill route exists.
"""
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra

from ..common.trail import Trail, resample

# Extra cost (m) of stepping into an existing trail's corridor when drawing a new trail:
# far more than any route's length, so routes only enter a corridor where they must.
AVOID_M = 100_000.0

# 16-neighbourhood: directions every 22.5 degrees
NEIGHBOURS = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1),
              (-2, -1), (-2, 1), (-1, -2), (-1, 2), (1, -2), (1, 2), (2, -1), (2, 1)]


def band_middles(S):
    return {"green": (S.GRADE_MIN + S.GREEN_MAX) / 2, "blue": (S.GREEN_MAX + S.BLUE_MAX) / 2,
            "black": (S.BLUE_MAX + S.GRADE_MAX) / 2}


class Router:
    """The coarse route grid, built once per terrain."""

    def __init__(self, T, S, grid_m, grade_cost):
        self.T, self.S, self.K = T, S, grade_cost
        step = max(1, int(round(grid_m / T.h)))
        self.step = step
        ii, jj = np.mgrid[0:T.ny:step, 0:T.nx:step]
        ok = T.inside_dist[ii, jj] >= S.W_SEC / 2
        self.shape = ii.shape
        self.idx = -np.ones(ii.shape, np.int64)
        self.idx[ok] = np.arange(ok.sum())
        self.n = int(ok.sum())
        self.ci, self.cj = ii[ok], jj[ok]                       # fine-grid cell of each node
        self.x = T.x0 + self.cj * T.h
        self.y = T.y0 + self.ci * T.h
        z = T.z[ii, jj]
        a_l, b_l, d_l, g_l = [], [], [], []
        H, W = self.shape
        for di, dj in NEIGHBOURS:
            sa = (slice(max(0, -di), H - max(0, di)), slice(max(0, -dj), W - max(0, dj)))
            sb = (slice(max(0, di), H + min(0, di)), slice(max(0, dj), W + min(0, dj)))
            a, b = self.idx[sa], self.idx[sb]
            d = T.h * step * np.hypot(di, dj)
            g = (z[sa] - z[sb]) / d
            m = (a >= 0) & (b >= 0) & (g >= S.GRADE_MIN) & (g <= S.GRADE_MAX)
            a_l.append(a[m]); b_l.append(b[m]); d_l.append(np.full(m.sum(), d)); g_l.append(g[m])
        self.ea, self.eb = np.concatenate(a_l), np.concatenate(b_l)
        self.ed, self.eg = np.concatenate(d_l), np.concatenate(g_l)
        self._graphs = {}

    def graph(self, target):
        key = round(float(target), 4)
        if key not in self._graphs:
            cost = self.ed * (1 + self.K * np.abs(self.eg - target))
            self._graphs[key] = coo_matrix((cost, (self.ea, self.eb)), shape=(self.n, self.n)).tocsr()
        return self._graphs[key]

    def node_at(self, x, y):
        i = int(round((y - self.T.y0) / self.T.h / self.step))
        j = int(round((x - self.T.x0) / self.T.h / self.step))
        if 0 <= i < self.shape[0] and 0 <= j < self.shape[1] and self.idx[i, j] >= 0:
            return int(self.idx[i, j])
        return int(np.argmin((self.x - x) ** 2 + (self.y - y) ** 2))   # nearest valid node

    def nodes_near(self, x, y, r):
        return np.flatnonzero((self.x - x) ** 2 + (self.y - y) ** 2 <= r * r)

    def tree(self, src, target, cover=None, w=0.0):
        """Cheapest routes from node src. With `cover` (the map's coverage counts), an
        edge into a node within w / 2 of an existing corridor costs AVOID_M more, so a
        new trail of corridor width w keeps clear of existing ones unless it is meant
        to end on them."""
        G = self.graph(target)
        if cover is not None:
            from scipy.ndimage import binary_dilation
            grid = np.zeros(self.shape, bool)
            grid[self.ci // self.step, self.cj // self.step] = cover[self.ci * self.T.nx + self.cj] > 0
            r = int(np.ceil(w / 2 / (self.step * self.T.h)))
            if r > 0:
                di, dj = np.mgrid[-r:r + 1, -r:r + 1]
                grid = binary_dilation(grid, structure=(di ** 2 + dj ** 2) <= r * r)
            covered = grid[self.ci // self.step, self.cj // self.step]
            G = G.copy()
            G.data = G.data + AVOID_M * covered[G.indices]
        return dijkstra(G, directed=True, indices=src, return_predecessors=True)

    @staticmethod
    def path(pred, goal):
        out = [goal]
        while pred[out[-1]] >= 0:
            out.append(int(pred[out[-1]]))
        return out[::-1]

    def to_terminal(self, dist, L):
        """The terminal the route tree reaches most cheaply: (node, terminal) or None."""
        best = (np.inf, None)
        for k in range(len(L.terminals)):
            near = self.nodes_near(*L.terminal_xy(k), 2 * self.step * self.T.h)
            if len(near):
                j = near[np.argmin(dist[near])]
                if dist[j] < best[0]:
                    best = (dist[j], (int(j), k))
        return best[1]


def nearest_on_trail(trail, x, y):
    """Nearest point of a trail's centre line to (x, y): (distance, segment, point)."""
    a, b = trail.pts[:-1], trail.pts[1:]
    d = b - a
    u = np.clip(((np.array([x, y]) - a) * d).sum(1) / ((d ** 2).sum(1) + 1e-12), 0, 1)
    q = a + u[:, None] * d
    dist = np.hypot(q[:, 0] - x, q[:, 1] - y)
    k = int(np.argmin(dist))
    return dist[k], k, q[k]


def insert_point(state, trail, seg, xy):
    """trail with a new guide point at xy on its segment seg (shape unchanged)."""
    pid = int(state.new_pids(1)[0])
    return trail.with_pts(np.insert(trail.pts, seg + 1, xy, axis=0),
                          np.insert(trail.pids, seg + 1, pid)), pid


def thin(pts, spacing):
    """Keep points about `spacing` apart along the route, always the two ends."""
    pts = np.asarray(pts, float)
    seg = np.hypot(*np.diff(pts, axis=0).T)
    pts = pts[np.r_[True, seg > 1e-6]]
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
    keep = [0]
    for i in range(1, len(pts) - 1):
        if s[i] - s[keep[-1]] >= spacing and s[-1] - s[i] >= spacing / 2:
            keep.append(i)
    keep.append(len(pts) - 1)
    return pts[keep]


def trail_nodes(state, exclude=()):
    """Route nodes inside existing trails' corridors: {node: tid}."""
    R, T = state.router, state.T
    out = {}
    for tid, p in state.prof.items():
        if tid in exclude:
            continue
        i, j = np.divmod(p.ov_cells, T.nx)
        m = (i % R.step == 0) & (j % R.step == 0)
        nodes = R.idx[i[m] // R.step, j[m] // R.step]
        for n in nodes[nodes >= 0]:
            out[int(n)] = tid
    return out


def propose_new_trail(state, rng, kind=None, color=None):
    """A change {tid: Trail} that adds one new trail (and inserts its junction points
    on the trails it starts and ends on), or None if no route exists."""
    S, L, R = state.S, state.L, state.router
    kind = kind or ("main" if rng.random() < 0.5 or not state.trails else "branch")
    color = color or str(rng.choice(["green", "blue", "black"]))
    change = {}
    if kind == "main":
        p = int(rng.integers(len(L.platforms)))
        start, xy0, parent = ("platform", p), L.platform_xy(p), None
    else:
        tids = list(state.trails)
        parent = tids[int(rng.integers(len(tids)))]
        t = state.trails[parent]
        _, _, _, cum = resample(t.pts, 1.0)
        lo, hi = S.W_MAIN, cum[-1] - S.W_MAIN
        if hi <= lo:
            return None
        sp = rng.uniform(lo, hi)
        seg = min(int(np.searchsorted(cum, sp, side="right") - 1), len(t.pts) - 2)
        xy0 = np.array([np.interp(sp, cum, t.pts[:, 0]), np.interp(sp, cum, t.pts[:, 1])])
        change[parent], pid = insert_point(state, t, seg, xy0)
        start = ("trail", parent, pid)
    w = S.W_MAIN if kind == "main" else S.W_SEC
    dist, pred = R.tree(R.node_at(*xy0), band_middles(S)[color], state.cover, w)
    goal, end = None, None
    if state.trails and rng.random() >= 0.5:
        tn = trail_nodes(state, exclude=() if parent is None else (parent,))
        cand = [n for n in tn if np.isfinite(dist[n]) and dist[n] >= S.MIN_TRAIL_M]
        if cand:
            goal = cand[int(rng.integers(len(cand)))]
            end = ("trail", tn[goal])
    if goal is None:
        hit = R.to_terminal(dist, L)
        if hit is None:
            return None
        goal, end = hit[0], ("terminal", hit[1])
    nodes = R.path(pred, goal)
    pts = [tuple(xy0)] + [(R.x[n], R.y[n]) for n in nodes[1:]]
    if end[0] == "terminal":
        pts.append(tuple(L.terminal_xy(end[1])))
    else:
        tgt = end[1]
        base_t = change.get(tgt, state.trails[tgt])
        _, seg, q = nearest_on_trail(base_t, *pts[-1])
        pts.append(tuple(q))
        change[tgt], pid = insert_point(state, base_t, seg, q)
        end = ("trail", tgt, pid)
    pts = thin(pts, S.MOVES["guide_spacing_m"])
    tid = state.new_tid()
    change[tid] = Trail(tid, pts, state.new_pids(len(pts)), start, end)
    return change


# ---------------------------------------------------------------------------------
# Olympic stage (Part 2, Section 4; A34, A55, A75)
# ---------------------------------------------------------------------------------

def fall_line_routes(state):
    """From each platform, the steepest route that leads to a terminal and passes the
    built-in checks: the route aimed at A41's maximum grade (80 %); if that one fails
    (a 100 m window steeper than 80 %, or a turn too sharp), the target is lowered in
    steps of 5 points until a route passes. Returns {platform: (pts, end, target)}."""
    S, L, R = state.S, state.L, state.router
    out = {}
    for p in range(len(L.platforms)):
        xy0 = L.platform_xy(p)
        for target in np.arange(S.GRADE_MAX, S.BLUE_MAX - 1e-9, -0.05):
            dist, pred = R.tree(R.node_at(*xy0), target)
            hit = R.to_terminal(dist, L)
            if hit is None:
                break
            nodes = R.path(pred, hit[0])
            pts = [tuple(xy0)] + [(R.x[n], R.y[n]) for n in nodes[1:]] + [tuple(L.terminal_xy(hit[1]))]
            pts = thin(pts, S.MOVES["guide_spacing_m"])
            end = ("terminal", hit[1])
            if state.measure(Trail(-1, pts, np.arange(len(pts)), ("platform", p), end)).ok:
                out[p] = (pts, end, round(float(target), 2))
                break
    return out


def choose_olympic(state, routes):
    """A75: an event's course is the top part of one platform's fall-line route, from
    the platform down to where its drop reaches the middle of the event's FIS range
    (A55); the rest of the route takes skiers on to the terminal. For each event pick
    the route with the smallest total drop that is at least the middle of the range.
    Returns ({platform: [events]}, table rows, events no route serves)."""
    T, S = state.T, state.S
    drops = {p: float(T.elev(*r[0][0]) - T.elev(*r[0][-1])) for p, r in routes.items()}
    chosen, rows, missing = {}, [], []
    for ev, (lo, hi) in S.OLYMPIC_DROP_M.items():
        mid = (lo + hi) / 2
        ok = [p for p, d in drops.items() if d >= mid]
        if not ok:
            missing.append(ev)
            continue
        p = min(ok, key=lambda q: drops[q])
        chosen.setdefault(p, []).append(ev)
        rows.append((ev, lo, hi, state.L.platforms[p][0], round(drops[p], 1), mid))
    return chosen, rows, missing


def lock_olympic(state, routes, chosen):
    """Add the chosen routes to the map as locked trails. Returns the routes that fail
    their built-in checks (those are left out)."""
    problems = []
    for p, events in chosen.items():
        pts, end = routes[p][:2]
        tid = state.new_tid()
        t = Trail(tid, pts, state.new_pids(len(pts)), ("platform", p), end, tuple(events))
        full, why = state.evaluate({tid: t})
        if full is None:
            problems.append((state.L.platforms[p][0], events, why))
            continue
        state.apply(full)
    return problems


def starting_map(state, rng, max_tries=40000, stall=2000):
    """Part 2, 6.6: from the locked Olympic courses, add trails until past 160 km.
    While it can, it keeps only trails that add no overlap or keep-out cells. After
    `stall` tries in a row without a clean trail it accepts any trail that passes its
    built-in rules: overlap is then left to the annealing's growing penalty (Part 2,
    5.1), as the plan intends for starting maps. Returns the number of tries."""
    tries, since_clean, clean_only = 0, 0, True
    while sum(p.length for p in state.prof.values()) < state.S.MIN_TOTAL_KM * 1000:
        tries += 1
        if tries > max_tries:
            km = sum(p.length for p in state.prof.values()) / 1000
            raise RuntimeError(f"starting map stalled at {km:.0f} km with {len(state.trails)} trails")
        ch = propose_new_trail(state, rng)
        full = state.evaluate(ch)[0] if ch is not None else None
        if full is None:
            since_clean += 1
        else:
            ov, ko = state.overlap, state.keepout()
            undo = state.apply(full)
            if clean_only and (state.overlap > ov or state.keepout() > ko):
                state.apply(undo)
                since_clean += 1
            else:
                since_clean = 0
        if since_clean >= stall:
            clean_only = False
    return tries


def reach_field(T, L, S):
    """Distance (m) from each cell to the nearest terminal along a route that descends
    at every 10 m step, no step steeper than A41's maximum, with the narrower corridor
    inside the property; inf where there is none. Used by propose_layout.py to see
    which ground each terminal can serve."""
    ok = T.inside_dist >= S.W_SEC / 2
    idx = -np.ones(T.z.shape, np.int64)
    idx[ok] = np.arange(ok.sum())
    rows, cols, wts = [], [], []
    for di, dj in NEIGHBOURS[:8]:
        sa = (slice(max(0, -di), T.ny - max(0, di)), slice(max(0, -dj), T.nx - max(0, dj)))
        sb = (slice(max(0, di), T.ny + min(0, di)), slice(max(0, dj), T.nx + min(0, dj)))
        a, b = idx[sa], idx[sb]
        d = T.h * np.hypot(di, dj)
        g = (T.z[sa] - T.z[sb]) / d
        m = (a >= 0) & (b >= 0) & (g > 0) & (g <= S.GRADE_MAX)
        rows.append(b[m]); cols.append(a[m]); wts.append(np.full(m.sum(), d))   # reversed
    n = int(ok.sum())
    G = coo_matrix((np.concatenate(wts), (np.concatenate(rows), np.concatenate(cols))), shape=(n, n)).tocsr()
    src = []
    for k in range(len(L.terminals)):
        x, y = L.terminal_xy(k)
        i, j = int(round((y - T.y0) / T.h)), int(round((x - T.x0) / T.h))
        for a in range(i - 2, i + 3):
            for b in range(j - 2, j + 3):
                if 0 <= a < T.ny and 0 <= b < T.nx and idx[a, b] >= 0:
                    src.append(idx[a, b])
    dist = dijkstra(G, directed=True, indices=src, min_only=True)
    out = np.full(T.z.shape, np.inf)
    out[ok] = dist
    return out
