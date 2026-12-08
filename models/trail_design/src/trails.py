"""Trail tracing and measurement.

Tracing (how a candidate trail is laid out)
-------------------------------------------
A trail is grown downhill one plan-view step (STEP_M) at a time. At each step
we test N_HEADINGS headings within +-MAX_TURN_DEG of the current heading and
compute the grade each would produce, g = (z_here - z_next) / STEP_M.
  * target-grade trails pick the heading whose grade is closest to a target
    (e.g. 0.18 for a green). This is how real trail designers traverse a
    steep face to keep a run easy (cat-tracks, switchbacks).
  * fall-line trails (target None) pick the steepest heading.
Headings that leave the property, climb, are flatter than MIN_SKIABLE or
steeper than MAX_SKIABLE are rejected. If every heading is rejected we allow
one switchback (reverse direction) and otherwise stop.

Measurement (numerical integration)
-----------------------------------
The traced polyline is resampled every ds = INTEGRATION_DS_M metres of plan
distance, elevation is read off the DEM by bilinear interpolation, and

    L = integral sqrt(1 + (dz/ds)^2) ds  ~=  sum_k sqrt(dx_k^2 + dy_k^2 + dz_k^2)

which is the composite (chord) rule for arc length of the 3-D curve. It
converges as ds -> 0; see tests/test_length.py for a check against a curve
whose length is known exactly.
"""
from dataclasses import dataclass, field

import numpy as np

from . import config as C


@dataclass(eq=False)
class Trail:
    xy: np.ndarray                 # (n, 2) plan-view polyline, metres
    start_id: int                  # which start node (lift top) it leaves
    target: float | None           # target grade used to trace it
    # filled by measure()
    s: np.ndarray = field(default=None, repr=False)   # plan distance samples
    z: np.ndarray = field(default=None, repr=False)
    length_m: float = 0.0          # 3-D length (numerical integral)
    plan_m: float = 0.0
    drop_m: float = 0.0
    # filled by grading.grade()
    max_grade: float = 0.0
    difficulty: float = 0.0
    rating: str = ""
    # design choices (expand_options)
    width_m: float = 40.0
    groomed: bool = True
    trace_id: int = -1             # which traced centreline this option uses


def trace(terrain, x0, y0, heading0, target, max_steps=1500, rng=None):
    h = C.STEP_M
    offsets = np.radians(np.linspace(-C.MAX_TURN_DEG, C.MAX_TURN_DEG, C.N_HEADINGS))
    pts = [(x0, y0)]
    x, y, th = x0, y0, heading0
    z = terrain.elev(x, y)
    last_switch = -999
    for k in range(max_steps):
        for attempt in (0, 1):
            cand = th + offsets + (np.pi if attempt else 0.0)
            nx, ny = x + h * np.sin(cand), y + h * np.cos(cand)  # heading = bearing
            nz = terrain.elev(nx, ny)
            g = (z - nz) / h
            ok = terrain.inside(nx, ny) & (g >= C.MIN_SKIABLE) & (g <= C.MAX_SKIABLE)
            if ok.any() or attempt or k - last_switch < 10:
                break
        if not ok.any():
            break
        if attempt:
            last_switch = k
        if target is None:
            score = -g
        else:
            score = np.abs(g - target) + 0.02 * np.abs(offsets)  # mild straightness pref
        score = np.where(ok, score, np.inf)
        b = int(np.argmin(score))
        x, y, z, th = nx[b], ny[b], nz[b], cand[b]
        pts.append((x, y))
    return np.array(pts)


def measure(terrain, trail, ds=None):
    """Arc length by numerical integration over a resampled polyline."""
    ds = ds or C.INTEGRATION_DS_M
    xy = trail.xy
    seg = np.hypot(*np.diff(xy, axis=0).T)
    s_knots = np.r_[0, np.cumsum(seg)]
    plan = s_knots[-1]
    n = max(int(np.ceil(plan / ds)), 1)
    s = np.linspace(0, plan, n + 1)
    x = np.interp(s, s_knots, xy[:, 0])
    y = np.interp(s, s_knots, xy[:, 1])
    z = terrain.elev(x, y)
    trail.s, trail.z = s, z
    trail.plan_m = plan
    trail.length_m = float(np.sum(np.sqrt(np.diff(x) ** 2 + np.diff(y) ** 2 + np.diff(z) ** 2)))
    trail.drop_m = float(z[0] - z.min())
    trail.xy_fine = np.c_[x, y]
    return trail


def start_nodes(terrain, spacing_m=450.0, min_quantile=0.35):
    """Candidate lift-top / trail-head locations: a lattice over the upper
    part of the property. Each is a place a lift could unload skiers."""
    zin = terrain.z[terrain.mask]
    zmin = np.quantile(zin, min_quantile)
    step = int(spacing_m / terrain.h)
    nodes = []
    for i in range(0, terrain.z.shape[0], step):
        for j in range(0, terrain.z.shape[1], step):
            if terrain.mask[i, j] and terrain.z[i, j] >= zmin:
                nodes.append((terrain.x[j], terrain.y[i]))
    return np.array(nodes)


def expand_options(pool):
    """Offer every traced trail in each width x grooming combination.

    The options of one trace share its centreline, so their footprints
    overlap completely; the overlap rule (search.py) therefore lets a design
    hold at most one option per trace.
    """
    from dataclasses import replace
    from .grading import finish_grade
    out = []
    for tid, t in enumerate(pool):
        for w in C.WIDTH_OPTIONS_M:
            for g in C.GROOM_OPTIONS:
                v = replace(t, width_m=w, groomed=g, trace_id=tid)
                for attr in ("xy_fine", "turn", "rough", "base_difficulty"):
                    setattr(v, attr, getattr(t, attr))
                out.append(finish_grade(v))
    return out


def build_pool(terrain, rng):
    """Trace every (start node, target grade, initial heading) combination."""
    nodes = start_nodes(terrain)
    pool = []
    for sid, (x0, y0) in enumerate(nodes):
        fall = np.radians(terrain.nearest(terrain.aspect, x0, y0))
        for target in C.TARGET_GRADES:
            heads = [fall] if target is None else [fall - np.pi / 3, fall + np.pi / 3]
            for th in heads:
                xy = trace(terrain, x0, y0, th, target, rng=rng)
                if len(xy) < 3:
                    continue
                t = measure(terrain, Trail(xy=xy, start_id=sid, target=target))
                if t.length_m >= C.MIN_TRAIL_LEN_M:
                    pool.append(t)
    return nodes, pool
