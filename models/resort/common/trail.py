"""A trail: a chain of guide points, and everything measured from it.

Representation (docs/plan/2_optimization.md, Section 3):
- `pts`: guide points (x, y) in local metres, joined by straight segments; `pids`:
  a stable id for each point, so another trail can be anchored to it.
- `start`: ("platform", k) for a trail that starts at platform k, or
  ("trail", tid, pid) for a branch that starts at point pid of trail tid.
- `end`: ("terminal", k) for a trail that ends at terminal k (the base or a lift
  bottom), or ("trail", tid, pid) for one that ends on another trail.
The first and last guide points always sit exactly on their anchors (resolve()).

Corridor width (A64 to A66, A70): W_MAIN for a trail that starts at a platform,
W_SEC for one that starts on another trail.

Trails and their measurements are never changed in place: a move makes new objects.
That makes undoing a move and keeping the best map cheap.
"""
from dataclasses import dataclass, field

import numpy as np

COLORS = ("green", "blue", "black")


@dataclass(frozen=True)
class Trail:
    tid: int
    pts: np.ndarray
    pids: np.ndarray
    start: tuple
    end: tuple
    olympic: tuple = ()          # events whose course is the top of this trail (locked)

    @property
    def is_branch(self):
        return self.start[0] == "trail"

    @property
    def locked(self):
        return bool(self.olympic)

    def width(self, S):
        return S.W_SEC if self.is_branch else S.W_MAIN

    def with_pts(self, pts, pids=None, start=None, end=None):
        return Trail(self.tid, np.asarray(pts, float), self.pids if pids is None else np.asarray(pids),
                     self.start if start is None else start, self.end if end is None else end,
                     self.olympic)

    def index_of(self, pid):
        return int(np.flatnonzero(self.pids == pid)[0])


@dataclass(frozen=True)
class Profile:
    """What the objective needs from one trail. `ok` is False if the trail breaks a
    built-in rule; `why` says which."""
    ok: bool
    why: str = ""
    length: float = 0.0          # 3-D length along the ground (m)
    plan_length: float = 0.0     # map-view length (m)
    drop: float = 0.0            # elevation of first minus last point (m)
    max_grade: float = 0.0       # steepest window grade (rise / run), A29 + A40
    color: str = ""
    in_band: float = 0.0         # C_i of Q5: share of window grades in the color's band
    cells: np.ndarray = field(default=None, repr=False)        # footprint (flat cell indices)
    ov_cells: np.ndarray = field(default=None, repr=False)     # footprint minus junction areas (A71)
    keepout: int = 0             # footprint cells inside another terminal's keep-out zone
    vertex_s: np.ndarray = field(default=None, repr=False)     # plan distance of each guide point


def color_of(g, S):
    """A29: green below 25 %, blue 25 to 40 %, black 40 % and over."""
    return "green" if g < S.GREEN_MAX else ("blue" if g < S.BLUE_MAX else "black")


def band(color, S):
    return {"green": (S.GRADE_MIN, S.GREEN_MAX), "blue": (S.GREEN_MAX, S.BLUE_MAX),
            "black": (S.BLUE_MAX, S.GRADE_MAX)}[color]


def resample(pts, ds):
    """Points every ~ds metres along the polyline (exact ends). Returns s, x, y."""
    seg = np.hypot(*np.diff(pts, axis=0).T)
    cum = np.r_[0.0, np.cumsum(seg)]
    n = max(1, int(np.ceil(cum[-1] / ds)))
    s = np.linspace(0.0, cum[-1], n + 1)
    return s, np.interp(s, cum, pts[:, 0]), np.interp(s, cum, pts[:, 1]), cum


def window_grades(s, z, window):
    """A40: mean grade over each window of `window` metres of trail (rise / run, plan
    distance), for every window that fits; the whole trail if it is shorter."""
    step = s[1] - s[0] if len(s) > 1 else window
    w = int(round(window / step))
    if w >= len(s) - 1 or w < 1:
        return np.array([(z[0] - z[-1]) / max(s[-1], 1e-9)])
    return (z[:-w] - z[w:]) / (s[w:] - s[:-w])


def max_net_turn(pts, stretch):
    """Largest net change of direction (rad) within any stretch of `stretch` metres
    (A43). Direction changes only at guide points, so this is the largest |sum of
    signed turns| over runs of consecutive guide points spanning at most `stretch`."""
    d = np.diff(pts, axis=0)
    hd = np.arctan2(d[:, 1], d[:, 0])
    turn = np.angle(np.exp(1j * np.diff(hd)))            # signed turn at interior points
    if len(turn) == 0:
        return 0.0
    seg = np.hypot(d[:, 0], d[:, 1])
    pos = np.cumsum(seg)[:-1]                           # plan distance of interior points
    best = 0.0
    for a in range(len(turn)):
        tot = 0.0
        for b in range(a, len(turn)):
            if pos[b] - pos[a] > stretch:
                break
            tot += turn[b]
            best = max(best, abs(tot))
    return best


_DISKS = {}


def _disk(r_cells):
    key = round(r_cells, 3)
    if key not in _DISKS:
        n = int(np.ceil(r_cells))
        di, dj = np.mgrid[-n:n + 1, -n:n + 1]
        keep = di ** 2 + dj ** 2 <= r_cells ** 2
        _DISKS[key] = (di[keep], dj[keep])
    return _DISKS[key]


def footprint(T, pts, w):
    """Flat indices of every cell whose centre is within w / 2 of the centre line
    (Part 2, Section 8.3). The centre line is sampled every half cell, and each sample
    stamps a disk of radius w / 2."""
    s, x, y, _ = resample(pts, T.h / 2)
    ci = np.rint((y - T.y0) / T.h).astype(int)
    cj = np.rint((x - T.x0) / T.h).astype(int)
    di, dj = _disk(w / 2 / T.h)
    I = (ci[:, None] + di[None, :]).ravel()
    J = (cj[:, None] + dj[None, :]).ravel()
    ok = (I >= 0) & (J >= 0) & (I < T.ny) & (J < T.nx)
    return np.unique(I[ok] * T.nx + J[ok])


def measure(trail, T, S, end_terminal=None):
    """Measure one trail whose end points are already resolved. Checks the built-in
    rules: inside the property (corridor), skiable grade (A41), turn limit (A43),
    minimum length (A44)."""
    pts = trail.pts
    w = trail.width(S)
    if len(pts) < 2 or np.any(np.hypot(*np.diff(pts, axis=0).T) < 1e-6):
        return Profile(False, "degenerate")
    s, x, y, cum = resample(pts, S.SAMPLE_M)
    if cum[-1] < S.MIN_TRAIL_M:
        return Profile(False, "too short")
    if np.any(T.edge_dist(x, y) < w / 2):
        return Profile(False, "outside property")
    if max_net_turn(pts, S.TURN_STRETCH_M) > 2 * S.TURN_STRETCH_M / w + 1e-9:
        return Profile(False, "turn too sharp")
    z = T.elev(x, y)
    g = window_grades(s, z, S.GRADE_WINDOW_M)
    if g.min() < S.GRADE_MIN or g.max() > S.GRADE_MAX:
        return Profile(False, "grade out of range")
    gmax = float(g.max())
    color = color_of(gmax, S)
    a, b = band(color, S)
    in_band = float(np.mean((g >= a) & (g <= b) if color == "black" else (g >= a) & (g < b)))
    length = float(np.sum(np.hypot(np.diff(s), np.diff(z))))
    cells = footprint(T, pts, w)
    # A71: the overlap check leaves out cells within JUNCTION_R of the two end points,
    # where trails necessarily meet (platforms, terminals, junctions).
    cx, cy = T.cell_xy(cells)
    r = S.JUNCTION_R
    near = ((cx - pts[0, 0]) ** 2 + (cy - pts[0, 1]) ** 2 <= r * r) | \
           ((cx - pts[-1, 0]) ** 2 + (cy - pts[-1, 1]) ** 2 <= r * r)
    ko = T.keepout.ravel()[cells]
    own = -1 if end_terminal is None else end_terminal + 1
    keepout = int(np.sum((ko > 0) & (ko != own)))
    return Profile(True, "", length, float(cum[-1]), float(z[0] - z[-1]), gmax, color, in_band,
                   cells, cells[~near], keepout, cum)
