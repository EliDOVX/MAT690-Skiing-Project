# Derived data

Each file in this folder is derived from a provided file or a public source. The sections below give the source and describe the columns.

## ski_slope_comparison.csv

- **Source:** `SkiSlopeComparison.xlsx` (problem attachment, sheet "Problem Data"), exported unchanged on 2026-12-07. The spreadsheet itself cites Wikipedia's *Comparison of North American ski resorts* and skiresort.info.
- **Rows:** the 16 North American resorts in the spreadsheet's "Partial List" table, followed by the 3 resorts in its "Winter Olympic Venues (2018, 2014)" table.
- **Names are copied exactly, typos included:** "Lake Louis" (Lake Louise), "Whistler Blackomb" (Whistler Blackcomb), "YongPong Alpine" (Yongpyong). The spreadsheet lists two resorts named "Breckenridge": one in Colorado and one in British Columbia. The British Columbia row doesn't match any resort we know of by that name, so check it before relying on it.
- **Check:** for every row, `green_km + blue_km + black_km` equals `slopes_total_km`.

| Column | Meaning | Units |
|---|---|---|
| `group` | `north_america` or `olympic_venue_2014_2018` (which table in the spreadsheet the row came from) | |
| `name` | Resort name as written in the spreadsheet | |
| `region` | State or province (for Olympic venues, the host city) | |
| `country` | Country | |
| `peak_elev_m` | Peak (top) elevation | m |
| `base_elev_m` | Base elevation | m |
| `skiable_acres` | Skiable area (blank for the Olympic venues) | acres |
| `slopes_total_km` | Total length of marked slopes | km |
| `green_km` | Length rated beginner (green circle) | km |
| `blue_km` | Length rated intermediate (blue square) | km |
| `black_km` | Length rated difficult (black diamond) | km |
| `lifts` | Number of lifts | count |

## 10 m elevation data and the topo map's georeference (2026-12-11)

Made by [`data/scripts/elevation_10m.py`](scripts/elevation_10m.py) (`python3 data/scripts/elevation_10m.py`, about a minute). The source, the method and every check are in [`docs/notes/elevation_data.md`](../docs/notes/elevation_data.md). **Adopted 2026-12-12 (Evan):** `elevation_10m_grid.csv` and `ranch_boundary_geopdf.csv` are the model's single sources of truth for elevation (A37) and the ranch boundary (A38); no other elevation or boundary data is used by the plan's model (`models/resort/`). The other files below are checks.

**Source:** USGS 3D Elevation Program, 1/3 arc-second DEM, tiles `USGS_13_n41w112_20260519.tif` and `USGS_13_n42w112_20240130.tif`, from https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/13/TIFF/historical/ (dated versions, so they don't change). Horizontal NAD83, vertical NAVD88. The georeference and boundary come from `WasatchPeaksTopoMap.pdf` itself, which is a GeoPDF.

### elevation_10m_grid.csv

- Ground elevation on the USGS grid, unchanged (no resampling or smoothing), cut to the bounding box of all ranch parcels plus 1 km. 1,786 rows × 1,303 columns.
- **Layout:** a matrix. The header row is `lat \ lon` followed by the longitude of each column (degrees, NAD83, cell centre, west to east). Each following row starts with that row's latitude (degrees, cell centre, north to south) followed by the elevation of each cell in metres (NAVD88), to 0.1 m.
- **Spacing:** 1/3 arc-second, which is 10.3 m north-south and 7.8 m east-west here.

### ranch_boundary_geopdf.csv

The ranch outlines exactly as drawn in the PDF's vector layer, converted to latitude/longitude with the map's georeference.

| Column | Meaning | Units |
|---|---|---|
| `shape` | `main_south_and_centre`, `main_northwest_block`, `main_north_strip` (together the main ranch), `detached_1` to `detached_3` (the three small detached parcels), `outparcel` (not part of the ranch) | |
| `vertex` | Order around the outline; the last vertex repeats the first | |
| `lon`, `lat` | Position (WGS 84, as the map's georeference gives it) | degrees |
| `page_x_pt`, `page_y_pt` | Position on the PDF page, origin bottom-left | PDF points (1/72 in) |

### topo_map_geopdf_georeference.csv

The georeference stored in the PDF (page `/VP` → `/Measure`): projection (WGS 84 Web Mercator) and the latitude/longitude of the map's edges. Columns: `quantity`, `value`, `note`.

### topo_map_spot_heights.csv

Spot heights printed on the map, compared with the 10 m data (check 2 in the note).

| Column | Meaning | Units |
|---|---|---|
| `name` | Peak name, or "unnamed" with its side of the map | |
| `map_elev_m` | The printed value; "a or b" where one digit can't be read for certain | m |
| `legibility` | `clear` or `unclear` | |
| `lon`, `lat` | Position of the dot | degrees |
| `dem_elev_at_dot_m` | 10 m data's elevation at the dot | m |
| `dem_max_within_100m_m` | Highest 10 m cell within 100 m of the dot | m |
| `distance_dot_to_dem_max_m` | Distance from the dot to that cell | m |
| `dem_max_minus_map_m` | Highest cell minus the printed value (one per reading) | m |

### elevation_10m_checks.csv and elevation_10m_contour_*.csv

- `elevation_10m_checks.csv`: every check's result. Columns: `check`, `value`, `unit`, `note`.
- `elevation_10m_contour_shift_search.csv`: the contour score (mean of $\cos(2\pi z/50\,\text{m})$ over the map's contour pixels, where $z$ is the 10 m data's elevation, m) for each shift of the map. Columns: `shift_east_m`, `shift_north_m` (m), `contour_score` (−1 to 1).
- `elevation_10m_contour_shift_by_quarter.csv`: the same search for each quarter of the map. Columns: `quarter`, `contour_pixels` (count), `score_no_shift`, `best_shift_east_m`, `best_shift_north_m` (m), `best_score`.
- `elevation_10m_contour_intervals.csv`: the score with no shift for other contour intervals. Columns: `interval_m` (m), `contour_score_no_shift`.

### trail_design_comparison*.csv and trail_design_trails_vs_10m.csv

These compare the 10 m data and the exact outline with the trail-design model's maps (the model was removed from main 2026-12-12; in git history at commit eda133c) (check 5 in [`docs/notes/elevation_data.md`](../docs/notes/elevation_data.md)). They are made by [`data/scripts/compare_with_trail_design.py`](scripts/compare_with_trail_design.py). All are on the trail-design model's 15 m grid (see `models/trail_design/results/README.md`).

- `trail_design_comparison.csv`: every result. Columns: `quantity`, `value` (units in the name: `_m` metres, `_acres` acres), `note`.
- `trail_design_comparison_shift.csv`: RMS of (15 m grid minus 10 m data) inside the exact outline when the 10 m data is read at a shifted position. Columns: `dx_m` (east, m), `dy_m` (north, m), `rms_m` (m).
- `trail_design_comparison_by_tile.csv`: the same search for each zoom-13 web tile with at least 3,000 ranch cells. Columns: `tile_x`, `tile_y` (tile index), `cells` (count), `mean_lon`, `mean_lat` (degrees), `mean_diff_m` and `rms_no_shift_m` (m, 15 m minus 10 m), `best_dx_m`, `best_dy_m` (m), `rms_best_shift_m` (m).
- `trail_design_trails_vs_10m.csv`: one row per trail of the winning design. Columns:
  - `trail_id`, `rating`: from `trails.csv`.
  - `n_pixels`: the trail's cells.
  - `n_pixels_outside_exact`: cells outside the exact outline; `share_outside` is the same as a fraction.
  - `top_elev_m_trail_design`: from `trails.csv` (m).
  - `top_elev_m_10m`: the 10 m data at the trail's first cell (m).
  - `difference_m`: the first minus the second (m).
  - `max_grade_trail_design`: from `trails.csv` (rise/run).
  - `max_grade_approx_15m` and `max_grade_approx_10m`: the steepest 50 m mean grade, measured on the smoothed cell path on each data set (rise/run; the method is described in the script and in check 5C).
  - `difficulty_trail_design`: the score $D$ from `trails.csv`.
  - `difficulty_with_10m_grade`: $D$ plus (10 m grade minus 15 m grade).
  - `rating_with_10m_grade`: that score against the 0.25 and 0.40 thresholds.

## wasatch_elevation_30m.csv

- **Source:** USGS 3D Elevation Program DEM (about 10 m), read from AWS Terrain Tiles (https://registry.opendata.aws/terrain-tiles/, Terrarium format, zoom 14) and resampled to a regular 10 m grid. Slope and aspect were computed after light smoothing (σ = 15 m), and the result was sampled every 30 m. Built 2026-12-03 in an earlier Claude session for Evan; the build scripts are not in this repo.
- **Area:** 14.7 km east-west by 17.8 km north-south around the ranch. 291,060 rows.
- **Ranch outline:** approximate (assumption A11).

| Column | Meaning | Units |
|---|---|---|
| `lat`, `lon` | WGS84 coordinates of the cell centre | degrees |
| `east_m`, `north_m` | Distance east / north of the south-west corner (41.0000 N, 111.8950 W) | m |
| `elev_m`, `elev_ft` | Ground elevation (NAVD88) | m, ft |
| `slope_pct` | Fall-line grade, 100 × rise / run | % |
| `aspect_deg` | Direction the slope faces, clockwise from north | degrees |
| `in_ranch_outline` | 1 if inside the approximate ranch outline | 0/1 |

## resorts_wikipedia_comparison.csv

- **Source:** Wikipedia, "Comparison of North American ski resorts" (retrieved 2026-11-30) for all columns **except** the three `pct_` columns. Those are **estimates** from resort marketing figures, not from a cited table, so check them before quoting.
- **Use:** only for the sensitivity check of the problem Part 2 ranking (35 resorts, more than the 16 in the problem's spreadsheet).

| Column | Meaning | Units |
|---|---|---|
| `name`, `region` | Resort and state/province | |
| `top_elev_ft`, `base_elev_ft`, `vertical_ft` | Summit and base elevation, vertical drop | ft |
| `skiable_acres` | Skiable area | acres |
| `n_runs`, `n_lifts` | Number of named runs and of lifts | count |
| `snowfall_in` | Average annual snowfall | inches |
| `pct_beginner`, `pct_intermediate`, `pct_advanced` | Share of terrain by difficulty (**estimates**) | % |

## trail_widths_7_resorts.csv and trail_width_correlations.csv

- **Why the model needs it:** one targeted check, used only to justify assumptions A29 and A64 (originally A31 and A39, retired 2026-12-11): whether real trail width is tied to difficulty (it isn't, in the direction the rating factor suggests), and what a typical run width is. It is not an input to the optimization. See [`docs/notes/trail_width.md`](../docs/notes/trail_width.md).
- **Source:** the per-trail "terrain specifications" tables in seven resorts' public master development plans (2011 to 2023). 419 trails in total.

| Resort | Table | Link |
|---|---|---|
| Aspen Mountain (CO) | 2018 Master Development Plan, Table IV-2 | U.S. Forest Service, https://www.fs.usda.gov/media/233276 (main document) |
| Loveland (CO) | 2013 Master Plan, Table 4-2 | https://skiloveland.com/wp-content/uploads/2015/07/Loveland-Ski-Area-2013-Master-Plan.pdf |
| Wolf Creek (CO) | 2012 MDP Appendices, Table D-2 | https://www.fs.usda.gov/sites/nfs/files/legacy-media/riogrande/WCSA%20MDP%20Appendices.pdf |
| Eldora (CO) | 2011 Master Plan, Table 4-2 | https://files.skimap.org/k32v057cdjnm54pq97a24gzr15a4.pdf |
| Mount Sunapee (NH) | 2020–2025 Master Development Plan, Table 3 | https://www.nhstateparks.org/getmedia/329167c7-9ae7-444e-80ae-922a997b2a74/Mount-Sunapee_2020-2025-Master-Development-Plan_FINALpg1-55_1.pdf |
| Arctic Valley (AK) | 2023 Master Plan, Table 2 | https://arcticvalley.org/wp/wp-content/uploads/2024/11/231009-Arctic-Valley-Master-Plan-Final.pdf |
| Tahoe Donner (CA) | 2018 Ecosign report, Table II.4 | https://www.tahoedonner.com/wp-content/uploads/2018/05/Ecosign-Report-for-Tahoe-Donner-2018-04-24.pdf |

- **Caveats:** the rows were read from the PDFs by an automated text reader, not typed by hand, so single-digit errors are possible. Where a plan prints totals, the column sums match them within rounding (Loveland: 903.1 vs 903 acres and 140,474 vs 140,480 ft; Eldora: 188.5 vs 188 acres; Sunapee: 216.7 vs 217.2 acres; Arctic Valley: 148.7 vs 148.6 acres). Aspen and Wolf Creek print no usable totals. Sunapee's "Sunrise Glades" row has no length and is left out. A trail's "slope area" can include skiable ground next to the cut trail, so width is an average, not a measured cut width.

`trail_widths_7_resorts.csv` columns (copied from the tables; nothing computed):

| Column | Meaning | Units |
|---|---|---|
| `resort` | Resort and state | |
| `source_table` | Document and table the row comes from | |
| `trail` | Trail name as printed | |
| `ability_level` | Rating as printed (Tahoe Donner: Ecosign skill class 1 to 4) | |
| `slope_length_ft` | Slope length | ft |
| `area_acres` | Slope area | acres |
| `avg_grade_pct`, `max_grade_pct` | Average and maximum grade | % |

`trail_width_correlations.csv` is written by `data/scripts/trail_widths_7_resorts.py`. Width is $w = A/L$ with $A$ the slope area (m²) and $L$ the slope length (m). Roads and cat-tracks ($w < 15$ m, or "Road", "TRV", "Traverse" in the name) are removed before correlating. Columns: `resort`; `trails`, `roads`, `runs` (counts); `rs_width_rating`, `p_rating` (Spearman correlation of width with rating, and its p-value); `rs_width_max_grade`, `p_max_grade` (same with maximum grade); `median_width_m`, `q25_width_m`, `q75_width_m` (run widths, m). The last row pools all resorts using each trail's rank within its own resort.

## Trail-design model files

| File | Made by | Contents |
|---|---|---|
| `georeference.csv` | `models/trail_design/src/boundary.py` (commit eda133c) | How `WasatchPeaksTopoMap.pdf` was placed on the ground. Columns: `quantity`, `value`, `note`. Includes map scale (m per pixel at 220 dpi), the fitted offset, traced area (acres) and the elevation range inside the boundary. |
| `bounded_area_outline.csv` | `models/trail_design/src/boundary.py` (commit eda133c) | Ranch outline traced from the topo map, as lon/lat vertices. Columns: `ring` (0 = the outer edge; higher numbers are separate rings, such as the outparcel hole), `vertex` (order around the ring), `lon`, `lat` (decimal degrees, WGS84). |
| `cache/` | `models/trail_design/src/dem.py`, `boundary.py` (commit eda133c) | Downloaded elevation tiles and binary arrays. Not committed; rebuilt by running the model. |

Elevation source: AWS Terrain Tiles (https://registry.opendata.aws/terrain-tiles/),
a public mosaic of USGS 3DEP / NED and SRTM data.

## land_cover_30m.csv (2026-12-12)

Land cover at the centre of every 30 m cell inside the property (main pieces minus the outparcel; detached parcels left out), for paper Appendix B, Figure B.3. Source: ESA WorldCover 2021 v200, 10 m (Zanaga et al., 2022), tile N39W114, read from the public bucket esa-worldcover.s3.eu-central-1.amazonaws.com. Written by `models/paper_figures/appendix_maps.py`. Not used by the model.

| Column | Meaning | Units |
|---|---|---|
| `x_m`, `y_m` | Cell centre, east and north of the average boundary point (the model's local coordinates) | m |
| `elevation_m` | Elevation from data/elevation_10m_grid.csv, bilinear | m |
| `worldcover_class` | WorldCover class: 10 tree cover, 20 shrubland, 30 grassland, 40 cropland, 50 built-up, 60 bare or sparse, 80 water | |
