## Appendix B. Results of the 20 weightings

This appendix shows the final map from each of the 20 weightings (Sections 4.5 and 5) and how much the maps agree.

![Coverage across the 20 valid maps](../figures/resort/coverage.png)

**Figure B.1: Where the 20 maps agree.** For each 30 m grid cell, the share of the 20 final maps whose trail corridors cover it. Yellow cells are covered by almost every map; dark cells by only a few. The black outline is the part of the property where trails are drawn (Section 5.2); grey is the rest of the property. The maps agree on the main trails down from each platform and differ on the trails filled in between them. This is why the medoid, the most typical map, is a fair summary of all 20 (Section 5.9). Made with code written by Claude (Anthropic, 2026).

**Table B.1: The 20 weightings and their final maps** Computed with code written by Claude (Anthropic, 2026).

| Weighting | $\alpha_1$ | $\alpha_2$ | $\alpha_3$ | $\alpha_4$ | $\alpha_5$ | Length (km) | Trails | Mix (green / blue / black) | $J$ |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 0.09 | 0.09 | 0.39 | 0.36 | 0.07 | 195.4 | 163 | 21 / 40 / 39 | 0.73 |
| **1 (medoid)** | 0.05 | 0.32 | 0.14 | 0.22 | 0.27 | 160.3 | 122 | 25 / 40 / 35 | 0.48 |
| 2 | 0.09 | 0.26 | 0.38 | 0.20 | 0.08 | 174.9 | 140 | 23 / 40 / 37 | 0.56 |
| 3 | 0.33 | 0.09 | 0.12 | 0.24 | 0.22 | 161.0 | 107 | 20 / 40 / 40 | 0.68 |
| 4 | 0.31 | 0.18 | 0.31 | 0.11 | 0.10 | 164.8 | 127 | 20 / 40 / 40 | 0.63 |
| 5 | 0.20 | 0.34 | 0.12 | 0.27 | 0.08 | 165.8 | 114 | 20 / 40 / 40 | 0.62 |
| 6 | 0.13 | 0.19 | 0.31 | 0.23 | 0.15 | 177.4 | 144 | 20 / 40 / 40 | 0.61 |
| 7 | 0.07 | 0.21 | 0.16 | 0.35 | 0.21 | 169.9 | 135 | 21 / 40 / 38 | 0.55 |
| 8 | 0.18 | 0.35 | 0.12 | 0.25 | 0.10 | 166.5 | 120 | 20 / 40 / 40 | 0.63 |
| 9 | 0.17 | 0.26 | 0.22 | 0.16 | 0.18 | 175.1 | 124 | 20 / 40 / 40 | 0.58 |
| 10 | 0.25 | 0.09 | 0.08 | 0.31 | 0.28 | 166.1 | 118 | 20 / 40 / 40 | 0.65 |
| 11 | 0.17 | 0.06 | 0.31 | 0.26 | 0.19 | 166.9 | 129 | 22 / 40 / 38 | 0.51 |
| 12 | 0.40 | 0.24 | 0.07 | 0.09 | 0.20 | 163.1 | 131 | 20 / 40 / 40 | 0.71 |
| 13 | 0.10 | 0.30 | 0.40 | 0.08 | 0.12 | 182.3 | 155 | 24 / 40 / 36 | 0.59 |
| 14 | 0.18 | 0.21 | 0.30 | 0.20 | 0.12 | 161.5 | 127 | 22 / 40 / 38 | 0.51 |
| 15 | 0.08 | 0.23 | 0.31 | 0.07 | 0.31 | 180.3 | 151 | 24 / 40 / 36 | 0.58 |
| 16 | 0.21 | 0.25 | 0.18 | 0.27 | 0.09 | 161.7 | 116 | 20 / 40 / 40 | 0.61 |
| 17 | 0.07 | 0.08 | 0.30 | 0.35 | 0.20 | 163.9 | 125 | 25 / 40 / 35 | 0.45 |
| 18 | 0.06 | 0.31 | 0.27 | 0.15 | 0.22 | 178.3 | 141 | 22 / 40 / 38 | 0.57 |
| 19 | 0.37 | 0.12 | 0.17 | 0.17 | 0.18 | 161.0 | 107 | 20 / 40 / 40 | 0.66 |

**Notes on Table B.1:**
- All 20 maps passed the strict check (Section 5.8). The mix is by effective color (Section 4.3), in percent.
- $J$ is each map's score under its *own* weighting, so it cannot be compared between rows.
- Weighting 1 is the medoid (Section 5.9): its map has the largest total similarity to the other 19. Its average similarity to them is $0.70$; between pairs of maps, the similarity ranges from $0.48$ to $0.87$.

**Table B.2: Variables in Appendix B**

| Variable | Meaning | Unit |
|---|---|---|
| $\alpha_1, \dots, \alpha_5$ | Weights of the quality terms $Q_1$ to $Q_5$ (Section 4.5) | none |
| $J$ | Total quality score (Section 4.5) | none |
