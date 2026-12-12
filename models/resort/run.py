"""One complete run of the resort model: start map, annealing, repair, hill-climb,
strict check, and outputs.

    python3 -m models.resort.run --dev [--weighting K] [--seed S]

(from the repository root). Without --dev the run stops if any value it needs is
still [INCOMPLETE] in docs/ASSUMPTIONS.md. With --dev it uses dev_values.py and writes
to models/resort/results/dev/, every file stamped "development values, not results".

Outputs, in models/resort/results[/dev]/run_w<K>_s<S>/:
  summary.md        what was run, the weighting, terms, checks, timings
  trails.csv        one row per trail (columns described in summary.md)
  trail_points.csv  every trail's points, so the map can be redrawn without the code
  olympic.csv       the Olympic courses and the routes they use
  trace.csv         the annealing run, every 50 steps
  map.png           the final map
"""
import argparse
import csv
import time

import numpy as np

from .common.layout import Layout
from .common.terrain import load_terrain
from .config import Settings
from .objective.terms import TERMS
from .objective.weights import sample_weights
from .optimization import search as SR
from .optimization.network import Grid, Network

NEEDED = ("ELEVATION_SOURCE", "GRID_M", "BOUNDARY_SOURCE", "LAYOUT_FILE", "SKI_AREA_MIN_Y", "TERM_SCALE",
          "WEIGHT_BOUNDS", "N_WEIGHTINGS", "ANNEAL", "MOVES")


def write_csv(path, rows, stamp):
    with open(path, "w", newline="") as f:
        if stamp:
            f.write(f"# {stamp}\n")
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def trail_rows(net):
    from .objective.access import effective_colors, exit_levels
    eff, acc = effective_colors(net)
    ext = exit_levels(net)
    rows = []
    for tid, t in sorted(net.trails.items()):
        p = net.prof[tid]
        name = lambda a: (net.L.platforms[a[1]][0] if a[0] == "platform" else
                          net.L.terminals[a[1]][0] if a[0] == "terminal" else f"trail {a[1]}")
        rows.append(dict(trail_id=tid, kind="branch" if t.is_branch else "main",
                         start=name(t.start), end=name(t.end), color=p.color,
                         effective_color=eff[tid], access_level=acc[tid], exit_level=ext[tid],
                         length_m=round(p.length, 1), plan_length_m=round(p.plan_length, 1),
                         drop_m=round(p.drop, 1), max_grade=round(p.max_grade, 3),
                         in_band_share=round(p.in_band, 3), target_grade=t.target,
                         olympic=";".join(t.olympic), lift_return=int(t.keep)))
    return rows


def point_rows(net):
    rows = []
    for tid, t in sorted(net.trails.items()):
        z = net.T.elev(t.pts[:, 0], t.pts[:, 1])
        for k, ((x, y), e) in enumerate(zip(t.pts, z)):
            rows.append(dict(trail_id=tid, order=k, x_m=round(float(x), 1), y_m=round(float(y), 1),
                             elevation_m=round(float(e), 1)))
    return rows


def draw_map(net, path, title):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    T, L = net.T, net.L
    ext = [T.x0 - T.h / 2, T.x0 + (T.nx - 0.5) * T.h, T.y0 - T.h / 2, T.y0 + (T.ny - 0.5) * T.h]
    fig, ax = plt.subplots(figsize=(7, 11))
    z = np.where(T.mask, T.z, np.nan)
    gy, gx = np.gradient(T.z, T.h)
    ax.imshow(np.where(T.full_mask, 1.0, np.nan), origin="lower", extent=ext, cmap="Greys",
              vmin=0, vmax=8)
    shade = np.where(T.mask, 1 - np.clip(np.hypot(gx, gy), 0, 1), np.nan)
    ax.imshow(shade, origin="lower", extent=ext, cmap="Greys_r", vmin=-0.5, vmax=1.2)
    X = T.x0 + np.arange(T.nx) * T.h
    Y = T.y0 + np.arange(T.ny) * T.h
    ax.contour(X, Y, z, levels=np.arange(1500, 2950, 100), colors="#a08060", linewidths=0.3)
    ax.contour(X, Y, T.full_mask.astype(float), levels=[0.5], colors="#999999", linewidths=0.6)
    ax.contour(X, Y, T.mask.astype(float), levels=[0.5], colors="k", linewidths=1.0)
    col = {"green": "#1a9641", "blue": "#2166ac", "black": "#000000"}
    for tid, t in net.trails.items():
        p = net.prof[tid]
        if t.olympic:
            ax.plot(t.pts[:, 0], t.pts[:, 1], color="#d7301f", lw=3.2, alpha=0.6, zorder=2)
        ax.plot(t.pts[:, 0], t.pts[:, 1], color=col[p.color], lw=1.3 if t.is_branch else 1.8, zorder=3)
    for k, pl in L.lifts:
        a, b = L.terminal_xy(k), L.platform_xy(pl)
        ax.plot([a[0], b[0]], [a[1], b[1]], "--", color="#e66101", lw=1.2, zorder=4)
    for name, x, y in L.platforms:
        ax.plot(x, y, "^", color="#e66101", ms=8, mec="k", zorder=5)
        ax.annotate(name, (x, y), xytext=(4, 4), textcoords="offset points", fontsize=7)
    for name, x, y, _ in L.terminals:
        ax.plot(x, y, "s", color="w", ms=7, mec="k", zorder=5)
        ax.annotate(name, (x, y), xytext=(5, -9), textcoords="offset points", fontsize=7)
    from matplotlib.lines import Line2D
    ax.legend(handles=[Line2D([], [], color=col[c], lw=2, label=c) for c in col]
              + [Line2D([], [], color="#d7301f", lw=3, alpha=0.6, label="Olympic course route"),
                 Line2D([], [], color="#e66101", ls="--", label="lift"),
                 Line2D([], [], marker="^", ls="", color="#e66101", mec="k", label="platform (lift top)"),
                 Line2D([], [], marker="s", ls="", color="w", mec="k", label="terminal (base, lift bottom)")],
              loc="lower left", fontsize=7)
    ax.set_xlabel("east (m)")
    ax.set_ylabel("north (m)")
    ax.set_title(title, fontsize=8)
    ax.set_aspect("equal")
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dev", action="store_true")
    ap.add_argument("--weighting", type=int, default=0)
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args()
    S = Settings(dev=a.dev)
    S.require(*NEEDED)
    out = S.out_dir / f"run_w{a.weighting}_s{a.seed}"
    out.mkdir(parents=True, exist_ok=True)
    clock = {}
    t0 = time.time()

    T = load_terrain(S)
    T.restrict(S.SKI_AREA_MIN_Y)
    L = Layout.from_csv(S.MODEL / S.LAYOUT_FILE)
    G = Grid(T, L, S)
    net = Network(G)
    rng = np.random.default_rng(a.seed)

    routes = SR.fall_line_routes(net)
    # A74: Q2's longest run is the fall-line route from the highest platform that has one
    hp = max(routes, key=lambda p: float(T.elev(*L.platform_xy(p))))
    ctx = {"longest_run_m": routes[hp][1].length}
    # Olympic courses first (they need long direct routes), then a way back down for
    # every lift that the courses don't already give
    chosen, olympic_rows, missing = SR.choose_olympic(net, routes)
    lock_problems = SR.lock_olympic(net, routes, chosen)
    no_return = SR.seed_lift_returns(net)
    no_route = [L.platforms[p][0] for p in range(len(L.platforms)) if p not in routes]
    clock["olympic"] = time.time() - t0

    weights = sample_weights(list(TERMS), S.N_WEIGHTINGS, S.WEIGHT_BOUNDS, seed=0)[a.weighting]

    t1 = time.time()
    tries = SR.starting_map(net, rng, S.MOVES["start_stall"])
    start = SR.evaluate(net, weights, 1.0, ctx)
    clock["starting map"] = time.time() - t1

    t1 = time.time()
    best, trace, T0 = SR.anneal(net, weights, ctx, rng)
    clock["annealing"] = time.time() - t1
    used_best = best[1] is not None
    if used_best:
        net.restore(best[1])

    t1 = time.time()
    V_after_repair = SR.repair(net, weights, ctx, rng, S.ANNEAL["repair_steps"])
    clock["repair"] = time.time() - t1
    t1 = time.time()
    kept = SR.hill_climb(net, weights, ctx)
    clock["hill-climb"] = time.time() - t1
    t1 = time.time()
    passed, checks, problems = SR.strict_check(net, ctx)
    clock["strict check"] = time.time() - t1
    final = SR.evaluate(net, weights, 1.0, ctx)
    clock["total"] = time.time() - t0

    stamp = S.stamp
    write_csv(out / "trails.csv", trail_rows(net), stamp)
    write_csv(out / "trail_points.csv", point_rows(net), stamp)
    if olympic_rows:
        write_csv(out / "olympic.csv", olympic_rows, stamp)
    write_csv(out / "trace.csv", [{k: (round(v, 5) if isinstance(v, float) else v)
                                    for k, v in r.items()} for r in trace], stamp)
    title = (f"Run w{a.weighting} s{a.seed}: {checks['trails']} trails, {checks['total_km']} km, "
             f"strict check {'passed' if passed else 'FAILED'}")
    if stamp:
        title = "DEVELOPMENT VALUES, NOT RESULTS\n" + title
    draw_map(net, out / "map.png", title)

    def terms_table(ev):
        _, q, V, m, qs, v = ev
        return q, V, m, qs, v
    sq, sV, sm, sqs, sv = terms_table(start)
    fq, fV, fm, fqs, fv = terms_table(final)
    lines = []
    if stamp:
        lines += [f"> **{stamp}**", ""]
    lines += [
        f"# Run w{a.weighting} s{a.seed}",
        "",
        "Made by `python3 -m models.resort.run" + (" --dev" if a.dev else "")
        + f" --weighting {a.weighting} --seed {a.seed}` (models/resort/run.py).",
        "",
        f"**Strict check: {'passed' if passed else 'FAILED'}.**",
        "",
        "## Setup",
        "",
        f"- Grid: {T.h:g} m cells, {G.n} route nodes, {len(G.ea)} downhill edges.",
        f"- Layout: `{S.LAYOUT_FILE}`, {len(L.platforms)} platforms, {len(L.terminals)} terminals.",
        f"- Platforms with no fall-line route to a terminal: {', '.join(no_route) or 'none'}.",
        f"- Longest run for Q2 (A74): {ctx['longest_run_m']:.0f} m, the fall-line route from {L.platforms[hp][0]}.",
        f"- Olympic events not served: {', '.join(missing) or 'none'}; courses that could not be placed: {lock_problems or 'none'}.",
        f"- {len(L.lifts)} lifts. Lifts with no route back down from top to bottom (transfer lifts): {no_return or 'none'}.",
        "- Weighting " + ", ".join(f"{k} = {v:.3f}" for k, v in weights.items()) + ".",
        f"- Starting map: {tries} attempted additions; annealing start temperature {T0:.4g}.",
        f"- Best valid map seen during annealing used: {'yes' if used_best else 'no (none was valid; the final annealing map went to repair)'}.",
        f"- Violation after repair: {V_after_repair:.4f}. Reroutes kept by the hill-climb: {kept}.",
        "",
        "## Starting map and final map",
        "",
        "| | starting map | final map |",
        "|---|---|---|",
        f"| trails | {sm.n_trails} | {fm.n_trails} |",
        f"| total length (km) | {sm.total_m / 1000:.1f} | {fm.total_m / 1000:.1f} |",
        f"| effective green / blue / black share (A60) | {sm.share['green']:.2f} / {sm.share['blue']:.2f} / {sm.share['black']:.2f} | "
        f"{fm.share['green']:.2f} / {fm.share['blue']:.2f} / {fm.share['black']:.2f} |",
        f"| own-color shares (A29, reported only) | {sm.own_share['green']:.2f} / {sm.own_share['blue']:.2f} / {sm.own_share['black']:.2f} | "
        f"{fm.own_share['green']:.2f} / {fm.own_share['blue']:.2f} / {fm.own_share['black']:.2f} |",
        f"| trails no route from the base reaches | {sm.unreachable} | {fm.unreachable} |",
        f"| main slopes | {len(sm.main_lengths)} | {len(fm.main_lengths)} |",
    ]
    for k in TERMS:
        lines.append(f"| {k} (scaled) | {sqs[k]:.3f} | {fqs[k]:.3f} |")
    lines.append(f"| weighted quality | {sq:.4f} | {fq:.4f} |")
    for k in sv:
        lines.append(f"| violation: {k} | {sv[k]:.4f} | {fv[k]:.4f} |")
    lines += ["", "Lift returns: before the starting map, each lift without a way back down "
              "gets one trail from its platform to its own bottom terminal (directly or by "
              "joining a trail that leads there) where the terrain allows one; it can be "
              "rerouted but not removed. Lifts with none are transfer lifts.",
              "", "## Strict check", "", "| check | value |", "|---|---|"]
    lines += [f"| {k} | {v} |" for k, v in checks.items()]
    if problems:
        lines += ["", "Problems found:", ""] + [f"- {p}" for p in problems[:50]]
    lines += ["", "## Time (s)", "", "| stage | seconds |", "|---|---|"]
    lines += [f"| {k} | {v:.1f} |" for k, v in clock.items()]
    lines += [
        "", "## Files", "",
        "- `trails.csv`: one row per trail. trail_id; kind (main: starts at a platform; "
        "branch: starts on a trail); start and end (platform, terminal or trail id); color "
        "(own color, A29); effective_color (A60 with Section 8 item 14: the hardest of the own "
        "color, the hardest color on the easiest way there from the base, and the hardest "
        "color on the easiest way from its start back down to a terminal); access_level (0 "
        "lifts only, 1 green, 2 blue, 3 black, 4 not reachable); exit_level (the way back "
        "down: 1 green, 2 blue, 3 black); length_m (3-D, m); plan_length_m (map view, m); drop_m; max_grade (steepest "
        "100 m window, rise/run); in_band_share (Q5's C_i); target_grade (grade the route was "
        "drawn for); olympic (events whose course is the top of this trail); lift_return (1 if this trail is "
        "a lift's guaranteed way back down to its bottom).",
        "- `trail_points.csv`: trail_id, order, x_m, y_m (local metres, east and north of "
        "the boundary's mean point), elevation_m. Each trail's points in order, top to bottom.",
        "- `olympic.csv`: each event, its FIS vertical-drop range (A55), the platform whose "
        "fall-line route holds the course, that route's drop and the course's drop (A75).",
        "- `trace.csv`: every 50 annealing steps: temperature, penalty weight, score, "
        "weighted quality, violation, trail count, total km, moves made and accepted in the "
        "last 50 steps.",
        "- `map.png`: the final map on a slope-shaded relief with 100 m contours. Trails are "
        "colored by rating; Olympic course routes have a red underlay; dashed lines are lifts. "
        "The black outline is the ski area; the grey area outside it is the rest of the property.",
    ]
    (out / "summary.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
