"""Problem Part 4: can the resort accommodate 50 % beginners, 35 % intermediates, 15 % advanced?

Method: A63 (docs/plan/3_analysis.md). The trail mix is not changed.
  1. Each group skis only its colors: beginners green; intermediates green and blue; advanced all.
     Colors are effective colors (A60), so a green trail counts as green only if a beginner can
     reach it from the base on green.
  2. Terrain capacity per color: C_k = A_k * d_k, with A_k the trail acres of color k and d_k the
     planning density (skiers per acre at one time; Aspen Skiing Company, 2018, Table II-3).
  3. The most skiers N the terrain holds for a customer mix (f1 = beginner share, f2 = beginner +
     intermediate share):
         N_max = min( C_g / f1,  (C_g + C_b) / f2,  C_g + C_b + C_k )
     Each term is one group's limit: beginners fit only on green; beginners plus intermediates fit
     only on green plus blue; everyone fits on all terrain.
  4. Test: the survey mix is accommodated if its N_max is at least the N_max of a typical market
     (20 / 60 / 20; Aspen Skiing Company, 2018, Table IV-4, grouped).

Two ways to run it, from the repo root:
    python models/resort/analysis/skier_mix.py
        Planned case, no map: trail AREA split 20 / 40 / 40. Everything scales with total trail
        area, so results are given per 100 acres of trail.
    python models/resort/analysis/skier_mix.py --trails <run folder>/trails.csv --name <label>
        A finished map: reads trails.csv as written by models/resort/run.py (columns used:
        effective_color, length_m, kind). Area = length x corridor width of the trail's kind.
    Add --time-shares results/time_shares_<map>.csv to also run step 3 with fixed time shares
    (time_shares.py): intermediates and advanced skiers also ski easier trails on the way to and
    from their runs. Then the skiers on color k are N * sum_g f_g t_gk, and
         N_max = min_k C_k / sum_g f_g t_gk
    with t_gk the share of group g's time on color k (beginners 100 % green, A63).
Outputs: models/resort/analysis/results/skier_mix_<name>.md and .csv, and
figures/resort/skier_mix_<name>.png.
"""
import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
COLORS = ("green", "blue", "black")
M2_PER_ACRE = 4046.86

# Planning densities, skiers per acre at one time (Aspen Skiing Company, 2018, Table II-3).
# Table II-3 ranges: beginner 25-35, novice 12-25, low intermediate 8-20, intermediate 6-15,
# advanced 4-10, expert 2-5. Green = novice, blue = intermediate, black = advanced (A63; grade
# bands of Table II-1). "planning" is the low end the table says to plan with; "high" the high end.
DENSITIES = {"planning": {"green": 12, "blue": 6, "black": 4},
             "high": {"green": 25, "blue": 15, "black": 10}}
# Customer mixes: beginner, intermediate, advanced shares.
MIXES = {"survey 50/35/15": (0.50, 0.35, 0.15),          # docs/PROBLEM.md, Part 4
         "typical market 20/60/20": (0.20, 0.60, 0.20)}  # Aspen Table IV-4, grouped (A63)

ap = argparse.ArgumentParser()
ap.add_argument("--trails", help="trails.csv of a finished map; omit for the planned 20/40/40 case")
ap.add_argument("--name", default="planned", help="label for the output files")
ap.add_argument("--w-main", type=float, default=1.0, help="corridor width of main trails, m (A65)")
ap.add_argument("--w-branch", type=float, default=1.0, help="corridor width of branch trails, m (A66)")
ap.add_argument("--source", help="how to name the input map in the write-up (default: the --trails path)")
ap.add_argument("--time-shares", help="time_shares_<name>.csv from time_shares.py: intermediates and advanced "
                                      "skiers spend measured shares of their time on each color")
args = ap.parse_args()


def trail_acres():
    """Acres of trail by effective color. Planned case: 100 acres split 20 / 40 / 40."""
    if not args.trails:
        return {"green": 20.0, "blue": 40.0, "black": 40.0}, "per 100 acres of trail (planned 20/40/40)"
    t = pd.read_csv(args.trails, comment="#")
    w = t["kind"].map({"main": args.w_main}).fillna(args.w_branch) if "kind" in t else args.w_main
    acres = (t["length_m"] * w / M2_PER_ACRE).groupby(t["effective_color"]).sum()
    if args.w_main == args.w_branch == 1.0:          # widths not given: shares by length only
        acres = 100 * acres / acres.sum()
        return {c: float(acres.get(c, 0)) for c in COLORS}, "per 100 acres of trail (shares by length)"
    return {c: float(acres.get(c, 0)) for c in COLORS}, "acres of trail on the map"


def n_max(cap, mix):
    """Most skiers at once, and the group whose limit binds (step 3)."""
    f1, f2 = mix[0], mix[0] + mix[1]
    limits = {"beginner": cap["green"] / f1,
              "beginner+intermediate": (cap["green"] + cap["blue"]) / f2,
              "all": sum(cap.values())}
    bind = min(limits, key=limits.get)
    return limits[bind], bind, limits


A, unit = trail_acres()
rows = []
for dname, dens in DENSITIES.items():
    cap = {c: A[c] * dens[c] for c in COLORS}
    total = sum(cap.values())
    for mname, mix in MIXES.items():
        N, bind, lim = n_max(cap, mix)
        rows.append({"densities": dname, "customer_mix": mname,
                     "green_acres": round(A["green"], 1), "blue_acres": round(A["blue"], 1),
                     "black_acres": round(A["black"], 1),
                     "cap_green": round(cap["green"]), "cap_blue": round(cap["blue"]), "cap_black": round(cap["black"]),
                     "limit_beginner": round(lim["beginner"]),
                     "limit_beginner_intermediate": round(lim["beginner+intermediate"]),
                     "limit_all": round(lim["all"]), "max_skiers_at_once": round(N), "binding": bind,
                     "share_of_capacity_used": round(N / total, 3),
                     "beginners_per_green_acre_at_max": round(mix[0] * N / A["green"], 1) if A["green"] else None})
res = pd.DataFrame(rows)
out = HERE / "results"
out.mkdir(exist_ok=True)
res.to_csv(out / f"skier_mix_{args.name}.csv", index=False)

# ---------------------------------------------------------------- headline numbers (planning densities)
p = res[res.densities == "planning"].set_index("customer_mix")
n_s, n_t = p.loc["survey 50/35/15", "max_skiers_at_once"], p.loc["typical market 20/60/20", "max_skiers_at_once"]
dens = DENSITIES["planning"]
cap = {c: A[c] * dens[c] for c in COLORS}
cap_share = {c: cap[c] / sum(cap.values()) for c in COLORS}
# What it would take to hold the survey mix at the typical market's N_max:
need_green = 0.50 * n_t / dens["green"]                       # green acres for the beginners
crowd = 0.50 * n_t / A["green"] if A["green"] else float("nan")   # or beginners per existing green acre
verdict = "Yes" if n_s >= n_t else "Not fully"
bind_s = p.loc["survey 50/35/15", "binding"]
unit_note = "per 100 acres of trail" if unit.startswith("per") else f"on the map's {sum(A.values()):,.0f} acres of trail"
why = (f"Why: the trails' skier capacity by color is {100 * cap_share['green']:.1f} / {100 * cap_share['blue']:.1f} / "
       f"{100 * cap_share['black']:.1f} % (green / blue / black); the survey's customers are 50 / 35 / 15 %. ")
if bind_s == "beginner":
    why += (f"Green holds {100 * cap_share['green']:.1f} % of capacity, less than the 50 % of customers who can only "
            f"ski green.\n\nTo hold the survey mix at the typical market's {n_t:,.0f} skiers would take either "
            f"{need_green:,.1f} green acres instead of {A['green']:,.1f} (a different trail mix, outside the question) "
            f"or {crowd:.1f} beginners per green acre instead of the planning {dens['green']} (inside Aspen's novice "
            f"range of 12 to 25, Table II-3).")
elif bind_s == "beginner+intermediate":
    gb = 100 * (cap_share["green"] + cap_share["blue"])
    why += (f"Green and blue together hold {gb:.1f} % of capacity, less than the 85 % of customers (beginners plus "
            f"intermediates) who can't ski black. Green alone ({100 * cap_share['green']:.1f} %) covers the 50 % beginners.")
else:
    why += "Every group's terrain has room; only total capacity limits the number."

# ---------------------------------------------------------------- figure
fig, ax = plt.subplots(figsize=(7, 4))
groups = ("beginner", "intermediate", "advanced")
xs = range(3)
ax.bar([x - 0.2 for x in xs], [100 * s for s in MIXES["survey 50/35/15"]], 0.4, color="#e6862e",
       label="customers (survey)")
ax.bar([x + 0.2 for x in xs], [100 * cap_share[c] for c in COLORS], 0.4, color="#3b6fb6",
       label="skier capacity of the trails")
for x, c in zip(xs, COLORS):
    ax.text(x + 0.2, 100 * cap_share[c] + 1, f"{100 * cap_share[c]:.1f}%", ha="center", fontsize=8)
    ax.text(x - 0.2, 100 * MIXES["survey 50/35/15"][x] + 1, f"{100 * MIXES['survey 50/35/15'][x]:.0f}%",
            ha="center", fontsize=8)
ax.set_xticks(list(xs), [f"{g}\n({c} trails)" for g, c in zip(groups, COLORS)])
ax.set_ylabel("share (%)")
ax.set_ylim(0, 60)
ax.legend(frameon=False)
ax.set_title(f"Customers vs trail capacity by ability ({args.name})", fontsize=10)
fig.tight_layout()
fdir = REPO / "figures" / "resort"
fdir.mkdir(parents=True, exist_ok=True)
fig.savefig(fdir / f"skier_mix_{args.name}.png", dpi=150)
plt.close(fig)


# ---------------------------------------------------------------- write-up
def md_table(df):
    cols = ["densities", "customer_mix", "limit_beginner", "limit_beginner_intermediate", "limit_all",
            "max_skiers_at_once", "binding", "share_of_capacity_used", "beginners_per_green_acre_at_max"]
    lines = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    lines += ["| " + " | ".join(str(r[c]) for c in cols) + " |" for _, r in df.iterrows()]
    return "\n".join(lines)


h = res[res.densities == "high"].set_index("customer_mix")
n_sh, n_th = h.loc["survey 50/35/15", "max_skiers_at_once"], h.loc["typical market 20/60/20", "max_skiers_at_once"]
src = args.source or args.trails or "none (planned 20/40/40 trail area)"
answer_head = ("## Answer if every skier can be put on their own color (A63 as written; an upper bound)"
               if args.time_shares else "## Answer")
md = f"""# Problem Part 4: skier mix, case `{args.name}`

Written by `models/resort/analysis/skier_mix.py`; do not edit by hand. Method: A63
([docs/plan/3_analysis.md](../../../../docs/plan/3_analysis.md)). Input trails: {src}.
Areas are {unit}: green {A['green']:.1f}, blue {A['blue']:.1f}, black {A['black']:.1f}.

{answer_head}

**{verdict}.** At planning densities the trails hold **{n_s:,.0f}** skiers at once with the survey mix
(50 / 35 / 15), against **{n_t:,.0f}** with a typical market (20 / 60 / 20): **{100 * (1 - n_s / n_t):.0f} % fewer**
({unit_note}). The binding group for the survey mix is **{p.loc['survey 50/35/15', 'binding']}**.

{why}

## Capacity under each customer mix

{md_table(res)}

*Columns: `limit_*` is the most skiers each group's terrain allows (step 3 of the method);
`max_skiers_at_once` the smallest of them; `binding` the group whose limit it is;
`share_of_capacity_used` = max skiers / total capacity; `beginners_per_green_acre_at_max` the
crowding on green at that number. Full table: `skier_mix_{args.name}.csv`.*

![Skier mix](../../../../figures/resort/skier_mix_{args.name}.png)

*Figure. Orange: survey customers by ability (docs/PROBLEM.md, Part 4). Blue: share of the trails'
skier capacity (acres x planning density, Aspen Skiing Company, 2018, Table II-3) open only at that
group's level: green for beginners, blue for intermediates, black for advanced. Made by
`models/resort/analysis/skier_mix.py`.*

## Sensitivity

- **High-end densities** (25 / 15 / 10): survey {n_sh:,.0f} vs typical {n_th:,.0f}, {100 * (1 - n_sh / n_th):.0f} % fewer.
  The conclusion holds.
- **Green density break-even:** beginners stop binding when green capacity reaches half of all capacity.
  With blue and black at {dens['blue']} and {dens['black']}, and a 20 / 40 / 40 area split, that needs
  $0.2\\,d_g \\ge 0.5\\,(0.2\\,d_g + 0.4 \\cdot {dens['blue']} + 0.4 \\cdot {dens['black']})$, so $d_g \\ge {2 * (dens['blue'] + dens['black'])}$
  skiers per acre on green: inside Aspen's novice range (12 to 25) but well above the planning value of
  {dens['green']}. So the survey mix fits only if beginner trails are run more crowded than planned.

## Limits

- One resort's densities are applied to another, and they count skiers at one moment, not per day.
- Capacity is terrain only: lifts, lodges and parking are not checked.
- A63 step 1 also asks that a beginner can ski back down on green; the effective color (A60) covers
  the way up only. Until trails.csv carries that, every effective green counts.
"""
def pct(a, b):
    """'x % fewer' or 'x % more' for a against b."""
    return f"{abs(100 * (1 - a / b)):.0f} % {'fewer' if a < b else 'more'}"


if args.time_shares:
    ts = pd.read_csv(args.time_shares).set_index("group")
    T = {"beginner": (1.0, 0.0, 0.0)}                                   # A63: beginners ski only green
    for g_ in ("intermediate", "advanced"):
        v = np.array([ts.loc[g_, f"time_{c}"] for c in COLORS], float)
        T[g_] = tuple(v / v.sum())
    trows = []
    for dname, dens_ in DENSITIES.items():
        cap_ = {c: A[c] * dens_[c] for c in COLORS}
        for mname, mix in MIXES.items():
            D = {c: sum(f * T[g_][i] for f, g_ in zip(mix, ("beginner", "intermediate", "advanced")))
                 for i, c in enumerate(COLORS)}                       # skiers on color c per skier
            lim = {c: cap_[c] / D[c] if D[c] else float("inf") for c in COLORS}
            bind = min(lim, key=lim.get)
            trows.append({"densities": dname, "customer_mix": mname,
                          **{f"skiers_on_{c}_per_skier": round(D[c], 3) for c in COLORS},
                          **{f"limit_{c}": round(lim[c]) for c in COLORS},
                          "max_skiers_at_once": round(lim[bind]), "binding_color": bind,
                          "share_of_capacity_used": round(lim[bind] / sum(cap_.values()), 3)})
    tr = pd.DataFrame(trows)
    tr.to_csv(out / f"skier_mix_{args.name}_time_shares.csv", index=False)
    tp = tr[tr.densities == "planning"].set_index("customer_mix")
    ms, mt = tp.loc["survey 50/35/15", "max_skiers_at_once"], tp.loc["typical market 20/60/20", "max_skiers_at_once"]
    th = tr[tr.densities == "high"].set_index("customer_mix")
    hs, ht = th.loc["survey 50/35/15", "max_skiers_at_once"], th.loc["typical market 20/60/20", "max_skiers_at_once"]
    cols = list(tr.columns)
    tbl = "\n".join(["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)] +
                     ["| " + " | ".join(str(r[c]) for c in cols) + " |" for _, r in tr.iterrows()])
    md += f"""
## With measured time shares (skiers also ski easier trails to and from their runs)

The table above lets the model put every advanced skier on black. Here each group spends fixed shares of
its time on each color, from `{args.time_shares}` (made by `time_shares.py`: for each blue or black run,
the share of the lift-top-to-lift-bottom run spent on each color, averaged over all runs of that color).

| group | green | blue | black |
|---|---|---|---|
""" + "\n".join(f"| {g_} | {100 * T[g_][0]:.1f} % | {100 * T[g_][1]:.1f} % | {100 * T[g_][2]:.1f} % |"
                for g_ in ("beginner", "intermediate", "advanced")) + f"""

Runs whose way down needs a harder color than their own: {ts.loc['intermediate', 'runs_needing_harder_color']} of
{ts.loc['intermediate', 'targets']} blue runs (their exits; the shares above count that time on black). A skier who
stays within their ability can't ski them as drawn.

$N_{{\\max}} = \\min_k C_k / \\sum_g f_g t_{{gk}}$: each color must hold the skiers on it.

**Result:** at planning densities, survey mix **{ms:,.0f}** vs typical market **{mt:,.0f}**:
**{pct(ms, mt)}** (high-end densities: {hs:,.0f} vs {ht:,.0f}, {pct(hs, ht)}).
The survey mix is limited by **{tp.loc['survey 50/35/15', 'binding_color']}** terrain, the typical market by
**{tp.loc['typical market 20/60/20', 'binding_color']}**.

{tbl}

*Columns: `skiers_on_<color>_per_skier` = $\\sum_g f_g t_{{gk}}$; `limit_<color>` = $C_k$ divided by it;
`max_skiers_at_once` the smallest limit; `binding_color` its color. File: `skier_mix_{args.name}_time_shares.csv`.*
"""
(out / f"skier_mix_{args.name}.md").write_text(md)
print(md.split("## Capacity")[0])
