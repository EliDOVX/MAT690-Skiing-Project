"""The grid, the route generator, and the map being optimized.

Everything uses one grid: the terrain's square cells (GRID_M, 30 m in development
runs). A trail is a path through those cells (common/trail.py).

Routes (Grid.route). A downhill route is a shortest path on the grid graph:
- nodes: cells whose distance to the property edge is at least W_MAIN / 2, so any
  corridor drawn around them stays inside the property;
- edges: from each node to its 16 neighbours (directions every 22.5 degrees), kept
  only if they go down at a grade between GRADE_MIN and GRADE_MAX (A41);
- cost of an edge: length x (1 + K d), where d is how far the edge's grade lies
  outside the band of the color the trail is drawn for (A29's band, narrowed by
  band_margin on each side; 0 inside it) and K = grade_cost. So the route keeps to
  ground of its color where it can, and is otherwise the shortest. A trail is drawn
  for a color; a different color gives a different trail between the same places.

No overlap and keep-out (hard rules, checked while routing):
- A trail's "core" is its path (the grid cells its route passes through) minus the parts
  within JUNCTION_R (A71) of its own two ends and of every platform and terminal,
  where trails must meet.
- Two trails' cores must stay at least (w_a + w_b) / 2 apart, so their corridors
  (A64 to A66) don't overlap. A new route may not enter a cell closer than that to
  any existing core, except within JUNCTION_R of its own start or of a platform or
  terminal.
- No route enters the keep-out zone (KEEPOUT_R, A53) of a terminal, except a short
  straight connector into the terminal it ends at.

Ends of a route: a trail ends at a terminal through a straight connector (falling at
least GRADE_MIN) from a node
in the ring KEEPOUT_R to JUNCTION_R around it, or on another trail through a straight
connector from a node within JUNCTION_R of one of that trail's cells to that cell.
"""
import numpy as np
from scipy import ndimage as ndi
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra

from ..common.trail import Trail, band, color_of, measure

NEIGHBOURS = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1),
              (-2, -1), (-2, 1), (-1, -2), (-1, 2), (1, -2), (1, 2), (2, -1), (2, 1)]


def disk_offsets(r, h):
    n = int(np.ceil(r / h))
    di, dj = np.mgrid[-n:n + 1, -n:n + 1]
    keep = (di * h) ** 2 + (dj * h) ** 2 <= r * r
    return di[keep], dj[keep]


class Grid:
    """The terrain grid as a graph, built once."""

    def __init__(self, T, L, S):
        self.T, self.L, self.S = T, L, S
        self.K = S.MOVES["grade_cost"]
        self._csr = {}
        h, ny, nx = T.h, T.ny, T.nx
        ok = T.inside_dist >= S.W_MAIN / 2
        self.node = -np.ones(ny * nx, np.int64)          # node index of each cell, or -1
        self.cell = np.flatnonzero(ok.ravel())            # cell of each node
        self.node[self.cell] = np.arange(len(self.cell))
        self.n = len(self.cell)
        idx = self.node.reshape(ny, nx)
        a_l, b_l, d_l, g_l = [], [], [], []
        for di, dj in NEIGHBOURS:
            sa = (slice(max(0, -di), ny - max(0, di)), slice(max(0, -dj), nx - max(0, dj)))
            sb = (slice(max(0, di), ny + min(0, di)), slice(max(0, dj), nx + min(0, dj)))
            a, b = idx[sa], idx[sb]
            d = h * np.hypot(di, dj)
            g = (T.z[sa] - T.z[sb]) / d
            m = (a >= 0) & (b >= 0) & (g >= S.GRADE_MIN) & (g <= S.GRADE_MAX)
            a_l.append(a[m]); b_l.append(b[m]); d_l.append(np.full(m.sum(), d)); g_l.append(g[m])
        self.ea, self.eb = np.concatenate(a_l), np.concatenate(b_l)
        self.ed, self.eg = np.concatenate(d_l), np.concatenate(g_l)
        self.x, self.y = T.cell_xy(self.cell)
        # fixed zones
        self.junction = self.disks([L.platform_xy(p) for p in range(len(L.platforms))]
                                   + [L.terminal_xy(k) for k in range(len(L.terminals))],
                                   S.JUNCTION_R)
        self.keepout = self.disks([L.terminal_xy(k) for k in range(len(L.terminals))], S.KEEPOUT_R)
        self.platform_node = [self.nearest_node(*L.platform_xy(p)) for p in range(len(L.platforms))]
        self.terminal_goal = []
        for k in range(len(L.terminals)):
            tx, ty = L.terminal_xy(k)
            d = np.hypot(self.x - tx, self.y - ty)
            self.terminal_goal.append(np.flatnonzero((d > S.KEEPOUT_R) & (d <= S.JUNCTION_R)))

    def nearest_node(self, x, y):
        return int(np.argmin((self.x - x) ** 2 + (self.y - y) ** 2))

    def xy_cell(self, x, y):
        i = int(round((y - self.T.y0) / self.T.h))
        j = int(round((x - self.T.x0) / self.T.h))
        return i * self.T.nx + j

    def disks(self, centres, r):
        """Boolean grid (flat) of cells within r of any centre."""
        T = self.T
        out = np.zeros(T.ny * T.nx, bool)
        di, dj = disk_offsets(r, T.h)
        for x, y in centres:
            c = self.xy_cell(x, y)
            i, j = divmod(c, T.nx)
            I, J = i + di, j + dj
            m = (I >= 0) & (J >= 0) & (I < T.ny) & (J < T.nx)
            out[I[m] * T.nx + J[m]] = True
        return out

    def route(self, src, target, blocked):
        """Shortest-route tree from node src, aimed at grade `target`, avoiding nodes
        marked in `blocked` (per node). Returns (dist, pred)."""
        key = round(float(target), 6)
        if key not in self._csr:   # one weighted graph per target grade, built once
            # distance of the edge's grade from the target color's band, narrowed by
            # a margin on each side so 100 m window grades stay inside the band
            lo, hi = band(color_of(target, self.S), self.S)
            mg = self.S.MOVES["band_margin"]
            off = np.maximum(0, (lo + mg) - self.eg) + np.maximum(0, self.eg - (hi - mg))
            w = self.ed * (1 + self.K * off)
            self._csr[key] = csr_matrix((w, (self.ea, self.eb)), shape=(self.n, self.n))
        G = self._csr[key].copy()
        blocked = blocked.copy()
        blocked[src] = False
        G.data[blocked[G.indices]] = np.inf      # no edge may enter a blocked node
        return dijkstra(G, directed=True, indices=src, return_predecessors=True)

    @staticmethod
    def path(pred, goal):
        out = [int(goal)]
        while pred[out[-1]] >= 0:
            out.append(int(pred[out[-1]]))
        return out[::-1]


def line_cells(T, pts):
    """Cells the polyline passes through (sampled every half cell)."""
    seg = np.hypot(*np.diff(pts, axis=0).T)
    cum = np.r_[0.0, np.cumsum(seg)]
    s = np.linspace(0, cum[-1], max(2, int(np.ceil(cum[-1] / (T.h / 2))) + 1))
    x, y = np.interp(s, cum, pts[:, 0]), np.interp(s, cum, pts[:, 1])
    i = np.rint((y - T.y0) / T.h).astype(int)
    j = np.rint((x - T.x0) / T.h).astype(int)
    return np.unique(i * T.nx + j)


class Network:
    """The current map: trails, their measurements, and the grids used by the
    no-overlap test. Changed only through add() and remove()."""

    def __init__(self, grid):
        self.G, self.T, self.L, self.S = grid, grid.T, grid.L, grid.S
        size = self.T.ny * self.T.nx
        self.trails, self.prof, self.core = {}, {}, {}
        self.core_main = np.zeros(size, np.int32)   # cores of trails of width W_MAIN
        self.core_sec = np.zeros(size, np.int32)    # cores of trails of width W_SEC
        self.on_cell = {}                           # path cell -> set of trail ids
        # near[w][c] = number of trail cores closer to cell c than a new trail of width
        # w may come: (w + w_other)/2. Updated on add/remove, so routing needs no
        # distance transform. The strict check uses dist_fields() instead, independently.
        self.near = {w: np.zeros(size, np.int32) for w in (self.S.W_MAIN, self.S.W_SEC)}
        self.near_cells = {}                        # trail id -> {w: cells counted}
        self.next_tid = 0
        self._dist = None
        # Counts changes to the map; results computed from the whole map (effective
        # colors, totals) are kept until it changes (objective/access.py, `memo`).
        self.version = 0

    # --- bookkeeping ----------------------------------------------------------------
    def new_tid(self):
        self.next_tid += 1
        return self.next_tid - 1

    def core_of(self, trail):
        """The trail's path cells (the nodes the router checked), minus the cells within
        JUNCTION_R of its own two ends and of every platform and terminal."""
        G = self.G
        c = np.asarray(trail.cells)
        ends = G.disks([trail.pts[0], trail.pts[-1]], self.S.JUNCTION_R)
        return c[~ends[c] & ~G.junction[c]]

    def add(self, trail, prof=None):
        prof = prof or measure(trail.pts, trail.width(self.S), self.T, self.S)
        assert prof.ok, prof.why
        self.trails[trail.tid] = trail
        self.prof[trail.tid] = prof
        core = self.core_of(trail)
        self.core[trail.tid] = core
        (self.core_sec if trail.is_branch else self.core_main)[core] += 1
        wt = trail.width(self.S)
        self.near_cells[trail.tid] = {w: self.dilate(core, (w + wt) / 2) for w in self.near}
        for w, cells in self.near_cells[trail.tid].items():
            self.near[w][cells] += 1
        for c in trail.cells:
            self.on_cell.setdefault(int(c), set()).add(trail.tid)
        self._dist = None
        self.version += 1

    def remove(self, tid):
        t, p = self.trails.pop(tid), self.prof.pop(tid)
        (self.core_sec if t.is_branch else self.core_main)[self.core.pop(tid)] -= 1
        for w, cells in self.near_cells.pop(tid).items():
            self.near[w][cells] -= 1
        for c in t.cells:
            self.on_cell[int(c)].discard(tid)
        self._dist = None
        self.version += 1
        return t, p

    def dependents(self, tid):
        return [u for u, t in self.trails.items()
                if (t.start[0] == "trail" and t.start[1] == tid)
                or (t.end[0] == "trail" and t.end[1] == tid)]

    def free(self):
        """Trails that may be rerouted: not Olympic, nothing anchored on them. Of these,
        the ones not marked `keep` (lift returns) may also be removed."""
        anchored = {a[1] for t in self.trails.values() for a in (t.start, t.end) if a[0] == "trail"}
        return [tid for tid, t in self.trails.items() if not t.locked and tid not in anchored]

    def snapshot(self):
        return dict(self.trails), dict(self.prof), self.next_tid

    def restore(self, snap):
        trails, prof, nt = snap
        for tid in list(self.trails):
            self.remove(tid)
        for tid in sorted(trails):
            self.add(trails[tid], prof[tid])
        self.next_tid = nt

    def total_m(self):
        return sum(p.length for p in self.prof.values())

    # --- the no-overlap test ----------------------------------------------------------
    def dilate(self, core, r):
        """Cells whose centres are closer than r (m) to a centre of a core cell."""
        T = self.T
        n = int(np.ceil(r / T.h))
        di, dj = np.mgrid[-n:n + 1, -n:n + 1]
        keep = (di * T.h) ** 2 + (dj * T.h) ** 2 < r * r
        i, j = np.divmod(np.asarray(core, np.int64), T.nx)
        I = (i[:, None] + di[keep][None, :]).ravel()
        J = (j[:, None] + dj[keep][None, :]).ravel()
        m = (I >= 0) & (J >= 0) & (I < T.ny) & (J < T.nx)
        return np.unique(I[m] * T.nx + J[m])

    def dist_fields(self):
        """Distance (m) from every cell to the nearest main core and branch core."""
        if self._dist is None:
            ny, nx, h = self.T.ny, self.T.nx, self.T.h
            out = []
            for g in (self.core_main, self.core_sec):
                if g.any():
                    out.append(ndi.distance_transform_edt(g.reshape(ny, nx) == 0).ravel() * h)
                else:
                    out.append(np.full(ny * nx, np.inf))
            self._dist = tuple(out)
        return self._dist

    def blocked(self, w, start_xy):
        """Per node: True where a trail of width w starting at start_xy may not go."""
        S, G = self.S, self.G
        c = G.cell
        corr = self.near[w][c] > 0
        corr &= ~G.junction[c]
        corr &= ~G.disks([start_xy], S.JUNCTION_R)[c]
        return corr | G.keepout[c]

    def in_keepout(self, trail):
        """True if the trail's centre line enters a terminal's keep-out zone other than
        at the terminal it ends at."""
        own = trail.end[1] if trail.end[0] == "terminal" else None
        c = line_cells(self.T, trail.pts)
        for k in range(len(self.L.terminals)):
            if k == own:
                continue
            tx, ty = self.L.terminal_xy(k)
            cx, cy = self.T.cell_xy(c)
            if np.any(np.hypot(cx - tx, cy - ty) <= self.S.KEEPOUT_R):
                return True
        return False
