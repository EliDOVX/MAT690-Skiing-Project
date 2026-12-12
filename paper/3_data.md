## 3. Data

Our model uses only the data below. The calculations done with it (distances, elevations, lengths and grades) are in Section 1.2.

**Table 3.1: Data sources**

| # | Source | What it holds | Used for |
|---|---|---|---|
| 1 | Elevation grid (U.S. Geological Survey, 2024, 2026) | Ground heights around the ranch | Every grade, length and color |
| 2 | Ranch boundary, from the provided topographic map (COMAP, 2017) | The outline of the property | rule 1, inside the property (Section 4.2) |
| 3 | The problem's comparison spreadsheet (COMAP, 2017) | Elevations, skiable area, km of each color and number of lifts for 16 North American resorts and 3 Olympic venues | The ranking (Problem Part 2) |
| 4 | Comparison of North American ski resorts (Wikipedia contributors, n.d.) | Number of runs and skiable area for 35 resorts | The trail counts in $Q_3$ |

The seven ski area master plans used for corridor widths, minimum trail length and the width evidence are described in Appendix A.

**Notes on the sources:**

- **Elevation grid:** the U.S. Geological Survey's 10 m elevation data, covering the ranch plus 1 km around it (Appendix B, Figure B.1).
    - 1,786 rows by 1,303 columns, about 2.3 million heights in meters.
    - Points are 10.3 m apart north–south and 7.8 m apart east–west.
    - It is bare-earth data: it shows the ground, not trees, rocks or buildings.
    - The model resamples it to one square grid with 30 m spacing, used for drawing trails, measuring them, testing overlap and comparing maps. Our first version used the 10 m grid and a separate 30 m grid for drawing trails, and it was too slow to finish a run. The cost is that detail smaller than 30 m is lost (Section 8.2).
- **Ranch boundary:** the outline as drawn in the topographic map file, which stores its own position on the Earth, so nothing is traced by hand.
    - The property is the ranch's three main pieces, minus one small parcel inside them that the map marks as not part of the ranch.
    - Three small detached parcels (110 acres in total) are left out, because a trail or lift there could not connect to the resort without leaving the property.
- **Wikipedia table:** only the 25 resorts of at least 2,500 acres are used. Small resorts pack their runs much more densely, which would not carry over to a property of our size.

### 3.1 What the terrain allows

Inside the boundary, the share of ground in each color's grade band is (map in Appendix B, Figure B.2):

- **Green band** ($6\%$ to $25\%$): $32\%$
- **Blue band** ($25\%$ to $40\%$): $25\%$
- **Black band** (over $40\%$): $41\%$

The remaining $2\%$ is flatter than $6\%$, too flat to ski.

Blue ground is the scarcest, while the target asks for $40\%$ blue. A trail can still hold a blue grade on steeper ground by crossing the slope at an angle instead of pointing straight down it:

$$g = S\cos\theta$$

For example, a trail crossing $50\%$ ground at $45^\circ$ has a grade of $50\% \times 0.71 = 35\%$, which is blue. So the 20/40/40 mix is reachable.

**Table 3.2: Variables in Section 3**

| Variable | Meaning | Unit |
|---|---|---|
| $g$ | Grade of the trail | % |
| $S$ | Steepness of the ground straight downhill | % |
| $\theta$ | Angle between the trail and the straight-downhill direction | degrees |
