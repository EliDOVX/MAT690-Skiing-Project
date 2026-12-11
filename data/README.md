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
- **Use:** only for the sensitivity check of the Part II ranking (35 resorts, more than the 16 in the problem's spreadsheet).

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
| `georeference.csv` | `models/trail_design/src/boundary.py` | How `WasatchPeaksTopoMap.pdf` was placed on the ground. Columns: `quantity`, `value`, `note`. Includes map scale (m per pixel at 220 dpi), the fitted offset, traced area (acres) and the elevation range inside the boundary. |
| `bounded_area_outline.csv` | `models/trail_design/src/boundary.py` | Ranch outline traced from the topo map, as lon/lat vertices. Columns: `ring` (0 = the outer edge; higher numbers are separate rings, such as the outparcel hole), `vertex` (order around the ring), `lon`, `lat` (decimal degrees, WGS84). |
| `cache/` | `models/trail_design/src/dem.py`, `boundary.py` | Downloaded elevation tiles and binary arrays. Not committed; rebuilt by running the model. |

Elevation source: AWS Terrain Tiles (https://registry.opendata.aws/terrain-tiles/),
a public mosaic of USGS 3DEP / NED and SRTM data.
