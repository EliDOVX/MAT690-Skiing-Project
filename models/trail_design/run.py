"""Run the whole trail-design model.

    cd models/trail_design && python run.py

Takes about 30 s (first run also downloads ~50 elevation tiles).

Outputs (all human-readable):
  results/bounded_area_rows.csv  output 1: the bounded area on the 15 m grid,
                                 one line per grid row: row, col_start, col_end
  results/trail_pixels.csv       output 2: every trail of the winning design
                                 as an ordered list of pixels (trail_id, order, row, col)
  results/trails.csv             one line per winning trail: rating, length, drop
  results/designs.csv            every candidate design: objective terms, win share
  results/RESULTS.md             summary written by this script
  figures/trail_design_map.png   both outputs drawn over contours
  figures/trail_design_win_share.png  win share of the top designs
  data/georeference.csv, data/bounded_area_outline.csv  (from boundary.py)

Pixel convention: 15 m grid, row 0 = NORTH edge, col 0 = WEST edge (image
convention). Row r, col c is at
  lat = 40.95 + (n_rows - 1 - r) * 15 / 111195,  lon = -111.93 + c * 15 / 83844
(see results/README.md).
"""
import csv

import numpy as np

from src import config as C
from src.dem import load_dem
from src.terrain import Terrain
from src.trails import build_pool
from src.grading import grade, RATINGS
from src.objective import TERMS
from src.optimize import sample_designs, win_counts

N_DESIGNS = 400
COLORS = dict(green="#2e9e44", blue="#1f5fd1", black="#111111")


def to_pixels(T, xy):
    """Metric (x, y) -> ordered, de-duplicated (row, col), row 0 = north."""
    i, j = T.to_ij(xy[:, 0], xy[:, 1])
    px = np.c_[T.z.shape[0] - 1 - np.round(i).astype(int), np.round(j).astype(int)]
    keep = np.r_[True, np.any(np.diff(px, axis=0) != 0, axis=1)]
    return px[keep]


def write_csv(path, header, rows):
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def main():
    rng = np.random.default_rng(C.RANDOM_SEED)
    T = Terrain(load_dem())
    C.OUT.mkdir(exist_ok=True)
    C.FIG.mkdir(exist_ok=True)

    # ---- output 1: bounded area as row runs -----------------------------
    img = T.mask[::-1]
    runs = []
    for r in range(img.shape[0]):
        d = np.diff(np.r_[0, img[r].astype(int), 0])
        for a, b in zip(np.nonzero(d == 1)[0], np.nonzero(d == -1)[0] - 1):
            runs.append((r, a, b))
    write_csv(C.OUT / "bounded_area_rows.csv", ["row", "col_start", "col_end"], runs)

    # ---- candidate trails, graded ---------------------------------------
    nodes, pool = build_pool(T, rng)
    for t in pool:
        grade(T, t)

    # ---- designs, objective, weight sampling ----------------------------
    designs = sample_designs(T, pool, N_DESIGNS, rng)
    wins = win_counts(designs, rng)
    wins_hard = win_counts(designs, rng, feasible_only=True)
    share, share_hard = wins / wins.sum(), wins_hard / wins_hard.sum()
    best = int(np.argmax(wins))

    write_csv(C.OUT / "designs.csv",
              ["design", "n_trails", "total_km", "len_std_km", "share_green", "share_blue",
               "share_black", "split_mse", "meets_160km", "olympic_ok", "win_share",
               "win_share_hard"],
              [[k, -m["n_trails"], round(m["total_km"], 1), round(-m["len_std"], 3),
                round(m["share_green"], 3), round(m["share_blue"], 3), round(m["share_black"], 3),
                round(m["split_mse"], 5), int(not m["fail_160"]), int(not m["fail_oly"]),
                round(share[k], 4), round(share_hard[k], 4)]
               for k, m in ((k, d["terms"]) for k, d in enumerate(designs))])

    # ---- output 2: winning trails ---------------------------------------
    win = sorted((pool[k] for k in designs[best]["trails"]), key=lambda t: -t.z[0])
    pix_rows, trail_rows = [], []
    for n, t in enumerate(win):
        px = to_pixels(T, t.xy_fine)
        pix_rows += [(n, k, int(r), int(c)) for k, (r, c) in enumerate(px)]
        trail_rows.append((n, t.rating, round(t.length_m), round(t.plan_m), round(t.drop_m),
                           round(float(t.z[0])), round(t.max_grade, 3), round(t.difficulty, 3),
                           "fall line" if t.target is None else t.target, len(px)))
    write_csv(C.OUT / "trail_pixels.csv", ["trail_id", "order", "row", "col"], pix_rows)
    write_csv(C.OUT / "trails.csv",
              ["trail_id", "rating", "length_m", "plan_length_m", "drop_m", "top_elev_m",
               "max_grade", "difficulty", "target_grade", "n_pixels"], trail_rows)

    report(T, nodes, pool, designs, share, share_hard, best, win)
    plot_map(T, win, designs[best]["terms"])
    plot_wins(share, designs)


def report(T, nodes, pool, designs, share, share_hard, best, win):
    m = designs[best]["terms"]
    n_ok = sum(1 for d in designs if not d["terms"]["fail_160"] and not d["terms"]["fail_oly"])
    top = np.argsort(share)[::-1][:5]
    pool_counts = {r: sum(t.rating == r for t in pool) for r in RATINGS}
    lines = [
        "# Trail-design results",
        "",
        "Written by `run.py`; do not edit by hand. Method: [README.md](README.md).",
        "",
        "## Bounded area (output 1)",
        "",
        f"- {T.mask.sum():,} cells of 15 m = {T.mask.sum() * 225 / 4046.86:,.0f} acres",
        f"- Elevation {T.z[T.mask].min():.0f} to {T.z[T.mask].max():.0f} m "
        f"(relief {(T.z[T.mask].max() - T.z[T.mask].min()) * 3.2808:,.0f} ft)",
        "- Pixels: `results/bounded_area_rows.csv`; lon/lat outline: `data/bounded_area_outline.csv`",
        "",
        "## Candidate trails",
        "",
        f"- {len(nodes)} start nodes, {len(pool)} candidate trails "
        f"(green {pool_counts['green']}, blue {pool_counts['blue']}, black {pool_counts['black']})",
        f"- {len(designs)} candidate designs; {n_ok} meet both the 160 km and Olympic checks",
        "",
        "## Winning design (output 2)",
        "",
        "| Quantity | Value |",
        "|---|---|",
        f"| Design id | {best} |",
        f"| Win share (weights sampled) | {share[best]:.1%} |",
        f"| Win share (binaries as hard constraints) | {share_hard[best]:.1%} |",
        f"| Trails | {len(win)} |",
        f"| Total length | {m['total_km']:.1f} km |",
        f"| Std-dev of trail length | {-m['len_std']:.2f} km |",
        f"| Green / blue / black share of length | {m['share_green']:.0%} / "
        f"{m['share_blue']:.0%} / {m['share_black']:.0%} (target 20 / 40 / 40) |",
        f"| Split MSE | {m['split_mse']:.5f} |",
        f"| At least 160 km | {'yes' if not m['fail_160'] else 'no'} |",
        f"| Olympic alpine events placeable | {'yes' if not m['fail_oly'] else 'no'} |",
        "",
        "Pixels: `results/trail_pixels.csv`; per-trail table: `results/trails.csv`.",
        "",
        "## Top five designs by win share",
        "",
        "| Design | Win share | Trails | km | Green/Blue/Black | 160 km | Olympic |",
        "|---|---|---|---|---|---|---|",
    ]
    for k in top:
        t = designs[k]["terms"]
        lines.append(f"| {k} | {share[k]:.1%} | {-t['n_trails']} | {t['total_km']:.0f} | "
                     f"{t['share_green']:.0%}/{t['share_blue']:.0%}/{t['share_black']:.0%} | "
                     f"{'yes' if not t['fail_160'] else 'no'} | "
                     f"{'yes' if not t['fail_oly'] else 'no'} |")
    lines += ["", "![map](../../figures/trail_design_map.png)", "",
              "*Figure 1. Bounded area (red outline, traced from WasatchPeaksTopoMap.pdf) and "
              "the winning trail design, coloured by rating, over 100 m contours from AWS "
              "Terrain Tiles. Made by `run.py`.*", "",
              "![wins](../../figures/trail_design_win_share.png)", "",
              "*Figure 2. Share of 20,000 random weight vectors for which each design scores "
              "best; top 15 designs. Made by `run.py`.*", ""]
    (C.OUT / "RESULTS.md").write_text("\n".join(lines))
    print("\n".join(lines[14:32]))


def plot_map(T, trails, m):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ys, xs = np.nonzero(T.mask)
    pad = 800
    xlim = T.x[xs.min()] - pad, T.x[xs.max()] + pad
    ylim = T.y[ys.min()] - pad, T.y[ys.max()] + pad
    fig, ax = plt.subplots(figsize=(7, 10))
    ax.imshow(T.z, origin="lower", cmap="Greys_r", alpha=0.35,
              extent=[T.x[0], T.x[-1], T.y[0], T.y[-1]])
    ax.contour(T.x, T.y, T.z, levels=np.arange(1300, 3000, 100), colors="0.55", linewidths=0.3)
    ax.contour(T.x, T.y, T.mask.astype(float), levels=[0.5], colors="red", linewidths=1.3)
    for t in trails:
        ax.plot(t.xy_fine[:, 0], t.xy_fine[:, 1], color=COLORS[t.rating], lw=0.8)
    for r in RATINGS:
        ax.plot([], [], color=COLORS[r], label=r)
    ax.plot([], [], color="red", label="bounded area")
    ax.legend(loc="lower left", fontsize=8)
    ax.set_xlim(xlim)
    ax.set_ylim(ylim)
    ax.set_aspect("equal")
    ax.set_xlabel("east of box centre (m)")
    ax.set_ylabel("north of box centre (m)")
    ax.set_title(f"Wasatch Peaks Ranch: {len(trails)} trails, {m['total_km']:.0f} km")
    fig.tight_layout()
    fig.savefig(C.FIG / "trail_design_map.png", dpi=130)
    plt.close(fig)


def plot_wins(share, designs):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    top = np.argsort(share)[::-1][:15]
    fig, ax = plt.subplots(figsize=(7, 3.5))
    ax.bar([str(k) for k in top], share[top] * 100, color="#1f5fd1")
    ax.set_xlabel("design id")
    ax.set_ylabel("win share (%)")
    ax.set_title("Designs that win most often under random weights")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(C.FIG / "trail_design_win_share.png", dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    main()
