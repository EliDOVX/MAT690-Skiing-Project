"""Builds the final-map analysis report (Problem Part 4 skier mix, Problem Part 2 category ranks and the
conventional-wisdom checks of A62) from the result files of skier_mix.py, time_shares.py, rank.py and
conventional_checks.py, as Markdown and as PDF.

Run from the repo root, after the four scripts have been run on the final map with --name final_w1:
    python models/resort/analysis/report/build_report.py
Writes models/resort/analysis/report/final_map_analysis.md (the readable source), figures/resort/
time_shares_final_w1.png, and final_map_analysis.pdf (Markdown -> HTML with pandoc, HTML -> PDF with
the pre-installed Chromium through Playwright). Every number in the report is read from the CSVs.
"""
import subprocess
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
RES = HERE.parent / "results"
FIG = REPO / "figures" / "resort"
NAME = "final_w1"
SOURCE = ("`models/resort/results/run_w1_s0/`: "
          "the medoid of the 20 valid maps, chosen as the final map in `results/summary.md`")
LIFTS = 14
W_MAIN, W_BRANCH = 70, 45

sm = pd.read_csv(RES / f"skier_mix_{NAME}.csv").set_index(["densities", "customer_mix"])
st = pd.read_csv(RES / f"skier_mix_{NAME}_time_shares.csv").set_index(["densities", "customer_mix"])
ts = pd.read_csv(RES / f"time_shares_{NAME}.csv").set_index("group")
rk = pd.read_csv(RES / f"rank_{NAME}.csv")
ro = pd.read_csv(RES / f"rank_{NAME}_other_runs.csv")
me = rk[rk.name.str.startswith("Wasatch")].iloc[0]
S, T = "survey 50/35/15", "typical market 20/60/20"
A = sm.loc[("planning", S)]
acres = {c: A[f"{c}_acres"] for c in ("green", "blue", "black")}
tot_acres = sum(acres.values())
km = {c: me[f"{c}_km"] for c in ("green", "blue", "black")}


def pct(a, b):
    return f"{abs(100 * (1 - a / b)):.0f} % {'fewer' if a < b else 'more'}"


def n(x):
    return f"{x:,.0f}"


# ---------------------------------------------------------------- time-share figure
fig, ax = plt.subplots(figsize=(7, 2.6))
cols = {"green": "#2e9e44", "blue": "#1f5fd1", "black": "#2b2b2b"}
groups = ["beginner", "intermediate", "advanced"]
shares = {"beginner": (1.0, 0.0, 0.0)}
for g in ("intermediate", "advanced"):
    v = [ts.loc[g, f"time_{c}"] for c in cols]
    shares[g] = tuple(x / sum(v) for x in v)
for i, g in enumerate(groups):
    left = 0
    for j, (c, col) in enumerate(cols.items()):
        w = 100 * shares[g][j]
        ax.barh(i, w, left=left, color=col)
        if w >= 6:
            ax.text(left + w / 2, i, f"{w:.0f}%", ha="center", va="center", color="white", fontsize=8)
        left += w
ax.set_yticks(range(3), groups)
ax.invert_yaxis()
ax.set_xlabel("share of skiing time (%)")
ax.set_xlim(0, 100)
ax.set_title("Where each group spends its skiing time on the final map", fontsize=10)
fig.tight_layout()
fig.savefig(FIG / f"time_shares_{NAME}.png", dpi=150)
plt.close(fig)

# ---------------------------------------------------------------- numbers for the text
fs, ft = sm.loc[("planning", S), "max_skiers_at_once"], sm.loc[("planning", T), "max_skiers_at_once"]
fsh, fth = sm.loc[("high", S), "max_skiers_at_once"], sm.loc[("high", T), "max_skiers_at_once"]
ms, mt = st.loc[("planning", S), "max_skiers_at_once"], st.loc[("planning", T), "max_skiers_at_once"]
msh, mth = st.loc[("high", S), "max_skiers_at_once"], st.loc[("high", T), "max_skiers_at_once"]
cap = {c: sm.loc[("planning", S), f"cap_{c}"] for c in cols}
capsh = {c: 100 * cap[c] / sum(cap.values()) for c in cols}
r = {c: int(me[f"{c}_rank"]) for c in ("vertical_m", "skiable_acres", "km_per_lift")}
acs = pd.read_csv(RES / f"rank_{NAME}_acres_sensitivity.csv").set_index("percentile")
rng = {c: (int(ro[f"{c}_rank"].min()), int(ro[f"{c}_rank"].max())) for c in r}


def ordinal(k):
    return f"{k}{'th' if 10 <= k % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(k % 10, 'th')}"


diffs = [100 * (a / b - 1) for a, b in ((ms, mt), (msh, mth), (fs, ft), (fsh, fth))]
lo_d, hi_d = min(diffs), max(diffs)


def signed(x):
    return f"{abs(x):.0f} % {'fewer' if x < 0 else 'more'}"


def rng_txt(c):
    lo, hi = rng[c]
    return f"#{lo} in all {len(ro)}" if lo == hi else f"#{lo} to #{hi}"


top = rk.sort_values("vertical_m_rank")
rank_rows = "\n".join(
    f"| {'**Our design**' if x.name.startswith('Wasatch') else x.name} | {x.region if isinstance(x.region, str) else 'Utah'} | "
    f"{x.vertical_m:,.0f} | {x.vertical_m_rank} | {x.skiable_acres:,.0f} | {x.skiable_acres_rank} | "
    f"{x.km_per_lift:.1f} | {x.km_per_lift_rank} |" for x in top.itertuples())

# ---------------------------------------------------------------- conventional-wisdom checks (A62)
cw = pd.read_csv(RES / "conventional_checks_run_w1_s0.csv").set_index("measure")
cwa = pd.read_csv(RES / "conventional_checks_all_weightings.csv")
cv = lambda m: float(cw.loc[m, "value"])
cc = lambda m: float(cw.loc[m, "compare"])
n_maps = len(cwa)
met = {k: int(cwa[f"check{k}"].sum()) for k in range(1, 7)}
dist = [cv(f"{c}: mean distance from the base (m)") / 1000 for c in ("green", "blue", "black")]
hgt = [cv(f"{c}: mean height above the base (m)") for c in ("green", "blue", "black")]
cos = [cv(f"{c}: mean cos(theta) = g/S") for c in ("green", "blue", "black")]
dens = cw[cw.index.str.startswith("trail density")]["value"].astype(float).tolist()
ok1 = cv("ridge share of trail length (step 1)") < cc("ridge share of trail length (step 1)")
ok2 = cv("N-to-E share of trail length") > cc("N-to-E share of trail length")
ok3 = all(a >= b for a, b in zip(dens, dens[1:]))
ok4 = dist[0] == min(dist) and hgt[0] == min(hgt)
ok5 = cos[2] == max(cos)
size = cv("km of trail per 1,000 skiable acres")
ok6 = 24 <= size <= 103
yn = lambda b: "yes" if b else "**no**"
counted = [ok1, ok3, ok4, ok5, ok6]

# ---------------------------------------------------------------- interpretation numbers
# (a) How full each color is at the survey mix's maximum (measured time shares, planning densities).
F_SURVEY = {"beginner": 0.50, "intermediate": 0.35, "advanced": 0.15}
F_TYPICAL = {"beginner": 0.20, "intermediate": 0.60, "advanced": 0.20}


def loads(f):
    """Skiers on each color per skier on the hill: sum over groups of share x time share (A63)."""
    return {c: sum(f[g] * shares[g][j] for g in groups) for j, c in enumerate(cols)}


def nmax(f):
    L = loads(f)
    return min(cap[c] / L[c] for c in cols), L


def use(f):
    """Share of each color's planning capacity in use when the hill holds its maximum for mix f."""
    N, L = nmax(f)
    return {c: N * L[c] / cap[c] for c in cols}


use_s, use_t = use(F_SURVEY), use(F_TYPICAL)
# (b) Skiable area vs skiers on it, survey mix at its maximum. Customers by ability (50 / 35 / 15) are not
# the skiers on each color: intermediates and advanced skiers also ski easier trails to reach theirs and get
# down (measured time shares), so each color's skier share is loads(F_SURVEY), which sums to 1.
DENS = {"green": 12, "blue": 6, "black": 4}                  # planning densities (Section 1.1)
L_s = loads(F_SURVEY)
cust = {"green": 0.50, "blue": 0.35, "black": 0.15}           # customers by ability, if each skied only their color
av = pd.DataFrame([{"color": c, "area_acres": round(acres[c], 1), "area_share": round(acres[c] / tot_acres, 4),
                    "customer_share": cust[c], "skier_share": round(L_s[c], 4),
                    "skiers_at_max": round(ms * L_s[c]), "skiers_per_acre_at_max": round(ms * L_s[c] / acres[c], 1),
                    "planning_density": DENS[c]} for c in cols])
av.to_csv(RES / f"area_vs_skiers_{NAME}.csv", index=False)
fig, ax = plt.subplots(figsize=(7, 3.4))
x = range(3)
bw = 0.27
bars = [("area_share", "share of skiable area (trail acres)", dict(color="#9aa5b1")),
        ("customer_share", "share of customers by ability (50 / 35 / 15)", dict(color="white", edgecolor="#e07b39", hatch="///")),
        ("skier_share", "share of skiers on it (with time on easier trails)", dict(color="#e07b39"))]
for k, (col, lab, kw) in enumerate(bars):
    v = 100 * av[col]
    ax.bar([xi + (k - 1) * bw for xi in x], v, bw, label=lab, **kw)
    for xi, vi in zip(x, v):
        ax.text(xi + (k - 1) * bw, vi + 1, f"{vi:.0f}%", ha="center", fontsize=7.5)
ax.set_xticks(list(x), ["green", "blue", "black"])
ax.set_ylabel("% of total")
ax.set_ylim(0, 80)
ax.legend(fontsize=7.5, frameon=False, loc="upper right")
ax.set_title("Survey mix (50 / 35 / 15) on the final map: skiable area vs skiers on it", fontsize=10)
fig.tight_layout()
fig.savefig(FIG / f"area_vs_skiers_{NAME}.png", dpi=150)
plt.close(fig)
avc = av.set_index("color")
# (c) Land: the whole property vs the ski area kept by A52, on the model's own 30 m grid.
import sys  # noqa: E402
sys.path.insert(0, str(REPO))
from models.resort.config import Settings  # noqa: E402
from models.resort.common.terrain import load_terrain  # noqa: E402
_S = Settings()
_T = load_terrain(_S)
_cell = _T.h ** 2 / 4046.86
prop_acres = float(_T.mask.sum()) * _cell
_T.restrict(_S.SKI_AREA_MIN_Y)
area_acres = float(_T.mask.sum()) * _cell
oth = rk[~rk.name.str.startswith("Wasatch")]
acre_per_km = me.skiable_acres / me.slopes_total_km
res_acre_per_km = (oth.skiable_acres / oth.slopes_total_km).median()
km_rank = int((oth.slopes_total_km > me.slopes_total_km).sum() + 1)
pd.DataFrame([{"property_acres": round(prop_acres), "ski_area_acres": round(area_acres),
               "cut_share": round(1 - area_acres / prop_acres, 3), "map_skiable_acres": me.skiable_acres,
               "map_km": me.slopes_total_km, "map_acres_per_km": round(acre_per_km, 1),
               "resorts_median_acres_per_km": round(res_acre_per_km, 1), "map_km_rank_of_17": km_rank}]
             ).to_csv(RES / f"rank_{NAME}_land.csv", index=False)

md = f"""---
title: "Analysis of the final map"
subtitle: "Problem Part 4 (50 / 35 / 15 customers), Problem Part 2 (ranking by category) and conventional-wisdom checks"
date: "2026-12-12"
---

*Generated by `models/resort/analysis/report/build_report.py` from the result files in
`models/resort/analysis/results/`; do not edit by hand. Methods: `models/resort/analysis/README.md`.*

# Summary

- **Map.** The final map: {SOURCE}. {me.slopes_total_km:.1f} km of trail on {LIFTS} lifts; by effective
  color (A60) {km['green']:.1f} / {km['blue']:.1f} / {km['black']:.1f} km green / blue / black
  ({100 * km['green'] / me.slopes_total_km:.0f} / {100 * km['blue'] / me.slopes_total_km:.0f} / {100 * km['black'] / me.slopes_total_km:.0f} %).
  With corridors of {W_MAIN} m (main slopes) and {W_BRANCH} m (branch trails) (A65, A66) that is
  {n(tot_acres)} acres of trail: {n(acres['green'])} / {n(acres['blue'])} / {n(acres['black'])}.
- **Part 4: yes, with at most a modest loss.** With half of the customers beginners, the trails hold
  {n(ms)} skiers at once against {n(mt)} for a typical 20 / 60 / 20 market ({pct(ms, mt)}), counting the time
  intermediates and advanced skiers spend on easier trails. At the high end of the published densities it is
  {pct(msh, mth)}. Green terrain is what limits the survey mix.
- **Part 2: ranked by category** against the 16 North American resorts in the problem's spreadsheet:
  **#{r['vertical_m']} of 17 in vertical** ({me.vertical_m:,.0f} m), **#{r['skiable_acres']} in skiable acres** ({me.skiable_acres:,.0f}), and
  **#{r['km_per_lift']} in terrain per lift** ({me.km_per_lift:.1f} km per lift). The ranks barely change across the 20 valid
  maps from the search (vertical {rng_txt('vertical_m')}, skiable acres {rng_txt('skiable_acres')}, terrain per lift
  {rng_txt('km_per_lift')}).
- **What it means** (Sections 1.4 and 2.3). The design is strong on vertical and compact: each lift opens a lot
  of terrain. It is on the small side in skiable acres, a trade-off of using only the ranch's main block
  (A52). The survey mix does not fit the trail mix perfectly: green trails are about {100 * acres['green'] / tot_acres:.0f} % of the skiable
  area but carry {100 * L_s['green']:.0f} % of the survey skiers, and are full, while most of the black terrain is idle.
- **Conventional wisdom: {sum(counted)} of 5 counted checks met** (Section 3). The trails avoid ridge crests,
  cluster around the lifts and are of a normal size for the area. Two failures are limitations of the model:
  greens are not nearest the base, and blacks are not closest to the fall line.

![**The final map** (`models/resort/results/run_w1_s0/`). Trails by color, lifts (dashed) from terminals
(squares) to platforms (triangles). The four Olympic courses are marked in their event's color from a start
triangle to a labeled finish dot. Made by `models/resort/run.py`, which adds the "FINAL MAP" banner to the
medoid's map.](../../../../figures/resort/final_map.png){{width=58%}}

# 1. Problem Part 4: can the resort accommodate 50 / 35 / 15 customers?

## 1.1 Method

The trail mix is not changed. The check follows A63 (`docs/plan/3_analysis.md`).

1. **Who skis what.** Beginners ski green only; intermediates green and blue; advanced skiers everything.
2. **How many skiers an acre holds.** Planning densities from the Aspen Mountain Master Development Plan
   (Aspen Skiing Company, 2018, Table II-3), which gives skiers per acre at one time by ability class:

   | trail color | Aspen class (grade bands of its Table II-1) | range | planning value (low end) | high-end check |
   |---|---|---|---|---|
   | green | novice | 12 to 25 | 12 | 25 |
   | blue | intermediate | 6 to 15 | 6 | 15 |
   | black | advanced | 4 to 10 | 4 | 10 |

3. **Capacity of each color:** $C_k = A_k d_k$, with $A_k$ the acres of trail of color $k$ and $d_k$ its density.
   On the final map: green {n(cap['green'])}, blue {n(cap['blue'])}, black {n(cap['black'])} skiers
   ({capsh['green']:.1f} / {capsh['blue']:.1f} / {capsh['black']:.1f} % of the total).
4. **Most skiers at once, $N_{{\\max}}$.** Two versions:
   - **Free placement (A63 as written):** any skier can be put anywhere their ability allows, so
     $N_{{\\max}} = \\min\\left(C_g/f_1,\\ (C_g + C_b)/f_2,\\ C_g + C_b + C_k\\right)$, with $f_1$ the beginner share
     and $f_2$ the beginner + intermediate share. This is an upper bound.
   - **Measured time shares:** skiers who come for a blue or black run also ski the trails from the lift top
     to it and from its end to a lift bottom. Each group $g$ spends a share $t_{{gk}}$ of its time on color $k$,
     and each color must hold the skiers on it: $N_{{\\max}} = \\min_k C_k / \\sum_g f_g t_{{gk}}$.
5. **Test:** compare with a typical market of 20 / 60 / 20 (Aspen Skiing Company, 2018, Table IV-4, grouped).
   The resort accommodates the survey mix if it holds about as many skiers as for that market.

## 1.2 Time shares measured on the map

For every trail, one run = the approach from the lift top + the trail + the exit to a lift bottom, with time
taken as proportional to length. Each group's shares are the plain average over the trails of its color:
{int(ts.loc['intermediate', 'targets'])} blue trails for intermediates, {int(ts.loc['advanced', 'targets'])} black trails for
advanced skiers. Beginners count as 100 % green (A63).

| group | trails averaged | the trail itself, share of a run | green | blue | black |
|---|---|---|---|---|---|
| intermediate | {int(ts.loc['intermediate', 'targets'])} blue | {100 * ts.loc['intermediate', 'mean_share_on_target']:.0f} % | {100 * shares['intermediate'][0]:.1f} % | {100 * shares['intermediate'][1]:.1f} % | {100 * shares['intermediate'][2]:.1f} % |
| advanced | {int(ts.loc['advanced', 'targets'])} black | {100 * ts.loc['advanced', 'mean_share_on_target']:.0f} % | {100 * shares['advanced'][0]:.1f} % | {100 * shares['advanced'][1]:.1f} % | {100 * shares['advanced'][2]:.1f} % |

![Share of skiing time on each color, by ability group, on the final map. Intermediates and advanced: averages
over their trails of the approach + trail + exit lengths by color (`time_shares.py`). Beginners: 100 % green
(A63).](../../../../figures/resort/time_shares_{NAME}.png){{width=75%}}

On this map most black trails are short branches off long green and blue main slopes, so advanced skiers spend
only {100 * shares['advanced'][2]:.0f} % of their time on black.

## 1.3 Result

| method | densities | survey 50/35/15 | typical 20/60/20 | difference | limited by (survey) |
|---|---|---|---|---|---|
| measured time shares | planning | **{n(ms)}** | **{n(mt)}** | **{pct(ms, mt)}** | {st.loc[('planning', S), 'binding_color']} terrain |
| measured time shares | high end | {n(msh)} | {n(mth)} | {pct(msh, mth)} | {st.loc[('high', S), 'binding_color']} terrain |
| free placement (upper bound) | planning | {n(fs)} | {n(ft)} | {pct(fs, ft)} | {sm.loc[('planning', S), 'binding']} |
| free placement (upper bound) | high end | {n(fsh)} | {n(fth)} | {pct(fsh, fth)} | {sm.loc[('high', S), 'binding']} |

*Skiers on the trails at one time, on the map's {n(tot_acres)} acres of trail.*

![Survey customers by ability (orange) against the share of the trails' skier capacity open only at that level
(blue), planning densities. Made by `skier_mix.py`.](../../../../figures/resort/skier_mix_{NAME}.png){{width=70%}}

**Conclusion.** The final map can accommodate the survey population. Under every method and density set the
survey mix holds between {signed(lo_d)} and {signed(hi_d)} skiers than a typical market.
Two features help: the map is {100 * km['green'] / me.slopes_total_km:.0f} % green by length (above the 20 % floor), and
green trails hold the most skiers per acre, so green carries {capsh['green']:.0f} % of the capacity. The limit is
green terrain: at the survey mix's maximum the green trails are full (at the planning density), while the black
trails are far from full. A resort expecting this market should keep the green share at the top of its allowed range.

**Checks and limits.**

- {int(ts.loc['beginner', 'runs_needing_harder_color'])} of {int(ts.loc['beginner', 'targets'])} green trails end on a harder trail before a lift bottom;
  beginners are still counted as 100 % green. No blue trail needs black.
- Time is taken as proportional to length (unverified). If skiers cover the easier trails twice as fast, less of
  their time falls on them, which helps the survey mix.
- The densities come from one resort's plan and count skiers at one moment, not per day.
- Terrain only: lifts, lodges and parking are not checked.

## 1.4 What the result means

**It does not fit perfectly.** By length the trails are {100 * km['green'] / me.slopes_total_km:.0f} / {100 * km['blue'] / me.slopes_total_km:.0f} / {100 * km['black'] / me.slopes_total_km:.0f} green / blue / black; the survey
customers are 50 / 35 / 15. At the survey mix's maximum ({n(ms)} skiers, measured time shares, planning densities)
green terrain is {100 * use_s['green']:.0f} % full, blue {100 * use_s['blue']:.0f} % and black only {100 * use_s['black']:.0f} %. Of the black terrain's room,
{100 - 100 * use_s['black']:.0f} % sits unused while the beginner slopes are at their limit. The resort holds about as many
survey skiers as typical ones only because green trails hold three times as many skiers per acre as black ones:
green is {100 * acres['green'] / tot_acres:.0f} % of the trail acres but {capsh['green']:.0f} % of the capacity. (Black is not full for the typical market
either, {100 * use_t['black']:.0f} %, because advanced skiers spend most of a run getting to and from their black trails.)

![**Skiable area vs skiers on it**, survey mix, final map. Gray: each color's share of the {n(tot_acres)} acres
of trail. Hatched: customers by ability, as if each skied only their own color. Orange: the share of skiers
actually on each color, counting the time intermediates and advanced skiers spend on easier trails getting to
and from their own (measured time shares, Section 1.2). Made by `report/build_report.py`; data
`results/area_vs_skiers_{NAME}.csv`.](../../../../figures/resort/area_vs_skiers_{NAME}.png){{width=80%}}

The nuance makes the mismatch larger, not smaller. By ability, half the customers are beginners; on the hill,
{100 * L_s['green']:.0f} % of the skiers are on green, because intermediates and advanced skiers also ski the green main slopes.
Only {100 * L_s['black']:.0f} % are on black, though black is {100 * acres['black'] / tot_acres:.0f} % of the area. At the survey maximum that is
{avc.loc['green', 'skiers_per_acre_at_max']:.1f} skiers per green acre (planning density {DENS['green']}), {avc.loc['blue', 'skiers_per_acre_at_max']:.1f} per blue acre ({DENS['blue']}) and
{avc.loc['black', 'skiers_per_acre_at_max']:.1f} per black acre ({DENS['black']}). Beginner terrain is what a beginner-heavy market runs short of; a learning
area at the base (Section 3, check 4) would add it without changing the trail mix.

# 2. Problem Part 2: ranking against existing resorts

## 2.1 Categories

Only three categories are used, each one depending on the design and computable from the problem's spreadsheet
(`data/ski_slope_comparison.csv`: peak and base elevation, km of trail by color, lifts) plus the map:

1. **Vertical** (m): resorts: peak minus base elevation. Our design: the highest point of its trails minus the
   lowest. A larger vertical gives longer continuous descents.
2. **Skiable acres**: resorts: the spreadsheet's figure. Our design: the area within $w/2$ of any trail center
   line, overlaps counted once, with $w = {acs.loc[50, 'width_m']}$ m. That width is calibrated on the resorts: their
   skiable acres per km of trail correspond to a median strip {acs.loc[50, 'width_m']} m wide ($w_i$ = skiable acres
   $\\times$ 4046.86 / (km $\\times$ 1000); middle half {acs.loc[25, 'width_m']} to {acs.loc[75, 'width_m']} m). So our trails are
   counted the way the resorts' acreage relates to their trails, while the overlaps and gaps of our own layout still
   count. Size is a standard category in resort rankings (acreage).
3. **Terrain per lift** (km of trail per lift): how much terrain each lift opens.

The 160 km and the color mix are not ranked: they are requirements the design is built to meet.

## 2.2 Result

![The design (red) against the 16 resorts in each category. Made by `rank.py`.](../../../../figures/resort/rank_{NAME}.png){{width=100%}}

| resort | region | vertical (m) | rank | skiable acres | rank | km per lift | rank |
|---|---|---|---|---|---|---|---|
{rank_rows}

**Robustness.** The search produced 20 valid maps (one per weighting). Ranked the same way they place: vertical
{rng_txt('vertical_m')}, skiable acres {rng_txt('skiable_acres')}, terrain per lift {rng_txt('km_per_lift')} (`results/rank_{NAME}_other_runs.csv`). With the 25th or 75th percentile width instead of the median,
the final map's skiable acres are {acs.loc[25, 'map_skiable_acres']:,} or {acs.loc[75, 'map_skiable_acres']:,}
(#{acs.loc[25, 'rank_of_17']} or #{acs.loc[75, 'rank_of_17']}; `results/rank_{NAME}_acres_sensitivity.csv`).

**How to say it.** Among the 16 North American resorts in the comparison data, the Wasatch Peaks design would be
**{ordinal(r['vertical_m'])} in vertical drop**, **{ordinal(r['skiable_acres'])} in skiable acres** and **{ordinal(r['km_per_lift'])} in terrain per lift**.
The design is mid-to-low on size because it uses only the part of the ranch with good ski terrain, and its trails
run close together in pods around the lifts.

**Limits.** Resort verticals are advertised top-to-bottom figures, which can overstate what one run gives.
Our skiable acres depend on the calibrated width (see Robustness). More terrain per lift can also mean longer lift lines;
the spreadsheet has no lift capacity. One spreadsheet row, "Breckenridge, British Columbia", matches no resort
known by that name (data/README.md).

## 2.3 What the ranks say

- **Good at vertical: #{r['vertical_m']} of 17** ({me.vertical_m:,.0f} m, {me.vertical_m - oth.vertical_m.median():,.0f} m above the resorts' median). The ranch's
  relief gives long top-to-bottom descents.
- **Compact and efficient: #{r['km_per_lift']} in terrain per lift** ({me.km_per_lift:.1f} km per lift against a median of
  {oth.km_per_lift.median():.1f}). Fourteen lifts serve {me.slopes_total_km:.0f} km of trail, because each lift top feeds many
  trails that branch off long main slopes.
- **A bit small: #{r['skiable_acres']} in skiable acres** ({me.skiable_acres:,.0f} against a median of {oth.skiable_acres.median():,.0f}). This is not a short
  trail network: at {me.slopes_total_km:.0f} km it is #{km_rank} of 17 in length. It is a trade-off we took by cutting off
  parts of the ranch. The ski area is the main block north of $y = -4650$ m (A52: farther south the property narrows and holds no
  route the layout can serve; detached parcels are left out too), {n(area_acres)} of the
  property's {n(prop_acres)} acres ({100 * (1 - area_acres / prop_acres):.0f} % cut), so {me.slopes_total_km:.0f} km of trail run close together
  on less land: {acre_per_km:.1f} skiable acres per km of trail against the resorts' median of {res_acre_per_km:.1f}.
  Packing the trails close lets fewer lifts serve them (the point above), but leaves less room per skier
  (Section 1.4 shows green is the limit).

*Land figures on the model's 30 m grid (`models/resort/common/terrain.py`); file `results/rank_{NAME}_land.csv`.*

# 3. The final map against conventional wisdom

## 3.1 Method

Six checks were fixed before the final map existed, each a measured number with a sourced expected result (A62,
`docs/plan/3_analysis.md`, Section 2). How each is measured is recorded in A84: trails are cut into 5 m pieces,
every share is weighted by trail length, and colors are effective colors (A60). Script:
`models/resort/analysis/conventional_checks.py`; full write-up: `models/resort/analysis/conventional_checks.md`.
The checks were run once. Nothing in the model was changed because of them.

## 3.2 Result

| # | Check | Expected (source) | Final map | Met? | Maps meeting it (of {n_maps}) |
|-|---|--------|----------|-|--|
| 1 | Ridges | few trails on ridge crests, which lose snow to wind (Föhn & Meister, 1983) | {100 * cv("ridge share of trail length (step 1)"):.1f} % of trail length on ridge cells, vs {100 * cc("ridge share of trail length (step 1)"):.1f} % of the ranch | {yn(ok1)} | {met[1]} |
| 2 | Aspect (not counted, see below) | more trail facing north to east than the ranch (SE Group, 2024) | {100 * cv("N-to-E share of trail length"):.1f} %, vs {100 * cc("N-to-E share of trail length"):.1f} % of the ranch | {yn(ok2)} | {met[2]} |
| 3 | Pods | trails cluster around lifts (SE Group, 2024) | {dens[0]:.1f} km of trail per km² within 250 m of a lift line, {dens[1]:.1f} at 250–500 m, {dens[2]:.1f} at 0.5–1 km, {dens[3]:.1f} beyond | {yn(ok3)} | {met[3]} |
| 4 | Beginner terrain | greens nearest the base (Brent Harley and Associates, n.d.) | mean distance from the base {dist[0]:.2f} / {dist[1]:.2f} / {dist[2]:.2f} km (green / blue / black) | {yn(ok4)} | {met[4]} |
| 5 | Fall line | blacks closest to the fall line (SE Group, 2024) | mean cos θ = g/S: {cos[0]:.2f} / {cos[1]:.2f} / {cos[2]:.2f} | {yn(ok5)} | {met[5]} |
| 6 | Size | 24 to 103 km per 1,000 skiable acres (comparison resorts) | {size:.1f} | {yn(ok6)} | {met[6]} |

![Checks 3 to 5 on the final map. Left: trail density by distance from the nearest lift line. Middle: trail km by
distance from the base, per effective color. Right: share of each color's length by cos θ = g/S (1 = straight
down the fall line). Made by `conventional_checks.py` from the map's trail points and the 30 m elevation
grid.](../../../../figures/resort/conventional_checks.png)

**What passes.** The trails keep off ridge crests, stay within 1 km of a lift and thin out away from the lifts.
The total length is a normal amount of trail for 5,500 skiable acres. Nothing in the model asks for any of
these. Check 3 is partly built in, though, because every trail starts and ends at a lift or on another trail.

**Aspect is not counted.** The ranch's terrain gives the trails essentially one natural direction, down its
main slopes, so the share facing north to east mostly reflects the ranch, not a choice the design made. The
check passes, but the team judged it not useful evidence (2026-12-12).

**Limitations shown by the two failures** (the team chose to report them as limitations, 2026-12-12):

- **Greens are not near the base.** They average {dist[0]:.1f} km from it, the same as the other colors. No
  objective term rewards beginner terrain near the base, and the spread term (Q4) pulls trails of every color
  toward the far lifts. Almost no green starts at the two beginner lift tops next to the base. A real resort
  would add a beginner area at the base, outside the 160 km of designed trails.
- **Blacks are not closest to the fall line.** A trail's color comes from its steepest 100 m stretch (A40), so
  a black trail can traverse at a blue grade between steep pitches. Effective color (A60) also counts some
  easier trails as black. The routing does not prefer the fall line over a traverse of the same grade.

# Sources

- Aspen Skiing Company. (2018). *Aspen Mountain master development plan 2018*. USDA Forest Service.
  https://www.fs.usda.gov/media/233276 (Tables II-1 and II-3: https://www.fs.usda.gov/media/233284;
  Table IV-4: https://www.fs.usda.gov/media/233288)
- Brent Harley and Associates. (n.d.). *Big White Ski Resort master plan (draft), Section 4*. Province of
  British Columbia, Mountain Resorts Branch. (p. 4-3)
- Föhn, P. M. B., & Meister, R. (1983). Distribution of snow drifts on ridge slopes: measurements and theoretical
  approximations. *Annals of Glaciology, 4*, 52–57. https://doi.org/10.3189/S0260305500005231
- SE Group. (2024). *Giants Ridge mountain operations assessment*. Minnesota IRRRB. (pp. 7, 13)
- COMAP. (2017). *HiMCM 2017 problems: Problem B*, comparison spreadsheet (`data/ski_slope_comparison.csv`).

# Reproducing

From the repo root, with the final run folder at `<run>`:

```
python models/resort/analysis/time_shares.py --run <run> --name {NAME}
python models/resort/analysis/skier_mix.py --trails <run>/trails.csv --name {NAME} --w-main {W_MAIN} --w-branch {W_BRANCH} --time-shares models/resort/analysis/results/time_shares_{NAME}.csv
python models/resort/analysis/rank.py --run <run> --lifts {LIFTS} --name {NAME} --other-runs <the 20 run folders>
python -m models.resort.analysis.conventional_checks --all
python models/resort/analysis/report/build_report.py
```
"""
(HERE / "final_map_analysis.md").write_text(md)

# ---------------------------------------------------------------- PDF: Markdown -> HTML -> PDF
css = HERE / "report.css"
html = HERE / "final_map_analysis.html"
subprocess.run(["pandoc", str(HERE / "final_map_analysis.md"), "-s", "--mathml", "--embed-resources",
                f"--resource-path={HERE}", "-c", str(css), "-o", str(html)], check=True)
js = f"""
const {{ chromium }} = require('playwright');
(async () => {{
  const b = await chromium.launch(); const p = await b.newPage();
  await p.goto('file://{html}'); await p.waitForTimeout(500);
  await p.pdf({{ path: '{HERE / "final_map_analysis.pdf"}', format: 'Letter', printBackground: true,
                margin: {{ top: '0.7in', bottom: '0.7in', left: '0.7in', right: '0.7in' }} }});
  await b.close();
}})();
"""
subprocess.run(["node", "-e", js], check=True, cwd="/tmp")
html.unlink()
print("wrote", HERE / "final_map_analysis.md", "and .pdf")
