"""Phase 1: the resort layout (base, lifts, valid area) by a greedy choice of connected lifts.

Run from the repo root, after models/development_area/run.py (it makes the valid area):
    python models/layout/layout.py            # about 5 minutes the first time, 1 minute after (cache)
Optional: --lifts N (total lifts, default 20), --max-length M (longest lift, m, default 2500),
--mountain-elev Z (lowest lift top, m; default the transition height of A75; 0 = no rule),
--neighbours 8|16 (steps of a way down; 16 adds the knight's moves, default), --tag (result suffix).

What it does (models/layout/README.md has the full description):
 1. Valid area = the development area for D = 800 m (A70, A71); base = its main base point.
 2. Ways down per level. Cells of the valid area are nodes. A directed edge joins a cell to a nearby
    cell (16 neighbours: the 8 next to it and the 8 a knight's move away) if that cell is lower and
    the step's grade is at most G_MAX[level] (green 0.25, blue 0.40, black 0.80). A path in this
    graph is a possible trail of that level. Because a step may run across the slope, a trail can
    be easier than the steepest grade of the ground it crosses (traverses and switchbacks, A76).
 3. Candidate lift ends: points of a 250 m lattice in the valid area, plus the base.
 4. Connected network (A77). A lift may start only at a STATION: the base, or a lattice point on a
    way down from the top of a lift already chosen back to that lift's own bottom. So every lift is
    reached from the base by riding lifts and skiing those lifts' own runs, and every top leads back
    the same way. For each station we keep the easiest level needed to get there (acc) and to get
    back (ret). A lift's level is the easiest level that can use it:
        e = max(acc[bottom], ret[bottom], easiest level with a way down from its top to its bottom).
 5. Mountain zone (A78): lift tops must be at or above the mountain height (2,042 m), and only
    terrain at or above it counts as served terrain. Lifts may start lower (the base is at 1,682 m).
 6. What a lift serves: at each level L >= e, the cells in the mountain zone that lie on a level-L
    way down from its top to its own bottom (its pod at level L). Served terrain at level L is the
    union over lifts of their level-L pods.
 7. Greedy: lifts are added one at a time, green-level first, then blue, then black, up to a quota
    per level (A72). Each time the lift of that level that adds the most new served terrain at that
    level is added (lazy greedy: gains only shrink, so old gains are upper bounds), among lifts that
      - start at a station and top out in the mountain zone;
      - are straight, inside the valid area, at most max length long, rise at least 100 m (A73);
      - are not already chosen and don't cross a chosen lift (sharing an end point is allowed).
 8. Checks on the final layout, the hand-off files for phase 2, and the results (CSV).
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

LEVELS = ("green", "blue", "black")
NONE = 3                 # level index meaning "no way"
G_MAX = (0.25, 0.40, 0.80)   # steepest step allowed on a way down, by level (A74)
ZONE_M = 50.0           # a way down "reaches" a point if it ends within this distance (A74)
MIN_RISE_M = 100.0      # smallest lift rise (A73)
SHARE = (0.2, 0.4, 0.4)  # lifts per level follow the 20/40/40 mix (A72)
M2_PER_ACRE = 4046.86

ap = argparse.ArgumentParser()
ap.add_argument("--lifts", type=int, default=20)
ap.add_argument("--max-length", type=float, default=2500.0)
ap.add_argument("--mountain-elev", type=float, default=None)
ap.add_argument("--neighbours", type=int, choices=(8, 16), default=16)
ap.add_argument("--traverse-deg", type=float, default=30.0,
                help="a trail may run this far off the fall line; terrain level uses grade x cos(angle) (A76)")
ap.add_argument("--fall-line-deg", type=float, default=60.0,
                help="a lift may run at most this far off the uphill direction along its line (A80); 180 = no rule")
ap.add_argument("--spacing", type=float, default=250.0,
                help="lift lines at least this far apart, except near a shared end (A82), m")
ap.add_argument("--peak-radius", type=float, default=400.0, help="a peak is the highest point within this radius (A83), m")
ap.add_argument("--max-hubs", type=int, default=3, help="hub sites that may become hubs (A83)")
ap.add_argument("--tag", default="", help="suffix for result files (sensitivity runs)")
args = ap.parse_args()
QUOTA = [int(round(s * args.lifts)) for s in SHARE]
QUOTA[2] = args.lifts - QUOTA[0] - QUOTA[1]

# Mountain height (A78) = transition height of A75: the lowest height band edge above which every
# tenth of the ranch's vertical has at least 70 % black chunks (slope_by_height.csv).
sbh = pd.read_csv(REPO / "models" / "development_area" / "results" / "slope_by_height.csv")
Z_T = float(next(r.elev_from_m for k, r in sbh.iterrows() if (sbh.share_black[k:] >= 0.70).all()))
Z_M = Z_T if args.mountain_elev is None else args.mountain_elev

# ---------------------------------------------------------------- terrain and valid area
d = terrain.load()
cache = terrain.CACHE.parent / "development_area_main.npz"
if not cache.exists():
    sys.exit("Run python models/development_area/run.py first (it makes the valid area).")
a = np.load(cache)
keep, base_patch, base_pt = a["keep"], a["base"] & a["keep"], tuple(a["base_point"])
z = d["z"]
zs = ndi.uniform_filter(z, 3)                 # same light smoothing as the grade (terrain.py)
grade = d["grade"]
dx, dy = d["dx"], d["dy"]
X, Y = np.meshgrid(d["x"], d["y"])
cell_acres = d["cell_m2"] / M2_PER_ACRE

n = int(keep.sum())
idx = -np.ones(z.shape, int)
idx[keep] = np.arange(n)
ci, cj = np.nonzero(keep)                     # row, column of each node
mountain = z[keep] >= Z_M                     # cells that count as served terrain (A78)
# Terrain level of a cell (A76): a trail may run up to TRAVERSE off the fall line, so the grade a
# skier meets there is at least grade x cos(TRAVERSE). Green under 0.25, blue 0.25-0.40, black 0.40-0.80.
eff = grade[keep] * np.cos(np.radians(args.traverse_deg))
color = [eff < 0.25, (eff >= 0.25) & (eff < 0.40), (eff >= 0.40) & (eff <= 0.80)]
# cells a level-L lift is meant to serve: green (beginner) lifts start at the base and serve green
# terrain anywhere in the valid area; blue and black lifts serve terrain in the mountain zone (A78, A81)
target = [np.packbits(color[0])] + [np.packbits(mountain & c) for c in color[1:]]


def downhill_graph(gmax):
    """Edges u -> v between nearby valid cells where v is lower and the drop/run <= gmax."""
    steps = [(di, dj) for di in (-1, 0, 1) for dj in (-1, 0, 1) if (di, dj) != (0, 0)]
    if args.neighbours == 16:
        steps += [(di, dj) for di in (-2, -1, 1, 2) for dj in (-2, -1, 1, 2) if abs(di) != abs(dj)]
    rows, cols = [], []
    H, W = z.shape
    for di, dj in steps:
        run = np.hypot(di * dy, dj * dx)
        i2, j2 = ci + di, cj + dj
        ok = (i2 >= 0) & (i2 < H) & (j2 >= 0) & (j2 < W)
        u = np.nonzero(ok)[0]
        v = idx[i2[ok], j2[ok]]
        ok2 = v >= 0
        u, v = u[ok2], v[ok2]
        drop = zs[ci[u], cj[u]] - zs[ci[v], cj[v]]
        good = (drop > 0) & (drop / run <= gmax)
        rows.append(u[good]); cols.append(v[good])
    r, c = np.concatenate(rows), np.concatenate(cols)
    return sparse.csr_matrix((np.ones(len(r), np.int8), (r, c)), shape=(n, n))


# ---------------------------------------------------------------- candidate lift ends (A83)
# Lift ends sit on terrain features, as on real lift maps: tops on PEAKS, bottoms at the base or at
# drainage JUNCTIONS, where runs from the slopes above collect. A junction may also be the top of a
# lift from below; it is then a mid-mountain HUB (at most --max-hubs of them).
# peaks: the highest cell within peak_radius, in the mountain zone
zk = np.where(keep, zs, -1e9)
pk = keep & (zs == ndi.maximum_filter(zk, footprint=terrain.ellipse(args.peak_radius, dx, dy))) & (z >= Z_M)
peaks = list(zip(*np.nonzero(pk)))
# hub sites: points of a 250 m lattice in the valid area, away from the peaks and the base; the greedy
# may make at most max_hubs of them into hubs (a lift top that is also the bottom of other lifts)
junc = []
for yy in np.arange(d["y"][0], d["y"][-1], 250.0):
    for xx in np.arange(d["x"][0], d["x"][-1], 250.0):
        i, j = int(round((yy - d["y"][0]) / dy)), int(round((xx - d["x"][0]) / dx))
        if 0 <= i < z.shape[0] and 0 <= j < z.shape[1] and keep[i, j] and \
                min(np.hypot((i - q[0]) * dy, (j - q[1]) * dx) for q in peaks + [base_pt]) > 150:
            junc.append((i, j))
pts = [base_pt] + peaks + junc                # point 0 is the base
KIND = np.array(["base"] + ["peak"] * len(peaks) + ["site"] * len(junc))
P = len(pts)
pi = np.array([p[0] for p in pts]); pj = np.array([p[1] for p in pts])
pnode = idx[pi, pj]
pz = z[pi, pj]
px, py = X[pi, pj], Y[pi, pj]
zones = [np.nonzero(base_patch[keep])[0]] + \
        [np.nonzero(np.hypot((ci - i) * dy, (cj - j) * dx) <= ZONE_M)[0] for i, j in pts[1:]]
print(f"valid area {n * cell_acres:,.0f} acres, {n:,} cells; base + {len(peaks)} peaks + {len(junc)} hub sites; "
      f"mountain height {Z_M:.0f} m ({mountain.sum() * cell_acres:,.0f} acres at or above it); "
      f"{args.neighbours} neighbours")


def bfs_set(G, src):
    s = np.zeros(G.shape[0], bool)
    s[breadth_first_order(G, src, directed=True, return_predecessors=False)] = True
    return s


# fwd[L][p]: cells reachable downhill from point p at level L (packed bits)
# bwd[L][p]: cells from which a level-L way down reaches point p's zone
reach_cache = terrain.CACHE.parent / f"layout_reach_n{args.neighbours}.npz"
area_key = int(np.packbits(keep).view(np.uint8).astype(np.int64).sum() % 1_000_003) + 7 * int(keep.sum())
if reach_cache.exists() and np.load(reach_cache)["P"] == P and np.load(reach_cache)["key"] == area_key \
        and (np.load(reach_cache)["pnode"] == pnode).all():
    rc = np.load(reach_cache)
    fwd, bwd = list(rc["fwd"]), list(rc["bwd"])
else:
    fwd, bwd = [], []
    zr = np.concatenate([np.full(len(zc), k) for k, zc in enumerate(zones)])
    zc_ = np.concatenate(zones)
    Z_edges = sparse.csr_matrix((np.ones(len(zr), np.int8), (zr, zc_)), shape=(P, n))
    for L in range(3):
        G = downhill_graph(G_MAX[L])
        # augmented reverse graph: one extra node per point, with edges to its zone cells
        A = sparse.bmat([[G.T.tocsr(), None], [Z_edges, None]], format="csr")
        A = sparse.csr_matrix((A.data, A.indices, A.indptr), shape=(n + P, n + P))
        fwd.append(np.array([np.packbits(bfs_set(G, pnode[k])) for k in range(P)]))
        bwd.append(np.array([np.packbits(bfs_set(A, n + k)[:n]) for k in range(P)]))
        print(f"  {LEVELS[L]}: {G.nnz:,} downhill steps; reach sets done")
    np.savez(reach_cache, fwd=np.array(fwd), bwd=np.array(bwd), P=P, key=area_key, pnode=pnode)


def bits_at(packed, nodes):
    """Bits of packed rows (k, nbytes) at the given nodes: array (k, len(nodes))."""
    return (packed[:, nodes >> 3] >> (7 - (nodes & 7))) & 1


FP = [bits_at(fwd[L], pnode).astype(bool) for L in range(3)]   # FP[L][t, c]: c on a way down from t
BP = [bits_at(bwd[L], pnode).astype(bool) for L in range(3)]   # BP[L][b, c]: from c a way down to b
# easiest level of a way down from top t to bottom b: ell[b, t]
ell = np.full((P, P), NONE, np.int8)
for L in (2, 1, 0):
    ell[BP[L]] = L

# ---------------------------------------------------------------- lift geometry (A73)
geo = np.zeros((P, P), bool)                  # geo[b, t]: a straight lift b -> t is allowed
gy_, gx_ = np.gradient(zs, dy, dx)             # uphill direction of the (lightly smoothed) ground
COS_FL = np.cos(np.radians(args.fall_line_deg))
L_h = np.hypot(px[None, :] - px[:, None], py[None, :] - py[:, None])
rise = pz[None, :] - pz[:, None]
TOP_OK = [np.zeros((P, P), bool), np.zeros((P, P), bool)]
TOP_OK[0][0, :] = True                         # green lifts: from the base, top anywhere (A81)
TOP_OK[1][:, pz >= Z_M] = True                 # blue and black lifts: top in the mountain zone (A78)
ENDS = (KIND[:, None] != "peak") & (KIND[None, :] != "base")   # bottoms: base or a site; tops: peak or site (A83)
TOP_OK = [T_ & ENDS for T_ in TOP_OK]
for b, t in zip(*np.nonzero((rise >= MIN_RISE_M) & (L_h <= args.max_length) & (TOP_OK[0] | TOP_OK[1]))):
    s = np.linspace(0, 1, max(2, int(L_h[b, t] // 10)))    # lift line inside the valid area
    li = np.round((py[b] + s * (py[t] - py[b]) - d["y"][0]) / dy).astype(int)
    lj = np.round((px[b] + s * (px[t] - px[b]) - d["x"][0]) / dx).astype(int)
    if not keep[li, lj].all():
        continue
    # A80: the lift climbs roughly straight up the slope: the angle between the lift line and the
    # mean uphill direction of the ground under it is at most fall_line_deg.
    ux, uy = gx_[li, lj].mean(), gy_[li, lj].mean()
    vx, vy = px[t] - px[b], py[t] - py[b]
    geo[b, t] = (ux * vx + uy * vy) >= COS_FL * np.hypot(ux, uy) * np.hypot(vx, vy)
print(f"  {geo.sum():,} lift lines pass the geometry and mountain rules")


def cross(p1, p2, q1, q2):
    """Do segments p1-p2 and q1-q2 cross? Shared end points don't count."""
    if {p1, p2} & {q1, q2}:
        return False
    A_, B_, C_, D_ = [np.array([px[k], py[k]]) for k in (p1, p2, q1, q2)]
    o = lambda a_, b_, c_: np.sign((b_[0] - a_[0]) * (c_[1] - a_[1]) - (b_[1] - a_[1]) * (c_[0] - a_[0]))
    return o(A_, B_, C_) != o(A_, B_, D_) and o(C_, D_, A_) != o(C_, D_, B_)


SK = ell.T.copy()    # SK[u, v]: easiest level of a way down from point u to point v's zone (NONE: none)


def seg_pts(b, t, step=25.0):
    s_ = np.linspace(0, 1, max(2, int(L_h[b, t] // step) + 1))
    return np.c_[px[b] + s_ * (px[t] - px[b]), py[b] + s_ * (py[t] - py[b])]


def too_close(b, t, q):
    """A82: are lift lines b-t and q closer than SPACING anywhere, apart from within SPACING of an end
    point they share (lifts may start together at a hub or the base)?"""
    A_, B_ = seg_pts(b, t), seg_pts(*q)
    for e in {b, t} & {q[0], q[1]}:
        ex, ey = px[e], py[e]
        A_ = A_[np.hypot(A_[:, 0] - ex, A_[:, 1] - ey) > args.spacing]
        B_ = B_[np.hypot(B_[:, 0] - ex, B_[:, 1] - ey) > args.spacing]
    if len(A_) == 0 or len(B_) == 0:
        return False
    return bool((np.hypot(A_[:, None, 0] - B_[None, :, 0], A_[:, None, 1] - B_[None, :, 1]) < args.spacing).any())


def stations(lifts):
    """Easiest level needed to reach each lattice point from the base (acc) and to get from it back
    to the base (ret), using lifts and runs (A77). NONE = can't.
      reach: a skier gets to the base (acc 0), rides a lift from a point they reached to its top,
             and skis a way down from the base or a lift top to any point;
      return: a skier skis a way down to the base or to the bottom of a lift, rides that lift and
             returns from its top.
    Also returns, for each point, the lift whose top it is skied from (-1: from the base)."""
    acc = np.full(P, NONE, int); ret = np.full(P, NONE, int)
    acc[0] = ret[0] = 0
    src = np.full(P, -1, int)
    B_ = np.array([b for b, _ in lifts], int); T_ = np.array([t for _, t in lifts], int)
    while True:
        old = (acc.copy(), ret.copy())
        for b, t in lifts:                                   # riding a lift up
            acc[t] = min(acc[t], acc[b])
        sources = np.concatenate([[0], T_])                  # skiing down from the base or a lift top
        via = np.maximum(acc[sources][:, None], SK[sources])  # (sources, P)
        k = via.argmin(0)
        better = via[k, np.arange(P)] < acc
        acc[better] = via[k, np.arange(P)][better]
        src[better] = k[better] - 1                          # -1: the base, else lift index
        targets = np.concatenate([[0], B_])                  # skiing down to the base or a lift bottom
        ret = np.minimum(ret, np.maximum(SK[:, targets], ret[targets][None, :]).min(1))
        for b, t in lifts:                                   # riding a lift up, then returning from its top
            ret[b] = min(ret[b], ret[t])
        if (acc == old[0]).all() and (ret == old[1]).all():
            return acc, ret, src


# ---------------------------------------------------------------- greedy choice
served = [np.zeros_like(t_) for t_ in target]   # S_L: level-L mountain cells served by level-L lifts
GB, GT = np.nonzero(geo)                        # all allowed lift lines (bottom, top)


def back_set(L, lifts):
    """Cells from which a level-L run reaches the base or the bottom of a lift (a hub) that leads
    back to the base at level L: the runs that end in the network."""
    _, ret_, _ = stations(lifts)
    R = bwd[L][0].copy()
    for q in {b for b, _ in lifts if b != 0}:
        if ret_[q] <= L:
            R |= bwd[L][q]
    return R


def pod(t, L, R):
    """A lift's pod at level L: cells on a level-L run from its top that ends in the network (A84)."""
    return fwd[L][t] & R & target[L]


def gain_matrix(L, R):
    """New level-L terrain served by every allowed lift line (P x P, 0 where not allowed).
    The pod depends only on the top, so the gain is computed once per top."""
    tops = np.unique(GT)
    g_t = np.zeros(P, np.int64)
    g_t[tops] = np.bitwise_count(fwd[L][tops] & R & target[L] & ~served[L]).sum(1)
    return np.where(geo, g_t[None, :], 0)


chosen, steps = [], []
extra = [0, 0, 0]                             # slots a level could not use pass to the harder levels (A72)
for lv in range(3):
    n_lv = 0
    for _ in range(QUOTA[lv] + extra[lv]):
        acc, ret, src = stations(chosen)
        R = back_set(lv, chosen)
        G1 = gain_matrix(lv, R)
        # a level-lv skier can use lift b -> t if they can reach b and get back from t
        allowed = geo & TOP_OK[min(lv, 1)]
        hubs = {q[0] for q in chosen if q[0] != 0}            # sites where lifts already start
        tops_ = {q[1] for q in chosen}
        at_hub = np.zeros(P, bool); at_hub[0] = True
        at_hub[list(tops_ if len(hubs) < args.max_hubs else hubs)] = True   # a new hub must be a lift top
        usable = allowed & at_hub[:, None] & (acc[:, None] <= lv) & (ret[None, :] <= lv)   # A83: start at base or hub
        best_from = np.where(allowed & (ret[None, :] <= lv), G1, 0).max(1)   # best next lift from each point
        # Score of a lift = max(its own gain, mean gain of it and the best lift it opens up): the second
        # term lets the greedy add an access lift that opens good terrain (one-step look-ahead).
        cand = []
        for b, t in zip(*np.nonzero(usable)):
            opened = np.array([t]) if len(hubs) < args.max_hubs and t not in tops_ else np.zeros(0, int)  # a new hub
            g2 = int(best_from[opened].max()) if len(opened) else 0
            cand.append((max(G1[b, t], (G1[b, t] + g2) / 2), int(b), int(t), opened))
        cand.sort(key=lambda c_: -c_[0])
        pick, best = None, 0.0
        for ub, b, t, opened in cand:                       # ub is an upper bound on the exact score
            if ub <= best:
                break
            if any((b, t) == q or (t, b) == q or cross(b, t, q[0], q[1]) or too_close(b, t, q) for q in chosen):
                continue                                    # once only; no crossing; spacing (A82)
            g1, g2 = int(G1[b, t]), 0
            if ub > g1:                                     # exact gain of the best next lift, after this one
                S2 = served[lv] | pod(t, lv, R)
                after = chosen + [(b, t)]
                for c in opened[best_from[opened] * 0.5 + g1 * 0.5 > max(best, g1)]:
                    ts = np.nonzero(allowed[c] & (ret <= lv))[0]
                    gs = np.bitwise_count(fwd[lv][ts] & (R | bwd[lv][c]) & target[lv] & ~S2).sum(1)
                    for i_ in np.argsort(-gs):               # best next lift that passes the same checks
                        if gs[i_] <= g2:
                            break
                        t2 = int(ts[i_])
                        if not any((c, t2) == q or cross(c, t2, *q) or too_close(c, t2, q) for q in after):
                            g2 = int(gs[i_])
                            break
            score = max(g1, (g1 + g2) / 2)
            if score > best:
                pick, best = (b, t, g1), score
        if pick is None:
            print(f"  {LEVELS[lv]}: no further lift adds served terrain")
            break
        n_lv += 1
        b, t, g_ = pick
        chosen.append((b, t))
        served[lv] |= pod(t, lv, R)
        steps.append((len(chosen), lv, b, t, g_ * cell_acres,
                      int(np.bitwise_count(served[lv]).sum()) * cell_acres))
        frm = "base" if src[b] < 0 else f"top of lift {src[b] + 1}"
        print(f"  lift {len(chosen):2d} {LEVELS[lv]:5s}: {pz[b]:6.0f} -> {pz[t]:6.0f} m "
              f"(bottom reached from {frm}, {L_h[b, t]:4.0f} m long), adds {g_ * cell_acres:5.0f} acres of "
              f"{LEVELS[lv]} terrain")
    unused = QUOTA[lv] + extra[lv] - n_lv
    if lv == 0:                               # green's unused slots are split between blue and black
        extra[1] += unused // 2
        extra[2] += unused - unused // 2
    elif lv == 1:
        extra[2] += unused

# ---------------------------------------------------------------- final layout and checks
lifts = chosen
acc, ret, src = stations(lifts)
easiest = [max(acc[b], ret[t]) for b, t in lifts]   # easiest level that can reach the lift, ride it and get back
lv_of = [s_[1] for s_ in steps]                                       # level of terrain it was chosen to serve
names, cnt = [], [0, 0, 0]
for L in lv_of:
    cnt[L] += 1
    names.append(f"{'GBK'[L]}{cnt[L]}")       # K = black, as in print colors


def access(k):
    """Where lift k's bottom is reached from: the base, or the easiest run from the base or the top
    of another lift (not its own). Returns (text, straight distance of that run in m)."""
    b = lifts[k][0]
    if b == 0:
        return "base", 0
    srcs = [0] + [t for q, (_, t) in enumerate(lifts) if q != k]
    lab = ["base"] + [f"{names[q]}_top" for q in range(len(lifts)) if q != k]
    lvl = [max(acc[s_], SK[s_, b]) for s_ in srcs]
    best_ = int(np.argmin(lvl))
    s_ = srcs[best_]
    if lvl[best_] > acc[b]:                   # the easiest way passes the zone of this lift's own top
        t = lifts[k][1]
        lvl2 = [max(acc[q], SK[q, t], SK[t, b]) for q in srcs]
        best_ = int(np.argmin(lvl2))
        s_ = srcs[best_]
        return (f"{LEVELS[lvl2[best_]]} run from {lab[best_]} past {names[k]}_top",
                round(float(np.hypot(px[s_] - px[t], py[s_] - py[t]) + np.hypot(px[t] - px[b], py[t] - py[b]))))
    return f"{LEVELS[lvl[best_]]} run from {lab[best_]}", round(float(np.hypot(px[s_] - px[b], py[s_] - py[b])))


checks = []
conn = all(acc[b] < NONE and ret[b] < NONE and acc[t] < NONE and ret[t] < NONE for b, t in lifts)
checks.append(("connected", bool(conn),
               "every lift's bottom and top can be reached from the base and lead back to it, by lifts and "
               "runs (ways down) from lift tops to lift bottoms or the base"))
checks.append(("each_lift_usable_at_its_level", all(easiest[k] <= lv_of[k] for k in range(len(lifts))),
               "a skier of each lift's level can reach it from the base, ride it, ski down and get back"))
checks.append(("no_crossing", not any(cross(*lifts[p], *lifts[q]) for p in range(len(lifts)) for q in range(p)),
               "no two lift lines cross"))
checks.append(("tops_in_mountain_zone", bool(all(pz[t] >= Z_M for k, (_, t) in enumerate(lifts) if lv_of[k] > 0)),
               f"every blue and black lift top is at or above the mountain height {Z_M:.0f} m (A78)"))
checks.append(("green_lifts_at_base", bool(all(b == 0 for k, (b, _) in enumerate(lifts) if lv_of[k] == 0)),
               "every green (beginner) lift starts at the base (A81)"))
checks.append(("lift_spacing", not any(too_close(*lifts[p], lifts[q]) for p in range(len(lifts)) for q in range(p)),
               f"lift lines are at least {args.spacing:.0f} m apart except near a shared end (A82)"))
checks.append(("ends_on_features", bool(all((b == 0 or b in {q[1] for q in lifts}) and KIND[t] != "base"
                                            for b, t in lifts)),
               "every lift runs from the base or a hub to a peak or a hub (A83)"))
checks.append(("hubs", len({b for b, _ in lifts if b != 0}) <= args.max_hubs,
               f"lifts start at the base or at most {args.max_hubs} hubs, each the top of another lift (A83)"))
fl = []
for b, t in lifts:
    s_ = np.linspace(0, 1, max(2, int(L_h[b, t] // 10)))
    li = np.round((py[b] + s_ * (py[t] - py[b]) - d["y"][0]) / dy).astype(int)
    lj = np.round((px[b] + s_ * (px[t] - px[b]) - d["x"][0]) / dx).astype(int)
    ux, uy = gx_[li, lj].mean(), gy_[li, lj].mean()
    vx, vy = px[t] - px[b], py[t] - py[b]
    fl.append(float(np.degrees(np.arccos(np.clip((ux * vx + uy * vy) / np.hypot(ux, uy) / np.hypot(vx, vy), -1, 1)))))
checks.append(("up_the_fall_line", bool(max(fl) <= args.fall_line_deg),
               f"largest angle between a lift and the uphill direction under it: {max(fl):.0f} deg (limit {args.fall_line_deg:.0f}, A80)"))
best_drop = 0.0
for b, t in lifts:
    reach = np.unpackbits(fwd[2][t])[:n].astype(bool)
    best_drop = max(best_drop, float(pz[t] - z[ci[reach], cj[reach]].min()))
checks.append(("olympic_downhill_fits", bool(best_drop >= 800),
               f"largest drop on a black-level way down from a lift top: {best_drop:.0f} m (need 800 to 1,100 m, A55)"))

# ---------------------------------------------------------------- outputs
tag = args.tag
res = HERE / "results"
ho = HERE / "handoff"


def ll(k):
    return round(float(d["lat"][pi[k]]), 6), round(float(d["lon"][pj[k]]), 6)


if not tag:
    with open(ho / "base.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["lat", "lon", "elev_m", "x_m", "y_m", "base_area_acres"])
        w.writerow([*ll(0), round(float(pz[0]), 1), round(float(px[0])), round(float(py[0])),
                    round(float(base_patch.sum() * cell_acres))])
with open((ho if not tag else res) / f"lifts{tag}.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["lift", "level", "bottom_lat", "bottom_lon", "bottom_elev_m", "top_lat", "top_lon", "top_elev_m",
                "horizontal_length_m", "rise_m", "slope_length_m", "angle_to_fall_line_deg",
                "bottom_reached_by", "access_run_straight_m",
                "easiest_level_using_it",
                "easiest_run_to_own_bottom",
                "level_to_reach_bottom", "level_to_return_from_top", "new_acres_served"])
    for k, (b, t) in enumerate(lifts):
        Lh = float(L_h[b, t])
        w.writerow([names[k], LEVELS[lv_of[k]], *ll(b), round(float(pz[b]), 1), *ll(t), round(float(pz[t]), 1),
                    round(Lh), round(float(pz[t] - pz[b])), round(float(np.hypot(Lh, pz[t] - pz[b]))),
                    round(fl[k]), *access(k), LEVELS[easiest[k]], LEVELS[int(ell[b, t])] if ell[b, t] < NONE else "none",
                    LEVELS[acc[b]], LEVELS[ret[t]], round(steps[k][4])])
if not tag:
    with open(ho / "lift_graph.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["from", "to", "kind", "easiest_level"])
        bottom_name = lambda k: "base" if lifts[k][0] == 0 else f"{names[k]}_bottom"
        for k, (b, t) in enumerate(lifts):
            w.writerow([bottom_name(k), f"{names[k]}_top", "lift", ""])
        # runs: from each top, ways down to the bottom of any lift (or the base) whose bottom is reached
        targets = [("base", 0)] + [(f"{names[q]}_bottom", lifts[q][0]) for q in range(len(lifts)) if lifts[q][0] != 0]
        for k, (b, t) in enumerate(lifts):
            for nm, p in targets:
                lvl = int(SK[t, p])
                if lvl < NONE:
                    w.writerow([f"{names[k]}_top", nm, "run", LEVELS[lvl]])
    shutil.copy(REPO / "models" / "development_area" / "results" / "valid_area_outline.csv", ho / "valid_area_outline.csv")
    with open(res / "greedy_steps.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["step", "lift", "level", "new_acres_served", "total_acres_served_at_level"])
        for s_, nm in zip(steps, names):
            w.writerow([s_[0], nm, LEVELS[s_[1]], round(s_[4]), round(s_[5])])
with open(res / f"checks{tag}.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["check", "passed", "note"])
    w.writerows(checks)
with open(res / f"coverage{tag}.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["level", "lifts", "counted_in", "acres_of_level", "acres_served_by_lifts_of_level", "share_served"])
    for L in range(3):
        tot = float(np.bitwise_count(target[L]).sum()) * cell_acres
        s_ = float(np.bitwise_count(served[L]).sum()) * cell_acres
        w.writerow([LEVELS[L], cnt[L], "valid area" if L == 0 else "mountain zone", round(tot), round(s_),
                    round(s_ / tot, 3)])
np.savez_compressed(terrain.CACHE.parent / f"layout{tag}.npz", lifts=np.array(lifts),
                    levels=np.array([LEVELS[L] for L in lv_of]), names=np.array(names), pi=pi, pj=pj, z_t=Z_M,
                    traverse_deg=args.traverse_deg,
                    parent_lift=np.array([names.index(access(k)[0].split("from ")[1].split("_top")[0])
                                          if lifts[k][0] and "_top" in access(k)[0] else -1
                                          for k in range(len(lifts))]),
                    served=np.array([np.unpackbits(served[L])[:n] for L in range(3)]))
for c_ in checks:
    print(c_)
