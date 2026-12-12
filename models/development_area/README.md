# Candidate development area (one main base)

**Status:** exploratory analysis, not part of the plan's model (`docs/plan/`). It is input for two open items: where the base, platforms and lifts go (A52, deferred) and, if the team wants it, which part of the ranch to design in. Nothing here is decided. Built by Claude (vigilant-mccarthy session), 2026-12-11, at a team member's request: "use 1 main base and essentially the top-ish area, getting rid of any peninsular sections; highlight in red what parts we might delete." Rerun 2026-12-12 on the team's agreed data (A37, A38).

## Purpose

The problem says only about 5,500 of the ranch's almost 13,000 acres are potential ski slopes and asks us to identify them (docs/PROBLEM.md). This analysis picks a simpler region to design in: one connected, wide-enough piece of the ranch that drains to a single main base.

## Inputs and assumptions

- Elevation: `data/elevation_10m_grid.csv` (A37), native 10 m grid (7.8 m east-west by 10.3 m north-south).
- Boundary: `data/ranch_boundary_geopdf.csv` (A38), the three main shapes minus the outparcel. On the grid it covers 12,933 acres (the polygons give 12,939), and the relief inside is 4,724 ft, as in A37.
- A70 (**unverified**): only land at least $D = 800$ m wide is developed.
- A71 (**unverified**): with one base, terrain more than 30 m below it, or cut off from it, is not developed.
- "Gentle" means a grade under 15 %. This threshold only picks the base patch. The largest patch is the same site for every D tested.

No outside data. `terrain.py` loads the two files and caches them as a binary in `data/cache/` (git-ignored).

## Variables

| Symbol | Meaning | Units |
|---|---|---|
| $M$ | ranch cells (A38) | set of cells |
| $D$ | minimum width of developed land | m |
| $g$ | fall-line grade of a cell, $\lvert\nabla z\rvert$ after a 3 × 3 cell moving average (about 23 m × 31 m) | m/m (shown as %) |
| $z_b$ | median elevation of the base patch | m |
| $\tau$ | tolerance below the base, 30 m | m |

## Method (`run.py`)

1. **Too narrow.** Open $M$ with a disk of diameter $D$: a cell survives if some disk of diameter $D$ that fits entirely inside the ranch covers it. Keep the largest surviving piece, the *body*. The rest is dropped as too narrow. These are the peninsulas: strips too thin for a lift with trails beside it (A70). The three main shapes of A38 are drawn 14 m and 70 m apart, about one line width. For deciding what is connected, those gaps are closed with a 50 m disk. Only connectivity uses this; no land outside $M$ is added.
2. **Main base.** The largest connected patch of the body with $g < 0.15$.
3. **Below the base.** Keep body cells with $z \ge z_b - \tau$ that connect to the base through such cells. Drop the rest (A71).

Commands, from the repo root (about 1 minute each; the first run builds the cache):

```
python models/development_area/run.py
python models/development_area/slope_by_height.py
python models/development_area/lift_counts.py
```

## Results

![Candidate development area](../../figures/development_area/development_area_D800.png)

*Figure 1. Candidate development area for $D$ = 800 m, by `run.py`. Blue: kept (8,449 acres). Dark red: dropped as narrower than 800 m (3,785 acres). Pink: dropped as below the base (698 acres). The gold outline is the base patch (201 acres under 15 % grade); the star is its centre, at about 1,682 m. Grey shading is elevation, with 100 m contours. North is up; coordinates are metres east and north of the elevation grid's south-west corner.*

From [results/dropped_land.csv](results/dropped_land.csv) (columns: `part`, `acres`, `elev_min_m`, `elev_max_m`, `mean_grade`, `share_grade_ge40`):

| Part | Acres | Elevation (m) | Mean grade | Share at 40 % or more | What it is |
|---|---|---|---|---|---|
| Too narrow | 3,785 | 1,466–2,903 | 44 % | 52 % | the southern strip (joined to the rest only by a neck about 300 m wide), the NW block, the Weber Canyon strip in the far north, small corners |
| Below the base | 698 | 1,510–1,652 | 24 % | 13 % | low NE ground and the east gully |
| **Kept** | **8,449** | 1,652–2,906 | 34 % | 35 % | |

- Vertical above the base: 1,224 m (4,016 ft).
- Kept area by grade: 39 % under 25 %, 26 % from 25 to 40 %, 35 % at 40 % or more.
- The land dropped as too narrow is steep, so little beginner-grade land is lost.

Full numbers for every D: [results/summary.csv](results/summary.csv). Columns: `D_m`; `ranch_acres`; `drop_narrow_acres`, `drop_below_base_acres`, `keep_acres`; `base_gentle_acres` (size of the base patch); `base_elev_m` ($z_b$); `base_x_m`, `base_y_m` (base point, local metres); `keep_elev_min_m`, `keep_elev_max_m`; `vertical_above_base_m`; `keep_share_grade_lt25`, `keep_share_grade_25_40`, `keep_share_grade_ge40` (fraction of kept area in each grade band).

### Base comparison

The base follows a simple rule, the largest gentle patch. This table compares it with the other large gentle patches in the body ($D$ = 800 m), from [results/base_candidates.csv](results/base_candidates.csv):

| Rank | Gentle acres | Elevation (m) | x, y (m) | Vertical above (m) | Share of body above base | Median / 90th-percentile distance to body (km) |
|---|---|---|---|---|---|---|
| 1 (chosen) | 201 | 1,682 | 5,533, 15,710 | 1,224 | 0.92 | 4.0 / 7.3 |
| 2 | 88 | 1,752 | 6,258, 12,357 | 1,154 | 0.81 | 2.7 / 4.5 |
| 3 | 76 | 1,746 | 5,810, 14,297 | 1,160 | 0.82 | 3.0 / 6.0 |
| 4 | 44 | 1,716 | 5,704, 15,259 | 1,190 | 0.88 | 3.7 / 6.9 |
| 5 | 42 | 1,715 | 7,843, 10,084 | 1,191 | 0.88 | 4.0 / 6.3 |
| 6 | 39 | 1,586 | 4,703, 16,327 | 1,320 | 0.99 | 4.5 / 7.9 |
| 7 | 36 | 1,778 | 7,119, 10,389 | 1,128 | 0.75 | 3.4 / 5.6 |
| 8 | 27 | 1,994 | 5,345, 10,407 | 912 | 0.47 | 2.8 / 5.0 |

Columns in the CSV: `rank`, `gentle_acres`, `elev_m`, `x_m`, `y_m`, `vertical_above_m`, `share_of_area_above_base` (share of body cells with $z \ge z_b - \tau$; elevation only, not whether that land drains to the site), `median_dist_km`, `p90_dist_km` (straight-line distance from the patch centre to every body cell).

The chosen site is the largest gentle patch by more than twice, among the lowest, and has most of the terrain above it. It is also on the north side, nearest the highway and Mountain Green. Its weakness is that it is not central: the far southern terrain is over 7 km away. Site 2 is 1.3 km closer on median but less than half the size, 70 m higher, and has 19 % of the body below it (mostly the gentle NE slopes). It would suit a mid-mountain lift hub rather than a second base. The considerations behind base and lift placement are in [docs/notes/lift_placement.md](../../docs/notes/lift_placement.md).

### Sensitivity to D (A70)

![Development area for each D](../../figures/development_area/development_area_by_D.png)

*Figure 2. The same map for D = 600, 800, 1,000 and 1,200 m, by `run.py`. Colors as in Figure 1.*

| D (m) | Dropped, narrow (ac) | Dropped, below base (ac) | Kept (ac) | Base elevation (m) | Kept share with grade under 25 / 25–40 / 40 % or more |
|---|---|---|---|---|---|
| 600 | 3,565 | 712 | 8,656 | 1,682 | 39 / 26 / 35 % |
| 800 | 3,785 | 698 | 8,449 | 1,682 | 39 / 26 / 35 % |
| 1,000 | 3,916 | 687 | 8,329 | 1,684 | 39 / 26 / 35 % |
| 1,200 | 4,016 | 685 | 8,232 | 1,686 | 39 / 26 / 35 % |

The result barely depends on D: the same blocks drop out and the base stays put.

### Sensitivity to the tolerance below the base (A71)

From [results/tolerance_sensitivity.csv](results/tolerance_sensitivity.csv), $D$ = 800 m (columns: `tol_m`, `drop_below_base_acres`, `keep_acres`, and the three grade shares of the kept area):

| $\tau$ (m) | Dropped below base (ac) | Kept (ac) | Kept share under 25 % grade |
|---|---|---|---|
| 0 | 1,076 | 8,071 | 38 % |
| 30 | 698 | 8,449 | 39 % |
| 60 | 407 | 8,740 | 40 % |
| 100 | 154 | 8,993 | 40 % |

$\tau$ changes the pink area a lot but the kept area by at most 7 %, and the base and the vertical don't change.

### Where the steep ground is (`slope_by_height.py`)

![Steepest grade per chunk and by height](../../figures/development_area/slope_by_height.png)

*Figure 3. Left: the ranch (A38) split into chunks of about 50 m × 50 m (6 × 5 cells, 47 m × 51 m), each colored by the steepest grade inside it in the problem's bands (green 6–25 %, blue 25–40 %, black over 40 %; grey under 6 %). Chunks mostly off the property are blank. Right: the share of chunks of each color in each tenth of the ranch's vertical. Made by `slope_by_height.py`.*

From [results/slope_by_height.csv](results/slope_by_height.csv) (columns: `height_band_pct`, `elev_from_m`, `elev_to_m`, `n_chunks`, then the share of chunks that are flat, green, blue and black):

- **Lower 30 % of the vertical (1,466–1,898 m):** about one third green, one third blue, the rest black. Almost all green-grade chunks are here, mostly on the NE slopes near the base.
- **From 40 % up (above 2,042 m):** 74 % to 99 % of chunks are black.
- So the black terrain sits high and the green terrain low, near the base. That is the layout a single NE base needs: beginners stay low, and experts ride up.

A chunk's color is its steepest grade, so this overstates difficulty compared with a trail, which can traverse steep ground at a gentler grade (docs/plan/1_objective.md, Section 3).

### Sanity checks

- **Enough room for 160 km.** The comparison resorts' median density is about 45 km of trail per 1,000 skiable acres (data/ski_slope_comparison.csv), so 160 km needs about 3,600 acres. The kept area is 2.3 to 2.4 times that for every D.
- **Vertical.** 1,224 m above the base, more than the 800 to 1,100 m vertical drop of a men's Olympic downhill (FIS rules, A55 in docs/plan/1_objective.md).
- **Units.** Acres = cells × 7.76 m × 10.30 m / 4,046.86 m² per acre. The ranch total on the grid (12,933 acres) matches the A38 polygons (12,939) to 0.05 %.

## Limitations

- D and $\tau$ are unverified (A70, A71), though the kept area changes little with D.
- "Above the base" uses elevation and connectivity only, not whether every valley drains toward the base.
- One base by design. The dropped southern strip has good steep terrain and could be added later with a second base or a connecting lift.
- No lifts, trails or access roads are placed here.

## History

The first version (2026-12-11, commit ff430c5) used the trail-design model's 15 m grid and its traced outline (13,503 acres; the trace includes the map line's 82 m width, see docs/notes/elevation_data.md, check 5). It kept 8,814 acres with the base at 1,685 m. That version also compared the traced outline with the objective-weights model's outline (archived A11): they overlapped by only 55 %, and about 4,400 acres of A11 lay outside the map's ranch line. Both outlines are now replaced by A38.
