"""Phase 1: the resort layout (base, lifts, valid area) as a hand-placed hub-and-spoke design.

Run from the repo root, after models/development_area/slope_by_height.py and run.py:
    python models/layout/design.py          # a few seconds
The design is in two human-readable files (each row has its reason):
    models/layout/design/points.csv   named points (x, y in metres on the A37 grid) and their kind
    models/layout/design/lifts.csv    lifts as (bottom point, top point)
This script does not choose anything; it TESTS the design and measures what it serves:
 1. Points are snapped to the nearest cell of the valid area (base-area points: of the base patch).
 2. Ways down per level (A74, A76): a path of 16-neighbour steps through the valid area, each step
    lower, with step grade at most 0.25 (green), 0.40 (blue) or 0.80 (black).
 3. Connected network (A77): the easiest level needed to reach each point from the base (riding
    lifts, skiing ways down from the base or a lift top) and to get back (skiing to the base or a
    lift bottom, riding up). A lift's level is the easiest level that can reach it, ride it and get
    back.
 4. What a lift serves at level L (A82): cells on a level-L way down from its top that ends at the
    base or at a lift bottom that leads back (runs that end in the network), for lifts usable at L.
    Terrain level of a cell (A76): grade x cos(30 deg): green < 0.25, blue 0.25-0.40, black 0.40-0.80.
 5. Checks: connected; no crossing; spacing (A81); lift length and rise (A73); fall-line angle (reported
    only); every top in the mountain zone except the beginner lift (A78, A80); Olympic drop (A55).
 6. Writes the hand-off files for phase 2 and results (CSV) and the cache for plots.py.
"""
import argparse
import csv
import shutil
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import ndimage as ndi
from scipy import sparse
from scipy.sparse.csgraph import breadth_first_order

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "models" / "development_area"))
import terrain  # noqa: E402

LEVELS = ("green", "blue", "black", "none")   # index 3 means "no way at any level"
NONE = 3
G_MAX = (0.25, 0.40, 0.80)   # steepest step on a way down, by level (A74)
ZONE_M = 50.0                # a way down reaches a point if it ends within this distance (A74)
M2_PER_ACRE = 4046.86

ap = argparse.ArgumentParser()
ap.add_argument("--neighbours", type=int, choices=(8, 16), default=16, help="steps of a way down (A76)")
ap.add_argument("--traverse-deg", type=float, default=30.0, help="terrain level uses grade x cos(angle) (A76)")
ap.add_argument("--max-length", type=float, default=2500.0, help="longest lift, horizontal (A73), m")
ap.add_argument("--min-rise", type=float, default=100.0, help="smallest lift rise (A73), m")
ap.add_argument("--spacing", type=float, default=250.0, help="lift lines at least this far apart (A81), m")
ap.add_argument("--fan-deg", type=float, default=15.0,
                help="lifts leaving the same terminal (or both the base area) diverge by at least this (A81), deg")
ap.add_argument("--tag", default="", help="suffix for result files (sensitivity runs)")
args = ap.parse_args()

# ---------------------------------------------------------------- terrain, valid area, base
d = terrain.load()
a = np.load(terrain.CACHE.parent / "development_area_main.npz")
keep, base_patch, base_pt = a["keep"], a["base"] & a["keep"], tuple(a["base_point"])
z, grade, dx, dy = d["z"], d["grade"], d["dx"], d["dy"]
zs = ndi.uniform_filter(z, 3)                 # same light smoothing as the grade (terrain.py)
X, Y = np.meshgrid(d["x"], d["y"])
cell_acres = d["cell_m2"] / M2_PER_ACRE
sbh = pd.read_csv(REPO / "models" / "development_area" / "results" / "slope_by_height.csv")
Z_M = float(next(r.elev_from_m for k, r in sbh.iterrows() if (sbh.share_black[k:] >= 0.70).all()))   # A75, A78

n = int(keep.sum())
idx = -np.ones(z.shape, int)
idx[keep] = np.arange(n)
ci, cj = np.nonzero(keep)
mountain = z[keep] >= Z_M
eff = grade[keep] * np.cos(np.radians(args.traverse_deg))                       # A76
color = [eff < 0.25, (eff >= 0.25) & (eff < 0.40), (eff >= 0.40) & (eff <= 0.80)]

# ---------------------------------------------------------------- design points and lifts
pts_df = pd.read_csv(HERE / "design" / "points.csv")
lifts_df = pd.read_csv(HERE / "design" / "lifts.csv")


def snap(x_, y_, m):
    """Nearest cell of mask m to (x_, y_)."""
    i_, j_ = np.nonzero(m)
    k = np.argmin(np.hypot(X[i_, j_] - x_, Y[i_, j_] - y_))
    return int(i_[k]), int(j_[k])


names = ["base"] + list(pts_df.name)
kinds = ["base"] + list(pts_df.kind)
cells = [base_pt] + [snap(r.x_m, r.y_m, base_patch if r.kind == "base_area" else keep) for r in pts_df.itertuples()]
P = len(cells)
pi = np.array([c[0] for c in cells]); pj = np.array([c[1] for c in cells])
pnode = idx[pi, pj]
pz, px, py = z[pi, pj], X[pi, pj], Y[pi, pj]
snap_m = [0.0] + [float(np.hypot(px[k + 1] - r.x_m, py[k + 1] - r.y_m)) for k, r in enumerate(pts_df.itertuples())]
in_base = np.array([k == "base" or k == "base_area" for k in kinds])
num = {nm: k for k, nm in enumerate(names)}
lifts = [(num[r.bottom], num[r.top]) for r in lifts_df.itertuples()]
lift_names = list(lifts_df.lift)
zones = [np.nonzero(base_patch[keep])[0] if in_base[k] else
         np.nonzero(np.hypot((ci - pi[k]) * dy, (cj - pj[k]) * dx) <= ZONE_M)[0] for k in range(P)]
print(f"valid area {n * cell_acres:,.0f} acres; {P} points, {len(lifts)} lifts; mountain height {Z_M:.0f} m")


# ---------------------------------------------------------------- ways down (A74, A76)
def downhill_graph(gmax):
    """Edges u -> v between nearby valid cells where v is lower and drop/run <= gmax."""
    steps = [(di, dj) for di in (-1, 0, 1) for dj in (-1, 0, 1) if (di, dj) != (0, 0)]
    if args.neighbours == 16:
        steps += [(di, dj) for di in (-2, -1, 1, 2) for dj in (-2, -1, 1, 2) if abs(di) != abs(dj)]
    rows, cols = [], []
    H, W = z.shape
    for di, dj in steps:
        i2, j2 = ci + di, cj + dj
        ok = (i2 >= 0) & (i2 < H) & (j2 >= 0) & (j2 < W)
        u = np.nonzero(ok)[0]
        v = idx[i2[ok], j2[ok]]
        u, v = u[v >= 0], v[v >= 0]
        drop = zs[ci[u], cj[u]] - zs[ci[v], cj[v]]
        good = (drop > 0) & (drop / np.hypot(di * dy, dj * dx) <= gmax)
        if max(abs(di), abs(dj)) == 2:
            # a knight's move passes between two cells; it counts only if one of them is in the valid
            # area and lies between the move's two ends in height, so it never hops over a rise or a gap
            mids = [(np.sign(di), 0), (np.sign(di), dj)] if abs(di) == 2 else [(0, np.sign(dj)), (di, np.sign(dj))]
            ok_mid = np.zeros(len(u), bool)
            for mi, mj in mids:
                im, jm = ci[u] + mi, cj[u] + mj
                inside = (im >= 0) & (im < H) & (jm >= 0) & (jm < W)
                im, jm = np.clip(im, 0, H - 1), np.clip(jm, 0, W - 1)
                zm = zs[im, jm]
                ok_mid |= inside & (idx[im, jm] >= 0) & (zm <= zs[ci[u], cj[u]]) & (zm >= zs[ci[v], cj[v]])
            good &= ok_mid
        rows.append(u[good]); cols.append(v[good])
    r, c = np.concatenate(rows), np.concatenate(cols)
    return sparse.csr_matrix((np.ones(len(r), np.int8), (r, c)), shape=(n, n))


def bfs(G, src):
    s = np.zeros(G.shape[0], bool)
    s[breadth_first_order(G, src, directed=True, return_predecessors=False)] = True
    return s


fwd, bwd = [], []        # fwd[L][p]: cells reachable downhill from p; bwd[L][p]: cells that reach p's zone
zr = np.concatenate([np.full(len(zc), k) for k, zc in enumerate(zones)])
Zedge = sparse.csr_matrix((np.ones(len(zr), np.int8), (zr, np.concatenate(zones))), shape=(P, n))
for L in range(3):
    G = downhill_graph(G_MAX[L])
    A = sparse.bmat([[G.T.tocsr(), None], [Zedge, None]], format="csr")
    A = sparse.csr_matrix((A.data, A.indices, A.indptr), shape=(n + P, n + P))
    fwd.append(np.array([bfs(G, pnode[k]) for k in range(P)]))
    bwd.append(np.array([bfs(A, n + k)[:n] for k in range(P)]))
# SK[u, v]: easiest level of a way down from point u to point v's zone
SK = np.full((P, P), NONE, int)
for L in (2, 1, 0):
    SK[bwd[L][:, pnode].T] = L


# ---------------------------------------------------------------- connected network (A77)
def stations():
    """Easiest level to reach each point from the base (acc) and to get back to the base (ret)."""
    acc = np.where(in_base, 0, NONE); ret = np.where(in_base, 0, NONE)
    B_ = [b for b, _ in lifts]; T_ = [t for _, t in lifts]
    while True:
        old = (acc.copy(), ret.copy())
        for b, t in lifts:
            acc[t] = min(acc[t], acc[b])
        src = [0] + T_
        acc = np.minimum(acc, np.maximum(acc[src][:, None], SK[src]).min(0))
        tgt = [0] + B_
        ret = np.minimum(ret, np.maximum(SK[:, tgt], ret[tgt][None, :]).min(1))
        for b, t in lifts:
            ret[b] = min(ret[b], ret[t])
        if (acc == old[0]).all() and (ret == old[1]).all():
            return acc, ret


acc, ret = stations()
level = [max(acc[b], ret[t]) for b, t in lifts]          # easiest level that can use the lift

# ---------------------------------------------------------------- what the lifts serve (A82)
served = []
for L in range(3):
    R = bwd[L][0].copy()                                   # runs that end at the base ...
    for b, _ in lifts:
        if ret[b] <= L:
            R |= bwd[L][b]                                 # ... or at a lift bottom that leads back
    S = np.zeros(n, bool)
    for k, (b, t) in enumerate(lifts):
        if level[k] <= L:
            S |= fwd[L][t] & R
    served.append(S)
per_lift = [[float((fwd[L][t] & served[L] & color[L]).sum() * cell_acres) for L in range(3)] for _, t in lifts]

# ---------------------------------------------------------------- checks
gy_, gx_ = np.gradient(zs, dy, dx)


def line(b, t):
    s_ = np.linspace(0, 1, max(2, int(np.hypot(px[t] - px[b], py[t] - py[b]) // 10)))
    li = np.round((py[b] + s_ * (py[t] - py[b]) - d["y"][0]) / dy).astype(int)
    lj = np.round((px[b] + s_ * (px[t] - px[b]) - d["x"][0]) / dx).astype(int)
    return li, lj


def fall_angle(b, t):
    li, lj = line(b, t)
    ux, uy = gx_[li, lj].mean(), gy_[li, lj].mean()
    vx, vy = px[t] - px[b], py[t] - py[b]
    return float(np.degrees(np.arccos(np.clip((ux * vx + uy * vy) / np.hypot(ux, uy) / np.hypot(vx, vy), -1, 1))))


def cross(p, q):
    if {p[0], p[1]} & {q[0], q[1]}:
        return False
    A_, B_, C_, D_ = [np.array([px[k], py[k]]) for k in (*p, *q)]
    o = lambda a_, b_, c_: np.sign((b_[0] - a_[0]) * (c_[1] - a_[1]) - (b_[1] - a_[1]) * (c_[0] - a_[0]))
    return o(A_, B_, C_) != o(A_, B_, D_) and o(C_, D_, A_) != o(C_, D_, B_)


def fan(p, q):
    """For two lifts that share a terminal, or both start in the base area: the angle between them
    as seen from that terminal (deg). Otherwise None."""
    shared = {p[0], p[1]} & {q[0], q[1]}
    if not shared and not (in_base[p[0]] and in_base[q[0]]):
        return None
    e = shared.pop() if shared else 0
    dirs = []
    for b, t in (p, q):
        o = t if e == b or (not shared and in_base[b]) else b                # the far end
        dirs.append(np.arctan2(py[o] - py[e], px[o] - px[e]))
    a_ = abs(np.degrees(dirs[0] - dirs[1])) % 360
    return float(min(a_, 360 - a_))


def gap(p, q):
    """Closest approach of two lift lines that share no terminal (m)."""
    A_, B_ = [np.c_[px[b] + np.linspace(0, 1, 200) * (px[t] - px[b]), py[b] + np.linspace(0, 1, 200) * (py[t] - py[b])]
              for b, t in (p, q)]
    return float(np.hypot(A_[:, None, 0] - B_[None, :, 0], A_[:, None, 1] - B_[None, :, 1]).min())


Lh = [float(np.hypot(px[t] - px[b], py[t] - py[b])) for b, t in lifts]
pairs = []                                                  # (lift a, lift b, kind, value)
for p in range(len(lifts)):
    for q in range(p):
        f_ = fan(lifts[p], lifts[q])
        pairs.append((lift_names[p], lift_names[q], "fan_angle_deg", f_) if f_ is not None else
                     (lift_names[p], lift_names[q], "closest_approach_m", gap(lifts[p], lifts[q])))
min_gap = min([v for *_, k_, v in pairs if k_ == "closest_approach_m"] or [np.inf])
min_fan = min([v for *_, k_, v in pairs if k_ == "fan_angle_deg"] or [180.0])
best_drop = max(float(pz[t] - z[ci[fwd[2][t]], cj[fwd[2][t]]].min()) for _, t in lifts)
checks = [
    ("connected", all(acc[b] < NONE and ret[t] < NONE for b, t in lifts),
     "every lift can be reached from the base and leads back to it, by lifts and ways down (A77)"),
    ("lines_inside_valid_area", all(keep[line(b, t)].all() for b, t in lifts), "every lift line lies in the valid area"),
    ("length_and_rise", all(Lh[k] <= args.max_length and pz[t] - pz[b] >= args.min_rise for k, (b, t) in enumerate(lifts)),
     f"every lift at most {args.max_length:.0f} m long and rising at least {args.min_rise:.0f} m (A73)"),
    ("no_crossing", not any(cross(lifts[p], lifts[q]) for p in range(len(lifts)) for q in range(p)), "no two lift lines cross"),
    ("spacing", min_gap >= args.spacing and min_fan >= args.fan_deg,
     f"lifts with separate terminals at least {min_gap:.0f} m apart (need {args.spacing:.0f}); lifts leaving one "
     f"terminal at least {min_fan:.0f} deg apart (need {args.fan_deg:.0f}) (A81)"),
    ("tops_in_mountain_zone", all(pz[t] >= Z_M for k, (b, t) in enumerate(lifts) if lift_names[k] != "Beginner"),
     f"every top except the beginner lift's is at or above {Z_M:.0f} m (A78, A80)"),
    ("olympic_downhill_fits", best_drop >= 800,
     f"largest drop on a black-level way down from a lift top: {best_drop:.0f} m (need 800 to 1,100 m, A55)"),
]

# ---------------------------------------------------------------- outputs
tag, res, ho = args.tag, HERE / "results", HERE / "handoff"
res.mkdir(exist_ok=True)


def ll(k):
    return round(float(d["lat"][pi[k]]), 6), round(float(d["lon"][pj[k]]), 6)


with open(res / f"checks{tag}.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["check", "passed", "note"])
    w.writerows([(c, bool(p_), nt) for c, p_, nt in checks])
with open(res / f"coverage{tag}.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["level", "lifts_usable_at_level", "acres_of_level_in_valid_area", "acres_served",
                "share_served", "acres_of_level_in_mountain_zone", "mountain_acres_served"])
    for L in range(3):
        tot, s_ = color[L].sum() * cell_acres, (served[L] & color[L]).sum() * cell_acres
        tm, sm = (color[L] & mountain).sum() * cell_acres, (served[L] & color[L] & mountain).sum() * cell_acres
        w.writerow([LEVELS[L], sum(lv <= L for lv in level), round(tot), round(s_), round(s_ / tot, 3), round(tm), round(sm)])
lift_rows = []
for k, (b, t) in enumerate(lifts):
    lift_rows.append([lift_names[k], LEVELS[level[k]], names[b], *ll(b), round(float(pz[b]), 1), names[t], *ll(t),
                      round(float(pz[t]), 1), round(Lh[k]), round(float(pz[t] - pz[b])),
                      round(float(np.hypot(Lh[k], pz[t] - pz[b]))), round(fall_angle(b, t)),
                      LEVELS[acc[b]], LEVELS[ret[t]], *[round(v) for v in per_lift[k]]])
with open((ho if not tag else res) / f"lifts{tag}.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["lift", "level", "bottom", "bottom_lat", "bottom_lon", "bottom_elev_m", "top", "top_lat", "top_lon",
                "top_elev_m", "horizontal_length_m", "rise_m", "slope_length_m", "angle_to_fall_line_deg",
                "level_to_reach_bottom", "level_to_return_from_top",
                "green_acres_from_top", "blue_acres_from_top", "black_acres_from_top"])
    w.writerows(lift_rows)
if not tag:
    with open(ho / "base.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["lat", "lon", "elev_m", "x_m", "y_m", "base_area_acres"])
        w.writerow([*ll(0), round(float(pz[0]), 1), round(float(px[0])), round(float(py[0])),
                    round(float(base_patch.sum() * cell_acres))])
    with open(ho / "points.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["point", "kind", "lat", "lon", "elev_m", "x_m", "y_m", "moved_by_snap_m",
                    "level_to_reach", "level_to_return"])
        for k in range(P):
            w.writerow([names[k], kinds[k], *ll(k), round(float(pz[k]), 1), round(float(px[k])), round(float(py[k])),
                        round(snap_m[k]), LEVELS[acc[k]], LEVELS[ret[k]]])
    with open(ho / "lift_graph.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["from", "to", "kind", "easiest_level"])
        for k, (b, t) in enumerate(lifts):
            w.writerow([names[b], names[t], f"lift ({lift_names[k]})", ""])
        ends = sorted({0} | {b for b, _ in lifts})
        for t in sorted({t for _, t in lifts}):
            for e in ends:
                if e != t and SK[t, e] < NONE:
                    w.writerow([names[t], names[e], "run", LEVELS[SK[t, e]]])
    shutil.copy(REPO / "models" / "development_area" / "results" / "valid_area_outline.csv", ho / "valid_area_outline.csv")
    with open(res / "lift_pairs.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["lift_a", "lift_b", "measure", "value"])
        w.writerows([(p_, q_, k_, round(v)) for p_, q_, k_, v in pairs])
    np.savez_compressed(terrain.CACHE.parent / "layout.npz", lifts=np.array(lifts), levels=np.array([LEVELS[L] for L in level]),
                        names=np.array(lift_names), pi=pi, pj=pj, z_t=Z_M, traverse_deg=args.traverse_deg,
                        point_names=np.array(names),
                        served=np.array([served[L] for L in range(3)]))
for row in lift_rows:
    print(f"  {row[0]:14s} {row[1]:5s} {row[2]:>12s} {row[5]:6.0f} -> {row[6]:>12s} {row[9]:6.0f} m, "
          f"{row[10]:5d} m long, {row[13]:3d} deg off fall line, serves g/b/k {row[-3]}/{row[-2]}/{row[-1]} ac")
for c_ in checks:
    print(c_)
