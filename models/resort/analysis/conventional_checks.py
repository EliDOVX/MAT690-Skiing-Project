"""The six conventional-wisdom checks of A62 (docs/plan/3_analysis.md, Section 2) on a finished map.

Each check is one measured number (or a few) with an expectation fixed before the map existed:
  1 Ridges       share of trail length on ridge cells                  expected low (below the ranch's share)
  2 Aspect       share of trail length facing north to east            expected above the ranch's share
  3 Pods         trail groups and trail density against distance to    expected clusters around lifts
                 the nearest lift; gaps between trails
  4 Beginners    mean distance from the base and height above it, by   expected greens nearest the base
                 effective color
  5 Fall line    mean cos(theta) = g / S by effective color            expected blacks closest to the fall line
  6 Size         km of trail per 1,000 acres                           expected within 24 to 103
Also reported, not counted (A62): mean ground grade S by color (it follows from the rating rule A29).

How the trail is measured: every trail polyline (trail_points.csv) is cut into pieces of at most
STEP_M metres. Each piece has a horizontal length, a midpoint and the trail's effective color (A60).
Shares are length-weighted over pieces. Ground values at a midpoint:
  - ridge flag and aspect: of the 30 m grid cell that contains the midpoint;
  - ground grade S: bilinear between cell centres of |grad z|, with grad z by central differences.
The trail grade g of a piece is |elevation change| / horizontal length of the grid step it lies on
(trail_points are grid nodes, so each step is one straight move between two nodes).

Run from the repo root:
    python -m models.resort.analysis.conventional_checks                       # final map (weighting 1)
    python -m models.resort.analysis.conventional_checks --run <run folder> --name <label>
    python -m models.resort.analysis.conventional_checks --all                 # also every weighting
Outputs (models/resort/analysis/results/): conventional_checks_<name>.csv (one row per measured
number) and .md (the write-up); with --all, conventional_checks_all_weightings.csv; for the final
map, figures/resort/conventional_checks.png.
"""
import argparse
import csv
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi

from ..common.layout import Layout
from ..common.terrain import load_terrain
from ..config import Settings

HERE = Path(__file__).resolve().parent
OUT = HERE / "results"
REPO = HERE.parents[2]
COLORS = ("green", "blue", "black")
STEP_M = 5.0             # sampling step along a trail (m); 1/6 of a grid cell
ACRE_M2 = 4046.8564224   # m^2 per acre
SKIABLE_ACRES = 5500     # "an estimated 5,500 acres of potential ski slopes" (docs/PROBLEM.md); the
                         # comparison resorts' figures are skiable acres, and A46 scales by the same number
DIST_BANDS = (0, 250, 500, 1000, 2000, np.inf)   # m from the nearest lift line, for check 3


# --------------------------------------------------------------------------------------------
# ground
# --------------------------------------------------------------------------------------------
def ridge_cells(z, step=1):
    """A62: a ridge cell is higher than both of its neighbours `step` cells away along at least one
    of the grid's two axes (step=1 is the rule; step=2 is the sensitivity check A62 names)."""
    r = np.zeros(z.shape, bool)
    c = z[step:-step, step:-step]
    ns = (c > z[:-2 * step, step:-step]) & (c > z[2 * step:, step:-step])     # north-south axis
    ew = (c > z[step:-step, :-2 * step]) & (c > z[step:-step, 2 * step:])     # east-west axis
    r[step:-step, step:-step] = ns | ew
    return r


def ground(T):
    """Per-cell ground grade S (m/m), aspect (degrees clockwise from north, the direction the
    slope faces = steepest descent) and ridge flags."""
    dzdy, dzdx = np.gradient(T.z, T.h)      # rows increase northward, columns eastward
    S = np.hypot(dzdx, dzdy)
    aspect = np.degrees(np.arctan2(-dzdx, -dzdy)) % 360   # downhill direction, from north
    return S, aspect, {1: ridge_cells(T.z, 1), 2: ridge_cells(T.z, 2)}


def north_to_east(a):
    return (a >= 0) & (a <= 90)


# --------------------------------------------------------------------------------------------
# trail pieces
# --------------------------------------------------------------------------------------------
def read_map(run):
    trails = {int(r["trail_id"]): r for r in csv.DictReader(open(run / "trails.csv"))}
    pts = {}
    for r in csv.DictReader(open(run / "trail_points.csv")):
        pts.setdefault(int(r["trail_id"]), []).append(
            (int(r["order"]), float(r["x_m"]), float(r["y_m"]), float(r["elevation_m"])))
    pts = {k: np.array(sorted(v))[:, 1:] for k, v in pts.items()}
    return trails, pts


def pieces(trails, pts):
    """Arrays over pieces: trail id, effective color (A60), own color (A29), horizontal length (m), midpoint x, y, step grade g."""
    out = {k: [] for k in ("tid", "color", "own", "len", "x", "y", "g")}
    for k, a in pts.items():
        for p, q in zip(a[:-1], a[1:]):
            d = float(np.hypot(*(q[:2] - p[:2])))
            if d == 0:
                continue
            n = int(np.ceil(d / STEP_M))
            f = (np.arange(n) + 0.5) / n
            out["tid"] += [k] * n
            out["color"] += [trails[k]["effective_color"]] * n
            out["own"] += [trails[k]["color"]] * n
            out["len"] += [d / n] * n
            out["x"] += list(p[0] + f * (q[0] - p[0]))
            out["y"] += list(p[1] + f * (q[1] - p[1]))
            out["g"] += [abs(q[2] - p[2]) / d] * n
    return {k: np.array(v) for k, v in out.items()}


def cell_of(T, x, y):
    i, j = T.to_ij(x, y)
    return np.clip(np.rint(i).astype(int), 0, T.ny - 1), np.clip(np.rint(j).astype(int), 0, T.nx - 1)


def seg_dist(px, py, a, b):
    """Distance from points (px, py) to segment a-b."""
    d = b - a
    t = np.clip(((px - a[0]) * d[0] + (py - a[1]) * d[1]) / (d @ d), 0, 1)
    return np.hypot(px - a[0] - t * d[0], py - a[1] - t * d[1])


def trail_groups(trails):
    """Pods: groups of trails linked by trail-to-trail junctions (a trail starting or ending on
    another) or by starting at the same platform. Lifts are not links, so each group is the set of
    runs skied off one lift top or a few neighbouring ones. Returns a list of sets of trail ids."""
    parent = {k: k for k in trails}

    def find(k):
        while parent[k] != k:
            parent[k] = parent[parent[k]]
            k = parent[k]
        return k

    def link(a, b):
        parent[find(a)] = find(b)

    first_at = {}
    for k, r in trails.items():
        for end in (r["start"], r["end"]):
            if end.startswith("trail "):
                link(k, int(end.split()[1]))
        if not r["start"].startswith("trail "):
            link(k, first_at.setdefault(r["start"], k))
    groups = {}
    for k in trails:
        groups.setdefault(find(k), set()).add(k)
    return list(groups.values())


def top_platforms(trails, group):
    """Platforms that the trails of a group start from."""
    return sorted({trails[k]["start"] for k in group if not trails[k]["start"].startswith("trail ")})


# --------------------------------------------------------------------------------------------
# the checks
# --------------------------------------------------------------------------------------------
def measure(run, T, L, G):
    trails, pts = read_map(run)
    P = pieces(trails, pts)
    S, aspect, ridge = G
    ski = T.mask                        # the ski area (A52 cut)
    ranch = T.full_mask                 # the whole property
    i, j = cell_of(T, P["x"], P["y"])
    w = P["len"]
    tot = w.sum()
    by = {c: P["color"] == c for c in COLORS}
    rows = []

    def add(check, measure_, value, compare=None, note=""):
        rows.append(dict(check=check, measure=measure_, value=value,
                         compare="" if compare is None else compare, note=note))

    # 1 ridges
    for step in (1, 2):
        rt = float(w[ridge[step][i, j]].sum() / tot)
        add(1, f"ridge share of trail length (step {step})", rt, float(ridge[step][ranch].mean()),
            "compare = share of ranch cells that are ridge cells" + (" [rule]" if step == 1 else " [sensitivity]"))
    add(1, "ridge share of ski-area cells (step 1)", float(ridge[1][ski].mean()))
    # 2 aspect
    ne = north_to_east(aspect)
    add(2, "N-to-E share of trail length", float(w[ne[i, j]].sum() / tot), float(ne[ranch].mean()),
        "compare = share of ranch cells facing N to E")
    add(2, "N-to-E share of ski-area cells", float(ne[ski].mean()))
    # 3 pods: groups, density against distance to lifts, gaps
    groups = trail_groups(trails)
    add(3, "trail groups (pods)", len(groups), len(L.platforms), "compare = lift-top platforms")
    segs = L.lift_segments()
    dl = np.min([seg_dist(P["x"], P["y"], a, b) for a, b in segs], axis=0)
    yy, xx = np.nonzero(ski)
    cx, cy = T.x0 + xx * T.h, T.y0 + yy * T.h
    dl_cell = np.min([seg_dist(cx, cy, a, b) for a, b in segs], axis=0)
    cell_km2 = T.h * T.h / 1e6
    dens = []
    for lo, hi in zip(DIST_BANDS[:-1], DIST_BANDS[1:]):
        km = w[(dl >= lo) & (dl < hi)].sum() / 1000
        area = ((dl_cell >= lo) & (dl_cell < hi)).sum() * cell_km2
        dens.append((lo, hi, km, area, km / area if area else float("nan")))
        add(3, f"trail density {lo:g}-{hi:g} m from a lift (km per km^2)", dens[-1][4], area,
            "compare = ski-area km^2 in the band")
    on = np.zeros(T.z.shape, bool)
    on[i, j] = True
    gap = ndi.distance_transform_edt(~on) * T.h
    add(3, "median distance from a ski-area cell to the nearest trail (m)", float(np.median(gap[ski])))
    add(3, "90th percentile of that distance (m)", float(np.percentile(gap[ski], 90)))
    add(3, "largest distance from a ski-area cell to a trail (m)", float(gap[ski].max()))
    # 4 beginner terrain
    bx, by_ = L.terminal_xy(L.base)
    zb = float(T.elev(bx, by_))
    db = np.hypot(P["x"] - bx, P["y"] - by_)
    zp = T.elev(P["x"], P["y"]) - zb
    for c in COLORS:
        m = by[c]
        add(4, f"{c}: mean distance from the base (m)", float(np.average(db[m], weights=w[m])))
    for c in COLORS:
        m = by[c]
        add(4, f"{c}: mean height above the base (m)", float(np.average(zp[m], weights=w[m])))
    tx = np.array([L.terminal_xy(k) for k in range(len(L.terminals))])
    dt = np.min(np.hypot(P["x"][:, None] - tx[:, 0], P["y"][:, None] - tx[:, 1]), axis=1)
    for c in COLORS:
        m = by[c]
        add(4, f"{c}: mean distance from the nearest lift bottom (m) [reported only]",
            float(np.average(dt[m], weights=w[m])))
    # 5 fall line, and difficulty versus terrain (reported only)
    Sp = T._bilinear(S, P["x"], P["y"])
    cos = np.clip(P["g"] / np.maximum(Sp, 1e-9), 0, 1)
    for c in COLORS:
        m = by[c]
        add(5, f"{c}: mean cos(theta) = g/S", float(np.average(cos[m], weights=w[m])))
    # the same two checks by each trail's own color (A29) instead of its effective color (A60);
    # reported only, the verdicts use effective colors as fixed before the results
    for c in COLORS:
        m = P["own"] == c
        add(4, f"{c} (own color): mean distance from the base (m) [reported only]",
            float(np.average(db[m], weights=w[m])))
    for c in COLORS:
        m = P["own"] == c
        add(5, f"{c} (own color): mean cos(theta) = g/S [reported only]",
            float(np.average(cos[m], weights=w[m])))
    for c in COLORS:
        m = by[c]
        add(7, f"{c}: mean ground grade S [reported only]", float(np.average(Sp[m], weights=w[m])))
    for c in COLORS:
        m = by[c]
        add(7, f"{c}: mean trail grade g [reported only]", float(np.average(P["g"][m], weights=w[m])))
    # 6 size
    km = sum(float(r["length_m"]) for r in trails.values()) / 1000
    ski_acres = ski.sum() * T.h * T.h / ACRE_M2
    add(6, "km of trail per 1,000 skiable acres", km / (SKIABLE_ACRES / 1000), "24-103",
        f"{km:.1f} km on {SKIABLE_ACRES} acres")
    add(6, "km of trail per 1,000 acres of ski area [reported only]", km / (ski_acres / 1000), "24-103",
        f"ski area {ski_acres:.0f} acres (A52 cut)")
    return rows, dict(P=P, cos=cos, Sp=Sp, db=db, zp=zp, dens=dens, groups=groups, trails=trails, km=km)


def value(rows, check, start):
    return next(r["value"] for r in rows if r["check"] == check and r["measure"].startswith(start))


def verdicts(rows):
    """Pass/fail of each check against its expectation, as fixed in A62."""
    out = {}
    r1 = next(r for r in rows if r["check"] == 1)
    out[1] = r1["value"] < r1["compare"]
    r2 = next(r for r in rows if r["check"] == 2)
    out[2] = r2["value"] > r2["compare"]
    d = [r["value"] for r in rows if r["check"] == 3 and r["measure"].startswith("trail density")]
    out[3] = all(a >= b for a, b in zip(d, d[1:]))
    dist = [value(rows, 4, f"{c}: mean distance from the base") for c in COLORS]
    hgt = [value(rows, 4, f"{c}: mean height") for c in COLORS]
    out[4] = dist[0] == min(dist) and hgt[0] == min(hgt)
    cs = [value(rows, 5, f"{c}: mean cos") for c in COLORS]
    out[5] = cs[2] == max(cs)
    out[6] = 24 <= value(rows, 6, "km of trail per 1,000 skiable acres") <= 103
    return out


# --------------------------------------------------------------------------------------------
# output
# --------------------------------------------------------------------------------------------
def write_csv(rows, path):
    with open(path, "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=["check", "measure", "value", "compare", "note"])
        wr.writeheader()
        for r in rows:
            wr.writerow({**r, "value": f"{r['value']:.4g}" if isinstance(r["value"], float) else r["value"],
                         "compare": f"{r['compare']:.4g}" if isinstance(r["compare"], float) else r["compare"]})


def figure(T, L, extra, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    P, cos, db = extra["P"], extra["cos"], extra["db"]
    w = P["len"]
    col = {"green": "#2e8b57", "blue": "#1f5fbf", "black": "#222222"}
    fig, ax = plt.subplots(1, 3, figsize=(13, 3.8))
    # density by distance band
    dens = extra["dens"]
    labels = [f"{lo / 1000:g}–{hi / 1000:g}" if np.isfinite(hi) else f">{lo / 1000:g}" for lo, hi, *_ in dens]
    ax[0].bar(labels, [d[4] for d in dens], color="#777")
    ax[0].set_xlabel("distance from the nearest lift line (km)")
    ax[0].set_ylabel("trail km per km² of ski area")
    ax[0].set_title("3 Pods: trail density near lifts")
    # distance from base, by color
    for c in COLORS:
        m = P["color"] == c
        h, e = np.histogram(db[m] / 1000, bins=np.arange(0, 9.5, 0.5), weights=w[m] / 1000)
        ax[1].stairs(h, e, color=col[c], label=c, lw=1.5)
    ax[1].set_xlabel("distance from the base (km)")
    ax[1].set_ylabel("trail km")
    ax[1].set_title("4 Beginner terrain: where each color is")
    ax[1].legend()
    # cos theta by color
    bins = np.linspace(0, 1, 11)
    for c in COLORS:
        m = P["color"] == c
        h, e = np.histogram(cos[m], bins=bins, weights=w[m])
        ax[2].stairs(h / h.sum(), e, color=col[c], label=c, lw=1.5)
    ax[2].set_xlabel("cos θ = g / S  (1 = straight down the fall line)")
    ax[2].set_ylabel("share of the color's length")
    ax[2].set_title("5 Fall line: alignment by color")
    ax[2].legend()
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


NAMES = {1: "Ridges", 2: "Aspect", 3: "Pods", 4: "Beginner terrain", 5: "Fall line", 6: "Size",
         7: "Difficulty vs terrain"}


def write_md(rows, ok, extra, name, run, path):
    v = lambda c, s: value(rows, c, s)
    trails, groups = extra["trails"], extra["groups"]
    L = []
    L.append(f"# Conventional-wisdom checks (A62) on map `{name}`\n")
    L.append(f"Made by `python -m models.resort.analysis.conventional_checks` "
             f"(models/resort/analysis/conventional_checks.py) from `{run.relative_to(REPO)}`. "
             f"The checks and their expected results were fixed in A62 "
             f"([docs/plan/3_analysis.md](../../../../docs/plan/3_analysis.md), Section 2) before the map "
             f"existed. Every share is weighted by horizontal trail length and uses effective colors (A60). "
             f"The numbers are in [conventional_checks_{name}.csv](conventional_checks_{name}.csv).\n")
    L.append("| # | Check | Expected (A62) | Measured | Meets it? |")
    L.append("|---|---|---|---|---|")
    r1 = next(r for r in rows if r["check"] == 1)
    r2 = next(r for r in rows if r["check"] == 2)
    d = [r for r in rows if r["check"] == 3 and r["measure"].startswith("trail density")]
    L.append(f"| 1 | Ridges | trail share on ridge cells low | {r1['value']:.1%} of trail length on ridge cells; "
             f"{r1['compare']:.1%} of the ranch's cells are ridge cells | {'yes' if ok[1] else 'no'} |")
    L.append(f"| 2 | Aspect | trail share facing N to E above the ranch's | {r2['value']:.1%} of trail length "
             f"vs {r2['compare']:.1%} of the ranch | {'yes' if ok[2] else 'no'} |")
    L.append(f"| 3 | Pods | trails cluster around lifts | {len(groups)} trail groups for {next(r['compare'] for r in rows if r['measure'] == 'trail groups (pods)')} "
             f"lift-top platforms; density {d[0]['value']:.2f} km/km² within 250 m of a lift, "
             f"{d[-2]['value']:.2f} at 1–2 km | {'yes' if ok[3] else 'no'} |")
    L.append(f"| 4 | Beginner terrain | greens nearest the base | mean distance from the base "
             + " / ".join(f"{v(4, c + ': mean distance from the base') / 1000:.2f}" for c in COLORS)
             + " km, height above it " + " / ".join(f"{v(4, c + ': mean height'):.0f}" for c in COLORS)
             + f" m (green / blue / black) | {'yes' if ok[4] else 'no'} |")
    L.append(f"| 5 | Fall line | blacks closest to the fall line | mean cos θ "
             + " / ".join(f"{v(5, c + ': mean cos'):.2f}" for c in COLORS)
             + f" (green / blue / black) | {'yes' if ok[5] else 'no'} |")
    L.append(f"| 6 | Size | 24 to 103 km per 1,000 acres | {v(6, 'km of trail per 1,000 skiable acres'):.1f} "
             f"({extra['km']:.1f} km on 5,500 skiable acres) | {'yes' if ok[6] else 'no'} |")
    L.append("")
    L.append(f"**Result: {sum(v for k, v in ok.items() if k != 2)} of the 5 counted checks meet the expectation** "
             f"(check 2, aspect, is reported but not counted: the team judged it not useful, 2026-12-12, because "
             f"the ranch gives trails essentially one natural direction). How each verdict is decided: "
             "1, trail share below the ranch's share; 2, trail share above the ranch's share; 3, trail density "
             "falls (or stays level) with each step away from the lifts; 4, green has the smallest mean distance "
             "from the base and the smallest mean height above it; 5, black has the largest mean cos θ; "
             "6, the number is inside the range of the comparison resorts.\n")
    L.append("## All measured numbers\n")
    L.append("`compare` is the reference the check compares against (blank: none). Rows marked "
             "[reported only] are not part of a verdict.\n")
    L.append("| check | measure | value | compare | note |")
    L.append("|---|---|---|---|---|")
    fmt = lambda x: f"{x:.3g}" if isinstance(x, float) else str(x)
    for r in rows:
        L.append(f"| {r['check']} {NAMES[r['check']]} | {r['measure']} | {fmt(r['value'])} | "
                 f"{fmt(r['compare'])} | {r['note']} |")
    L.append("")
    allp = OUT / "conventional_checks_all_weightings.csv"
    if allp.exists() and name == "run_w1_s0":
        A = list(csv.DictReader(open(allp)))
        L.append("## The same checks on all 20 weightings' maps\n")
        L.append(f"From [conventional_checks_all_weightings.csv](conventional_checks_all_weightings.csv) "
                 f"(`--all`). How many of the {len(A)} maps meet each expectation:\n")
        L.append("| check | " + " | ".join(NAMES[k] for k in range(1, 7)) + " |")
        L.append("|---|" + "---|" * 6)
        L.append("| maps meeting it | " + " | ".join(str(sum(int(a[f"check{k}"]) for a in A)) for k in range(1, 7)) + " |")
        L.append("")
    L.append("## Figure\n")
    L.append("![Checks 3 to 5 on the final map](../../../../figures/resort/conventional_checks.png)\n")
    L.append("*Figure: checks 3 to 5 on the final map (weighting 1). Left: trail km per km² of ski area in bands "
             "of distance from the nearest lift line (straight line from lift bottom to lift top). Middle: trail "
             "km by distance from the base terminal, one line per effective color. Right: share of each color's "
             "length by cos θ = g/S, where g is the trail's grade on one grid step and S the ground grade there "
             "(1 means straight down the fall line). Made by conventional_checks.py from trail_points.csv and "
             "the 30 m elevation grid.*\n")
    open(path, "w").write("\n".join(L))
    return L


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", default=None, help="run folder (default: the final map, weighting 1)")
    ap.add_argument("--name", default=None)
    ap.add_argument("--all", action="store_true", help="also measure every weighting's map")
    a = ap.parse_args()
    S = Settings()
    T = load_terrain(S)
    T.restrict(S.SKI_AREA_MIN_Y)
    L = Layout.from_csv(S.MODEL / S.LAYOUT_FILE)
    G = ground(T)
    OUT.mkdir(exist_ok=True)
    run = Path(a.run).resolve() if a.run else S.RESULTS / "run_w1_s0"
    name = a.name or run.name
    if a.all:
        allrows = []
        for r in sorted(S.RESULTS.glob("run_w*_s0"), key=lambda p: int(p.name[5:].split("_")[0])):
            rr, _ = measure(r, T, L, G)
            okk = verdicts(rr)
            allrows.append(dict(run=r.name, **{f"check{k}": int(okk[k]) for k in okk},
                                ridge=value(rr, 1, "ridge share of trail length (step 1)"),
                                ne=value(rr, 2, "N-to-E share of trail length"),
                                groups=value(rr, 3, "trail groups"),
                                dist_green=value(rr, 4, "green: mean distance from the base"),
                                dist_blue=value(rr, 4, "blue: mean distance from the base"),
                                dist_black=value(rr, 4, "black: mean distance from the base"),
                                cos_green=value(rr, 5, "green: mean cos"),
                                cos_blue=value(rr, 5, "blue: mean cos"),
                                cos_black=value(rr, 5, "black: mean cos"),
                                km_per_1000ac=value(rr, 6, "km of trail per 1,000 skiable acres")))
        with open(OUT / "conventional_checks_all_weightings.csv", "w", newline="") as f:
            wr = csv.DictWriter(f, fieldnames=list(allrows[0]))
            wr.writeheader()
            for r in allrows:
                wr.writerow({k: f"{x:.4g}" if isinstance(x, float) else x for k, x in r.items()})
    rows, extra = measure(run, T, L, G)
    ok = verdicts(rows)
    write_csv(rows, OUT / f"conventional_checks_{name}.csv")
    md = write_md(rows, ok, extra, name, run, OUT / f"conventional_checks_{name}.md")
    if not a.run:
        figure(T, L, extra, REPO / "figures" / "resort" / "conventional_checks.png")
    for r in rows:
        print(r["check"], r["measure"], r["value"], r["compare"])
    print(ok)
    return md


if __name__ == "__main__":
    main()
