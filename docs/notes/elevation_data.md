# Input note: the 10 m elevation data, and how it lines up with the provided topo map

Prepared 2026-12-11 by Claude (setup session), at the human's request: "one specific topographical map, we're hoping for 10m resolution. Keep track of the source and make sure it matches up with the low res topographical map provided in the problem."

**Status:** a candidate input. It does not by itself complete assumption A37 (which elevation data and grid the model uses) or A38 (which ranch boundary). Those are team decisions; see "What the team still has to decide" at the end.

## Summary

- **Data:** the USGS 3D Elevation Program (3DEP) 1/3 arc-second elevation model, about 10 m. Two pinned, dated USGS tiles, listed in full under "Source".
- **Placing the topo map on the ground:** the problem's `WasatchPeaksTopoMap.pdf` is a **GeoPDF**. It carries its own georeference, the latitude and longitude of the page corners in Web Mercator, written by Esri ArcMap. So every point on the map has an exact ground position, with no tracing or fitting by hand.
- **The two line up.** The map's own 50 m contour lines lie on the 10 m data's 50 m contours, with **no shift**. The best fit is 0 m east, 0 m north (searched ±300 m), and each quarter of the map agrees to within 10 m.
- **The spot heights agree.** The three spot heights that can be read clearly agree with the 10 m data to within 0 to 2 m.
- **The ranch matches the problem statement.** The ranch outline, read from the PDF's own vector drawing, gives 12,939 acres ("almost 13,000 acre ranch") and a 4,724 ft drop ("a 4750 foot drop").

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
| `figures/inputs/*.png` | Figures 1 to 4. |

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
2. **A38 (ranch boundary):** whether the model uses the PDF's vector outline (`data/ranch_boundary_geopdf.csv`). It is the map's own data, so it settles the "boundary disagreement" task in favor of the topo-map outline, at full precision. It's still the team's call, along with whether the north strip and north-west block count as part of the ranch (they do in the 12,939 acres).
