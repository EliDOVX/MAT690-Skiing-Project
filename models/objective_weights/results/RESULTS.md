# Objective-weights model: results

Written by `run.py`; do not edit by hand. Method: [../README.md](../README.md).
Run: 200 sampled weightings, 705 candidate lifts,
6791 candidate trails, 75.4 s.

## 1. Recommended design (Problem Part 1)

Chosen by minimax regret from the pool of admissible optimal designs (pool member `sample_026`).

| Quantity | Value |
|---|---|
| Total trail length | 231.6 km (requirement: at least 160 km) |
| Runs | 102 |
| Green / blue / black share of length | 21% / 40% / 39% (target 20 / 40 / 40) |
| Lifts | 15 (capital cost about $202 M under A15) |
| Base elevation | 5,462 ft (1,665 m) |
| Highest lift top | 9,601 ft (2,926 m) |
| Lift-served vertical | 4,139 ft (1,262 m) |
| Longest run | 7.0 km |
| Largest single-run drop | 1,262 m (men's downhill needs at least 800 m) |
| Skiable area of cut trails | 2,687 acres (trails only, under A14) |
| Worst-case regret | 0.073 (at most 7.3% below the best pool design under any admissible weighting) |

Per-trail and per-lift tables: `final_trails.csv`, `final_lifts.csv`. Map: `final_design.geojson`.

![Recommended design](../../../figures/objective_weights/fig1_final_design.png)

*Figure 1. Recommended design on a hillshade of the 30 m elevation grid. Trail colour is the
difficulty rating of the trail's steepest ~100 m section (A12). Orange lines are lifts (A15),
the star is the base area (A17), and the dashed red line is the approximate ranch outline (A11).
Made by `plots.design_map`.*

## 2. Data-implied weight bounds

177 of 200 sampled weightings were admissible (A19).
Shape-ratio envelope taken from the 16 North American resorts in `data/ski_slope_comparison.csv`:

| ratio | lo | hi | median |
|---|---|---|---|
| acres_per_lift | 85.382 | 505.833 | 199.624 |
| km_per_lift | 5.782 | 16.798 | 9.257 |
| acres_per_vertical_ft | 0.442 | 1.825 | 1.121 |

Range of each weight across the admissible weightings:

| feature | min | p05 | median | p95 | max | max_if_unconstrained |
|---|---|---|---|---|---|---|
| skiable_km | 0.001 | 0.006 | 0.097 | 0.353 | 0.488 | 0.516 |
| vertical | 0.001 | 0.007 | 0.114 | 0.361 | 0.743 | 0.743 |
| snow_quality | 0.001 | 0.010 | 0.135 | 0.418 | 0.525 | 0.525 |
| run_variety | 0.001 | 0.012 | 0.117 | 0.387 | 0.560 | 0.560 |
| olympic | 0.001 | 0.011 | 0.090 | 0.371 | 0.600 | 0.600 |
| mix_match | 0.002 | 0.009 | 0.124 | 0.429 | 0.536 | 0.536 |
| lift_economy | 0.000 | 0.005 | 0.102 | 0.355 | 0.497 | 0.721 |

`max_if_unconstrained` is the largest value among all sampled weightings. Where it is larger than
`max`, real-resort data rules out weightings that lean that heavily on the feature.

![Weight bounds](../../../figures/objective_weights/fig3_weight_bounds.png)

*Figure 2. Every sampled weight vector, one row per objective term. Blue points are admissible
weightings (their optimal design has resort-like proportions) and grey points were rejected. The
black bar is the 5th to 95th percentile range of the admissible values. Made by `plots.weight_bounds_plot`.*

## 3. Aggregation across weightings

Mean admissible weight vector: skiable_km 0.128, vertical 0.151, snow_quality 0.161, run_variety 0.149, olympic 0.125, mix_match 0.160, lift_economy 0.127.
Its optimal design maximises the average score over all admissible weightings. It has
233 km, 104 runs, 17 lifts and a 16/42/42 split.

The five pool designs with the lowest worst-case regret (full table: `regret_table.csv`):

| design | max_regret | p90_regret | mean_regret | mean_score |
|---|---|---|---|---|
| sample_026 | 0.073 | 0.042 | 0.018 | 0.822 |
| sample_035 | 0.075 | 0.045 | 0.021 | 0.820 |
| sample_009 | 0.078 | 0.045 | 0.022 | 0.819 |
| sample_041 | 0.079 | 0.046 | 0.021 | 0.820 |
| sample_187 | 0.080 | 0.046 | 0.021 | 0.820 |

![Trail frequency](../../../figures/objective_weights/fig2_trail_frequency.png)

*Figure 3. How often each candidate trail appears in the optimal design across the admissible
weightings. Darker, thicker lines are chosen under more weightings, and trails chosen under fewer
than 10% are hidden. Made by `plots.frequency_map`.*

![Mean-weight design](../../../figures/objective_weights/fig5_mean_weight_design.png)

*Figure 4. The optimal design for the mean admissible weight vector, the design that is best on
average. Same legend as Figure 1. Made by `plots.design_map`.*

## 4. Ranking (Problem Part 2)

Compared with the 16 North American resorts in the problem's spreadsheet, on these features:
vertical_m, skiable_acres, slopes_km, lifts, peak_elev_m, mix_deviation. Ranks come from 5,000 random weightings (A20, A21).

**Our design: median rank 5 of 17, 90% interval 1 to
8, rank 5 under equal weights.** Real resorts that are at least as good on
every feature: 0.

| name | equal_weight_score | equal_weight_rank | median_rank | rank_p05 | rank_p95 | p_top5 | dominates_ours |
|---|---|---|---|---|---|---|---|
| Big Sky Resort (Montana) | 0.70 | 1 | 2.00 | 1.00 | 5.00 | 0.97 | False |
| Vail (Colorado) | 0.66 | 2 | 3.00 | 1.00 | 5.00 | 0.96 | False |
| Whistler Blackomb (British Columbia) | 0.66 | 3 | 4.00 | 1.00 | 9.00 | 0.75 | False |
| Park City Mountain (Utah) | 0.63 | 4 | 4.00 | 1.00 | 12.00 | 0.69 | False |
| Wasatch Peaks (our design) | 0.59 | 5 | 5.00 | 1.00 | 8.00 | 0.73 | False |
| Breckenridge (Colorado) | 0.55 | 6 | 5.00 | 1.00 | 8.00 | 0.54 | False |
| Beaver Creek (Colorado) | 0.50 | 7 | 7.00 | 3.00 | 10.00 | 0.28 | False |
| Jackson Hole (Wyoming) | 0.42 | 8 | 9.00 | 6.00 | 13.00 | 0.04 | False |
| Winter Park Resort (Colorado) | 0.40 | 9 | 9.00 | 6.00 | 14.00 | 0.03 | False |
| Steamboat Springs (Colorado) | 0.39 | 10 | 10.00 | 7.00 | 16.00 | 0.00 | False |
| Squaw Valley (California) | 0.36 | 11 | 11.00 | 7.00 | 15.00 | 0.00 | False |
| Lake Louis (Alberta) | 0.34 | 12 | 11.00 | 8.00 | 15.00 | 0.01 | False |
| Breckenridge (British Columbia) | 0.29 | 13 | 13.00 | 10.00 | 15.00 | 0.00 | False |
| Silver Star (British Columbia) | 0.28 | 14 | 14.00 | 8.00 | 16.00 | 0.01 | False |
| Killington (Vermont) | 0.24 | 15 | 15.00 | 11.00 | 16.00 | 0.00 | False |
| Sun Peaks (British Columbia) | 0.22 | 16 | 15.00 | 12.00 | 17.00 | 0.00 | False |
| Sugarloaf Mountain (Maine) | 0.20 | 17 | 17.00 | 12.00 | 17.00 | 0.00 | False |

![Ranking](../../../figures/objective_weights/fig4_ranking.png)

*Figure 5. Rank of each resort under 5,000 random weightings of the ranking features. The dot
is the median rank and the bar spans the 5th to 95th percentile. Our design is in orange. Made by
`plots.ranking_plot`.*

## 5. Sensitivity checks

- **Weights (design).** The recommended design is never more than 7.3% below the
  best pool design under any admissible weighting (section 3).
- **Weights (ranking).** Our rank moves between 1 and 8 out of 17 over 90% of random ranking weightings (section 4).
- **Comparison set.** Ranked instead against the 35-resort Wikipedia table
  (`data/resorts_wikipedia_comparison.csv`, which adds run count and snowfall but uses estimated
  difficulty mixes), our design's median rank is 17 of 36 (90% interval
  4 to 24). Full table: `ranking_wikipedia_sensitivity.csv`.
