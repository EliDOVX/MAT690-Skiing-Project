"""Phase 1: the resort layout (base, lifts, valid area) by a greedy choice of lifts.

Run from the repo root, after models/development_area/run.py (it makes the valid area):
    python models/layout/layout.py            # about 3 minutes
Optional: --lifts N (total lifts, default 20), --max-length M (longest lift, m, default 2500).

What it does (models/layout/README.md has the full description):
 1. Valid area = the development area for D = 800 m (A70, A71); base = its main base patch.
 2. Downhill graph per level. Cells of the valid area are nodes. A directed edge joins a cell to a
    neighbouring cell (8 neighbours) if the neighbour is lower and the step's grade is at most
    G_MAX[level] (green 0.25, blue 0.40, black 0.80). A path in this graph is a possible way down
    for a skier of that level.
 3. Candidate terminals: points of a 250 m lattice in the valid area. A candidate lift runs from a
    lower lattice point (bottom) or the base to a higher one (top).
 4. A lift of level L "serves" the cells of its own color that lie on a level-L way down from its
    top to its own bottom (its pod). Green cells: grade under 25 %; blue 25-40 %; black 40-80 %.
 5. Greedy: lifts are added one at a time, green first, then blue, then black, up to a quota per
    level. Each time the lift that serves the most cells of its color not yet served by lifts of
    its level is added, among the lifts that pass the checks:
      - straight, inside the valid area, horizontal length <= max length, rise >= 100 m;
      - does not cross a lift already chosen (sharing an end point is allowed);
      - its bottom can be reached from the base at its level (lifts plus level-L ways down);
      - from its top a level-L way down leads back to the base (directly or through other lifts).
 6. Writes the hand-off files for phase 2 and the results (CSV, PNG).
"""
import argparse
import csv
import shutil
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi
from scipy import sparse
from scipy.sparse.csgraph import breadth_first_order

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "models" / "development_area"))
import terrain  # noqa: E402

LEVELS = ("green", "blue", "black")
G_MAX = {"green": 0.25, "blue": 0.40, "black": 0.80}   # steepest step allowed on a way down
LATTICE_M = 250.0       # spacing of candidate terminals (A74)
ZONE_M = 50.0           # a way down "reaches" a lift bottom if it ends within this distance (A74)
MIN_RISE_M = 100.0      # smallest lift rise (A73)
SHARE = {"green": 0.2, "blue": 0.4, "black": 0.4}       # lifts per level follow the mix (A72)
M2_PER_ACRE = 4046.86

ap = argparse.ArgumentParser()
ap.add_argument("--lifts", type=int, default=20)
ap.add_argument("--max-length", type=float, default=2500.0)
ap.add_argument("--tag", default="", help="suffix for result files (sensitivity runs)")
ap.add_argument("--zone-rule", choices=("green_black", "all", "none"), default="green_black",
                help="transition-height rule (A75): green_black = green lifts top out at or below the "
                     "transition, black lifts above it, blue anywhere; all = blue also below; none = no rule")
args = ap.parse_args()
QUOTA = {lv: int(round(SHARE[lv] * args.lifts)) for lv in LEVELS}
QUOTA["black"] = args.lifts - QUOTA["green"] - QUOTA["blue"]

# Transition height (A75): the lowest height band edge above which every tenth of the ranch's
# vertical has at least 70 % black chunks (models/development_area/results/slope_by_height.csv).
# Green lifts top out at or below it and black lifts above it (blue: anywhere, or below with "all").
import pandas as pd  # noqa: E402
sbh = pd.read_csv(REPO / "models" / "development_area" / "results" / "slope_by_height.csv")
Z_T = float(next(r.elev_from_m for k, r in sbh.iterrows() if (sbh.share_black[k:] >= 0.70).all()))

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
color = {"green": grade[keep] < 0.25,
         "blue": (grade[keep] >= 0.25) & (grade[keep] < 0.40),
         "black": (grade[keep] >= 0.40) & (grade[keep] <= 0.80)}


def downhill_graph(gmax):
    """Edges u -> v between neighbouring valid cells where v is lower and the drop/run <= gmax."""
    rows, cols = [], []
    H, W = z.shape
    for di in (-1, 0, 1):
        for dj in (-1, 0, 1):
            if di == dj == 0:
                continue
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


def zone_cells(i, j, radius):
    """Valid cells within radius (m) of cell (i, j), as node numbers."""
    r = np.hypot((ci - i) * dy, (cj - j) * dx)
    return np.nonzero(r <= radius)[0]


# ---------------------------------------------------------------- candidate terminals
lat_pts = []
for yy in np.arange(d["y"][0], d["y"][-1], LATTICE_M):
    for xx in np.arange(d["x"][0], d["x"][-1], LATTICE_M):
        i, j = int(round((yy - d["y"][0]) / dy)), int(round((xx - d["x"][0]) / dx))
        if 0 <= i < z.shape[0] and 0 <= j < z.shape[1] and keep[i, j]:
            lat_pts.append((i, j))
# node 0 is the base; nodes 1.. are lattice points
pts = [base_pt] + lat_pts
P = len(pts)
pi = np.array([p[0] for p in pts]); pj = np.array([p[1] for p in pts])
pnode = idx[pi, pj]
pz = z[pi, pj]
px, py = X[pi, pj], Y[pi, pj]
zones = [np.nonzero(base_patch[keep])[0]] + [zone_cells(i, j, ZONE_M) for i, j in lat_pts]
print(f"valid area {n * cell_acres:,.0f} acres, {n:,} cells; {P - 1} lattice points + base; "
      f"transition height {Z_T:.0f} m (rule: {args.zone_rule})")


def bfs_set(G, src):
    s = np.zeros(G.shape[0], bool)
    s[breadth_first_order(G, src, directed=True, return_predecessors=False)] = True
    return s


fwd, bwd = {}, {}            # fwd[lv][p]: cells reachable downhill from point p (packed bits)
for lv in LEVELS:            # bwd[lv][p]: cells that can reach point p's zone downhill
    G = downhill_graph(G_MAX[lv])
    GT = G.T.tocsr()
    # augmented reverse graph: one extra node per point, with edges to its zone cells
    zr = np.concatenate([np.full(len(zc), n + k) for k, zc in enumerate(zones)])
    zc_ = np.concatenate(zones)
    A = sparse.bmat([[GT, None], [sparse.csr_matrix((np.ones(len(zr), np.int8), (zr - n, zc_)), shape=(P, n)), None]],
                    format="csr")
    A = sparse.csr_matrix((A.data, A.indices, A.indptr), shape=(n + P, n + P))
    fwd[lv] = np.array([np.packbits(bfs_set(G, pnode[k])) for k in range(P)])
    bwd[lv] = np.array([np.packbits(bfs_set(A, n + k)[:n]) for k in range(P)])
    print(f"  {lv}: {G.nnz:,} downhill steps; reach sets done")


def bit(packed, node):
    return (packed[node >> 3] >> (7 - (node & 7))) & 1


colorp = {lv: np.packbits(color[lv]) for lv in LEVELS}
basep = np.packbits(base_patch[keep])

# ---------------------------------------------------------------- candidate lifts
pairs = {lv: [] for lv in LEVELS}
for b in range(P):
    for t in range(1, P):
        rise = pz[t] - pz[b]
        L = np.hypot(px[t] - px[b], py[t] - py[b])
        if rise < MIN_RISE_M or L > args.max_length:
            continue
        s = np.linspace(0, 1, max(2, int(L // 10)))            # lift line inside the valid area
        li = np.round((py[b] + s * (py[t] - py[b]) - d["y"][0]) / dy).astype(int)
        lj = np.round((px[b] + s * (px[t] - px[b]) - d["x"][0]) / dx).astype(int)
        if not keep[li, lj].all():
            continue
        for lv in LEVELS:
            below = pz[t] <= Z_T
            if args.zone_rule != "none" and ((lv == "green" and not below) or (lv == "black" and below)
                                             or (lv == "blue" and args.zone_rule == "all" and not below)):
                continue                                        # A75: green below, black above
            if bit(bwd[lv][b], pnode[t]):                       # a level-lv way down from top to bottom
                pairs[lv].append((b, t))
pod = {}
for lv in LEVELS:
    pr = np.array(pairs[lv]) if pairs[lv] else np.zeros((0, 2), int)
    pairs[lv] = pr
    pod[lv] = fwd[lv][pr[:, 1]] & bwd[lv][pr[:, 0]] & colorp[lv]   # served cells of the lift's color
    print(f"  {lv}: {len(pr):,} candidate lifts")


def cross(p1, p2, q1, q2):
    """Do segments p1-p2 and q1-q2 cross? Shared end points don't count."""
    if {p1, p2} & {q1, q2}:
        return False
    A_, B_, C_, D_ = [np.array([px[k], py[k]]) for k in (p1, p2, q1, q2)]
    o = lambda a, b, c: np.sign((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]))
    return o(A_, B_, C_) != o(A_, B_, D_) and o(C_, D_, A_) != o(C_, D_, B_)


def reach_sets(lifts, lv):
    """Which chosen lifts can be reached from the base, and which lead back to it, at level lv.
    Lifts need no skiing ability; skiing between lifts uses level-lv ways down."""
    m = len(lifts)
    up = np.zeros(m, bool)       # bottom reachable from the base (so its top is too)
    back = np.zeros(m, bool)     # from its top a way leads back to the base (so from its bottom too)
    for _ in range(m + 1):
        for k, (b, t, _) in enumerate(lifts):
            if not up[k]:
                up[k] = b == 0 or bool((bwd[lv][b] & basep).any()) or any(
                    up[q] and bit(bwd[lv][b], pnode[lifts[q][1]]) for q in range(m))
            if not back[k]:
                back[k] = bool(bit(bwd[lv][0], pnode[t])) or any(
                    back[q] and bit(bwd[lv][lifts[q][0]], pnode[t]) for q in range(m))
    return up, back


# ---------------------------------------------------------------- greedy choice
chosen, steps = [], []
served = {lv: np.zeros_like(colorp[lv]) for lv in LEVELS}
for lv in LEVELS:
    for _ in range(QUOTA[lv]):
        pr = pairs[lv]
        gain = np.bitwise_count(pod[lv] & ~served[lv]).sum(1).astype(np.int64)
        order = np.argsort(-gain, kind="stable")
        pick = None
        up, back = reach_sets(chosen, lv)
        for k in order:
            if gain[k] == 0:
                break
            b, t = int(pr[k, 0]), int(pr[k, 1])
            if any((b, t) == (q[0], q[1]) or cross(b, t, q[0], q[1]) for q in chosen):
                continue                                        # one physical lift is chosen once
            ok_up = b == 0 or bool((bwd[lv][b] & basep).any()) or any(
                up[q] and bit(bwd[lv][b], pnode[chosen[q][1]]) for q in range(len(chosen)))
            ok_back = bool(bit(bwd[lv][0], pnode[t])) or any(
                back[q] and bit(bwd[lv][chosen[q][0]], pnode[t]) for q in range(len(chosen)))
            if ok_up and ok_back:
                pick = k
                break
        if pick is None:
            print(f"  {lv}: no further lift passes the checks")
            break
        b, t = int(pr[pick, 0]), int(pr[pick, 1])
        served[lv] |= pod[lv][pick]
        chosen.append((b, t, lv))
        steps.append((len(chosen), lv, b, t, int(gain[pick]) * cell_acres,
                      int(np.bitwise_count(served[lv]).sum()) * cell_acres))
        print(f"  lift {len(chosen):2d} {lv:5s}: {pz[b]:6.0f} -> {pz[t]:6.0f} m, serves {gain[pick] * cell_acres:6.0f} new acres")

# ---------------------------------------------------------------- checks on the final layout
lifts = chosen
names = []
cnt = {lv: 0 for lv in LEVELS}
for b, t, lv in lifts:
    cnt[lv] += 1
    names.append(f"{dict(green='G', blue='B', black='K')[lv]}{cnt[lv]}")   # K = black, as in print colors
checks = []
up3, back3 = reach_sets(lifts, "black")
checks.append(("everything_returns", bool(up3.all() and back3.all()),
               "every lift can be reached from the base and leads back to it (black level)"))
serve_ok = all(reach_sets(lifts, lv)[0][k] and reach_sets(lifts, lv)[1][k] for k, (_, _, lv) in enumerate(lifts))
checks.append(("each_lift_serves_its_level", bool(serve_ok),
               "each lift is reached from the base and leads back at its own level"))
cross_ok = not any(cross(lifts[p][0], lifts[p][1], lifts[q][0], lifts[q][1])
                   for p in range(len(lifts)) for q in range(p))
checks.append(("no_crossing", bool(cross_ok), "no two lift lines cross"))
best_drop = 0.0
for b, t, lv in lifts:
    reach = np.unpackbits(fwd["black"][t])[:n].astype(bool)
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
lift_rows = []
for k, (b, t, lv) in enumerate(lifts):
    L = float(np.hypot(px[t] - px[b], py[t] - py[b]))
    lift_rows.append([names[k], lv, *ll(b), round(float(pz[b]), 1), *ll(t), round(float(pz[t]), 1),
                      round(L), round(float(pz[t] - pz[b])), round(float(np.hypot(L, pz[t] - pz[b]))),
                      "base_area" if base_patch[pi[b], pj[b]] else "",
                      round(float(np.hypot(px[b] - px[0], py[b] - py[0]))), round(steps[k][4])])
with open((ho if not tag else res) / f"lifts{tag}.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["lift", "level", "bottom_lat", "bottom_lon", "bottom_elev_m", "top_lat", "top_lon", "top_elev_m",
                "horizontal_length_m", "rise_m", "slope_length_m", "bottom_at", "bottom_dist_to_base_m",
                "new_acres_served"])
    w.writerows(lift_rows)
if not tag:
    with open(ho / "lift_graph.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["from", "to", "kind", "easiest_level"])
        node_name = lambda k, end: "base" if (end == "bottom" and lifts[k][0] == 0) else f"{names[k]}_{end}"
        for k, (b, t, lv) in enumerate(lifts):
            w.writerow([node_name(k, "bottom"), f"{names[k]}_top", "lift", ""])
        targets = [("base", 0)] + [(f"{names[q]}_bottom", lifts[q][0]) for q in range(len(lifts)) if lifts[q][0] != 0]
        for k, (b, t, lv) in enumerate(lifts):
            for nm, p in targets:
                lvl = next((L_ for L_ in LEVELS if bit(bwd[L_][p], pnode[t])), None)
                if lvl:
                    w.writerow([f"{names[k]}_top", nm, "ski_link", lvl])
    shutil.copy(REPO / "models" / "development_area" / "results" / "valid_area_outline.csv", ho / "valid_area_outline.csv")
    with open(res / "greedy_steps.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["step", "lift", "level", "new_acres_served", "total_acres_served_at_level"])
        for s_, nm in zip(steps, names):
            w.writerow([s_[0], nm, s_[1], round(s_[4]), round(s_[5])])
with open(res / f"checks{tag}.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["check", "passed", "note"])
    w.writerows(checks)
tot = {lv: round(float(np.bitwise_count(colorp[lv]).sum()) * cell_acres) for lv in LEVELS}
with open(res / f"coverage{tag}.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["level", "lifts", "acres_of_color_in_valid_area", "acres_served", "share_served"])
    for lv in LEVELS:
        s_ = float(np.bitwise_count(served[lv]).sum()) * cell_acres
        w.writerow([lv, cnt[lv], tot[lv], round(s_), round(s_ / tot[lv], 3)])
np.savez_compressed(terrain.CACHE.parent / f"layout{tag}.npz", lifts=np.array([(b, t) for b, t, _ in lifts]),
                    levels=np.array([lv for *_, lv in lifts]), names=np.array(names), pi=pi, pj=pj, z_t=Z_T,
                    served=np.array([np.unpackbits(served[lv])[:n] for lv in LEVELS]))
for c_ in checks:
    print(c_)
