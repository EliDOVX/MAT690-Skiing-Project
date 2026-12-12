# Analysis of the final map (Part 3)

**All final-map results, under one title ("Analysis of the final map"): [report/final_map_analysis.pdf](report/final_map_analysis.pdf)** (source:
[report/final_map_analysis.md](report/final_map_analysis.md), built by `report/build_report.py`). The final map is
`models/resort/results/run_w1_s0/`, the medoid of the
20 valid maps. In short:
- **Part 4:** the survey mix holds 10,703 skiers at once against 10,401 for a typical market (3 % more, planning
  densities, measured time shares); between 14 % fewer and 3 % more across all methods and density sets. Green limits it.
- **Part 2, by category, of 17:** #5 in vertical (1,212 m), #12 in skiable acres (2,579), #4 in terrain per lift
  (11.5 km). Across the 20 valid maps: #5, #9 to #12, #4.
- **What it means** (report Sections 1.4 and 2.3): good at vertical, compact on terrain per lift, a bit small in
  skiable acres (a trade-off of the A52 ski-area cut: 9,455 of the property's 12,998 acres; 16.1 skiable acres per km
  of trail against the resorts' 22.1). The survey mix does not fit perfectly: at its maximum green is full, black
  26 % in use. The team's argument (unverified) that advanced customers are worth more is shown as a what-if: if
  they ski $m$ times as many days, the mix on the hill shifts toward the trail mix ($m$ = 2: 12 % more than a typical
  market, black 49 % in use).

**Files the report itself writes** (`report/build_report.py`):
- `results/skier_mix_final_w1_days_weighting.csv`: one row per advanced days multiplier $m$ (`advanced_days_multiplier`);
  the mix on the hill on a given day (`hill_beginner`, `hill_intermediate`, `hill_advanced`, shares);
  `max_skiers_at_once` and `vs_typical_market` (fraction more or fewer than the 20 / 60 / 20 market, measured
  time shares, planning densities); `green_use`, `blue_use`, `black_use` (share of each color's capacity in use at that maximum).
- `results/rank_final_w1_land.csv`: `property_acres` and `ski_area_acres` (whole property and the A52 ski area, 30 m
  grid), `cut_share`, `map_skiable_acres`, `map_km`, `map_acres_per_km`, `resorts_median_acres_per_km`,
  `map_km_rank_of_17` (rank of the map's trail length among the 17).

**Conventional-wisdom checks (A62, plan Section 2):** [conventional_checks.md](conventional_checks.md), made by
`conventional_checks.py`; also Section 3 of the report. 3 of the 5 counted checks met (ridges, pods, size). The
two failures, reported as limitations: greens are not nearest the base, and blacks are not closest to the fall
line. Aspect passes but is not counted (team, 2026-12-12).

## Ranking by category (`rank.py`)

Three categories, each depending on the design and computable from `data/ski_slope_comparison.csv` plus the map:
vertical (highest minus lowest trail point), skiable acres (the area within $w/2$ of any trail center line, with
$w$ = 89 m, the resorts' median of skiable acres × 4046.86 / (km of trail × 1000); 25th and 75th percentile widths
as the sensitivity check) and terrain per lift (km per lift). Higher is better; no combined rank. Trail length and
color mix are not ranked, because they are requirements. Outputs: `results/rank_<name>.csv` (17 rows: spreadsheet
columns, `vertical_m`, `skiable_acres`, `km_per_lift` and a `_rank` column for each),
`results/rank_<name>_acres_sensitivity.csv` (`percentile`, `width_m`, `map_skiable_acres`, `rank_of_17`),
`results/rank_<name>_other_runs.csv` (one row per other map: the three values and ranks),
`figures/resort/rank_<name>.png`.

```bash
python models/resort/analysis/rank.py --run <run folder> --lifts <lifts> --name <name> --other-runs <other run folders>
```

**Assumption (unverified, proposed for the team):** the map's skiable acres are counted with the resorts' median
skiable width per km of trail. Sensitivity: with the 25th / 75th percentile widths the final map ranks #14 / #10.


`skier_mix.py` answers Problem Part 4 (docs/PROBLEM.md): can the resort, with its trail mix unchanged,
accommodate customers who are 50 % beginners, 35 % intermediates and 15 % advanced? It implements A63
([docs/plan/3_analysis.md](../../../docs/plan/3_analysis.md)) and nothing more.

## Method in one paragraph

Each ability group skis only its colors (beginners green; intermediates green and blue; advanced all).
Each color's trail acres $A_k$ times a planning density $d_k$ (skiers per acre at one time) gives its
capacity $C_k$. The most skiers the trails hold for a mix with beginner share $f_1$ and
beginner-plus-intermediate share $f_2$ is
$$N_{\max} = \min\left(\frac{C_g}{f_1},\ \frac{C_g + C_b}{f_2},\ C_g + C_b + C_k\right).$$
The survey mix is accommodated if its $N_{\max}$ is at least that of a typical 20 / 60 / 20 market.

| Symbol | Meaning | Units | Value / source |
|---|---|---|---|
| $A_k$ | trail area of color $k$ (effective color, A60) | acres | planned: 20 / 40 / 40 of the total; map: length × corridor width |
| $d_k$ | planning density | skiers per acre at one time | green 12, blue 6, black 4 (low end of Aspen Skiing Company, 2018, Table II-3: novice 12–25, intermediate 6–15, advanced 4–10); high-end check 25 / 15 / 10 |
| $f_1$, $f_2$ | beginner share; beginner + intermediate share | – | survey 0.50, 0.85; typical market 0.20, 0.80 (Aspen Table IV-4, grouped) |

## How to run

```bash
python models/resort/analysis/skier_mix.py
```
Planned case, before a map exists: trail area split 20 / 40 / 40. Every capacity scales with total trail
area, so the results are per 100 acres of trail and the answer does not depend on trail length or width.

```bash
python models/resort/analysis/skier_mix.py --trails models/resort/results/<run>/trails.csv --name <run> --w-main <m> --w-branch <m>
```
A finished map: reads the `trails.csv` that models/resort/run.py writes (columns `effective_color`,
`length_m`, `kind`). With the corridor widths (A65, A66) it gives absolute numbers; without them, shares
by length. Tested on the teammate's development run `run_w0_s1` (development values, so not kept): it
read the file and gave 15 / 41 / 44 by length and 32 % fewer skiers for the survey mix.

## Time shares: skiers also ski easier trails (`time_shares.py`)

A63 as written lets the model put every advanced skier on black. In fact a skier who rides up for one
black run also skis from the lift top to it and from its end to a lift bottom, often on easier trails.
`time_shares.py` measures this on a map:

1. Each trail starts at a lift-top platform or on another trail, and ends at a lift bottom or on another
   trail (columns `start`, `end` of trails.csv; branch points lie exactly on the parent trail in
   trail_points.csv). So each trail has one approach and one exit.
2. One run on a target trail = approach + target + exit; time is taken as proportional to length.
3. Per target, the share of the run's length on each effective color; per group, the plain average over
   all targets of its color (intermediates: blue trails; advanced: black). Beginners stay 100 % green (A63).

`skier_mix.py --time-shares results/time_shares_<map>.csv` then uses
$N_{\max} = \min_k C_k / \sum_g f_g t_{gk}$, with $t_{gk}$ group $g$'s time share on color $k$ (each color
must hold the skiers on it).

```bash
python models/resort/analysis/time_shares.py --run <run folder> --name <map>
python models/resort/analysis/skier_mix.py --trails <run folder>/trails.csv --name <map> --time-shares models/resort/analysis/results/time_shares_<map>.csv
```

**Proposed amendment to A63, needs team approval:** time on a trail is proportional to its length.
**Unverified** (no source for skiing speed by color). Sensitivity check: if skiers cover the easier
off-target trails twice as fast (count them at half weight), the result below moves from 470 vs 428 to
474 vs 434 skiers (survey vs typical, planning densities). The conclusion doesn't change.

## Result on the newest map (development values)

Map: `models/resort/results/dev/run_w0_s2/` on branch claude/hopeful-mccarthy-lnlvah (commit 7e6078b; development runs removed from main 2026-12-12; in git history at commit eda133c),
the best run in the teammate's latest batch. It uses development values for open constants, so these
are not final results. Full write-up: [results/skier_mix_dev_run_w0_s2.md](results/skier_mix_dev_run_w0_s2.md).

| group | runs averaged | target trail's share of a run | time on green | blue | black |
|---|---|---|---|---|---|
| intermediate | 99 blue | 26 % | 1.5 % | 88.9 % | 9.6 % |
| advanced | 43 black | 39 % | 3.9 % | 14.0 % | 82.1 % |

Most of the approach and exit is on the same color, so the target is a small part of a run but the color
shares stay high.

| case (per 100 acres of trail) | survey 50/35/15 | typical 20/60/20 | binding color (survey / typical) |
|---|---|---|---|
| A63 as written (free placement, upper bound) | 480 | 600 | green / green+blue |
| measured time shares, planning densities | 470 | 428 | green / blue |
| measured time shares, high-end densities | 978 | 1,069 | green / blue |

With measured time shares the gap almost closes: the survey mix holds 10 % more skiers than a typical
market at planning densities and 9 % fewer at high-end densities. The reason is that a typical market's
60 % intermediates crowd the blue trails, while the survey's beginners fill the green ones. Green stays
the limit for the survey mix, and black terrain stays partly empty (the survey mix uses 73 % of total
capacity).

**Map finding (for the trail optimizer):** 38 of 99 blue runs and 22 of 69 green runs end on a harder
trail before reaching a lift bottom. Effective color (A60) checks only the way in from the base. The
shares above count that time on the harder color, as the map is drawn.

## Outputs

| File | What it holds |
|---|---|
| `results/skier_mix_<name>.md` | the answer, table, figure and sensitivity in words |
| `results/skier_mix_<name>.csv` | one row per density set × customer mix. Columns: `densities`, `customer_mix`; `green_acres`, `blue_acres`, `black_acres` (trail area, acres or per 100 acres); `cap_green`, `cap_blue`, `cap_black` ($C_k$, skiers); `limit_beginner`, `limit_beginner_intermediate`, `limit_all` (the three terms of $N_{\max}$); `max_skiers_at_once` ($N_{\max}$); `binding` (the group whose limit is smallest); `share_of_capacity_used` ($N_{\max} / \sum C_k$); `beginners_per_green_acre_at_max` |
| `figures/resort/skier_mix_<name>.png` | customer shares vs capacity shares by ability |
| `results/skier_mix_<name>_time_shares.csv` | with `--time-shares`: per density set × mix, `skiers_on_<color>_per_skier` ($\sum_g f_g t_{gk}$), `limit_<color>`, `max_skiers_at_once`, `binding_color`, `share_of_capacity_used` |
| `results/time_shares_<map>.csv` | per group: `targets`, `mean_share_on_target`, `time_green`, `time_blue`, `time_black`, `runs_needing_harder_color` |
| `results/time_share_runs_<map>.csv` | per target trail: `trail_id`, `color`, `length_m`, `approach_m`, `exit_m`, `run_m`, `share_on_target`, `share_green`, `share_blue`, `share_black` |

## Result for the planned 20 / 40 / 40 mix

See [results/skier_mix_planned.md](results/skier_mix_planned.md). In short: not fully. Per 100 acres of
trail the survey mix fits 480 skiers at once against 600 for a typical market (20 % fewer; 27 % fewer at
high-end densities), and beginners are the binding group. Green holds 37.5 % of the trails' skier
capacity but beginners are 50 % of customers. Holding 600 would take 25 % more green area, or 15
beginners per green acre instead of 12.

## Limits

- One resort's densities are applied to another; skiers at one moment, not per day.
- Terrain only: lifts, lodges and parking are not checked (A63 dropped the lift check).
- A green trail with no green way back down still counts as green until trails.csv carries that (A63 step 1).
