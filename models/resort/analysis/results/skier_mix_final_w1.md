# Problem Part 4: skier mix, case `final_w1`

Written by `models/resort/analysis/skier_mix.py`; do not edit by hand. Method: A63
([docs/plan/3_analysis.md](../../../../docs/plan/3_analysis.md)). Input trails: models/resort/results/run_w1_s0/ (final map: medoid of the 20 weightings) on branch claude/hopeful-mccarthy-lnlvah, commit cff93aa.
Areas are acres of trail on the map: green 599.2, blue 755.1, black 661.1.

## Answer if every skier can be put on their own color (A63 as written; an upper bound)

**Not fully.** At planning densities the trails hold **13,790** skiers at once with the survey mix
(50 / 35 / 15), against **14,366** with a typical market (20 / 60 / 20): **4 % fewer**
(on the map's 2,015 acres of trail). The binding group for the survey mix is **beginner+intermediate**.

Why: the trails' skier capacity by color is 50.1 / 31.5 / 18.4 % (green / blue / black); the survey's customers are 50 / 35 / 15 %. Green and blue together hold 81.6 % of capacity, less than the 85 % of customers (beginners plus intermediates) who can't ski black. Green alone (50.1 %) covers the 50 % beginners.

## Capacity under each customer mix

| densities | customer_mix | limit_beginner | limit_beginner_intermediate | limit_all | max_skiers_at_once | binding | share_of_capacity_used | beginners_per_green_acre_at_max |
|---|---|---|---|---|---|---|---|---|
| planning | survey 50/35/15 | 14381 | 13790 | 14366 | 13790 | beginner+intermediate | 0.96 | 11.5 |
| planning | typical market 20/60/20 | 35953 | 14652 | 14366 | 14366 | all | 1.0 | 4.8 |
| high | survey 50/35/15 | 29961 | 30950 | 32919 | 29961 | beginner | 0.91 | 25.0 |
| high | typical market 20/60/20 | 74902 | 32884 | 32919 | 32884 | beginner+intermediate | 0.999 | 11.0 |

*Columns: `limit_*` is the most skiers each group's terrain allows (step 3 of the method);
`max_skiers_at_once` the smallest of them; `binding` the group whose limit it is;
`share_of_capacity_used` = max skiers / total capacity; `beginners_per_green_acre_at_max` the
crowding on green at that number. Full table: `skier_mix_final_w1.csv`.*

![Skier mix](../../../../figures/resort/skier_mix_final_w1.png)

*Figure. Orange: survey customers by ability (docs/PROBLEM.md, Part 4). Blue: share of the trails'
skier capacity (acres x planning density, Aspen Skiing Company, 2018, Table II-3) open only at that
group's level: green for beginners, blue for intermediates, black for advanced. Made by
`models/resort/analysis/skier_mix.py`.*

## Sensitivity

- **High-end densities** (25 / 15 / 10): survey 29,961 vs typical 32,884, 9 % fewer.
  The conclusion holds.
- **Green density break-even:** beginners stop binding when green capacity reaches half of all capacity.
  With blue and black at 6 and 4, and a 20 / 40 / 40 area split, that needs
  $0.2\,d_g \ge 0.5\,(0.2\,d_g + 0.4 \cdot 6 + 0.4 \cdot 4)$, so $d_g \ge 20$
  skiers per acre on green: inside Aspen's novice range (12 to 25) but well above the planning value of
  12. So the survey mix fits only if beginner trails are run more crowded than planned.

## Limits

- One resort's densities are applied to another, and they count skiers at one moment, not per day.
- Capacity is terrain only: lifts, lodges and parking are not checked.
- A63 step 1 also asks that a beginner can ski back down on green; the effective color (A60) covers
  the way up only. Until trails.csv carries that, every effective green counts.

## With measured time shares (skiers also ski easier trails to and from their runs)

The table above lets the model put every advanced skier on black. Here each group spends fixed shares of
its time on each color, from `models/resort/analysis/results/time_shares_final_w1.csv` (made by `time_shares.py`: for each blue or black run,
the share of the lift-top-to-lift-bottom run spent on each color, averaged over all runs of that color).

| group | green | blue | black |
|---|---|---|---|
| beginner | 100.0 % | 0.0 % | 0.0 % |
| intermediate | 37.6 % | 62.4 % | 0.0 % |
| advanced | 26.8 % | 30.6 % | 42.6 % |

Runs whose way down needs a harder color than their own: 0 of
44 blue runs (their exits; the shares above count that time on black). A skier who
stays within their ability can't ski them as drawn.

$N_{\max} = \min_k C_k / \sum_g f_g t_{gk}$: each color must hold the skiers on it.

**Result:** at planning densities, survey mix **10,703** vs typical market **10,401**:
**3 % more** (high-end densities: 22,299 vs 26,004, 14 % fewer).
The survey mix is limited by **green** terrain, the typical market by
**blue**.

| densities | customer_mix | skiers_on_green_per_skier | skiers_on_blue_per_skier | skiers_on_black_per_skier | limit_green | limit_blue | limit_black | max_skiers_at_once | binding_color | share_of_capacity_used |
|---|---|---|---|---|---|---|---|---|---|---|
| planning | survey 50/35/15 | 0.672 | 0.264 | 0.064 | 10703 | 17143 | 41383 | 10703 | green | 0.745 |
| planning | typical market 20/60/20 | 0.479 | 0.436 | 0.085 | 15005 | 10401 | 31038 | 10401 | blue | 0.724 |
| high | survey 50/35/15 | 0.672 | 0.264 | 0.064 | 22299 | 42857 | 103458 | 22299 | green | 0.677 |
| high | typical market 20/60/20 | 0.479 | 0.436 | 0.085 | 31261 | 26004 | 77594 | 26004 | blue | 0.79 |

*Columns: `skiers_on_<color>_per_skier` = $\sum_g f_g t_{gk}$; `limit_<color>` = $C_k$ divided by it;
`max_skiers_at_once` the smallest limit; `binding_color` its color. File: `skier_mix_final_w1_time_shares.csv`.*
