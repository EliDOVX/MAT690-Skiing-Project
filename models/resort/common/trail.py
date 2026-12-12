"""A trail: a path through the cells of the grid, and everything measured from it.

Representation (simplified version, models/resort/IMPLEMENTATION_PLAN.md, Section 9):
- `cells`: the grid cells the trail passes through, top to bottom (flat indices into
  the terrain grid).
- `pts`: the (x, y) centre of each cell, plus, where there is one, a short straight
  "connector" end point: the terminal, or the cell of the trail it joins.
- `start`: ("platform", k), or ("trail", tid, cell) for a branch leaving trail tid at
  that cell (the branch's first cell).
- `end`: ("terminal", k), or ("trail", tid, cell) for a trail joining trail tid there.

Corridor width (A64 to A66, A70): W_MAIN for a trail that starts at a platform,
W_SEC for one that starts on another trail.

Trails and their measurements are never changed in place: a move makes new objects.
"""
from dataclasses import dataclass, field

import numpy as np

COLORS = ("green", "blue", "black")


@dataclass(frozen=True)
class Trail:
    tid: int
    pts: np.ndarray
    cells: np.ndarray
    start: tuple
    end: tuple
    target: float = 0.0          # grade the route was drawn for (rise / run)
    olympic: tuple = ()          # events whose course is the top of this trail (locked)
    keep: bool = False           # a lift's way back down: may be rerouted, not removed

    @property
    def is_branch(self):
        return self.start[0] == "trail"

    @property
    def locked(self):
        return bool(self.olympic)

    def width(self, S):
        return S.W_SEC if self.is_branch else S.W_MAIN

    def index_of(self, cell):
        """Position of `cell` in the path. The lookup table is built on first use and
        kept (the trail never changes)."""
        idx = self.__dict__.get("_index")
        if idx is None:
            idx = {int(c): i for i, c in enumerate(self.cells)}
            object.__setattr__(self, "_index", idx)
        return idx[int(cell)]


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
    vertex_s: np.ndarray = field(default=None, repr=False)   # plan distance of each point
    # A40 grade windows, for A60's route trails: start and end plan distance (m) of
    # each window and its grade. A skier on part of the trail skis the windows that
    # overlap that part.
    win_s0: np.ndarray = field(default=None, repr=False)
    win_s1: np.ndarray = field(default=None, repr=False)
    win_g: np.ndarray = field(default=None, repr=False)


def color_of(g, S):
    """A29: green below 25 %, blue 25 to 40 %, black 40 % and over."""
    return "green" if g < S.GREEN_MAX else ("blue" if g < S.BLUE_MAX else "black")


def band(color, S):
    return {"green": (S.GRADE_MIN, S.GREEN_MAX), "blue": (S.GREEN_MAX, S.BLUE_MAX),
            "black": (S.BLUE_MAX, S.GRADE_MAX)}[color]


def resample(pts, ds):
    """Points every ~ds metres along the polyline (exact ends). Returns s, x, y, cum."""
    seg = np.hypot(*np.diff(pts, axis=0).T)
    cum = np.r_[0.0, np.cumsum(seg)]
    n = max(1, int(np.ceil(cum[-1] / ds)))
    s = np.linspace(0.0, cum[-1], n + 1)
    return s, np.interp(s, cum, pts[:, 0]), np.interp(s, cum, pts[:, 1]), cum


def max_net_turn(pts, stretch):
    """Largest net change of direction (rad) within any stretch of `stretch` metres
    (A43): the largest |sum of signed turns| over runs of consecutive points that span
    at most `stretch`."""
    d = np.diff(pts, axis=0)
    hd = np.arctan2(d[:, 1], d[:, 0])
    turn = np.angle(np.exp(1j * np.diff(hd)))
    if len(turn) == 0:
        return 0.0
    pos = np.cumsum(np.hypot(d[:, 0], d[:, 1]))[:-1]
    best = 0.0
    for a in range(len(turn)):
        tot = 0.0
        for b in range(a, len(turn)):
            if pos[b] - pos[a] > stretch:
                break
            tot += turn[b]
            best = max(best, abs(tot))
    return best


def window_spans(s, window):
    """Start and end plan distance of each A40 window that vertex_window_grades
    measures, in the same order."""
    if s[-1] <= window:
        return np.array([0.0]), np.array([float(s[-1])])
    j = np.searchsorted(s, s + window - 1e-9)
    i = np.flatnonzero(j < len(s))
    return s[i], s[j[i]]


def vertex_window_grades(s, z, window):
    """A40 on a grid path: for each point, the mean grade from it to the first point at
    least `window` metres further along (rise / run, plan distance); the whole trail if
    it is shorter. Elevations are the path's own points, so the grade is what the grid
    sees: detail smaller than a cell is not represented."""
    if s[-1] <= window:
        return np.array([(z[0] - z[-1]) / max(s[-1], 1e-9)])
    j = np.searchsorted(s, s + window - 1e-9)
    i = np.flatnonzero(j < len(s))
    j = j[i]
    return (z[i] - z[j]) / (s[j] - s[i])


def measure(pts, w, T, S):
    """Measure one trail and check the built-in rules: corridor inside the property,
    skiable grade (A41), turn limit (A43), minimum length (A44). Grades are read
    between the trail's own points (grid cell centres, and the end point)."""
    pts = np.asarray(pts, float)
    if len(pts) < 2 or np.any(np.hypot(*np.diff(pts, axis=0).T) < 1e-6):
        return Profile(False, "degenerate")
    _, x, y, cum = resample(pts, T.h)
    if cum[-1] < S.MIN_TRAIL_M:
        return Profile(False, "too short")
    if np.any(T.edge_dist(x, y) < w / 2 - 1e-6):
        return Profile(False, "outside property")
    if max_net_turn(pts, S.TURN_STRETCH_M) > S.TURN_STRETCH_M / (S.TURN_R_FRAC * w) + 1e-9:
        return Profile(False, "turn too sharp")
    s = cum
    z = T.elev(pts[:, 0], pts[:, 1])
    seg = (z[:-1] - z[1:]) / np.diff(s)
    if seg.min() < S.GRADE_MIN or seg.max() > S.GRADE_MAX:
        return Profile(False, "grade out of range")
    g = vertex_window_grades(s, z, S.GRADE_WINDOW_M)
    if g.min() < S.GRADE_MIN or g.max() > S.GRADE_MAX:
        return Profile(False, "grade out of range")
    gmax = float(g.max())
    color = color_of(gmax, S)
    a, b = band(color, S)
    in_band = float(np.mean((g >= a) & (g <= b) if color == "black" else (g >= a) & (g < b)))
    length = float(np.sum(np.hypot(np.diff(s), np.diff(z))))
    s0, s1 = window_spans(s, S.GRADE_WINDOW_M)
    return Profile(True, "", length, float(cum[-1]), float(z[0] - z[-1]), gmax, color,
                   in_band, cum, s0, s1, g)
