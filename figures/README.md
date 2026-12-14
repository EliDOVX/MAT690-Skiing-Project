# Figures

Every figure in the repository, what it shows, the script that makes it, and where it is used. Figures in the paper carry their paper number; the full caption is in the paper section named. All commands run from the repository root.

## In the final paper

| Figure | File | Shows | Made by |
|---|---|---|---|
| 6.1 | [resort/final_map.png](resort/final_map.png) | The final map: 122 trails in their own colors, 14 lifts, the base, platforms and terminals, and the four Olympic courses | `python3 -m models.resort.run --redraw models/resort/results/run_w1_s0` |
| 7.1 | [resort/area_vs_skiers_final_w1.png](resort/area_vs_skiers_final_w1.png) | Each color's share of the trail area, the survey customers' shares by ability (teacher extension, 50 / 35 / 15), and the share of skiers actually on each color | `models/resort/analysis/report/build_report.py` |
| A.1 | [inputs/elevation_10m_ranch.png](inputs/elevation_10m_ranch.png) | The USGS 10 m elevation grid around the ranch, with the property boundary | `python3 data/scripts/elevation_10m.py` |
| A.2 | [paper/grade_bands.png](paper/grade_bands.png) | The grade at every point inside the property, in the problem's color bands | `python3 -m models.paper_figures.appendix_maps` |
| B.1 | [resort/coverage.png](resort/coverage.png) | For each 30 m cell, the share of the 20 final maps (one per weighting) with a trail there | `python3 -m models.resort.run --all` |
| D.1 | [resort/rank_final_w1.png](resort/rank_final_w1.png) | The design against the 16 North American resorts, one panel per ranking category | `python3 models/resort/analysis/rank.py` (see [its README](../models/resort/analysis/README.md)) |

## Supporting figures (not in the paper)

| File | Shows | Made by | Explained in |
|---|---|---|---|
| [inputs/topo_map_with_10m_contours.png](inputs/topo_map_with_10m_contours.png) | The provided topo map with contours drawn from the 10 m data on top, to check they line up | `data/scripts/elevation_10m.py` | [docs/notes/elevation_data.md](../docs/notes/elevation_data.md) |
| [inputs/contour_residuals.png](inputs/contour_residuals.png) | Elevation differences between the map's contours and the 10 m data | `data/scripts/elevation_10m.py` | same |
| [inputs/contour_shift_search.png](inputs/contour_shift_search.png) | Search for the map offset that best lines up the contours | `data/scripts/elevation_10m.py` | same |
| [inputs/trail_design_comparison.png](inputs/trail_design_comparison.png) | Comparison with an earlier model's elevation grid (that model was removed; see [data/README.md](../data/README.md)) | `data/scripts/compare_with_trail_design.py` | same |
| [trail_width/width_vs_rating_7_resorts.png](trail_width/width_vs_rating_7_resorts.png) | Trail width against difficulty rating at 7 resorts: wider runs are not rated easier | `data/scripts/trail_widths_7_resorts.py` | [docs/notes/trail_width.md](../docs/notes/trail_width.md) |
| [resort/conventional_checks.png](resort/conventional_checks.png) | The final map's conventional-wisdom checks (cut from the paper) | `models/resort/analysis/conventional_checks.py` | [conventional_checks.md](../models/resort/analysis/conventional_checks.md) |
| [resort/skier_mix_final_w1.png](resort/skier_mix_final_w1.png) | Skiers each color can hold under each customer mix, final map | `models/resort/analysis/skier_mix.py` | [skier_mix_final_w1.md](../models/resort/analysis/results/skier_mix_final_w1.md) |
| [resort/time_shares_final_w1.png](resort/time_shares_final_w1.png) | How much of their time each ability group spends on each color, final map | `models/resort/analysis/report/build_report.py` | [final-map analysis report](../models/resort/analysis/report/final_map_analysis.md) |
| [resort/skier_mix_planned.png](resort/skier_mix_planned.png) | The skier-mix check for an exact 20 / 40 / 40 trail mix (a reference case) | `models/resort/analysis/skier_mix.py` | [skier_mix_planned.md](../models/resort/analysis/results/skier_mix_planned.md) |
| [resort/skier_mix_dev_run_w0_s2.png](resort/skier_mix_dev_run_w0_s2.png) | The skier-mix check on a development map from before the final runs | `models/resort/analysis/skier_mix.py` | [skier_mix_dev_run_w0_s2.md](../models/resort/analysis/results/skier_mix_dev_run_w0_s2.md) |
| [paper/optimization_progress.png](paper/optimization_progress.png) | Score, rule breaking and total length over the 30,000 search steps of the final map's run (was Appendix F, cut from the paper) | `python3 -m models.paper_figures.appendix_tables` | [models/paper_figures/README.md](../models/paper_figures/README.md) |

Each of the 20 weightings also has its own map, `models/resort/results/run_w<k>_s0/map.png`; `run_w1_s0` is the final map (the same image as Figure 6.1).
