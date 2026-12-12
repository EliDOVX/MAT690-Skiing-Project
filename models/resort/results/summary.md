# All weightings

Made by `python3 -m models.resort.run --all --seed 0` (models/resort/run.py).
20 weightings (A51), all annealed from the same starting map (seed 0, 5770 attempted additions), 4 at a time.

**Final map (medoid of the 20 valid maps): weighting 1**, [`run_w1_s0/`](run_w1_s0/summary.md). Its mean similarity to the other valid maps is 0.703; similarity between pairs of valid maps ranges from 0.476 to 0.865 (Jaccard index of footprints: grid cells within w/2 of a trail's center line; 2_optimization.md, Section 8).

Valid maps: 20 of 20.

| weighting | w Q1 | w Q2 | w Q3 | w Q4 | w Q5 | valid | quality | km | trails | green / blue / black | Q1 | Q2 | Q3 | Q4 | Q5 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 0.09 | 0.09 | 0.39 | 0.36 | 0.07 | yes | 0.728 | 195.4 | 163 | 0.21 / 0.40 / 0.39 | 0.85 | 0.60 | 0.84 | 0.66 | 0.47 |
| 1 (medoid) | 0.05 | 0.32 | 0.14 | 0.22 | 0.27 | yes | 0.483 | 160.3 | 122 | 0.25 / 0.40 / 0.35 | 0.00 | 0.60 | 0.29 | 0.54 | 0.49 |
| 2 | 0.08 | 0.26 | 0.38 | 0.19 | 0.08 | yes | 0.555 | 174.9 | 140 | 0.23 / 0.40 / 0.37 | 0.44 | 0.60 | 0.53 | 0.62 | 0.49 |
| 3 | 0.33 | 0.09 | 0.12 | 0.24 | 0.22 | yes | 0.676 | 161.0 | 107 | 0.20 / 0.40 / 0.40 | 0.99 | 0.68 | 0.09 | 0.67 | 0.54 |
| 4 | 0.31 | 0.18 | 0.31 | 0.11 | 0.09 | yes | 0.631 | 164.8 | 127 | 0.20 / 0.40 / 0.40 | 1.00 | 0.60 | 0.36 | 0.53 | 0.51 |
| 5 | 0.20 | 0.34 | 0.11 | 0.27 | 0.08 | yes | 0.625 | 165.8 | 114 | 0.20 / 0.40 / 0.40 | 0.99 | 0.60 | 0.19 | 0.61 | 0.48 |
| 6 | 0.13 | 0.19 | 0.31 | 0.23 | 0.15 | yes | 0.613 | 177.4 | 144 | 0.20 / 0.40 / 0.40 | 0.91 | 0.60 | 0.59 | 0.58 | 0.48 |
| 7 | 0.07 | 0.21 | 0.16 | 0.35 | 0.21 | yes | 0.555 | 169.9 | 135 | 0.21 / 0.40 / 0.38 | 0.69 | 0.60 | 0.47 | 0.59 | 0.47 |
| 8 | 0.18 | 0.35 | 0.12 | 0.25 | 0.10 | yes | 0.633 | 166.5 | 120 | 0.20 / 0.40 / 0.40 | 1.00 | 0.60 | 0.27 | 0.65 | 0.51 |
| 9 | 0.17 | 0.26 | 0.22 | 0.16 | 0.18 | yes | 0.579 | 175.1 | 124 | 0.20 / 0.40 / 0.40 | 0.91 | 0.60 | 0.32 | 0.56 | 0.57 |
| 10 | 0.25 | 0.09 | 0.08 | 0.31 | 0.28 | yes | 0.645 | 166.1 | 118 | 0.20 / 0.40 / 0.40 | 0.99 | 0.60 | 0.24 | 0.60 | 0.51 |
| 11 | 0.17 | 0.06 | 0.31 | 0.26 | 0.19 | yes | 0.509 | 166.9 | 129 | 0.22 / 0.40 / 0.38 | 0.60 | 0.60 | 0.39 | 0.59 | 0.48 |
| 12 | 0.40 | 0.24 | 0.07 | 0.08 | 0.20 | yes | 0.713 | 163.1 | 131 | 0.20 / 0.40 / 0.40 | 0.99 | 0.60 | 0.41 | 0.43 | 0.53 |
| 13 | 0.10 | 0.30 | 0.40 | 0.08 | 0.11 | yes | 0.595 | 182.3 | 155 | 0.24 / 0.40 / 0.36 | 0.13 | 0.60 | 0.73 | 0.62 | 0.50 |
| 14 | 0.18 | 0.21 | 0.30 | 0.20 | 0.12 | yes | 0.512 | 161.5 | 127 | 0.22 / 0.40 / 0.38 | 0.66 | 0.60 | 0.36 | 0.54 | 0.48 |
| 15 | 0.08 | 0.23 | 0.31 | 0.07 | 0.31 | yes | 0.577 | 180.3 | 151 | 0.24 / 0.40 / 0.36 | 0.26 | 0.60 | 0.68 | 0.63 | 0.53 |
| 16 | 0.21 | 0.25 | 0.18 | 0.27 | 0.09 | yes | 0.614 | 161.7 | 116 | 0.20 / 0.40 / 0.40 | 0.99 | 0.66 | 0.21 | 0.58 | 0.53 |
| 17 | 0.07 | 0.08 | 0.30 | 0.35 | 0.20 | yes | 0.453 | 163.9 | 125 | 0.25 / 0.40 / 0.35 | 0.09 | 0.60 | 0.33 | 0.56 | 0.52 |
| 18 | 0.06 | 0.31 | 0.27 | 0.15 | 0.22 | yes | 0.569 | 178.3 | 141 | 0.22 / 0.40 / 0.38 | 0.64 | 0.60 | 0.55 | 0.58 | 0.53 |
| 19 | 0.37 | 0.12 | 0.17 | 0.17 | 0.18 | yes | 0.665 | 161.0 | 107 | 0.20 / 0.40 / 0.40 | 1.00 | 0.68 | 0.09 | 0.63 | 0.54 |

Quality is each weighting's own weighted sum of the terms (A36), so it is not comparable between weightings. Shares are of effective color (A60).

## Time

- Setup and starting map (once): 16 s.
- Each weighting: 83 to 105 s.
- Whole batch: 510 s (8.5 min).

## Files

- `run_w<K>_s<S>/`: each weighting's run (its own `summary.md` describes the files).
- `weightings.csv`: one row per weighting: weighting number; w_Q1 to w_Q5 (the weights); passed (1 if the strict check passed); quality (weighted, under its own weighting); total_km; n_trails; green, blue, black (shares of length by effective color); Q1 to Q5 (scaled terms); seconds (annealing to strict check).
- `coverage.png`: for each grid cell, the share of valid maps whose trail corridors cover it; bright where the runs agree on a trail.
