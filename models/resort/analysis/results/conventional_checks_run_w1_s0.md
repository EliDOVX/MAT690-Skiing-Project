# Conventional-wisdom checks (A62) on map `run_w1_s0`

Made by `python -m models.resort.analysis.conventional_checks` (models/resort/analysis/conventional_checks.py) from `models/resort/results/run_w1_s0`. The checks and their expected results were fixed in A62 ([docs/plan/3_analysis.md](../../../../docs/plan/3_analysis.md), Section 2) before the map existed. Every share is weighted by horizontal trail length and uses effective colors (A60). The numbers are in [conventional_checks_run_w1_s0.csv](conventional_checks_run_w1_s0.csv).

| # | Check | Expected (A62) | Measured | Meets it? |
|---|---|---|---|---|
| 1 | Ridges | trail share on ridge cells low | 12.4% of trail length on ridge cells; 14.9% of the ranch's cells are ridge cells | yes |
| 2 | Aspect | trail share facing N to E above the ranch's | 52.6% of trail length vs 48.4% of the ranch | yes |
| 3 | Pods | trails cluster around lifts | 2 trail groups for 8 lift-top platforms; density 7.45 km/km² within 250 m of a lift, 0.00 at 1–2 km | yes |
| 4 | Beginner terrain | greens nearest the base | mean distance from the base 3.56 / 3.24 / 3.57 km, height above it 424 / 421 / 578 m (green / blue / black) | no |
| 5 | Fall line | blacks closest to the fall line | mean cos θ 0.60 / 0.64 / 0.60 (green / blue / black) | no |
| 6 | Size | 24 to 103 km per 1,000 acres | 29.1 (160.3 km on 5,500 skiable acres) | yes |

**Result: 3 of the 5 counted checks meet the expectation** (check 2, aspect, is reported but not counted: the team judged it not useful, 2026-12-12, because the ranch gives trails essentially one natural direction). How each verdict is decided: 1, trail share below the ranch's share; 2, trail share above the ranch's share; 3, trail density falls (or stays level) with each step away from the lifts; 4, green has the smallest mean distance from the base and the smallest mean height above it; 5, black has the largest mean cos θ; 6, the number is inside the range of the comparison resorts.

## All measured numbers

`compare` is the reference the check compares against (blank: none). Rows marked [reported only] are not part of a verdict.

| check | measure | value | compare | note |
|---|---|---|---|---|
| 1 Ridges | ridge share of trail length (step 1) | 0.124 | 0.149 | compare = share of ranch cells that are ridge cells [rule] |
| 1 Ridges | ridge share of trail length (step 2) | 0.161 | 0.199 | compare = share of ranch cells that are ridge cells [sensitivity] |
| 1 Ridges | ridge share of ski-area cells (step 1) | 0.149 |  |  |
| 2 Aspect | N-to-E share of trail length | 0.526 | 0.484 | compare = share of ranch cells facing N to E |
| 2 Aspect | N-to-E share of ski-area cells | 0.505 |  |  |
| 3 Pods | trail groups (pods) | 2 | 8 | compare = lift-top platforms |
| 3 Pods | trail density 0-250 m from a lift (km per km^2) | 7.45 | 14.2 | compare = ski-area km^2 in the band |
| 3 Pods | trail density 250-500 m from a lift (km per km^2) | 3.56 | 9.44 | compare = ski-area km^2 in the band |
| 3 Pods | trail density 500-1000 m from a lift (km per km^2) | 1.85 | 8.98 | compare = ski-area km^2 in the band |
| 3 Pods | trail density 1000-2000 m from a lift (km per km^2) | 0 | 4.26 | compare = ski-area km^2 in the band |
| 3 Pods | trail density 2000-inf m from a lift (km per km^2) | 0 | 1.36 | compare = ski-area km^2 in the band |
| 3 Pods | median distance from a ski-area cell to the nearest trail (m) | 234 |  |  |
| 3 Pods | 90th percentile of that distance (m) | 1.31e+03 |  |  |
| 3 Pods | largest distance from a ski-area cell to a trail (m) | 2.94e+03 |  |  |
| 4 Beginner terrain | green: mean distance from the base (m) | 3.56e+03 |  |  |
| 4 Beginner terrain | blue: mean distance from the base (m) | 3.24e+03 |  |  |
| 4 Beginner terrain | black: mean distance from the base (m) | 3.57e+03 |  |  |
| 4 Beginner terrain | green: mean height above the base (m) | 424 |  |  |
| 4 Beginner terrain | blue: mean height above the base (m) | 421 |  |  |
| 4 Beginner terrain | black: mean height above the base (m) | 578 |  |  |
| 4 Beginner terrain | green: mean distance from the nearest lift bottom (m) [reported only] | 1.33e+03 |  |  |
| 4 Beginner terrain | blue: mean distance from the nearest lift bottom (m) [reported only] | 1.34e+03 |  |  |
| 4 Beginner terrain | black: mean distance from the nearest lift bottom (m) [reported only] | 1.75e+03 |  |  |
| 5 Fall line | green: mean cos(theta) = g/S | 0.598 |  |  |
| 5 Fall line | blue: mean cos(theta) = g/S | 0.637 |  |  |
| 5 Fall line | black: mean cos(theta) = g/S | 0.595 |  |  |
| 4 Beginner terrain | green (own color): mean distance from the base (m) [reported only] | 3.4e+03 |  |  |
| 4 Beginner terrain | blue (own color): mean distance from the base (m) [reported only] | 3.43e+03 |  |  |
| 4 Beginner terrain | black (own color): mean distance from the base (m) [reported only] | 3.48e+03 |  |  |
| 5 Fall line | green (own color): mean cos(theta) = g/S [reported only] | 0.608 |  |  |
| 5 Fall line | blue (own color): mean cos(theta) = g/S [reported only] | 0.615 |  |  |
| 5 Fall line | black (own color): mean cos(theta) = g/S [reported only] | 0.616 |  |  |
| 7 Difficulty vs terrain | green: mean ground grade S [reported only] | 0.319 |  |  |
| 7 Difficulty vs terrain | blue: mean ground grade S [reported only] | 0.352 |  |  |
| 7 Difficulty vs terrain | black: mean ground grade S [reported only] | 0.436 |  |  |
| 7 Difficulty vs terrain | green: mean trail grade g [reported only] | 0.164 |  |  |
| 7 Difficulty vs terrain | blue: mean trail grade g [reported only] | 0.209 |  |  |
| 7 Difficulty vs terrain | black: mean trail grade g [reported only] | 0.243 |  |  |
| 6 Size | km of trail per 1,000 skiable acres | 29.1 | 24-103 | 160.3 km on 5500 acres |
| 6 Size | km of trail per 1,000 acres of ski area [reported only] | 17 | 24-103 | ski area 9455 acres (A52 cut) |

## The same checks on all 20 weightings' maps

From [conventional_checks_all_weightings.csv](conventional_checks_all_weightings.csv) (`--all`). How many of the 20 maps meet each expectation:

| check | Ridges | Aspect | Pods | Beginner terrain | Fall line | Size |
|---|---|---|---|---|---|---|
| maps meeting it | 20 | 20 | 20 | 6 | 0 | 20 |

## Figure

![Checks 3 to 5 on the final map](../../../../figures/resort/conventional_checks.png)

*Figure: checks 3 to 5 on the final map (weighting 1). Left: trail km per km² of ski area in bands of distance from the nearest lift line (straight line from lift bottom to lift top). Middle: trail km by distance from the base terminal, one line per effective color. Right: share of each color's length by cos θ = g/S, where g is the trail's grade on one grid step and S the ground grade there (1 means straight down the fall line). Made by conventional_checks.py from trail_points.csv and the 30 m elevation grid.*
