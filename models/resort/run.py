"""Runs of the resort model: starting map, annealing, repair, hill-climb, strict check,
outputs, and (with --all) the medoid of all weightings.

    python3 -m models.resort.run --all [--seed S]         every weighting (A51)
    python3 -m models.resort.run [--weighting K] [--seed S]   one weighting

(from the repository root). The setup (terrain, layout, Olympic courses, lift
returns) and the starting map are built once from seed S and shared by every
weighting (2_optimization.md, Section 6.6: one pool of starts for all weightings;
A57: one start). Weighting K then anneals from that map with its own random numbers
(seed (S, K)). With --all, N_WORKERS weightings run at the same time, and the final
map is the medoid of the valid maps (2_optimization.md, Section 8).

Outputs, in models/resort/results/:
  run_w<K>_s<S>/    one folder per weighting:
    summary.md        what was run, the weighting, terms, checks, timings
    trails.csv        one row per trail (columns described in summary.md)
    trail_points.csv  every trail's points, so the map can be redrawn without the code
    olympic.csv       the Olympic courses and the routes they use
    trace.csv         the annealing run, every 50 steps
    map.png           the final map
  With --all, also:
    summary.md        every weighting's result, the medoid and the timings
    weightings.csv    one row per weighting (columns described in summary.md)
    coverage.png      how many valid maps cover each grid cell (2_optimization.md, 8.4)
  and copies of the final map and coverage.png in figures/resort/.
"""
import argparse
import csv
import multiprocessing as mp
import shutil
import time
from pathlib import Path

import numpy as np

from .common.layout import Layout
from .common.terrain import load_terrain
from .config import Settings
from .objective.terms import TERMS
from .objective.weights import sample_weights
from .optimization import search as SR
from .optimization.network import Grid, Network

def write_csv(path, rows):
    with open(path, "w", newline="") as f:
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


EVENT_STYLE = {   # how each Olympic course is marked on the map: label, color, line width
    "downhill": ("Downhill", "#e31a1c", 8.0),
    "super_g": ("Super-G", "#ff33cc", 4.5),
    "giant_slalom": ("Giant slalom", "#7b2cbf", 6.0),
    "slalom": ("Slalom", "#00b4d8", 6.0),
}


def course_part(pts, z, drop):
    """The top part of a route down to where it has dropped `drop` metres (A83: an Olympic
    course is the top of its route, down to the middle of the event's FIS range)."""
    d = z[0] - z
    k = int(np.argmax(d >= drop)) if (d >= drop).any() else len(z) - 1
    if k == 0 or d[k] <= drop:
        return pts[:k + 1]
    f = (drop - d[k - 1]) / (d[k] - d[k - 1])
    return np.vstack([pts[:k], pts[k - 1] + f * (pts[k] - pts[k - 1])])


def draw_map(net, path, title):
    """The map of a finished run, drawn from the network in memory (see draw_trails)."""
    trails = [dict(pts=t.pts, color=net.prof[tid].color, branch=t.is_branch, olympic=t.olympic)
              for tid, t in net.trails.items()]
    draw_trails(net.T, net.L, net.S, trails, path, title)


def draw_trails(T, L, S, trails, path, title):
    """Shaded ground, trails in their own colors (A29), lifts, platforms and terminals. Each
    Olympic course is marked over its route in its event's color, with a start triangle, a
    finish dot and a label giving its vertical drop."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ext = [T.x0 - T.h / 2, T.x0 + (T.nx - 0.5) * T.h, T.y0 - T.h / 2, T.y0 + (T.ny - 0.5) * T.h]
    fig, ax = plt.subplots(figsize=(10.5, 7.8))   # wide enough for the key beside the map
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
    courses = []
    for t in trails:
        for ev in t["olympic"]:
            lo, hi = S.OLYMPIC_DROP_M[ev]
            zz = T.elev(t["pts"][:, 0], t["pts"][:, 1])
            courses.append((ev, course_part(t["pts"], zz, (lo + hi) / 2), (lo + hi) / 2))
    courses.sort(key=lambda c: -EVENT_STYLE[c[0]][2])      # wider lines first, so all show
    for ev, c, _ in courses:
        ax.plot(c[:, 0], c[:, 1], color=EVENT_STYLE[ev][1], lw=EVENT_STYLE[ev][2], alpha=0.8,
                solid_capstyle="butt", zorder=2)
    for t in trails:
        ax.plot(t["pts"][:, 0], t["pts"][:, 1], color=col[t["color"]], lw=1.3 if t["branch"] else 1.8,
                zorder=3)
    for ev, c, drop in courses:
        name, color, _ = EVENT_STYLE[ev]
        ax.plot(*c[0], marker="v", color=color, ms=9, mec="k", zorder=6)
        ax.plot(*c[-1], marker="o", color=color, ms=8, mec="k", zorder=6)
        ax.annotate(f"{name} finish\n({drop:.0f} m drop)", c[-1], xytext=(6, -16 if ev == "super_g" else 6),
                    textcoords="offset points", fontsize=7, fontweight="bold", color=color, zorder=7,
                    bbox=dict(boxstyle="round,pad=0.15", fc="white", ec=color, alpha=0.85))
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
    present = [ev for ev in EVENT_STYLE if any(c[0] == ev for c in courses)]
    ax.legend(handles=[Line2D([], [], color=col[c], lw=2, label=c) for c in col]
              + [Line2D([], [], color=EVENT_STYLE[ev][1], lw=5, alpha=0.8,
                        label=f"Olympic course: {EVENT_STYLE[ev][0]}") for ev in present]
              + [Line2D([], [], marker="v", ls="", color="w", mec="k", label="course start (▼), finish (●)"),
                 Line2D([], [], color="#e66101", ls="--", label="lift"),
                 Line2D([], [], marker="^", ls="", color="#e66101", mec="k", label="platform (lift top)"),
                 Line2D([], [], marker="s", ls="", color="w", mec="k", label="terminal (base, lift bottom)")],
              loc="upper left", bbox_to_anchor=(1.02, 1), borderaxespad=0, fontsize=11,
              title="Key", title_fontsize=12)
    ax.set_xlabel("east (m)")
    ax.set_ylabel("north (m)")
    ax.set_title(title, fontsize=8)
    ax.set_aspect("equal")
    # show the ski area only (A52): the unused south of the property (grey) is cut off below
    # 300 m south of the ski area's edge, so the trails are drawn larger
    ys = np.flatnonzero(T.mask.any(axis=1))
    ax.set_ylim(S.SKI_AREA_MIN_Y - 300, T.y0 + (ys.max() + 0.5) * T.h + 300)
    ax.text(0.02, 0.01, "property continues south (not used)", transform=ax.transAxes,
            fontsize=8, color="#666666", va="bottom")
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def redraw_from_files(S, run_dir):
    """Redraw a run's map.png from its trails.csv and trail_points.csv (no new run), with the
    same title it was made with. Used to update the final map's figure after a change to the
    drawing; if the run is the final map, its FINAL MAP banner is added again and the figure
    copied to figures/resort/final_map.png."""
    T = load_terrain(S)
    T.restrict(S.SKI_AREA_MIN_Y)
    L = Layout.from_csv(S.MODEL / S.LAYOUT_FILE)
    rows = list(csv.DictReader(open(run_dir / "trails.csv")))
    pts = {}
    for r in csv.DictReader(open(run_dir / "trail_points.csv")):
        pts.setdefault(r["trail_id"], []).append((int(r["order"]), float(r["x_m"]), float(r["y_m"])))
    trails = [dict(pts=np.array(sorted(pts[r["trail_id"]]))[:, 1:], color=r["color"],
                   branch=r["kind"] == "branch", olympic=tuple(e for e in r["olympic"].split(";") if e))
              for r in rows]
    passed = "passed" in (run_dir / "summary.md").read_text().split("Strict check: ")[1][:12]
    km = sum(float(r["length_m"]) for r in rows) / 1000
    w, s = run_dir.name[5:].split("_s")
    title = f"Run w{w} s{s}: {len(rows)} trails, {km:.2f} km, strict check {'passed' if passed else 'FAILED'}"
    draw_trails(T, L, S, trails, run_dir / "map.png", title)
    head = (run_dir / "summary.md").read_text().split("\n")[:4]
    if any(FINAL_BANNER in t for t in head):
        n_valid = int(next(t for t in head if FINAL_BANNER in t).split("medoid of the ")[1].split()[0])
        stamp_final(run_dir, n_valid)
        S.FIGURES.mkdir(parents=True, exist_ok=True)
        shutil.copy(run_dir / "map.png", S.FIGURES / "final_map.png")


def setup(S, seed):
    """Everything shared by the weightings: terrain, layout, routes, Olympic courses,
    lift returns and the starting map (built once, with seed `seed`)."""
    T = load_terrain(S)
    T.restrict(S.SKI_AREA_MIN_Y)
    L = Layout.from_csv(S.MODEL / S.LAYOUT_FILE)
    net = Network(Grid(T, L, S))
    rng = np.random.default_rng(seed)
    routes = SR.fall_line_routes(net)
    # A82: Q2's longest run is the fall-line route from the highest platform that has one
    hp = max(routes, key=lambda p: float(T.elev(*L.platform_xy(p))))
    ctx = {"longest_run_m": routes[hp][1].length}
    # Olympic courses first (they need long direct routes), then a way back down for
    # every lift that the courses don't already give
    chosen, olympic_rows, missing = SR.choose_olympic(net, routes)
    lock_problems = SR.lock_olympic(net, routes, chosen)
    no_return = SR.seed_lift_returns(net)
    t1 = time.time()
    tries = SR.starting_map(net, rng, S.MOVES["start_stall"])
    info = dict(hp=L.platforms[hp][0], olympic_rows=olympic_rows, missing=missing,
                lock_problems=lock_problems, no_return=no_return, tries=tries,
                no_route=[L.platforms[p][0] for p in range(len(L.platforms)) if p not in routes],
                start_s=time.time() - t1)
    return net, ctx, info


def optimize(net, weights, ctx, rng):
    """Annealing, repair, hill-climb and strict check of one weighting, starting from
    the map `net` holds. Returns the evaluations, checks and timings."""
    S = net.S
    clock = {}
    t0 = time.time()
    start = SR.evaluate(net, weights, 1.0, ctx)
    best, trace, T0 = SR.anneal(net, weights, ctx, rng)
    clock["annealing"] = time.time() - t0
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
    return dict(start=start, final=final, trace=trace, T0=T0, used_best=used_best,
                V_after_repair=V_after_repair, kept=kept, passed=passed, checks=checks,
                problems=problems, clock=clock)


def footprint(net):
    """Grid cells within w/2 of any trail's center line (2_optimization.md, 8.3)."""
    cells = [net.dilate(t.cells, t.width(net.S) / 2) for t in net.trails.values()]
    return np.unique(np.concatenate(cells))


def write_run(net, out, k, seed, weights, ctx, info, r):
    """The files of one weighting's run (see the module docstring)."""
    S, L = net.S, net.L
    out.mkdir(parents=True, exist_ok=True)
    write_csv(out / "trails.csv", trail_rows(net))
    write_csv(out / "trail_points.csv", point_rows(net))
    if info["olympic_rows"]:
        write_csv(out / "olympic.csv", info["olympic_rows"])
    write_csv(out / "trace.csv", [{c: (round(v, 5) if isinstance(v, float) else v)
                                    for c, v in row.items()} for row in r["trace"]])
    title = (f"Run w{k} s{seed}: {r['checks']['trails']} trails, {r['checks']['total_km']} km, "
             f"strict check {'passed' if r['passed'] else 'FAILED'}")
    draw_map(net, out / "map.png", title)
    passed = r["passed"]

    def terms_table(ev):
        _, q, V, m, qs, v = ev
        return q, V, m, qs, v
    sq, sV, sm, sqs, sv = terms_table(r['start'])
    fq, fV, fm, fqs, fv = terms_table(r['final'])
    lines = [
        f"# Run w{k} s{seed}",
        "",
        f"Made by `python3 -m models.resort.run --weighting {k} --seed {seed}` "
        "(models/resort/run.py; `--all` makes the same run for every weighting).",
        "",
        f"**Strict check: {'passed' if passed else 'FAILED'}.**",
        "",
        "## Setup",
        "",
        f"- Grid: {net.T.h:g} m cells, {net.G.n} route nodes, {len(net.G.ea)} downhill edges.",
        f"- Layout: `{S.LAYOUT_FILE}`, {len(L.platforms)} platforms, {len(L.terminals)} terminals.",
        f"- Platforms with no fall-line route to a terminal: {', '.join(info['no_route']) or 'none'}.",
        f"- Longest run for Q2 (A82): {ctx['longest_run_m']:.0f} m, the fall-line route from {info['hp']}.",
        f"- Olympic events not served: {', '.join(info['missing']) or 'none'}; courses that could not be placed: {info['lock_problems'] or 'none'}.",
        f"- {len(L.lifts)} lifts. Lifts for which no lift-return trail could be drawn before the starting map (the final map's transfer lifts are in the checks table below): {info['no_return'] or 'none'}.",
        "- Weighting " + ", ".join(f"{k} = {v:.3f}" for k, v in weights.items()) + ".",
        f"- Starting map (shared by every weighting): {info['tries']} attempted additions, built in {info['start_s']:.0f} s; annealing start temperature {r['T0']:.4g}.",
        f"- Best valid map seen during annealing used: {'yes' if r['used_best'] else 'no (none was valid; the final annealing map went to repair)'}.",
        f"- Violation after repair: {r['V_after_repair']:.4f}. Reroutes kept by the hill-climb: {r['kept']}.",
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
    for j in TERMS:
        lines.append(f"| {j} (scaled) | {sqs[j]:.3f} | {fqs[j]:.3f} |")
    lines.append(f"| weighted quality | {sq:.4f} | {fq:.4f} |")
    for j in sv:
        lines.append(f"| violation: {j} | {sv[j]:.4f} | {fv[j]:.4f} |")
    lines += ["", "Lift returns: before the starting map, each lift without a way back down "
              "gets one trail from its platform to its own bottom terminal (directly or by "
              "joining a trail that leads there) where the terrain allows one; it can be "
              "rerouted but not removed. Lifts with none are transfer lifts.",
              "", "## Strict check", "", "| check | value |", "|---|---|"]
    lines += [f"| {c} | {v} |" for c, v in r['checks'].items()]
    if r['problems']:
        lines += ["", "Problems found:", ""] + [f"- {p}" for p in r['problems'][:50]]
    lines += ["", "## Time (s)", "", "| stage | seconds |", "|---|---|"]
    lines += [f"| {c} | {v:.1f} |" for c, v in r['clock'].items()]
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
        "fall-line route holds the course, that route's drop and the course's drop (A83).",
        "- `trace.csv`: every 50 annealing steps: temperature, penalty weight, score, "
        "weighted quality, violation, trail count, total km, moves made and accepted in the "
        "last 50 steps.",
        "- `map.png`: the final map on a slope-shaded relief with 100 m contours. Trails are "
        "colored by rating; Olympic course routes have a red underlay; dashed lines are lifts. "
        "The black outline is the ski area; the grey area outside it is the rest of the property.",
    ]
    (out / "summary.md").write_text("\n".join(lines) + "\n")
    return lines


# --- one weighting per worker process (--all) ------------------------------------------
_SHARED = {}


def _one(k):
    """Run weighting k from the shared starting map (in a worker process)."""
    sh = _SHARED
    net = sh["net"]
    net.restore(sh["snap"])
    rng = np.random.default_rng([sh["seed"], k])
    r = optimize(net, sh["weights"][k], sh["ctx"], rng)
    out = net.S.out_dir / f"run_w{k}_s{sh['seed']}"
    write_run(net, out, k, sh["seed"], sh["weights"][k], sh["ctx"], sh["info"], r)
    _, q, V, m, qs, v = r["final"]
    return dict(k=k, passed=r["passed"], quality=q, total_km=m.total_m / 1000,
                share=m.share, terms=qs, n_trails=m.n_trails, seconds=r["clock"]["total"],
                cells=footprint(net) if r["passed"] else None)


FINAL_BANNER = "FINAL MAP"


def label_final(run_dir, n_valid):
    """Mark the chosen map as the final map: a banner under the heading of its summary.md and a
    banner across the top of its map.png. Does nothing if the summary already has the banner."""
    sp = run_dir / "summary.md"
    text = sp.read_text().split("\n")
    if any(FINAL_BANNER in t for t in text[:4]):
        return
    text[0] = f"# Final map: {text[0][2:]}"
    text[1:1] = ["", f"> **{FINAL_BANNER}.** This map is the design: the medoid of the {n_valid} valid "
                 "maps ([../summary.md](../summary.md)). Its analysis (skier mix, ranking, "
                 "conventional-wisdom checks) is in "
                 "[../../analysis/report/final_map_analysis.md](../../analysis/report/final_map_analysis.md)."]
    sp.write_text("\n".join(text))
    stamp_final(run_dir, n_valid)


def stamp_final(run_dir, n_valid):
    """A FINAL MAP banner across the top of the run's map.png."""
    import matplotlib.image as mpimg
    import matplotlib.pyplot as plt
    img = mpimg.imread(run_dir / "map.png")
    h, w = img.shape[:2]
    band = int(0.045 * h)
    fig = plt.figure(figsize=(w / 100, (h + band) / 100), dpi=100)
    ax = fig.add_axes([0, 0, 1, h / (h + band)])
    ax.imshow(img)
    ax.axis("off")
    fig.text(0.5, 1 - 0.5 * band / (h + band),
             f"{FINAL_BANNER}: medoid of the {n_valid} valid maps ({run_dir.name})",
             ha="center", va="center", fontsize=16, fontweight="bold")
    fig.savefig(run_dir / "map.png", dpi=100)
    plt.close(fig)


def medoid(rows):
    """Index (into rows) of the valid map with the highest total Jaccard similarity of
    footprints to the other valid maps, and the similarity matrix."""
    sets = [set(r["cells"].tolist()) for r in rows]
    n = len(sets)
    J = np.ones((n, n))
    for i in range(n):
        for j in range(i + 1, n):
            J[i, j] = J[j, i] = len(sets[i] & sets[j]) / len(sets[i] | sets[j])
    return int(np.argmax(J.sum(axis=1))), J


def draw_coverage(net, rows, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    T = net.T
    count = np.zeros(T.ny * T.nx)
    for r in rows:
        count[r["cells"]] += 1
    count = count.reshape(T.ny, T.nx)
    ext = [T.x0 - T.h / 2, T.x0 + (T.nx - 0.5) * T.h, T.y0 - T.h / 2, T.y0 + (T.ny - 0.5) * T.h]
    fig, ax = plt.subplots(figsize=(7, 11))
    ax.imshow(np.where(T.full_mask, 1.0, np.nan), origin="lower", extent=ext, cmap="Greys",
              vmin=0, vmax=8)
    im = ax.imshow(np.where(count > 0, count / len(rows), np.nan), origin="lower", extent=ext,
                   cmap="viridis", vmin=0, vmax=1)
    X = T.x0 + np.arange(T.nx) * T.h
    Y = T.y0 + np.arange(T.ny) * T.h
    ax.contour(X, Y, T.mask.astype(float), levels=[0.5], colors="k", linewidths=1.0)
    fig.colorbar(im, ax=ax, shrink=0.5, label="share of valid maps with a trail corridor here")
    ax.set_xlabel("east (m)")
    ax.set_ylabel("north (m)")
    ax.set_title(f"Coverage across the {len(rows)} valid maps", fontsize=8)
    ax.set_aspect("equal")
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--all", action="store_true", help="every weighting, then the medoid")
    ap.add_argument("--weighting", type=int, default=0)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--redraw", metavar="RUN_FOLDER", help="only redraw that run's map.png from its files")
    a = ap.parse_args()
    S = Settings()
    if a.redraw:
        redraw_from_files(S, Path(a.redraw).resolve())
        return
    t0 = time.time()
    net, ctx, info = setup(S, a.seed)
    weights = sample_weights(list(TERMS), S.N_WEIGHTINGS, S.WEIGHT_BOUNDS, seed=0)
    if not a.all:
        rng = np.random.default_rng([a.seed, a.weighting])
        r = optimize(net, weights[a.weighting], ctx, rng)
        out = S.out_dir / f"run_w{a.weighting}_s{a.seed}"
        print("\n".join(write_run(net, out, a.weighting, a.seed, weights[a.weighting], ctx, info, r)))
        return

    t_setup = time.time() - t0
    _SHARED.update(net=net, snap=net.snapshot(), seed=a.seed, weights=weights, ctx=ctx, info=info)
    with mp.get_context("fork").Pool(S.N_WORKERS) as pool:
        rows = pool.map(_one, range(S.N_WEIGHTINGS), chunksize=1)
    t_all = time.time() - t0
    ok = [r for r in rows if r["passed"]]
    write_csv(S.out_dir / "weightings.csv", [
        dict(weighting=r["k"], **{f"w_{j}": round(weights[r["k"]][j], 3) for j in TERMS},
             passed=int(r["passed"]), quality=round(r["quality"], 4),
             total_km=round(r["total_km"], 1), n_trails=r["n_trails"],
             green=round(r["share"]["green"], 3), blue=round(r["share"]["blue"], 3),
             black=round(r["share"]["black"], 3),
             **{j: round(r["terms"][j], 3) for j in TERMS}, seconds=round(r["seconds"], 1))
        for r in rows])
    lines = ["# All weightings", "",
             f"Made by `python3 -m models.resort.run --all --seed {a.seed}` (models/resort/run.py).",
             f"{S.N_WEIGHTINGS} weightings (A51), all annealed from the same starting map "
             f"(seed {a.seed}, {info['tries']} attempted additions), {S.N_WORKERS} at a time.", ""]
    if ok:
        i, J = medoid(ok)
        mk = ok[i]["k"]
        draw_coverage(net, ok, S.out_dir / "coverage.png")
        # the paper's copies (figures/resort/; captions in PROCEDURE.md, Section 10)
        S.FIGURES.mkdir(parents=True, exist_ok=True)
        label_final(S.out_dir / f"run_w{mk}_s{a.seed}", len(ok))
        shutil.copy(S.out_dir / f"run_w{mk}_s{a.seed}" / "map.png", S.FIGURES / "final_map.png")
        shutil.copy(S.out_dir / "coverage.png", S.FIGURES / "coverage.png")
        off = J[~np.eye(len(ok), dtype=bool)] if len(ok) > 1 else np.array([1.0])
        lines += [f"**Final map (medoid of the {len(ok)} valid maps): weighting {mk}**, "
                  f"[`run_w{mk}_s{a.seed}/`](run_w{mk}_s{a.seed}/summary.md). "
                  f"Its mean similarity to the other valid maps is "
                  f"{(J[i].sum() - 1) / max(1, len(ok) - 1):.3f}; similarity between pairs of "
                  f"valid maps ranges from {off.min():.3f} to {off.max():.3f} (Jaccard index "
                  "of footprints: grid cells within w/2 of a trail's center line; "
                  "2_optimization.md, Section 8).", ""]
    else:
        lines += ["**No weighting produced a valid map, so there is no final map.**", ""]
    lines += [f"Valid maps: {len(ok)} of {len(rows)}.", "",
              "| weighting | " + " | ".join(f"w {j}" for j in TERMS)
              + " | valid | quality | km | trails | green / blue / black | "
              + " | ".join(TERMS) + " |",
              "|---" * (len(TERMS) * 2 + 6) + "|"]
    for r in rows:
        w = weights[r["k"]]
        lines.append(f"| {r['k']}{' (medoid)' if ok and r['k'] == mk else ''} | "
                     + " | ".join(f"{w[j]:.2f}" for j in TERMS)
                     + f" | {'yes' if r['passed'] else 'no'} | {r['quality']:.3f} | {r['total_km']:.1f} | "
                     f"{r['n_trails']} | {r['share']['green']:.2f} / {r['share']['blue']:.2f} / "
                     f"{r['share']['black']:.2f} | " + " | ".join(f"{r['terms'][j]:.2f}" for j in TERMS) + " |")
    lines += ["", "Quality is each weighting's own weighted sum of the terms (A36), so it "
              "is not comparable between weightings. Shares are of effective color (A60).", "",
              "## Time", "",
              f"- Setup and starting map (once): {t_setup:.0f} s.",
              f"- Each weighting: {min(r['seconds'] for r in rows):.0f} to "
              f"{max(r['seconds'] for r in rows):.0f} s.",
              f"- Whole batch: {t_all:.0f} s ({t_all / 60:.1f} min).", "",
              "## Files", "",
              "- `run_w<K>_s<S>/`: each weighting's run (its own `summary.md` describes the files).",
              "- `weightings.csv`: one row per weighting: weighting number; w_Q1 to w_Q5 "
              "(the weights); passed (1 if the strict check passed); quality (weighted, "
              "under its own weighting); total_km; n_trails; green, blue, black (shares of "
              "length by effective color); Q1 to Q5 (scaled terms); seconds (annealing to "
              "strict check).",
              "- `coverage.png`: for each grid cell, the share of valid maps whose trail "
              "corridors cover it; bright where the runs agree on a trail."]
    (S.out_dir / "summary.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
