"""A map under search: its trails, their measurements, and the coverage grid.

The coverage grid counts, for every cell, how many trails' overlap footprints cover it
(Profile.ov_cells). The overlap amount is sum over cells of max(count - 1, 0). It is
updated incrementally when a trail changes: only that trail's cells are touched
(models/resort/IMPLEMENTATION_PLAN.md, 4.4). tests/test_state.py checks that it always
equals a recount from scratch.

A change to the map is a dict {tid: Trail or None}; None removes the trail. apply()
makes the change and returns the change that undoes it.
"""
import numpy as np

from ..common.trail import Trail, measure


class MapState:
    def __init__(self, T, L, S):
        self.T, self.L, self.S = T, L, S
        self.trails = {}            # tid -> Trail
        self.prof = {}              # tid -> Profile
        self.cover = np.zeros(T.ny * T.nx, np.int16)
        self.overlap = 0            # cells counted more than once (sum of count - 1)
        self.next_tid = 0
        self.next_pid = 0
        self.router = None          # generate.Router, the coarse route grid

    # --- ids ----------------------------------------------------------------------
    def new_tid(self):
        self.next_tid += 1
        return self.next_tid - 1

    def new_pids(self, n):
        self.next_pid += n
        return np.arange(self.next_pid - n, self.next_pid)

    # --- anchors ------------------------------------------------------------------
    def anchor_xy(self, anchor, trails=None):
        trails = self.trails if trails is None else trails
        kind = anchor[0]
        if kind == "platform":
            return self.L.platform_xy(anchor[1])
        if kind == "terminal":
            return self.L.terminal_xy(anchor[1])
        t = trails[anchor[1]]
        return t.pts[t.index_of(anchor[2])]

    def resolve(self, trail, trails=None):
        """The trail with its first and last points put exactly on its anchors."""
        pts = trail.pts.copy()
        pts[0] = self.anchor_xy(trail.start, trails)
        pts[-1] = self.anchor_xy(trail.end, trails)
        return trail.with_pts(pts)

    def dependents(self, tid, trails=None):
        """Trails anchored to trail tid (they start or end on it)."""
        trails = self.trails if trails is None else trails
        return [u for u, t in trails.items()
                if (t.start[0] == "trail" and t.start[1] == tid) or (t.end[0] == "trail" and t.end[1] == tid)]

    def anchored_pids(self, tid, trails=None):
        trails = self.trails if trails is None else trails
        out = set()
        for t in trails.values():
            for a in (t.start, t.end):
                if a[0] == "trail" and a[1] == tid:
                    out.add(a[2])
        return out

    def measure(self, trail):
        end_t = trail.end[1] if trail.end[0] == "terminal" else None
        return measure(trail, self.T, self.S, end_t)

    # --- changes ------------------------------------------------------------------
    def _cover(self, cells, sign):
        if cells is None or len(cells) == 0:
            return
        c = self.cover[cells]
        if sign > 0:
            self.overlap += int(np.count_nonzero(c >= 1))
            self.cover[cells] = c + 1
        else:
            self.overlap -= int(np.count_nonzero(c >= 2))
            self.cover[cells] = c - 1

    def evaluate(self, change):
        """Resolve and measure a proposed change, including trails anchored to moved
        points. Returns (full change {tid: (Trail, Profile) or None}, reason) where
        reason is "" if every affected trail passes its built-in rules."""
        new = dict(self.trails)
        for tid, t in change.items():
            if t is None:
                new.pop(tid, None)
            else:
                new[tid] = t
        todo = [tid for tid, t in change.items() if t is not None]
        for tid in list(todo):
            if tid in self.trails:                 # moved points carry their dependents
                for u in self.dependents(tid, new):
                    if u not in todo:
                        todo.append(u)
        out = {tid: None for tid, t in change.items() if t is None}
        for tid in todo:
            t = self.resolve(new[tid], new)
            old = self.trails.get(tid)
            if old is not None and old.pts.shape == t.pts.shape and np.array_equal(old.pts, t.pts):
                p = self.prof[tid]                 # same geometry (e.g. a point inserted on a segment
            else:                                  # is a new shape array, so it is re-measured)
                p = self.measure(t)
                if not p.ok:
                    return None, f"trail {tid}: {p.why}"
            out[tid] = (t, p)
        return out, ""

    def apply(self, full):
        """Apply an evaluated change; return the evaluated change that undoes it."""
        undo = {}
        for tid, v in full.items():
            if tid in self.trails:
                undo[tid] = (self.trails[tid], self.prof[tid])
                self._cover(self.prof[tid].ov_cells, -1)
                del self.trails[tid], self.prof[tid]
            else:
                undo[tid] = None
            if v is not None:
                self.trails[tid], self.prof[tid] = v
                self._cover(v[1].ov_cells, +1)
        return undo

    def snapshot(self):
        return dict(self.trails), dict(self.prof)

    def restore(self, snap):
        self.trails, self.prof = dict(snap[0]), dict(snap[1])
        self.recount()

    def recount(self):
        self.cover[:] = 0
        self.overlap = 0
        for p in self.prof.values():
            self._cover(p.ov_cells, +1)

    def keepout(self):
        return sum(p.keepout for p in self.prof.values())

    def n_points(self):
        return sum(len(t.pts) for t in self.trails.values())
