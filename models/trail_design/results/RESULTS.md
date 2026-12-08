# Trail-design results

Written by `run.py`; do not edit by hand. Method: [README.md](README.md).

## Bounded area (output 1)

- 242,867 cells of 15 m = 13,503 acres
- Elevation 1466 to 2916 m (relief 4,757 ft)
- Pixels: `results/bounded_area_rows.csv`; lon/lat outline: `data/bounded_area_outline.csv`

## Candidate trails

- 174 start nodes, 1376 candidate trails (green 219, blue 659, black 498)
- 400 candidate designs; 176 meet both the 160 km and Olympic checks

## Winning design (output 2)

| Quantity | Value |
|---|---|
| Design id | 26 |
| Win share (weights sampled) | 46.4% |
| Win share (binaries as hard constraints) | 37.7% |
| Trails | 193 |
| Total length | 335.7 km |
| Std-dev of trail length | 1.38 km |
| Green / blue / black share of length | 27% / 48% / 26% (target 20 / 40 / 40) |
| Split MSE | 0.01024 |
| At least 160 km | yes |
| Olympic alpine events placeable | yes |

Pixels: `results/trail_pixels.csv`; per-trail table: `results/trails.csv`.

## Top five designs by win share

| Design | Win share | Trails | km | Green/Blue/Black | 160 km | Olympic |
|---|---|---|---|---|---|---|
| 26 | 46.4% | 193 | 336 | 27%/48%/26% | yes | yes |
| 89 | 19.7% | 130 | 229 | 18%/58%/24% | yes | yes |
| 229 | 9.7% | 194 | 327 | 23%/44%/33% | yes | yes |
| 140 | 7.3% | 196 | 326 | 31%/38%/32% | yes | yes |
| 54 | 5.8% | 188 | 329 | 14%/38%/48% | yes | yes |

![map](../../../figures/trail_design/map.png)

*Figure 1. Bounded area (red outline, traced from WasatchPeaksTopoMap.pdf) and the winning trail design, coloured by rating, over 100 m contours from AWS Terrain Tiles. Made by `run.py`.*

![wins](../../../figures/trail_design/win_share.png)

*Figure 2. Share of 20,000 random weight vectors for which each design scores best; top 15 designs. Made by `run.py`.*
