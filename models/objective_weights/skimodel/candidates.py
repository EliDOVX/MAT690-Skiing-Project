"""
Candidate generation: turn the terrain into a finite menu of possible lifts and trails.

The optimiser (optimize.py) never draws trails itself; it only chooses from this menu.
That keeps the optimisation a clean "pick a subset" problem, and keeps the terrain
physics (grades, path-finding) in one place.

Three kinds of STATIONS (graph nodes):
    base      - gentle, low ground where the resort village and first lifts go
    summit    - local high points (lift tops)
    junction  - a lattice of gentler mid-mountain points (lift bottoms/tops, trail finishes)

LIFT candidates:  straight lines from a lower station to a higher station that pass
                  length / rise / steepness limits (config.CandidateSpec).

TRAIL candidates: for every station that is the top of some lift, and for each
                  difficulty class, a least-cost downhill path to several lower
                  stations. The path cost rewards staying inside that class's grade
                  band, so a "green" search finds switchbacks and a "black" search
                  finds the fall line. Each trail is then RATED by its hardest
                  section (problem statement rule), which may differ from the class
                  it was searched for.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy import sparse
from scipy.ndimage import gaussian_filter, maximum_filter, minimum_filter
from scipy.sparse.csgraph import dijkstra

from .config import Config
from .terrain import Terrain

CLASS_NAMES = ("beginner", "intermediate", "advanced")

# 16-neighbourhood: 8 king moves + 8 knight moves. Knight moves let a path traverse
# across the slope at shallower angles, which is how real green runs keep grades down.
OFFSETS = [(di, dj) for di in (-2, -1, 0, 1, 2) for dj in (-2, -1, 0, 1, 2)
           if (di, dj) != (0, 0) and max(abs(di), abs(dj)) <= 2
           and not (abs(di) == 2 and abs(dj) == 2) and not (abs(di) == 2 and dj == 0)
           and not (di == 0 and abs(dj) == 2)]


@dataclass
class Candidates:
    stations: pd.DataFrame      # id, cell, kind, elev_m, east_m, north_m
    lifts: pd.DataFrame         # id, bottom, top, horiz_m, rise_m, slope_len_m, cost_musd
    trails: pd.DataFrame        # id, top, end, searched_class, rated_class, length_m, drop_m, ...
    trail_cells: list           # trail id -> np.array of flat cell ids along the path
    trail_stations: list        # trail id -> np.array of station ids the trail passes
    incidence: sparse.csr_matrix  # (n_trails, n_cells) 1 if trail uses the cell


# ----------------------------------------------------------------------------- stations
def find_stations(T: Terrain, cfg: Config) -> pd.DataFrame:
    c = cfg.candidates
    elev = np.where(T.usable, T.elev, -np.inf)
    rows = []

    # Summits: local maxima of elevation inside the ranch.
    w = int(round(c.summit_window_m / T.cell)) | 1
    is_max = (elev == maximum_filter(elev, size=w)) & T.ranch
    is_max &= T.elev > c.min_base_elev_m + c.lift_min_rise_m
    for i, j in zip(*np.nonzero(is_max)):
        rows.append((T.flat(i, j), "summit"))

    # Junctions: a regular lattice, each point snapped to the gentlest cell nearby.
    step = int(round(c.junction_spacing_m / T.cell))
    slope = np.where(T.ranch, T.slope, np.inf)
    gentle = minimum_filter(slope, size=5)
    for i in range(step // 2, T.shape[0], step):
        for j in range(step // 2, T.shape[1], step):
            if not T.ranch[i, j] or gentle[i, j] > c.junction_max_grade:
                continue
            win = slope[max(i - 2, 0):i + 3, max(j - 2, 0):j + 3]
            di, dj = np.unravel_index(np.argmin(win), win.shape)
            ii, jj = max(i - 2, 0) + di, max(j - 2, 0) + dj
            if T.elev[ii, jj] >= c.min_base_elev_m:
                rows.append((T.flat(ii, jj), "junction"))

    # Bases: the lowest gentle cells, at least 2 km apart from each other.
    ok = T.ranch & (T.slope <= c.base_max_grade) & (T.elev >= c.min_base_elev_m)
    cand = np.flatnonzero(ok.ravel())
    cand = cand[np.argsort(T.elev.ravel()[cand])]
    bases = []
    for cell in cand:
        x, y = T.xy(cell)
        if all(np.hypot(x - bx, y - by) > 2000 for bx, by in (T.xy(b) for b in bases)):
            bases.append(cell)
        if len(bases) == c.n_base_candidates:
            break
    rows += [(b, "base") for b in bases]

    df = pd.DataFrame(rows, columns=["cell", "kind"]).drop_duplicates("cell", keep="last")
    df["elev_m"] = T.elev.ravel()[df.cell]
    df["east_m"], df["north_m"] = T.xy(df.cell.to_numpy())
    return df.reset_index(drop=True).rename_axis("id").reset_index()


# -------------------------------------------------------------------------------- lifts
def find_lifts(T: Terrain, st: pd.DataFrame, cfg: Config) -> pd.DataFrame:
    c, o = cfg.candidates, cfg.objective
    xs, ys, zs = st.east_m.to_numpy(), st.north_m.to_numpy(), st.elev_m.to_numpy()
    can_top = st.kind.isin(["summit", "junction"]).to_numpy()
    rows = []
    for b in st.itertuples():
        if b.kind == "summit":
            continue
        dx, dy = xs - b.east_m, ys - b.north_m
        horiz = np.hypot(dx, dy)
        rise = zs - b.elev_m
        ok = (can_top & (rise >= c.lift_min_rise_m) & (rise <= c.lift_max_rise_m)
              & (horiz >= c.lift_min_len_m) & (horiz <= c.lift_max_len_m)
              & (100 * rise / np.maximum(horiz, 1) <= c.lift_max_mean_grade))
        idx = np.flatnonzero(ok)
        idx = [k for k in idx if _line_inside(T, b.east_m, b.north_m, xs[k], ys[k])]
        if not idx:
            continue
        # Keep the biggest-rise option in each of 8 compass sectors, then the best few.
        sector = ((np.degrees(np.arctan2(dx[idx], dy[idx])) + 360) % 360 // 45).astype(int)
        best = {}
        for k, s in zip(idx, sector):
            if s not in best or rise[k] > rise[best[s]]:
                best[s] = k
        for k in sorted(best.values(), key=lambda k: -rise[k])[: c.lifts_per_bottom]:
            slope_len = float(np.hypot(horiz[k], rise[k]))
            rows.append((b.id, k, horiz[k], rise[k], slope_len,
                         o.lift_fixed_cost_musd + o.lift_cost_per_km_musd * slope_len / 1000))
    df = pd.DataFrame(rows, columns=["bottom", "top", "horiz_m", "rise_m", "slope_len_m", "cost_musd"])
    return df.rename_axis("id").reset_index()


def _line_inside(T: Terrain, x0, y0, x1, y1, n=25) -> bool:
    t = np.linspace(0, 1, n)
    j = np.round((x0 + t * (x1 - x0) - T.east0) / T.cell).astype(int)
    i = np.round((y0 + t * (y1 - y0) - T.north0) / T.cell).astype(int)
    return bool(T.usable[i, j].all())


# ------------------------------------------------------------------------------- trails
def _grade_band(cls: int, cfg: Config) -> tuple[float, float]:
    p = cfg.problem
    return [(p.flat_max_grade, p.beginner_max_grade),
            (p.beginner_max_grade, p.intermediate_max_grade),
            (p.intermediate_max_grade, 100.0)][cls]  # >100 % (45 deg) treated as cliff


def _build_graph(T: Terrain, cls: int, cfg: Config):
    """Directed graph over usable cells; edge cost = distance x penalty for leaving the grade band."""
    c = cfg.candidates
    lo, hi = _grade_band(cls, cfg)
    node_of = -np.ones(T.shape, dtype=np.int64)
    ii, jj = np.nonzero(T.usable)
    node_of[ii, jj] = np.arange(len(ii))
    src, dst, w = [], [], []
    for di, dj in OFFSETS:
        i2, j2 = ii + di, jj + dj
        inb = (i2 >= 0) & (i2 < T.shape[0]) & (j2 >= 0) & (j2 < T.shape[1])
        a = np.flatnonzero(inb)
        b = node_of[i2[inb], j2[inb]]
        keep = b >= 0
        a, b = a[keep], b[keep]
        d = T.cell * np.hypot(di, dj)
        g = 100 * (T.elev[ii[a], jj[a]] - T.elev[ii[b], jj[b]]) / d   # downhill grade, %
        keep = g >= -100 * c.uphill_tolerance
        a, b, g = a[keep], b[keep], g[keep]
        over = np.maximum(0, g - hi) / 100
        under = np.maximum(0, lo - g) / 100
        cost = d * (1 + c.over_grade_penalty * over + c.under_grade_penalty * under)
        src.append(a); dst.append(b); w.append(cost)
    n = len(ii)
    G = sparse.csr_matrix((np.concatenate(w), (np.concatenate(src), np.concatenate(dst))), shape=(n, n))
    return G, node_of, T.flat(ii, jj)


def rate_trail(cells: np.ndarray, T: Terrain, cfg: Config) -> tuple[float, int, float, float]:
    """Return (hardest-section grade %, rated class 0/1/2 or -1 if too flat, length m, drop m)."""
    i, j = T.ij(cells)
    z = T.elev[i, j]
    seg = T.cell * np.hypot(np.diff(i), np.diff(j))
    k = cfg.terrain.section_edges
    if len(seg) < k:
        return 0.0, -1, float(seg.sum()), float(z[0] - z[-1])
    # Grade over each window of k consecutive edges (a ~100 m "section").
    dz = z[:-k] - z[k:]
    dl = np.convolve(seg, np.ones(k), "valid")
    hardest = float(np.max(100 * dz / dl))
    p = cfg.problem
    if hardest < p.flat_max_grade:
        rated = -1
    elif hardest <= p.beginner_max_grade:
        rated = 0
    elif hardest <= p.intermediate_max_grade:
        rated = 1
    else:
        rated = 2
    return hardest, rated, float(seg.sum()), float(z[0] - z[-1])


def find_trails(T: Terrain, st: pd.DataFrame, lifts: pd.DataFrame, cfg: Config, verbose=True):
    c = cfg.candidates
    tops = np.unique(lifts.top.to_numpy())
    xs, ys, zs = st.east_m.to_numpy(), st.north_m.to_numpy(), st.elev_m.to_numpy()
    st_cells = st.cell.to_numpy()
    is_base = (st.kind == "base").to_numpy()

    # Raster marking which station (if any) sits in / next to each cell.
    station_at = -np.ones(T.shape[0] * T.shape[1], dtype=np.int64)
    for sid, cell in zip(st.id, st_cells):
        i, j = T.ij(cell)
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1):
                if 0 <= i + di < T.shape[0] and 0 <= j + dj < T.shape[1]:
                    station_at[T.flat(i + di, j + dj)] = sid

    rows, cells_list, seen = [], [], set()
    rng = np.random.default_rng(c.seed)
    rounds = [(cls, r) for cls in range(3) for r in range(1 + c.path_variant_rounds)]
    graphs = {}
    for cls, rnd in rounds:
        if cls not in graphs:
            graphs[cls] = _build_graph(T, cls, cfg)
        G, node_of, node_cell = graphs[cls]
        if rnd > 0:  # perturbed copy of the cost surface -> alternative lines down the face
            noise = gaussian_filter(rng.standard_normal(T.shape), c.path_variant_smoothing_cells)
            noise = 1 + c.path_variant_amplitude * noise / np.abs(noise).max()
            G = G.copy()
            G.data *= noise.ravel()[node_cell[G.indices]]
        src_nodes = node_of.ravel()[st_cells[tops]]
        dist, pred = dijkstra(G, directed=True, indices=src_nodes, return_predecessors=True)
        tgt_nodes = node_of.ravel()[st_cells]
        for r, top in enumerate(tops):
            drop = zs[top] - zs
            horiz = np.hypot(xs - xs[top], ys - ys[top])
            cost = dist[r, tgt_nodes]
            ok = (drop >= c.trail_min_drop_m) & (horiz <= c.trail_max_horiz_m) & np.isfinite(cost)
            idx = np.flatnonzero(ok)
            if len(idx) == 0:
                continue
            # Rank finishes by how well the path fits the class (cost per metre of drop,
            # normalised by straight-line length), always keeping reachable bases.
            fit = cost[idx] / np.maximum(horiz[idx], 1)
            order = idx[np.lexsort((fit, ~is_base[idx]))]
            chosen = []
            for k in order:
                if len(chosen) >= c.trail_targets_per_class:
                    break
                if all(np.hypot(xs[k] - xs[q], ys[k] - ys[q]) > 400 for q in chosen):
                    chosen.append(k)
            for k in chosen:
                path = _walk(pred[r], src_nodes[r], tgt_nodes[k])
                cells = node_cell[path]
                key = hash(cells.tobytes())
                if key in seen:
                    continue
                seen.add(key)
                hardest, rated, length, dz = rate_trail(cells, T, cfg)
                if rated < 0:
                    continue
                rows.append((top, k, cls, rated, hardest, length, dz,
                             float(T.snow.ravel()[cells].mean())))
                cells_list.append(cells)
        if verbose:
            print(f"  trails: class {CLASS_NAMES[cls]:<12} round {rnd} -> {len(rows)} candidate trails")

    trails = pd.DataFrame(rows, columns=["top", "end", "searched_class", "rated_class",
                                         "hardest_grade_pct", "length_m", "drop_m", "snow_mean"])
    trails = trails.rename_axis("id").reset_index()
    trail_stations = [np.unique(station_at[cells][station_at[cells] >= 0]) for cells in cells_list]
    # Incidence matrix: entry (trail, cell) = metres of that trail attributed to the cell
    # (length of the path step that enters the cell). Summing a row gives the trail length;
    # multiplying by a 0/1 "cell not yet used" vector gives the NEW length a trail adds.
    ncell = T.shape[0] * T.shape[1]
    indptr = np.cumsum([0] + [len(x) for x in cells_list])
    data = np.concatenate([_step_lengths(cells, T) for cells in cells_list])
    inc = sparse.csr_matrix((data, np.concatenate(cells_list), indptr),
                            shape=(len(cells_list), ncell))
    return trails, cells_list, trail_stations, inc


def _step_lengths(cells: np.ndarray, T: Terrain) -> np.ndarray:
    i, j = T.ij(cells)
    return np.r_[0.0, T.cell * np.hypot(np.diff(i), np.diff(j))]


def _walk(pred_row: np.ndarray, src: int, tgt: int) -> np.ndarray:
    path = [tgt]
    while path[-1] != src:
        path.append(pred_row[path[-1]])
    return np.array(path[::-1])


# ------------------------------------------------------------------------------- driver
def generate_candidates(T: Terrain, cfg: Config, verbose=True) -> Candidates:
    st = find_stations(T, cfg)
    lifts = find_lifts(T, st, cfg)
    if verbose:
        print(f"  stations: {len(st)} ({st.kind.value_counts().to_dict()}), lift options: {len(lifts)}")
    trails, cells, tst, inc = find_trails(T, st, lifts, cfg, verbose)
    return Candidates(st, lifts, trails, cells, tst, inc.tocsr())
