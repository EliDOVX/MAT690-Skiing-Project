## 3. Data

Our model uses only the data below; Claude (Anthropic, 2026) processed the elevation grid and the boundary into the model's data files. The calculations done with it (distances, elevations, lengths and grades) are in Section 1.2.

**Table 3.1: Data sources**

| # | Source | What it holds | Used for |
|-|-----|------|----|
| 1 | Elevation grid (U.S. Geological Survey, 2024, 2026) | Ground heights around the ranch | Every grade, length and color |
| 2 | Ranch boundary, from the provided topographic map (COMAP, 2017) | The outline of the property | rule 1, inside the property (Section 4.2) |
| 3 | The problem's comparison spreadsheet (COMAP, 2017) | Elevations, skiable area, km of each color and number of lifts for 16 North American resorts and 3 Olympic venues | The ranking (Problem Part 2) |
| 4 | Comparison of North American ski resorts (Wikipedia contributors, n.d.) | Number of runs and skiable area for 35 resorts | The trail counts in $Q_3$ |

The seven ski area master plans used for corridor widths, minimum trail length and the width evidence are cited in Section 2.

### 3.1 What the terrain allows

Inside the boundary, the share of ground in each color's grade band is (map in Appendix A, Figure A.2):

- **Green band** ($6\%$ to $25\%$): $32\%$
- **Blue band** ($25\%$ to $40\%$): $25\%$
- **Black band** (over $40\%$): $41\%$

The remaining $2\%$ is flatter than $6\%$, too flat to ski.

Blue ground is the scarcest, while the target asks for $40\%$ blue. A trail can still hold a blue grade on steeper ground by crossing the slope at an angle instead of pointing straight down it:

$$g = S\cos\theta$$

For example, a trail crossing $50\%$ ground at $45^\circ$ has a grade of $50\% \times 0.71 = 35\%$, which is blue. So the 20/40/40 mix is reachable.

**Table 3.2: Variables in Section 3**

| Variable | Meaning | Unit |
|---|--------|--|
| $g$ | Grade of the trail | % |
| $S$ | Steepness of the ground straight downhill | % |
| $\theta$ | Angle between the trail and the straight-downhill direction | degrees |
