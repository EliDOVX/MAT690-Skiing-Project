# Result files

Written by `../run.py`; do not edit by hand. The summary is [RESULTS.md](RESULTS.md). Figures are in `figures/objective_weights/`.

| File | One row per | Columns |
|---|---|---|
| `final_trails.csv` | trail in the recommended design | `id` candidate trail id; `difficulty` beginner/intermediate/advanced (A12); `length_m` (m); `drop_m` vertical drop (m); `hardest_grade_pct` grade of the steepest section (%); `snow_mean` mean snow index 0–1 (A16); `top`, `end` start and finish station ids; `frequency_across_weightings` share of admissible optimal designs that include this trail |
| `final_lifts.csv` | lift in the recommended design | `id`; `bottom`, `top` station ids; `horiz_m` horizontal length (m); `rise_m` (m); `slope_len_m` (m); `cost_musd` capital cost ($ M, A15); `bottom_elev_ft`, `top_elev_ft` (ft); `frequency_across_weightings` |
| `final_design.geojson` | trail, lift or base | Same design as lon/lat lines and a point; opens in geojson.io, QGIS or Google Earth |
| `weight_sweep.csv` | sampled weighting | `w_<term>` weight; `s_<term>` score 0–1 of that weighting's optimal design; `km`; `n_lifts`; `n_runs`; `vertical_ft`; `skiable_acres`; `lift_cost_musd`; `feasible`; `admissible` (A19); `rejected_because` which shape ratio fell outside the envelope |
| `weight_bounds.csv` | objective term | `min`, `p05`, `median`, `p95`, `max` of the weight over admissible weightings; `max_if_unconstrained` largest sampled value overall |
| `resort_envelope.csv` | shape ratio | `lo`, `hi` 5th / 95th percentile and `median` over the 16 spreadsheet resorts |
| `regret_table.csv` | pool design | `design` (`sample_NNN` or `mean_weight`); `max_regret`, `p90_regret`, `mean_regret` relative regret over admissible weightings; `mean_score` mean of $J$ |
| `ranking.csv` | resort (spreadsheet set + ours) | `equal_weight_score`, `equal_weight_rank`; `median_rank`, `rank_p05`, `rank_p95` over random weightings; `p_top5`; `dominates_ours` true if that resort is at least as good on every feature |
| `ranking_features.csv` | resort | Raw ranking features: `vertical_m`, `skiable_acres`, `slopes_km`, `lifts`, `peak_elev_m`, `mix_deviation` |
| `ranking_wikipedia_sensitivity.csv`, `ranking_wikipedia_features.csv` | resort (35 Wikipedia resorts + ours) | Same as the two files above, for the sensitivity check |
| `SKIER_MIX.md` | | Problem Part 4 answer, written by `../skier_mix.py` |
| `skier_mix_groups.csv` | ability group | `usable_lifts`, `usable_trails` the group can reach and return from; `green_km`, `blue_km`, `black_km` union length it can ski (km); `*_acres` the same in acres (A14) |
| `skier_mix_capacity.csv` | density set × customer mix | `cap_beginner_reachable`, `cap_intermediate_reachable`, `cap_all` skiers at once that terrain holds (A23); `max_skiers_at_once` $N_{\max}$; `binding_group` whose limit binds first; `share_of_terrain_capacity_used` $N_{\max}$ / `cap_all` |
| `summary.json` | | Headline numbers in machine-readable form |
