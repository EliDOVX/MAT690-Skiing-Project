# Trail-design results

Written by `run.py`; do not edit by hand. Method: [README.md](README.md).

## Bounded area (output 1)

- 242,867 cells of 15 m = 13,503 acres
- Elevation 1466 to 2916 m (relief 4,757 ft)
- Pixels: `results/bounded_area_rows.csv`; lon/lat outline: `data/bounded_area_outline.csv`

## Candidate trails

- 174 start nodes, 1376 traced centrelines, each offered at 3 widths x groomed/ungroomed = 8256 trail options (green 947, blue 3397, black 3912)
- 400 random starting designs

## Optimisation

- 80 weight vectors were each optimised by simulated annealing (20,000 iterations, starting from the best random design for that weighting)
- The search lowered the weighted score in 79 of 80 cases; median drop 0.0725, largest 0.2510 (scores are on a 0 to 1 scale)
- 75 of 80 optimised designs meet both the 160 km and Olympic checks
- Robust choice: design 54 (wins 50.1% of 20,000 weight samples). With the two checks as hard constraints: design 54 (50.2%).

## Winning design (output 2)

| Quantity | Value |
|---|---|
| Design id | 54 |
| Win share (weights sampled) | 50.1% |
| Win share (binaries as hard constraints) | 50.2% |
| Trails | 258 |
| Total length | 395.1 km |
| Std-dev of trail length | 1.35 km |
| Green / blue / black share of length | 11% / 43% / 46% (target 20 / 40 / 40) |
| Split MSE | 0.00423 |
| Trails by width (20 / 40 / 60 m) | 145 / 76 / 37 |
| Groomed trails | 120 of 258 |
| At least 160 km | yes |
| Olympic alpine events placeable | yes |

Pixels: `results/trail_pixels.csv`; per-trail table: `results/trails.csv`.

## Top five designs by win share

| Design | Win share | Trails | km | Green/Blue/Black | 160 km | Olympic |
|---|---|---|---|---|---|---|
| 54 | 50.1% | 258 | 395 | 11%/43%/46% | yes | yes |
| 75 | 16.3% | 250 | 402 | 14%/45%/42% | yes | yes |
| 26 | 6.1% | 55 | 160 | 11%/40%/49% | yes | yes |
| 4 | 5.0% | 68 | 174 | 9%/39%/53% | yes | yes |
| 16 | 4.4% | 257 | 371 | 15%/44%/41% | yes | yes |

![map](../../../figures/trail_design/map.png)

*Figure 1. Bounded area (red outline, traced from WasatchPeaksTopoMap.pdf) and the winning trail design, coloured by rating, over 100 m contours from AWS Terrain Tiles. Line thickness is proportional to trail width (20, 40 or 60 m); dashed trails are not groomed. Made by `run.py`.*

![wins](../../../figures/trail_design/win_share.png)

*Figure 2. Share of 20,000 random weight vectors for which each optimised design scores best; top 15 designs. Made by `run.py`.*
