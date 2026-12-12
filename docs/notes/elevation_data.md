# Input note: the 10 m elevation data, and how it lines up with the provided topo map

Prepared 2026-12-11 by Claude (setup session), at the human's request: "one specific topographical map, we're hoping for 10m resolution. Keep track of the source and make sure it matches up with the low res topographical map provided in the problem."

**Update 2026-12-12:** adopted. Evan chose `data/elevation_10m_grid.csv` and `data/ranch_boundary_geopdf.csv` as the model's single sources of truth (docs/ASSUMPTIONS.md, A37 and A38; the detached parcels are left out). The status line below is kept as written on 2026-12-11.

**Status (2026-12-11):** a candidate input. It does not by itself complete assumption A37 (which elevation data and grid the model uses) or A38 (which ranch boundary). Those are team decisions; see "What the team still has to decide" at the end.

## Summary

- **Data:** the USGS 3D Elevation Program (3DEP) 1/3 arc-second elevation model, about 10 m. Two pinned, dated USGS tiles, listed in full under "Source".
- **Placing the topo map on the ground:** the problem's `WasatchPeaksTopoMap.pdf` is a **GeoPDF**. It carries its own georeference, the latitude and longitude of the page corners in Web Mercator, written by Esri ArcMap. So every point on the map has an exact ground position, with no tracing or fitting by hand.
- **The two line up.** The map's own 50 m contour lines lie on the 10 m data's 50 m contours, with **no shift**. The best fit is 0 m east, 0 m north (searched ±300 m), and each quarter of the map agrees to within 10 m.
- **The spot heights agree.** The three spot heights that can be read clearly agree with the 10 m data to within 0 to 2 m.
- **The ranch matches the problem statement.** The ranch outline, read from the PDF's own vector drawing, gives 12,939 acres ("almost 13,000 acre ranch") and a 4,724 ft drop ("a 4750 foot drop").
- **Against the trail-design model's maps** (check 5): its 15 m elevation grid agrees with the 10 m data to a median of 2.4 m with no overall offset. Its traced ranch is about 590 acres too big, mainly because it includes the width of the map's red line. 2.7 % of its trail pixels fall outside the exact outline. On the 10 m data, its trails' steepest pitches come out about 0.06 steeper, enough to change roughly 80 of 258 ratings (an estimate).

## Source

| Item | Value |
|---|---|
| Dataset | USGS 3D Elevation Program (3DEP), 1/3 arc-second seamless DEM ("The National Map") |
| Publisher | U.S. Geological Survey |
| Tiles used | `USGS_13_n41w112_20260519.tif` (covers 40–41° N, published 2026-05-20) and `USGS_13_n42w112_20240130.tif` (covers 41–42° N, published 2024-01-30). The map straddles 41° N, so it needs both. |
| Download links | https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/13/TIFF/historical/n41w112/USGS_13_n41w112_20260519.tif and https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/13/TIFF/historical/n42w112/USGS_13_n42w112_20240130.tif |
| Metadata | https://www.sciencebase.gov/catalog/item/6a0e69a2c986bf8985021900 (n41w112) and https://www.sciencebase.gov/catalog/item/65b9e2add34e18c6baf2c7fe (n42w112) |
| How they were found | The USGS National Map API (`tnmaccess.nationalmap.gov/api/v1/products`, dataset "National Elevation Dataset (NED) 1/3 arc-second", the map's bounding box), on 2026-12-11. Each tile is the latest dated version listed. |
| Why dated files | USGS also publishes a "current" version of each tile that is replaced when the data is updated. The dated ("historical") files never change, so the grid can be rebuilt exactly. |
| Horizontal reference | NAD83, geographic (latitude/longitude) |
| Vertical reference | NAVD88, metres |
| Grid spacing | 1/3 arc-second = 10.3 m north-south × 7.8 m east-west at this latitude (it's a latitude/longitude grid, so the cells aren't square) |
| Citation | U.S. Geological Survey, 2026, USGS 1/3 Arc Second n41w112 20260519; U.S. Geological Survey, 2024, USGS 1/3 Arc Second n42w112 20240130. |

**Why this dataset:** it's the standard public US elevation data, the finest that covers the whole ranch as one seamless product, and its spacing is the 10 m the team asked for. The two earlier models used the same USGS data, but only indirectly: through AWS Terrain Tiles, a resampled web-map copy, at 15 m and 30 m (archived assumptions A1 and A11). This takes the data straight from USGS, at its native resolution, with exact file versions.

## What was done

Script: [`data/scripts/elevation_10m.py`](../../data/scripts/elevation_10m.py). It's commented step by step, and runs in about a minute:

```bash
python3 data/scripts/elevation_10m.py
```

1. **Read the map's georeference.** The PDF page has a `/VP` (viewport) entry with a `/Measure` dictionary, the GeoPDF standard. It gives the four page corners in latitude and longitude, and the projection: WGS 84 Web Mercator. The map is north-up. Its edges are 40.97641° N to 41.16526° N and 111.91108° W to 111.71709° W. A point's position on the page converts to latitude and longitude by linear interpolation in Web Mercator coordinates, between those corners.
2. **Read the ranch boundary from the PDF's vector drawing.** The red outlines are stored as lines, not as part of the scanned image. The script reads them and converts them to latitude and longitude. This gives exactly the outline the map shows, without tracing.
3. **Download the elevation data** for the map's full extent (read straight from the two USGS files, only the needed window). The part around the ranch, plus 1 km, is written as a CSV grid.
4. **Check that the data and the map line up,** in four independent ways (below).

## Checks

### 1. Contour lines: does the map sit on the right ground?

**Method.**
- **Find the contour pixels.** The scan's brown contour lines were picked out by color: 137,244 pixels, at the scan's own 150 dpi. One pixel is about 13 m on the ground.
- **Place them on the data.** Each pixel was placed on the ground using the map's georeference, and the 10 m data's elevation $z$ was read there.
- **Score the match.** If the map is in the right place, every contour pixel should sit on a multiple of the contour interval, 50 m. The score used is the average of $\cos(2\pi z / 50\,\text{m})$. It is 1 if every pixel is exactly on a 50 m level, and about 0 if elevations are unrelated to the contours.
- **Search for a better position.** The map was then moved in 10 m steps up to 300 m in every direction, to see whether any shift fits better.

**Results** ([`data/elevation_10m_checks.csv`](../../data/elevation_10m_checks.csv), [`data/elevation_10m_contour_shift_search.csv`](../../data/elevation_10m_contour_shift_search.csv), [`data/elevation_10m_contour_shift_by_quarter.csv`](../../data/elevation_10m_contour_shift_by_quarter.csv)):

| Measure | Value |
|---|---|
| Score with no shift | 0.347 |
| Score with the map placed at random (baseline) | −0.003 |
| Best shift | **0 m east, 0 m north** (score 0.347) |
| Best shift, each quarter of the map | NW −5 E, −5 N; NE +10 E, −5 N; SW −5 E, +5 N; SE 0 E, +5 N (m) |
| Median distance (in elevation) from a contour pixel to the nearest 50 m level | 7.7 m (random: 12.5 m) |

![Contour score for every shift of the map](../../figures/inputs/contour_shift_search.png)

*Figure 1. Contour score for every shift of the topo map relative to the 10 m data, from −300 m to +300 m east and north in 10 m steps. The single sharp peak is at no shift (the map's own georeference). Made by `data/scripts/elevation_10m.py`.*

**Why the score is 0.35 and not 1:** the map is a scan at 150 dpi, about 13 m per pixel, and its contour lines are 2 to 3 pixels thick. On slopes as steep as these, that blurs each line's elevation by roughly 10 m, which lowers the average cosine a lot without moving the peak. What matters is that the peak is sharp, unique and at zero shift, and is the same in all four quarters.

**The contour interval:** the same test with other intervals scores 0.001 (10 m), 0.026 (20 m), 0.039 (25 m), 0.027 (40 m), **0.347 (50 m)** and 0.005 (100 m) ([`data/elevation_10m_contour_intervals.csv`](../../data/elevation_10m_contour_intervals.csv)). So the map's contours are 50 m apart and in metres, which fits the map's labeled index contours (1500, 1750, 2250).

![The topo map with the 10 m data's contours drawn on it](../../figures/inputs/topo_map_with_10m_contours.png)

*Figure 2. Left: the provided topo map, with the 10 m data's contours every 250 m in blue, and the ranch boundary read from the PDF's vector data in red. Right: a 3 × 3 km zoom (the black box on the left) with the 10 m data's contours every 50 m in blue, over the map's own 50 m contours in brown. The blue lines follow the brown ones. Made by `data/scripts/elevation_10m.py`.*

![Histogram of contour-pixel elevations relative to the nearest 50 m level](../../figures/inputs/contour_residuals.png)

*Figure 3. For each contour pixel on the map, the 10 m data's elevation there minus the nearest multiple of 50 m. Brown bars: the map in its own position, piled up near 0. Black outline: the same pixels placed at random, which is flat. Made by `data/scripts/elevation_10m.py`.*

### 2. Spot heights printed on the map

**Method.**
- **Which spot heights.** The map prints a few summit elevations in metres. The scan is only 150 dpi, so many can't be read. Five were used, and classed by how legible they are.
- **Where they are.** Each dot was located by eye on a 400 dpi rendering, then snapped to the darkest pixel nearby.
- **What's compared.** A spot height marks a summit, so the comparison is with the highest 10 m cell within 100 m of the dot.

| Spot height | Printed (m) | Legible? | Highest 10 m cell within 100 m (m) | Difference (m) | Dot to that cell (m) |
|---|---|---|---|---|---|
| Middle Peak | 2287 | clear | 2289.1 | +2.1 | 38 |
| unnamed, east | 1998 | clear | 1998.2 | +0.2 | 43 |
| unnamed, east | 1736 | clear | 1736.9 | +0.9 | 3 |
| Nielsons Peak | 1836 or 1886 | one digit unclear | 1886.8 | +50.8 or **+0.8** | 13 |
| unnamed, west | 2095 or 2025 | one digit unclear | 2028.1 | −66.9 or **+3.1** | 93 |

Source: [`data/topo_map_spot_heights.csv`](../../data/topo_map_spot_heights.csv).

- **The three clear readings agree to within 2.1 m.** That's the vertical check.
- **The two unclear ones don't count as evidence.** Each matches one of its two possible readings (1886, 2025), but picking that reading by looking at the data would be circular.
- **Spot heights left out** because a digit or the dot can't be read: for example 1733, 1909, 2019, 2023, 2678.

### 3. The ranch against the problem statement

| Quantity | This data | Problem statement |
|---|---|---|
| Ranch area (main parcel minus the outparcel) | 12,939 acres | "almost 13,000 acre ranch" |
| Vertical drop inside the ranch | 1,466 m to 2,906 m = **4,724 ft** | "a 4750 foot drop" |

The 26 ft (8 m) difference in drop is small relative to the map's accuracy. A spot height of the highest point inside the boundary would settle it, but none is printed there.

**Detached parcels and outparcel:** the three detached parcels total 110 acres and the outparcel 156 acres. The main parcel is drawn as three separate outlines:
- the large south-and-centre parcel;
- a block at its north-west corner, about 14 m away (one line width on the map);
- a strip along the Weber River at the top, about 70 m away.

The area above treats all three as the ranch. That matches the earlier traced outline (archived assumption A2) and the stated acreage.

### 4. Against the earlier data in the repo

- **The earlier hand fit of the map** (`data/georeference.csv`, from section lines and streams; archived A3) put the map's top-left corner 29 m east and 24 m south of where the GeoPDF puts it. So the earlier fit was close, and the GeoPDF now makes it unnecessary.
- **The earlier traced ranch outline** (`data/bounded_area_outline.csv`, archived A2) overlaps the PDF's vector outline with a Jaccard index of 0.950 (1 = identical). Its edges are at most 122 m away. The vector outline is the map's own data, so it is exact by construction.
- **The older 30 m grid** (`data/wasatch_elevation_30m.csv`, archived A11) against this one, at its 291,060 points: mean difference −0.1 m, median absolute difference 2.2 m, 99th percentile 12.3 m. The same underlying data, resampled; the larger differences are where the older grid smoothed steep ground.

![The 10 m elevation data with the ranch boundary](../../figures/inputs/elevation_10m_ranch.png)

*Figure 4. The 10 m elevation data around the ranch (shaded relief, colored by elevation), with the ranch boundary read from the PDF (red: main parcel and outparcel; orange: the three detached parcels) and the five spot heights used in check 2 (triangles; four lie just outside the grid's extent). Made by `data/scripts/elevation_10m.py`.*

### 5. Against the trail-design model's maps (vigilant-mccarthy session)

Added 2026-12-11 at the human's request: "check the map you made against the other maps in the repo, specifically in vigilant-mccarthy". The vigilant-mccarthy session built `models/trail_design/` (removed from main 2026-12-12; in git history at commit eda133c; the script below needs that commit's files). Its maps are a 15 m elevation grid (AWS Terrain Tiles, zoom 13, resampled; `models/trail_design/src/dem.py`), a ranch mask traced from a picture of the topo map (`results/bounded_area_rows.csv`, `src/boundary.py`), and the winning design's trails (`results/trail_pixels.csv`, `results/trails.csv`). Its elevation grid is not committed, so the script rebuilds it with the model's own code from the same public tiles (`cd models/trail_design && python3 -m src.dem`). Everything is compared on the 15 m grid's cells.

Script: `python3 data/scripts/compare_with_trail_design.py` (about 1 min). Every number below is in `data/trail_design_comparison.csv`.

**Short answer:** the two sets of maps are the same ground, placed within a few tens of metres of each other. There are three differences worth the team's attention. The traced ranch is about 590 acres too big because it includes the width of the map's red line. 815 trail pixels (2.7 %) lie outside the exact outline. And the 10 m data makes trails' steepest pitches steeper, enough to change about a third of the ratings.

**A. Elevation (15 m grid against the 10 m data, at 232,242 cells inside the exact outline)**

| Quantity | Value |
|---|---|
| Mean difference (15 m minus 10 m) | −0.4 m |
| Median absolute difference | 2.4 m |
| 95th / 99th percentile absolute difference | 8.5 m / 11.4 m |
| Largest absolute difference | 36.7 m |
| Best horizontal shift between them (5 m steps, ±60 m) | 5 m W, 5 m N (RMS 4.1 m → 3.8 m) |
| Same search one web tile at a time (9 tiles) | mean difference −4.5 to +3.0 m per tile; best shift at most 11 m |
| Each trail's top elevation (`trails.csv`) against the 10 m data | median 2.8 m apart, at most 14.1 m |

The two agree to a few metres and are not offset overall. Panel B of Figure 5 shows patches with straight edges. They follow the edges of the web tiles the 15 m grid is built from, so each tile carries its own small error. The worst is the tile over the north-west block (`data/trail_design_comparison_by_tile.csv`, first row): it is 4.5 m low on average and about 11 m out of place, and shifting it brings its RMS difference from 6.6 m down to 1.7 m.

**Relief.** The trail-design model's 4,757 ft comes from its traced boundary, which reaches past the exact one. Inside the exact outline both data sets give 1,466 to 2,905–2,906 m, about 4,722 ft. That is still within 0.6 % of the problem's "4750 foot drop".

**B. Boundary (traced mask against the exact outline, rasterized on the same 15 m grid)**

| Quantity | Value |
|---|---|
| Traced area | 13,503 acres |
| Exact area: main ranch minus outparcel, on this grid | 12,912 acres (12,939 from the polygons, check 3) |
| Exact detached parcels, left out of the trace | 108 acres |
| Overlap (Jaccard index, 1 = identical) | 0.950 |
| Inside the trace but outside the exact outline | 637 acres |
| Inside the exact outline but outside the trace | 46 acres |
| Distance between the two outlines: median / 95th percentile / largest | 30 m / 88 m / 117 m |

The traced mask is bigger all the way round, as the thin orange band in panel A shows. The cause is the width of the map's red line. The parcel lines are drawn 3.12 pt wide. At the 1:74,942 scale the trail-design model found, that is 3.12 / 72 × 0.0254 × 74,942 = 82 m on the ground. The trace fills the whole line, while the PDF's vector line is its centre, so the trace should reach about 41 m too far on every side. **Test:** shrinking the traced mask by 30 m (2 cells) gives 12,958 acres (exact: 12,912) and raises the overlap to 0.965. Shifting it a further 15 m east and 30 m north raises it to 0.979. So the trace is too wide by about half a line width and sits about 15 to 30 m south-west of the exact outline. Both are small next to the ranch (about 6 by 17 km), but the 637 acres are 5 % of the area.

**C. Trails of the winning design**

- **Outside the exact outline:** 815 of 30,449 trail pixels (2.7 %). Of these, 180 are more than 30 m outside, 3 are more than 60 m outside, and the farthest is 75 m. They lie in the band the trace adds (panel C).
- **Trails affected:** 84 of 258 trails touch the band; 27 have more than 10 % of their pixels in it. Per trail: `data/trail_design_trails_vs_10m.csv`.
- **Steepness.** The trail-design model rates a trail mostly by its steepest 50 m stretch (`max_grade`). `trail_pixels.csv` keeps only the 15 m cells, not the finely traced path, so the script measures this approximately. It follows a 3-cell running mean of the cell centres, resampled every 5 m, on both data sets. This reproduces `trails.csv`'s `max_grade` with a correlation of 0.92 and a median error of 0.04. Same path, same method:

  | Quantity | Value |
  |---|---|
  | Steepest 50 m grade, 10 m data minus 15 m grid: median | +0.059 |
  | 90th percentile of the absolute change | 0.14 |
  | Trails steeper on the 10 m data | 87 % |
  | Ratings that change if the difficulty score moves by the change in grade alone (thresholds 0.25 and 0.40) | 81 of 258: green→blue 24, green→black 1, blue→black 54, blue→green 1, black→blue 1 |

  Changing the running mean to 1, 5 or 7 cells gives medians of +0.036 to +0.049 and 70 to 76 changed ratings (tested; recorded in the script's comments), so the direction and size don't depend on that choice. A likely cause, not verified here: the 15 m grid is smoothed twice, first into ~11 m web-tile pixels and then by resampling onto the 15 m grid, which flattens short steep pitches. **This is an estimate.** The real effect would come from rerunning the trail-design model on the 10 m data. That also changes roughness, which this check ignores.

![Comparison with the trail-design model's maps](../../figures/inputs/trail_design_comparison.png)

*Figure 5. The trail-design model's maps against the 10 m data and exact outline, on the 15 m grid. A: shaded relief of the 10 m data with the exact outline (red line); orange cells are inside the traced mask only, blue cells inside the exact outline only, purple cells the detached parcels, which the trace leaves out. B: the 15 m grid minus the 10 m data inside the exact outline (m; color scale clipped at ±15 m); the straight-edged patches follow the web tiles. C: the winning design's trails (green) with the pixels outside the exact outline (magenta). Made by `data/scripts/compare_with_trail_design.py`.*

## Output files

All are described column by column in [`data/README.md`](../../data/README.md).

| File | What it is |
|---|---|
| `data/elevation_10m_grid.csv` | The elevation grid around the ranch: 1,786 rows × 1,303 columns, the ranch's bounding box plus 1 km. |
| `data/ranch_boundary_geopdf.csv` | The ranch boundary read from the PDF's vector data, as latitude/longitude vertices. |
| `data/topo_map_geopdf_georeference.csv` | The map's embedded georeference. |
| `data/topo_map_spot_heights.csv` | Check 2. |
| `data/elevation_10m_checks.csv` | Every number in the checks above. |
| `data/elevation_10m_contour_*.csv` | Check 1 in detail. |
| `data/trail_design_comparison.csv` | Check 5: every number, as quantity, value, note. |
| `data/trail_design_comparison_shift.csv` | Check 5A: RMS elevation difference for each shift of the 10 m data. |
| `data/trail_design_comparison_by_tile.csv` | Check 5A: the same, one web tile at a time. |
| `data/trail_design_trails_vs_10m.csv` | Check 5C: per trail, pixels outside the exact outline, top elevation and steepest grade on both data sets. |
| `figures/inputs/*.png` | Figures 1 to 5. |

## Assumptions

- **A68:** the map's embedded georeference is correct. Justified by check 1.
- **A69:** the map's WGS 84 coordinates and the data's NAD83 coordinates are treated as the same. The difference is a few metres at most, smaller than one cell, and check 1 finds no shift.

## Limitations

- **The checks can't do better than the scan.** The map is a 150 dpi scan of what appears to be a 1:100,000-scale USGS map. The contour test confirms the placement to about the size of one scan pixel (13 m), not better. That's fine for a 10 m model.
- **The ranch boundary is only as accurate as the broker's map.** The red outline was drawn by the seller's agent (the map says "This map is intended only as a general guideline and is based on information provided. Accuracy cannot be guaranteed."). It is exactly the map's outline, but not a survey.
- **The cells aren't square.** The data is a latitude/longitude grid. A model working in metres should either work on this grid with the cell sizes above, or resample it to a square metric grid. That choice is part of A37.
- **The data doesn't show surface features.** It's a bare-earth elevation model: no trees, rocks or buildings.

## What the team still has to decide

1. **A37 (elevation data and grid):** whether the model uses this dataset, and on what grid: native 10.3 × 7.8 m, or resampled to a square metric grid such as 10 m.
   Check 5 bears on this. The 10 m data makes trails' steepest pitches about 0.06 steeper than the trail-design model's 15 m grid, enough to change roughly 80 of its 258 ratings (an estimate). So the choice of data affects the ratings, not just the precision.
2. **A38 (ranch boundary):** whether the model uses the PDF's vector outline (`data/ranch_boundary_geopdf.csv`). Check 5 shows the traced mask the trail-design model uses is about 590 acres (5 %) too big, mainly because it includes the red line's 82 m width. It is the map's own data, so it settles the "boundary disagreement" task in favor of the topo-map outline, at full precision. It's still the team's call, along with whether the north strip and north-west block count as part of the ranch (they do in the 12,939 acres).
