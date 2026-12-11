# Candidate development area (one main base)

**Status:** exploratory analysis, not part of the plan's model (`docs/plan/`). It proposes an answer to two open items: which part of the ranch to develop (bears on A38, the boundary) and where the main base goes (bears on A52). Nothing here is decided. Built by Claude (vigilant-mccarthy session), 2026-12-11, at a team member's request: "use 1 main base and essentially the top-ish area, getting rid of any peninsular sections; highlight in red what parts we might delete."

## Purpose

The problem says only about 5,500 of the ranch's almost 13,000 acres are potential ski slopes and asks us to identify them (docs/PROBLEM.md). This analysis picks a simpler region to design in: one connected, wide-enough piece of the ranch that drains to a single main base.

## Inputs and assumptions

- Elevation grid and ranch outline from the trail-design model: AWS Terrain Tiles resampled to 15 m, and the outline traced from `WasatchPeaksTopoMap.pdf` (A2, A3; `data/bounded_area_outline.csv`). The outline is checked below.
- A68 (unverified): only land at least $D = 800$ m wide is developed.
- A69 (unverified): with one base, terrain more than 30 m below it, or cut off from it, is not developed.
- "Gentle" means a grade under 15 %. This threshold only picks the base patch. The largest patch is the same site for every D tested.

No outside data beyond what the trail-design model already uses.

## Variables

| Symbol | Meaning | Units |
|---|---|---|
| $M$ | ranch cells (15 m grid) | set of cells |
| $D$ | minimum width of developed land | m |
| $g$ | fall-line grade of a cell, $\lvert\nabla z\rvert$ after 3 × 3 smoothing | m/m (shown as %) |
| $z_b$ | median elevation of the base patch | m |
| $\tau$ | tolerance below the base, 30 m | m |

## Method (`run.py`)

1. **Too narrow.** Open $M$ with a disk of diameter $D$: a cell survives if some disk of diameter $D$ that fits entirely inside the ranch covers it. Keep the largest surviving piece, the *body*. The rest of the ranch is dropped as too narrow. These are the peninsulas: strips too thin for a lift with trails beside it (A68).
2. **Main base.** The largest connected patch of the body with $g < 0.15$.
3. **Below the base.** Keep body cells with $z \ge z_b - \tau$ that connect to the base through such cells. Drop the rest (A69).

Run from the repo root (about 1 minute; the first run downloads the elevation tiles):

```
python models/development_area/run.py
python models/development_area/verify_outline.py
```

## Results

![Candidate development area](../../figures/development_area/development_area_D800.png)

*Figure 1. Candidate development area for $D$ = 800 m, by `run.py`. Blue: kept (8,814 acres). Dark red: dropped as narrower than 800 m (3,948 acres). Pink: dropped as below the base (741 acres). The gold outline is the base patch (208 acres under 15 % grade); the star is its centre, at about 1,685 m. Grey shading is elevation, with 100 m contours. North is up; coordinates are metres in the model's local grid.*

| | D = 800 m |
|---|---|
| Ranch | 13,503 acres |
| Dropped, too narrow | 3,948 acres: the southern strip (joined to the rest only by a neck about 300 m wide), the NW block, the Weber Canyon slivers in the far north, small corners |
| Dropped, below the base | 741 acres, 1,510 to 1,655 m, mean grade 23 % |
| **Kept** | **8,814 acres**, 1,655 to 2,913 m |
| Vertical above the base | 1,228 m (4,029 ft) |
| Kept area by grade | 40 % under 25 %, 26 % from 25 to 40 %, 34 % 40 % or more |

The land dropped as too narrow is steep: mean grade 43 %, and 51 % of it is 40 % or more. So little beginner-grade land is lost.

Full numbers for every D: [results/summary.csv](results/summary.csv). Columns: `D_m`; `ranch_acres`; `drop_narrow_acres`, `drop_below_base_acres`, `keep_acres`; `base_gentle_acres` (size of the base patch); `base_elev_m` ($z_b$); `base_x_m`, `base_y_m` (base point, local grid metres); `keep_elev_min_m`, `keep_elev_max_m`; `vertical_above_base_m`; `keep_share_grade_lt25`, `keep_share_grade_25_40`, `keep_share_grade_ge40` (fraction of kept area in each grade band).

### Base comparison

The base follows a simple rule, the largest gentle patch. This table compares it with the other large gentle patches in the body ($D$ = 800 m), from [results/base_candidates.csv](results/base_candidates.csv):

| Rank | Gentle acres | Elevation (m) | x, y (m) | Vertical above (m) | Share of body above base | Median / 90th-percentile distance to body (km) |
|---|---|---|---|---|---|---|
| 1 (chosen) | 208 | 1,685 | 406, 7,011 | 1,228 | 0.92 | 4.1 / 7.4 |
| 2 | 128 | 1,753 | 1,163, 3,681 | 1,161 | 0.80 | 2.8 / 4.5 |
| 3 | 124 | 1,735 | 2,453, 1,547 | 1,179 | 0.84 | 3.8 / 6.0 |
| 4 | 120 | 1,750 | 727, 5,621 | 1,163 | 0.81 | 3.1 / 6.0 |
| 5 | 65 | 1,885 | 599, 2,293 | 1,028 | 0.58 | 2.7 / 4.5 |
| 6 | 46 | 1,716 | 599, 6,588 | 1,198 | 0.88 | 3.8 / 7.0 |
| 7 | 43 | 1,585 | −412, 7,661 | 1,329 | 0.99 | 4.6 / 8.0 |
| 8 | 40 | 1,820 | 1,288, 2,161 | 1,094 | 0.66 | 2.9 / 4.9 |

"Share of body above base" uses elevation only ($z \ge z_b - \tau$), not whether that land actually drains to the site. Distances are straight-line from the patch centre to every body cell.

The chosen site is the largest and among the lowest, with most of the terrain above it. It is also on the north side, nearest the highway and Mountain Green. Its weakness is that it is not central: the far southern terrain is over 7 km away. Site 2 is 1.3 km closer on median but smaller, about 70 m higher, and has 20 % of the body below it (mostly the gentle NE slopes). It would suit a mid-mountain lift hub rather than a second base.

### Sensitivity to D (A68)

![Development area for each D](../../figures/development_area/development_area_by_D.png)

*Figure 2. The same map for D = 600, 800, 1,000 and 1,200 m, by `run.py`. Colors as in Figure 1.*

| D (m) | Dropped, narrow (ac) | Dropped, below base (ac) | Kept (ac) | Base elevation (m) | Kept share with grade under 25 / 25–40 / 40 % or more |
|---|---|---|---|---|---|
| 600 | 3,852 | 751 | 8,900 | 1,684 | 40 / 26 / 34 % |
| 800 | 3,948 | 741 | 8,814 | 1,685 | 40 / 26 / 34 % |
| 1,000 | 4,203 | 725 | 8,575 | 1,685 | 40 / 26 / 34 % |
| 1,200 | 4,344 | 725 | 8,433 | 1,687 | 40 / 26 / 34 % |

The result barely depends on D: the same blocks drop out and the base stays put. The tolerance $\tau$ matters more for the pink area; see A69 for its sensitivity (kept area 8,392 to 9,382 acres for $\tau$ = 0 to 100 m).

### Sanity checks

- **Enough room for 160 km.** The comparison resorts' median density is about 45 km of trail per 1,000 skiable acres (data/ski_slope_comparison.csv), so 160 km needs about 3,600 acres. The kept area is 2.3 to 2.5 times that for every D.
- **Vertical.** 1,228 m above the base. That leaves room for a men's downhill course, whose vertical drop is about 800 to 1,100 m under FIS rules (a general fact, not checked against a source in this repo).
- **Units.** Acres = cells × 15 m × 15 m / 4,046.86 m² per acre. The ranch total (13,503 acres) matches the traced outline in data/georeference.csv.

## Check of the ranch outline (`verify_outline.py`)

The result depends on the outline, so it was checked against the provided map and compared with the other outline in the repo.

![Outline check](../../figures/development_area/outline_check.png)

*Figure 3. Ranch outlines drawn on WasatchPeaksTopoMap.pdf, by `verify_outline.py`. Blue: the outline traced from this map (A2). Orange dashed: the objective-weights model's outline (A11, `in_ranch_outline` in data/wasatch_elevation_30m.csv). Orange fill is inside A11 only; blue fill is inside A2 only. The thick red line is the map's own ranch boundary.*

**Does the traced outline follow the map?** Of the map's thick red pixels, 93.9 % lie within 121 m (14 map pixels) of the traced edge. The other 6.1 % are the three small detached squares, which A2 leaves out on purpose. So the traced outline follows the whole main boundary.

**Is the map placed and scaled right?** Spot heights printed on the map (in metres) were compared with the highest elevation-data point within 100 m of each printed dot ([results/spot_heights.csv](results/spot_heights.csv)):

| Spot | Map (m) | Elevation data (m) | Difference |
|---|---|---|---|
| Middle Peak (12 km from the map's anchor) | 2,289 | 2,287 | −2 m |
| Nielsons Peak (label blurry, read as 1,886) | 1,886 | 1,884 | −2 m |
| spot SE of ranch (label blurry, read as 1,998) | 1,998 | 1,993 | −5 m |
| spot east of ranch | 1,736 | 1,737 | +1 m |
| spot west of ridge (label unreadable) | 2,095? | 2,026 | not usable |

The four readable labels agree within 5 m, at points 16 to 98 m from the printed dots. The map is a low-resolution scan, so labels and dot positions were read by eye. The outparcel cut out of the ranch measures 160 acres, exactly a quarter section, which also checks the scale.

**Comparison with the objective-weights outline** ([results/outline_comparison.csv](results/outline_comparison.csv)). That outline was traced by hand from the sale brochure in an earlier session, outside this repo (A11). It covers 14,407 acres, against 13,509 for the traced outline on the same map grid. Only 9,963 acres are in both (overlap over union 0.55). About 4,445 acres of it lie outside the map's ranch line: west of the ridge, a wedge in the NE toward Peterson, and the outparcel. It leaves out 3,547 acres of ranch land: the southern strip below Francis Peak and the east lobe around Nielsons Peak. A shift alone doesn't fix this (the best shift reaches 0.59), so the shapes differ, not just their position. The traced outline (A2) is the one that matches the provided map.

## Limitations

- D and $\tau$ are unverified (A68, A69), though the kept area changes little with D.
- "Above the base" uses elevation and connectivity only, not whether every valley drains toward the base.
- One base by design. The dropped southern strip has good steep terrain and could be added later with a second base or a connecting lift.
- No lifts, trails or access roads are placed here.
