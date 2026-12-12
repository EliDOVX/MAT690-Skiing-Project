"""Compare the 10 m elevation data and the GeoPDF boundary (docs/notes/elevation_data.md)
with the inputs and outputs of the trail-design model (models/trail_design/,
removed from main 2026-12-12; in git history at commit eda133c: check out that commit to rerun this script).

Run from the repository root:
    python3 data/scripts/compare_with_trail_design.py

Needs the two caches the other scripts build:
    data/cache/usgs_3dep_13_mapextent.tif   python3 data/scripts/elevation_10m.py
    data/cache/dem.npz                       cd models/trail_design && python3 -m src.dem

What it does, in words:
  A. Elevation. The trail-design model uses AWS Terrain Tiles (zoom 13, about 11 m
     pixels here) resampled to a 15 m grid. At the centre of every cell of that grid
     we read the 10 m USGS data and take the difference. We also slide the 10 m data
     by whole 5 m steps (up to 60 m) and find the shift that makes the two agree
     best, to see whether the 15 m grid is offset on the ground. Finally we compare
     the trail-design model's `top_elev_m` for each trail with the 10 m data.
  B. Boundary. The trail-design model traced the ranch from a picture of the map and
     placed it by its own georeference (scale from the section lines, offset from
     the streams). We rasterize the exact outline (the map's own vector lines,
     placed by the map's own georeference) on the same 15 m grid and compare cell
     by cell, then find the whole-cell shift of the traced mask that matches best.
  C. Trails. We count the trail pixels of the winning design that fall outside the
     exact outline, by trail. We also measure each trail's steepest 50 m grade on both
     data sets with one approximate method (see max_grade) and ask which ratings
     would change if the difficulty score moved by the change in grade alone.

Writes:
    data/trail_design_comparison.csv          one row per check (quantity, value, note)
    data/trail_design_comparison_shift.csv    elevation-shift search (dx_m, dy_m, rms_m)
    data/trail_design_comparison_by_tile.csv  the same, one web tile at a time
    data/trail_design_trails_vs_10m.csv       per trail: top elevation and pixels outside
    figures/inputs/trail_design_comparison.png
"""
import csv
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import elevation_10m as E  # noqa: E402  (my 10 m script: DEM loader and exact boundary)

ROOT = E.ROOT
TD = os.path.join(ROOT, "models", "trail_design", "results")
OUT_DATA = os.path.join(ROOT, "data")
OUT_FIG = os.path.join(ROOT, "figures", "inputs")

# The trail-design grid, as models/trail_design/src/dem.py builds it and as
# models/trail_design/results/README.md documents it (row 0 = north in the CSVs).
LAT_MIN, LAT_MAX, LON_MIN, LON_MAX = 40.95, 41.17, -111.93, -111.70
STEP = 15.0
R_EARTH = 6371008.8
LAT0 = (LAT_MIN + LAT_MAX) / 2
KY = np.radians(1) * R_EARTH                      # m per degree latitude
KX = KY * np.cos(np.radians(LAT0))                # m per degree longitude at the centre
M2_PER_ACRE = 4046.8564224


def td_grid():
    d = np.load(os.path.join(ROOT, "data", "cache", "dem.npz"))
    z = d["z"][::-1].astype(np.float64)          # flip so row 0 = north, as in the CSVs
    n_r, n_c = z.shape
    lat = LAT_MIN + (n_r - 1 - np.arange(n_r)) * STEP / KY
    lon = LON_MIN + np.arange(n_c) * STEP / KX
    assert abs(float(d["kx"]) - KX) < 1e-6 and abs(float(d["ky"]) - KY) < 1e-6
    return z, lon, lat


def td_mask(shape):
    m = np.zeros(shape, bool)
    with open(os.path.join(TD, "bounded_area_rows.csv")) as f:
        for r in csv.DictReader(f):
            m[int(r["row"]), int(r["col_start"]):int(r["col_end"]) + 1] = True
    return m


def exact_masks(lon, lat):
    """Exact outline on the 15 m grid: (main ranch minus outparcel, detached parcels)."""
    from matplotlib.path import Path
    geo = E.MapGeoref(E.PDF)
    LON, LAT = np.meshgrid(lon, lat)
    pts = np.column_stack([LON.ravel(), LAT.ravel()])
    main = np.zeros(LON.size, bool)
    det = np.zeros(LON.size, bool)
    out = np.zeros(LON.size, bool)
    for name, page_pts in E.boundary_shapes(E.PDF):
        ll = np.array([geo.page_to_lonlat(x, y) for x, y in page_pts])
        inside = Path(ll).contains_points(pts)
        if name.startswith("main"):
            main |= inside
        elif name.startswith("detached"):
            det |= inside
        else:
            out |= inside
    sh = LON.shape
    return (main & ~out).reshape(sh), det.reshape(sh)


def jaccard(a, b):
    return (a & b).sum() / (a | b).sum()


def shift(m, dr, dc):
    """Shift a boolean grid by dr rows (south) and dc columns (east), filling with False."""
    o = np.zeros_like(m)
    H, W = m.shape
    o[max(dr, 0):H + min(dr, 0), max(dc, 0):W + min(dc, 0)] = \
        m[max(-dr, 0):H + min(-dr, 0), max(-dc, 0):W + min(-dc, 0)]
    return o


RATINGS = ["green", "blue", "black"]
GRADE_WINDOW_M = 50.0   # models/trail_design/src/config.py: steepest 50 m stretch


def max_grade(rr, cc, z15, dem10, lon, lat):
    """Approximate steepest 50 m mean grade of one trail on each data set.

    The trail-design model measures max_grade on the finely traced path, which
    trail_pixels.csv does not keep; it keeps only the 15 m cells. So this follows the
    smoothed line through the cell centres, resampled every 5 m, takes the grade between
    consecutive points and the largest 50 m (10-point) running mean. The same path and
    method are used for both data sets, so their difference shows the effect of the
    data alone. Returns (grade on the 15 m grid, grade on the 10 m data)."""
    from scipy.ndimage import map_coordinates, uniform_filter1d
    # A 3-cell running mean takes the corners off the cell staircase. Tested with 1, 3,
    # 5 and 7 cells: 3 reproduces trails.csv max_grade best (correlation 0.93, against
    # 0.82, 0.89, 0.81), and the 10 m minus 15 m median stays between +0.04 and +0.06.
    rr = uniform_filter1d(rr.astype(float), 3, mode="nearest")
    cc = uniform_filter1d(cc.astype(float), 3, mode="nearest")
    s = np.r_[0, np.cumsum(np.hypot(np.diff(rr), np.diff(cc)) * STEP)]
    sf = np.arange(0, s[-1], 5.0)
    rf, cf = np.interp(sf, s, rr), np.interp(sf, s, cc)
    za = map_coordinates(z15, [rf, cf], order=1)
    zb = dem10.at(np.interp(cf, np.arange(len(lon)), lon), np.interp(rf, np.arange(len(lat)), lat))
    w = int(GRADE_WINDOW_M / 5.0)

    def mg(z):
        g = -np.diff(z) / 5.0
        return float(np.convolve(g, np.ones(w) / w, "valid").max()) if len(g) >= w else float(g.max())
    return mg(za), mg(zb)


def write_csv(name, header, rows):
    with open(os.path.join(OUT_DATA, name), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def main():
    z15, lon, lat = td_grid()
    LON, LAT = np.meshgrid(lon, lat)
    dem10 = E.Dem(*E.load_dem(LON_MIN, LAT_MIN, LON_MAX, LAT_MAX))
    tdm = td_mask(z15.shape)
    exm, det = exact_masks(lon, lat)
    cell_acres = STEP * STEP / M2_PER_ACRE
    rows = []

    def rec(q, v, note):
        rows.append((q, v, note))
        print(f"{q:42s} {v}")

    # ---------------- A. elevation ----------------
    # 10 m data at every 15 m cell centre inside the exact ranch, plus a 1 km margin is
    # not needed: the comparison is only about the ranch.
    z10 = dem10.at(LON, LAT)
    d = (z15 - z10)[exm]
    rec("cells_compared", int(exm.sum()), "15 m cells inside the exact ranch outline")
    rec("elev_diff_mean_m", round(float(d.mean()), 2), "15 m grid minus 10 m data")
    rec("elev_diff_median_abs_m", round(float(np.median(abs(d))), 2), "")
    rec("elev_diff_p95_abs_m", round(float(np.percentile(abs(d), 95)), 2), "")
    rec("elev_diff_p99_abs_m", round(float(np.percentile(abs(d), 99)), 2), "")
    rec("elev_diff_max_abs_m", round(float(abs(d).max()), 1), "")

    # Shift search: read the 10 m data at (cell + shift) and compare with the 15 m grid.
    sh_rows, best = [], (np.inf, 0, 0)
    sel = np.flatnonzero(exm.ravel())[::7]                 # every 7th cell is plenty
    la, lo, zz = LAT.ravel()[sel], LON.ravel()[sel], z15.ravel()[sel]
    for dx in range(-60, 61, 5):
        for dy in range(-60, 61, 5):
            r = float(np.sqrt(np.mean((zz - dem10.at(lo + dx / KX, la + dy / KY)) ** 2)))
            sh_rows.append((dx, dy, round(r, 3)))
            if r < best[0]:
                best = (r, dx, dy)
    write_csv("trail_design_comparison_shift.csv", ["dx_m", "dy_m", "rms_m"], sh_rows)
    rms0 = [r for x, y, r in sh_rows if x == 0 and y == 0][0]
    rec("elev_rms_no_shift_m", round(rms0, 2), "RMS difference with no shift")
    rec("elev_best_shift_m", f"{best[1]} E, {best[2]} N",
        "shift of the 10 m data that best matches the 15 m grid (5 m steps)")
    rec("elev_rms_best_shift_m", round(best[0], 2), "")

    # The same search tile by tile. The 15 m grid is resampled from 256 x 256 px web
    # tiles (zoom 13, about 3.7 km wide here); panel B of the figure shows patches that
    # follow the tile edges, so each tile with at least 3,000 ranch cells is checked on its own.
    n = 2 ** 13
    tx = np.floor((LON + 180) / 360 * n).astype(int)
    ty = np.floor((1 - np.arcsinh(np.tan(np.radians(LAT))) / np.pi) / 2 * n).astype(int)
    tile_rows = []
    for kx, ky in sorted(set(zip(tx[exm], ty[exm]))):
        m = exm & (tx == kx) & (ty == ky)
        if m.sum() < 3000:
            continue
        lo, la, zz = LON[m], LAT[m], z15[m]
        dz0 = zz - dem10.at(lo, la)
        tb = (np.inf, 0, 0)
        for dx in range(-60, 61, 5):
            for dy in range(-60, 61, 5):
                r = float(np.sqrt(np.mean((zz - dem10.at(lo + dx / KX, la + dy / KY)) ** 2)))
                if r < tb[0]:
                    tb = (r, dx, dy)
        tile_rows.append((kx, ky, int(m.sum()), round(float(lo.mean()), 4), round(float(la.mean()), 4),
                          round(float(dz0.mean()), 2), round(float(np.sqrt(np.mean(dz0 ** 2))), 2),
                          tb[1], tb[2], round(tb[0], 2)))
    write_csv("trail_design_comparison_by_tile.csv",
              ["tile_x", "tile_y", "cells", "mean_lon", "mean_lat", "mean_diff_m", "rms_no_shift_m",
               "best_dx_m", "best_dy_m", "rms_best_shift_m"], tile_rows)
    rec("tile_mean_diff_range_m", f"{min(r[5] for r in tile_rows)} to {max(r[5] for r in tile_rows)}",
        "mean of (15 m minus 10 m) per web tile")
    rec("tile_best_shift_max_m", round(max(np.hypot(r[7], r[8]) for r in tile_rows), 1),
        "largest best-fit horizontal shift of any one tile")

    # Highest and lowest point and relief, each DEM, each boundary.
    for nm, m in (("traced", tdm), ("exact", exm)):
        for dn, zg in (("15m", z15), ("10m", z10)):
            lo_, hi_ = float(zg[m].min()), float(zg[m].max())
            rec(f"relief_{nm}_boundary_{dn}_dem", f"{lo_:.0f} to {hi_:.0f} m = {(hi_ - lo_) * 3.28084:.0f} ft",
                "elevations at 15 m cell centres; the problem says 4,750 ft")

    # ---------------- B. boundary ----------------
    rec("area_traced_acres", round(tdm.sum() * cell_acres), "bounded_area_rows.csv")
    rec("area_exact_main_acres", round(exm.sum() * cell_acres),
        "exact main ranch minus outparcel, on the 15 m grid")
    rec("area_exact_detached_acres", round(det.sum() * cell_acres),
        "the three small detached squares, left out of the traced mask")
    rec("jaccard_no_shift", round(float(jaccard(tdm, exm)), 3), "overlap / union")
    only_t, only_e = tdm & ~exm, exm & ~tdm
    rec("acres_traced_not_exact", round(only_t.sum() * cell_acres), "")
    rec("acres_exact_not_traced", round(only_e.sum() * cell_acres), "")
    bj = (0, 0, 0)
    for dr in range(-15, 16):
        for dc in range(-15, 16):
            j = jaccard(shift(tdm, dr, dc), exm)
            if j > bj[0]:
                bj = (j, dr, dc)
    rec("traced_mask_best_shift_m", f"{bj[2] * STEP:.0f} E, {-bj[1] * STEP:.0f} N",
        "whole-cell shift of the traced mask that best matches the exact outline")
    rec("jaccard_best_shift", round(float(bj[0]), 3), "")

    # Distance from each cell of the traced edge to the exact edge, and the reverse.
    from scipy import ndimage as ndi
    edge = lambda m: m & ~ndi.binary_erosion(m)
    de = ndi.distance_transform_edt(~edge(exm)) * STEP
    dt = ndi.distance_transform_edt(~edge(tdm)) * STEP
    a, b = de[edge(tdm)], dt[edge(exm)]
    rec("edge_dist_median_m", round(float(np.median(np.r_[a, b])), 1),
        "distance between the two outlines, both directions, edge cells of the 15 m grid")
    rec("edge_dist_p95_m", round(float(np.percentile(np.r_[a, b], 95)), 1), "")
    rec("edge_dist_max_m", round(float(max(a.max(), b.max())), 1), "")

    # The map's parcel lines are 3.12 pt wide; at the map scale the trail-design model
    # found (1:74,942) that is 3.12 / 72 * 0.0254 * 74942 = 82 m on the ground. The
    # trace fills the whole line, so its mask should reach about 41 m past the exact
    # outline (the line's centre). Test: shrink the traced mask by 2 cells (30 m) and
    # repeat the shift search.
    er = ndi.binary_erosion(tdm, iterations=2)
    be = (0, 0, 0)
    for dr in range(-6, 7):
        for dc in range(-6, 7):
            j = jaccard(shift(er, dr, dc), exm)
            if j > be[0]:
                be = (j, dr, dc)
    rec("eroded_30m_acres", round(er.sum() * cell_acres), "traced mask shrunk by 2 cells")
    rec("eroded_30m_jaccard_no_shift", round(float(jaccard(er, exm)), 3), "")
    rec("eroded_30m_best_shift_m", f"{be[2] * STEP:.0f} E, {-be[1] * STEP:.0f} N", "")
    rec("eroded_30m_jaccard_best_shift", round(float(be[0]), 3), "")

    # ---------------- C. trails ----------------
    tp = {}
    with open(os.path.join(TD, "trail_pixels.csv")) as f:
        for r in csv.DictReader(f):
            tp.setdefault(int(r["trail_id"]), []).append((int(r["order"]), int(r["row"]), int(r["col"])))
    trows, n_all, n_out = [], 0, 0
    with open(os.path.join(TD, "trails.csv")) as f:
        for r in csv.DictReader(f):
            t = int(r["trail_id"])
            px = sorted(tp[t])
            rr = np.array([p[1] for p in px])
            cc = np.array([p[2] for p in px])
            out = int((~exm[rr, cc]).sum())
            n_all += len(px)
            n_out += out
            top10 = float(dem10.at(lon[cc[:1]], lat[rr[:1]])[0])
            g15, g10 = max_grade(rr, cc, z15, dem10, lon, lat)
            D = float(r["difficulty"])
            new_rating = RATINGS[int(np.digitize(D + g10 - g15, [0.25, 0.40]))]
            trows.append((t, r["rating"], len(px), out, round(out / len(px), 3),
                          r["top_elev_m"], round(top10, 1), round(float(r["top_elev_m"]) - top10, 1),
                          r["max_grade"], round(g15, 3), round(g10, 3), r["difficulty"],
                          round(D + g10 - g15, 3), new_rating))
    write_csv("trail_design_trails_vs_10m.csv",
              ["trail_id", "rating", "n_pixels", "n_pixels_outside_exact", "share_outside",
               "top_elev_m_trail_design", "top_elev_m_10m", "difference_m",
               "max_grade_trail_design", "max_grade_approx_15m", "max_grade_approx_10m",
               "difficulty_trail_design", "difficulty_with_10m_grade", "rating_with_10m_grade"], trows)
    tops = np.array([r[7] for r in trows])
    rec("trail_pixels_total", n_all, "winning design, trail_pixels.csv")
    rec("trail_pixels_outside_exact", n_out, f"{100 * n_out / n_all:.2f} % of trail pixels")
    rec("trails_with_any_pixel_outside", sum(r[3] > 0 for r in trows), f"of {len(trows)} trails")
    rec("trails_more_than_10pct_outside", sum(r[4] > 0.10 for r in trows), "")
    dist_out = ndi.distance_transform_edt(~exm) * STEP     # metres outside the exact outline
    allr = np.array([p[1] for v in tp.values() for p in v])
    allc = np.array([p[2] for v in tp.values() for p in v])
    do = dist_out[allr, allc]
    rec("trail_pixels_outside_by_more_than_30m", int((do > 30).sum()), "")
    rec("trail_pixels_outside_by_more_than_60m", int((do > 60).sum()), "")
    rec("trail_pixel_farthest_outside_m", round(float(do.max()), 1), "")
    rec("trail_top_elev_diff_median_abs_m", round(float(np.median(abs(tops))), 1),
        "trails.csv top_elev_m minus the 10 m data at the trail's first pixel")
    rec("trail_top_elev_diff_max_abs_m", round(float(abs(tops).max()), 1), "")
    g_td = np.array([float(r[8]) for r in trows])
    g15 = np.array([r[9] for r in trows])
    g10 = np.array([r[10] for r in trows])
    rec("approx_vs_model_max_grade_median_abs", round(float(np.median(abs(g15 - g_td))), 3),
        "how well this script's approximate max grade (15 m data) reproduces trails.csv max_grade")
    rec("approx_vs_model_max_grade_corr", round(float(np.corrcoef(g15, g_td)[0, 1]), 3), "")
    rec("max_grade_10m_minus_15m_median", round(float(np.median(g10 - g15)), 3),
        "same approximate method on both data sets; positive = steeper on the 10 m data")
    rec("max_grade_10m_minus_15m_p90_abs", round(float(np.percentile(abs(g10 - g15), 90)), 3), "")
    rec("max_grade_10m_steeper_share", round(float(np.mean(g10 > g15)), 3), "share of trails")
    changed = [r for r in trows if r[13] != r[1]]
    rec("ratings_changed_by_10m_grade", len(changed),
        f"of {len(trows)} trails, if difficulty moves by the change in max grade alone; "
        + ", ".join(f"{a}->{b}: {sum(1 for r in changed if (r[1], r[13]) == (a, b))}"
                    for a in RATINGS for b in RATINGS if a != b
                    and any((r[1], r[13]) == (a, b) for r in changed)))
    write_csv("trail_design_comparison.csv", ["quantity", "value", "note"], rows)

    # ---------------- figure ----------------
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import ListedColormap
    x_km = (lon - lon[0]) * KX / 1000
    y_km = (lat - lat[-1]) * KY / 1000
    ext = [x_km[0], x_km[-1], y_km[-1], y_km[0]]
    gy, gx = np.gradient(z10, STEP)
    shade = np.clip(0.6 - 0.5 * (gx - gy) / np.hypot(1, np.hypot(gx, gy)), 0, 1)
    r_idx, c_idx = np.nonzero(exm | tdm | det)
    r0, r1, c0, c1 = r_idx.min() - 40, r_idx.max() + 40, c_idx.min() - 40, c_idx.max() + 40
    fig, axes = plt.subplots(1, 3, figsize=(15, 9.5))
    ax = axes[0]
    ax.imshow(shade, cmap="gray", extent=ext, vmin=0, vmax=1)
    diff = np.zeros(z15.shape)
    diff[only_t] = 1
    diff[only_e] = 2
    diff[det] = 3
    ax.imshow(np.ma.masked_equal(diff, 0), extent=ext, interpolation="nearest",
              cmap=ListedColormap(["tab:orange", "tab:blue", "tab:purple"]), vmin=0.5, vmax=3.5)
    ax.contour(x_km, y_km, exm.astype(float), [0.5], colors="red", linewidths=0.8)
    ax.set_title("A. Boundaries: exact (red line)\norange = traced only, blue = exact only,\n"
                 "purple = detached parcels (not traced)", fontsize=10)
    ax = axes[1]
    dd = np.where(exm, z15 - z10, np.nan)
    im = ax.imshow(dd, cmap="RdBu_r", vmin=-15, vmax=15, extent=ext, interpolation="nearest")
    plt.colorbar(im, ax=ax, shrink=0.6, label="15 m grid minus 10 m data (m)")
    ax.set_title("B. Elevation difference inside the exact outline", fontsize=10)
    ax = axes[2]
    ax.imshow(shade, cmap="gray", extent=ext, vmin=0, vmax=1)
    ax.contour(x_km, y_km, exm.astype(float), [0.5], colors="red", linewidths=0.8)
    for t, px in tp.items():
        rr = np.array([p[1] for p in sorted(px)])
        cc = np.array([p[2] for p in sorted(px)])
        ax.plot(x_km[cc], y_km[rr], color="tab:green", lw=0.5)
        o = ~exm[rr, cc]
        ax.plot(x_km[cc[o]], y_km[rr[o]], ".", color="magenta", ms=2)
    ax.set_title(f"C. Winning design's trails (green); pixels outside\nthe exact outline (magenta): "
                 f"{n_out} of {n_all}", fontsize=10)
    for ax in axes:
        ax.set_xlim(x_km[c0], x_km[c1])
        ax.set_ylim(y_km[r1], y_km[r0])
        ax.set_xlabel("km east of the grid's west edge")
    axes[0].set_ylabel("km north of the grid's south edge")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT_FIG, "trail_design_comparison.png"), dpi=110)
    print("wrote figure")


if __name__ == "__main__":
    main()
