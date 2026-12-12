# Modeling assumptions

Number them sequentially and never reuse a number. Every justification has to give a real reason (a cited source, data, a derivation, or a sensitivity check). If it can't, label the assumption **unverified** and give a sensitivity check. See "Standards for modeling work" in CLAUDE.md. If an assumption is dropped, mark it **[RETIRED]** with the reason instead of deleting it. An entry tagged **[INCOMPLETE]** names a value that hasn't been chosen yet: it has no value or justification, and no model code may use it until it is completed (see "What is incomplete" below).

Format:
```
### A<n>. <short statement>
- Justification:
- Source (if any):
- Used by:
- Added by / date:
```

## How this file is organized (2026-12-10)

Several AI sessions each added assumptions for their own earlier models, so many of A1 to A28 overlapped or disagreed with each other and with the team's plan ([`docs/plan/`](plan/README.md), decided 2026-12-09). At Evan's request (2026-12-10) the plan's assumptions were split into decided (A29 to A36, A64, A68, A69) and [INCOMPLETE] (A37 to A63, A65, A66) values, and on 2026-12-12 grouped into categories. The file now has these parts:

1. **[Assumptions by category](#assumptions-by-category-reorganized-2026-12-12):** every assumption of the plan's model (`models/resort/`), decided, completed or still [INCOMPLETE], in six categories with a summary table. Only these apply to new work. An [INCOMPLETE] entry names a value not yet chosen; it has a matching task in [`docs/TASKS.md`](TASKS.md), is listed in "What is incomplete" just below, and model code may not use it. When a value is chosen, the same entry is completed in place (same number) and the change is logged in `docs/LOG.md`.
2. **Retired plan assumptions (A31, A39, A67, retired 2026-12-11)**, kept word for word with the reason.
3. **Archive (A1 to A28):** the earlier models' assumptions, kept word for word and unrenumbered, because `models/trail_design/` and `models/objective_weights/` still cite them. Nothing was deleted. A table at the start of the archive says how each old entry relates to the plan.
4. **References (added 2026-12-12):** every outside source cited by an active or completed entry is listed in APA 7th edition in [References](#references-apa-7th-edition) at the end of this file, and cited in the text as (Author, year, page). Archived entries keep their original citations.

## What is incomplete

Values the plan needs but hasn't chosen yet. Each has a full entry in its category below and a task in docs/TASKS.md.

- **A49.** The scaling constants that map each quality term Q1 to Q5 to 0–1.
- **A51.** The weight bounds $w_{\min}$ and $w_{\max}$, whether Q1 to Q3 get a combined minimum, and the number of weightings.
- **A52.** The rule for placing platforms, the base and lift bottoms, the layout it gives, the lift layout, and a second layout for the sensitivity check (if time allows).
- **A54.** The sampling distance along trail segments.
- **A56.** The annealing settings: starting temperature, cooling factor, number of steps, and penalty schedule.
- **A57.** The number of starting maps per weighting.
- **A58.** The move settings: nudge distance and how it shrinks with temperature; $k$ and so $p_{\text{trail}}$.
- **A59.** The hill-climb step sizes.
- **A61.** The ranking criteria, and whether lifts, km and the mix count.

Two entries are labelled unverified: A35 (quality as variety; a value judgement) and A53 (the keep-out radius, completed 2026-12-12; no source sizes the queue space yet, task in docs/TASKS.md). A32's "trails under lifts" part got its source on 2026-12-11.

Completed on 2026-12-11 (same numbers, in place): A41, A43, A44, A47, A48, A55, A62, A65, A66. Completed on 2026-12-12: A53 (**unverified**); A40, A42, A45, A46, A50, A63; A60 (relabel rule, Evan's choice); A37 and A38 (the two data files as the single sources of truth).

## Assumptions by category (reorganized 2026-12-12)

At Evan's request (2026-12-12) the plan's assumptions are grouped into six categories. The table lists them by category; the full entries follow under each category heading (click a category in the table to jump there). **Numbers are unchanged** (tasks, the log, code and other branches cite them), and no entry was edited or deleted: each was moved under its category, in number order. Status: *Decided* = the team's plan choice; *Completed* = an [INCOMPLETE] value since chosen; *Incomplete* = no value yet.

| No. | Assumption | Category | Status |
|---|---|---|---|
| A37 | Elevation data and grid | [1. Data and the property](#1-data-and-the-property) | Completed 2026-12-12 |
| A38 | Ranch boundary | [1. Data and the property](#1-data-and-the-property) | Completed 2026-12-12 |
| A68 | Topo map georeference | [1. Data and the property](#1-data-and-the-property) | Decided |
| A69 | Map and elevation datum treated as the same | [1. Data and the property](#1-data-and-the-property) | Decided |
| A29 | Color from the steepest section | [2. Modeling choices](#2-modeling-choices) | Decided |
| A30 | Mix measured by length | [2. Modeling choices](#2-modeling-choices) | Decided |
| A32 | Lifts as straight hand-placed lines | [2. Modeling choices](#2-modeling-choices) | Decided |
| A33 | Platforms, base and lift bottoms placed by rule | [2. Modeling choices](#2-modeling-choices) | Decided |
| A34 | Olympics means alpine courses | [2. Modeling choices](#2-modeling-choices) | Decided |
| A35 | Quality means variety | [2. Modeling choices](#2-modeling-choices) | Decided, **unverified** |
| A36 | All weightings in bounds equally valid | [2. Modeling choices](#2-modeling-choices) | Decided |
| A48 | Q5 measures trail consistency | [2. Modeling choices](#2-modeling-choices) | Completed 2026-12-11 |
| A52 | Platform and lift layout | [2. Modeling choices](#2-modeling-choices) | Incomplete |
| A60 | Beginner access: effective color by relabeling | [2. Modeling choices](#2-modeling-choices) | Completed 2026-12-12 |
| A64 | Width not modeled; corridors | [2. Modeling choices](#2-modeling-choices) | Decided |
| A40 | Grade window | [3. Constants in the pass/fail rules](#3-constants-in-the-passfail-rules) | Completed 2026-12-12 |
| A41 | Minimum and maximum grade | [3. Constants in the pass/fail rules](#3-constants-in-the-passfail-rules) | Completed 2026-12-11 |
| A42 | Mix tolerance | [3. Constants in the pass/fail rules](#3-constants-in-the-passfail-rules) | Completed 2026-12-12 |
| A43 | Turn sharpness | [3. Constants in the pass/fail rules](#3-constants-in-the-passfail-rules) | Completed 2026-12-11 |
| A44 | Minimum trail length | [3. Constants in the pass/fail rules](#3-constants-in-the-passfail-rules) | Completed 2026-12-11 |
| A53 | Lift-bottom keep-out radius | [3. Constants in the pass/fail rules](#3-constants-in-the-passfail-rules) | Completed 2026-12-12, **unverified** |
| A55 | Olympic vertical-drop windows | [3. Constants in the pass/fail rules](#3-constants-in-the-passfail-rules) | Completed 2026-12-11 |
| A65 | Main-slope corridor width | [3. Constants in the pass/fail rules](#3-constants-in-the-passfail-rules) | Completed 2026-12-11 |
| A66 | Branch-trail corridor width | [3. Constants in the pass/fail rules](#3-constants-in-the-passfail-rules) | Completed 2026-12-11 |
| A45 | Bottom run-out left out of Q5 | [4. Constants in the objective and the weights](#4-constants-in-the-objective-and-the-weights) | Completed 2026-12-12 |
| A46 | Length bins for Q2 | [4. Constants in the objective and the weights](#4-constants-in-the-objective-and-the-weights) | Completed 2026-12-12 |
| A47 | Trail-count trapezoid for Q3 | [4. Constants in the objective and the weights](#4-constants-in-the-objective-and-the-weights) | Completed 2026-12-11 |
| A49 | Scaling constants for Q1 to Q5 | [4. Constants in the objective and the weights](#4-constants-in-the-objective-and-the-weights) | Incomplete |
| A51 | Weight bounds and number of weightings | [4. Constants in the objective and the weights](#4-constants-in-the-objective-and-the-weights) | Incomplete |
| A54 | Sampling distance along trails | [5. Algorithm](#5-algorithm) | Incomplete |
| A56 | Annealing settings | [5. Algorithm](#5-algorithm) | Incomplete |
| A57 | Starting maps per weighting | [5. Algorithm](#5-algorithm) | Incomplete |
| A58 | Move settings | [5. Algorithm](#5-algorithm) | Incomplete |
| A59 | Hill-climb step sizes | [5. Algorithm](#5-algorithm) | Incomplete |
| A50 | Redundancy threshold for quality terms | [6. Analysis of the result](#6-analysis-of-the-result) | Completed 2026-12-12 |
| A61 | Ranking criteria | [6. Analysis of the result](#6-analysis-of-the-result) | Incomplete |
| A62 | Conventional-wisdom checks | [6. Analysis of the result](#6-analysis-of-the-result) | Completed 2026-12-11 |
| A63 | Part IV skier-mix method | [6. Analysis of the result](#6-analysis-of-the-result) | Completed 2026-12-12 |

## 1. Data and the property

Where the terrain and the boundary come from, and how the map and the elevation data are lined up.

**Single sources of truth (Evan, 2026-12-12):** the plan's model uses exactly two data files for the ground and the property: `data/elevation_10m_grid.csv` (A37) and `data/ranch_boundary_geopdf.csv` (A38). No other elevation or boundary data may be used.

### A37. The model's only elevation data is `data/elevation_10m_grid.csv` (USGS 3DEP 1/3 arc-second), used on its native grid without resampling. Elevation between cell centres is found by bilinear interpolation, and horizontal distances come from latitude and longitude as below. No other elevation data may be used by the plan's model.
- Justification: **What it controls.** Every grade, rating, length and footprint in the model is computed from this grid. **Why this file (source of truth, Evan, 2026-12-12).** It is the standard public US elevation model (U.S. Geological Survey, 2024, 2026), taken straight from USGS as two dated tiles that never change, so it can be rebuilt exactly (data/README.md). It was checked against the provided topo map: the map's 50 m contours fit it best at a shift of 0 m east and 0 m north, and the three legible spot heights agree within 2.1 m (docs/notes/elevation_data.md, checks 1 and 2; A68). The ranch's drop on it is 4,724 ft against the problem's "4750 foot drop" (check 3). **Contents.** 1,786 rows by 1,303 columns, elevation in metres (NAVD88) at cell centres; latitude about 40.98° to 41.15° N, longitude about 111.876° to 111.755° W (all parcels plus 1 km). **Why no resampling.** Resampling to a square metric grid would make a second copy of the data that differs slightly from the source; using the native grid keeps one source and loses nothing. **Distances.** The cells are $1/3$ arc-second apart, which is not square on the ground. With latitude $\varphi$ and longitude $\lambda$ in radians, mean latitude $\bar\varphi$ of the two points and $R = 6{,}371{,}000$ m, the east and north distances (m) between two points are
  $$\Delta x = R\cos\bar\varphi\,\Delta\lambda, \qquad \Delta y = R\,\Delta\varphi, \qquad d = \sqrt{\Delta x^2 + \Delta y^2}.$$
  **Check:** one cell is $\Delta y = 6{,}371{,}000 \times (1/3 \times \pi/648{,}000) = 10.3$ m north-south and $\Delta x = 10.3 \times \cos 41.06^\circ = 7.8$ m east-west, the spacing stated in data/README.md. Using a sphere instead of the WGS 84 ellipsoid changes distances by under 0.3 % here, so a 40 % grade would read at most about 40.1 %. **Why bilinear interpolation.** Trail points don't fall on cell centres. Taking the nearest cell could shift a point's elevation by up to half a cell times the grade, about $0.8 \times 5 = 4$ m on the steepest allowed ground (A41), which is a 4-point error over the 100 m grade window (A40). Bilinear interpolation between the four surrounding cell centres removes that jump and adds no data of its own. **Worked example:** two trail points 0.0009° apart in latitude and 0.0005° apart in longitude at $41.06^\circ$ N are $\Delta y = 100.1$ m and $\Delta x = 41.9$ m apart, so $d = 108.5$ m; if their interpolated elevations differ by 43.4 m, the mean grade is $43.4/108.5 = 40\,\%$ (black, A29). **Not used:** the older grids in data/ (`wasatch_elevation_30m.csv`, archived A11; the trail-design model's 15 m tiles, archived A1) stay only for the archived models. **Limits.** It is bare-earth data: no trees, rocks or buildings (docs/notes/elevation_data.md).
- Source (if any): data/elevation_10m_grid.csv and data/README.md (made by data/scripts/elevation_10m.py); docs/notes/elevation_data.md, checks 1 to 3. **APA references:** U.S. Geological Survey (2024); U.S. Geological Survey (2026); COMAP (2017) (full entries in [References](#references-apa-7th-edition) at the end of this file).
- Used by: models/resort (planned): every grade, length and rating
- Added by / date: Claude (Evan's objective-model session) 2026-12-10 as [INCOMPLETE], at Evan's request; completed 2026-12-12 by Claude (Evan's blocker-recommendations session): Evan chose the file as the single source of truth ("can we treat those two documents as our single two sources of truth", 2026-12-12); the file was made 2026-12-11 by Claude (setup session).

### A38. The model's only ranch boundary is `data/ranch_boundary_geopdf.csv`: the property is the union of its three main shapes (`main_south_and_centre`, `main_northwest_block`, `main_north_strip`) minus the `outparcel`, 12,939 acres. The three detached parcels are left out. No other boundary data may be used by the plan's model.
- Justification: **What it controls.** Where guide points, trails and lift ends may be placed (pass/fail condition "inside the property", docs/plan/1_objective.md, Section 2). **Why this file (source of truth, Evan, 2026-12-12).** It is the outline exactly as drawn in the vector layer of the provided `WasatchPeaksTopoMap.pdf`, converted with the map's own georeference (A68), so nothing is traced or fitted by hand (docs/notes/elevation_data.md). **Check against the problem:** the main ranch minus the outparcel is 12,939 acres, matching "almost 13,000 acre ranch", with a 4,724 ft drop against "a 4750 foot drop" (COMAP, 2017; check 3). **Why the three main shapes count together:** they are drawn as separate outlines but sit about 14 m and 70 m apart (about one line width), and only together do they give the stated acreage (check 3). **Why the detached parcels are left out:** they total 110 acres (under 1 % of the ranch) and are separate from the main ranch, so a trail or lift there could not connect to the rest of the resort without leaving the property (connectivity condition, docs/plan/1_objective.md, Section 2). This is easy to revisit: adding them changes only which shapes count. **Why the outparcel is removed:** the map marks it as not part of the ranch. **Inside test:** a point is on the property when it is inside at least one main shape and not inside the outparcel. The outline is in WGS 84 and the elevation grid in NAD83; they are treated as the same datum (A69). **Worked example:** the earlier traced outline (`data/bounded_area_outline.csv`, archived A2) covers 13,503 acres; 637 acres of it lie outside this outline, mostly the 82 m width of the map's red line, so trails placed with the old outline could leave the property (docs/notes/elevation_data.md, check 5). **Not used:** that traced outline and the brochure outline (archived A11) stay only for the archived models.
- Source (if any): data/ranch_boundary_geopdf.csv and data/README.md; WasatchPeaksTopoMap.pdf; docs/notes/elevation_data.md, checks 3 and 5. **APA references:** COMAP (2017) (full entries in [References](#references-apa-7th-edition) at the end of this file).
- Used by: models/resort (planned): the "inside the property" condition
- Added by / date: Claude (Evan's objective-model session) 2026-12-10 as [INCOMPLETE], at Evan's request; completed 2026-12-12 by Claude (Evan's blocker-recommendations session): Evan chose the file as the single source of truth (2026-12-12); leaving out the detached parcels was Claude's recommendation, not answered by Evan, and can be revisited.

### A68. The topo map's embedded georeference (it is a GeoPDF) places it correctly on the ground: page position converts to latitude/longitude by linear interpolation in Web Mercator between the page corners the PDF lists.
- Justification: The georeference is written into `WasatchPeaksTopoMap.pdf` itself (page `/VP` → `/Measure`, by Esri ArcMap), so it isn't fitted by us. It was tested against the independent USGS 10 m elevation data (U.S. Geological Survey, 2024, 2026): the map's 50 m contour lines fit the data best at a shift of 0 m east and 0 m north, out of every shift up to ±300 m in 10 m steps, and each quarter of the map agrees within 10 m. The three clearly legible spot heights agree within 2.1 m. Details: [docs/notes/elevation_data.md](notes/elevation_data.md), checks 1 and 2; data/elevation_10m_checks.csv.
- Source (if any): WasatchPeaksTopoMap.pdf; USGS 3DEP 1/3 arc-second (tiles in data/README.md). **APA references:** U.S. Geological Survey (2024); U.S. Geological Survey (2026) (full entries in [References](#references-apa-7th-edition) at the end of this file).
- Used by: data/scripts/elevation_10m.py (makes data/ranch_boundary_geopdf.csv, the model's boundary, A38); models/resort (planned), through A37 and A38
- Added by / date: Claude (setup session) 2026-12-11, at the human's request

### A69. The map's coordinates (WGS 84) and the elevation data's (NAD83) are treated as the same datum.
- Justification: **Main justification: the contour test (restated 2026-12-12).** If the difference between the two datums mattered, the topo map would fit the elevation data best at some shift; it fits best at 0 m east, 0 m north, to within the 5 to 10 m steps searched ([docs/notes/elevation_data.md](notes/elevation_data.md), check 1; data/elevation_10m_contour_shift_search.csv). The NOAA statement below is supporting context only. **Context:** the two datums differ by a few metres at most. NOAA's National Geodetic Survey states that "NAD 83 is misaligned to the earth's center by about 2.2 meters", and by "two to four meters (depending on the frame)" (National Geodetic Survey, n.d.), while WGS 84 is an Earth-centred system. That is less than half of one elevation cell (7.8 × 10.3 m) and under a third of one pixel of the scanned map (about 13 m). The contour test also measures it directly: if the datum offset mattered, the best fit would be shifted, but it is at 0 m east, 0 m north, to within the 5 to 10 m steps searched ([docs/notes/elevation_data.md](notes/elevation_data.md), check 1). So converting between them would change no result here. The NGS statement bounds NAD 83's offset from the Earth's centre, not the NAD 83 to WGS 84 difference directly; no NGS page read on 2026-12-11 gives that number.
- Source (if any): NOAA NGS, "New Datums", https://geodesy.noaa.gov/datums/newdatums/index.shtml (quoted above); data/elevation_10m_contour_shift_search.csv. **APA references:** National Geodetic Survey (n.d.) (full entries in [References](#references-apa-7th-edition) at the end of this file).
- Used by: data/scripts/elevation_10m.py; models/resort (planned), through A37 and A38
- Added by / date: Claude (setup session) 2026-12-11

## 2. Modeling choices

How the model reads and simplifies the problem: what sets a trail's color, how the mix is measured, how lifts and platforms are placed, what "Olympics" and "quality" mean, and beginner access.

### A29. A trail's own color $c(t)$ is set only by the grade of its steepest section, using the problem's bands: green 6 to 25 %, blue 25 to 40 %, black 40 % and over. Width, grooming, turns and roughness don't change the rating. (Amended 2026-12-12: the mix and the Part IV check use the effective color $c^*(t)$ of A60, which can be harder than this own color.)
- Justification: The problem says gradient is "the primary consideration" and that "a trail will be rated by its most difficult part" (COMAP, 2017; docs/PROBLEM.md). The other factors the problem lists are held fixed or ruled out, so they can't change a rating: two fixed widths by trail type, not optimized (A64), every trail groomed, sharp turns banned by the turn-sharpness condition, and roughness not modeled because the elevation grid can't resolve moguls or rocks. The team chose this so difficulty is controlled by one measurable quantity instead of free design variables with nothing to limit them (docs/plan/1_objective.md, Section 2). **Width is left out of the rating on evidence (2026-12-10):** at 7 real resorts (380 runs), no resort rates narrower runs harder; the Spearman correlation of width with rating is between $-0.11$ and $+0.83$, and $+0.25$ pooled, so where there is a link harder runs are *wider*, because expert terrain there is open bowls and faces (data/trail_width_correlations.csv, from the terrain tables of seven master plans: Anchorage Ski Club, 2023; Aspen Skiing Company, 2018; Ecosign Resort Planners, 2018; Eldora Mountain Resort, 2011; Loveland Ski Area, 2013; Mount Sunapee Resort, 2020; Wolf Creek Ski Area, 2012; [docs/notes/trail_width.md](notes/trail_width.md)). The bands are a "rule of thumb" in the problem, so they are tested: **sensitivity check (if time allows)**, shift the band edges by ±5 percentage points and report how much the color mix and the final map change. Replaces A4, A5, A12, A26, A27 (archived). Incomplete parts: the rating window (A40). The minimum and maximum skiable grade were completed 2026-12-11 (A41: 6 % to 80 %).
- Source (if any): docs/PROBLEM.md (bands and "most difficult part"); docs/plan/1_objective.md, Section 2 (team, 2026-12-09); data/trail_widths_7_resorts.csv (width evidence). **APA references:** COMAP (2017); Anchorage Ski Club (2023); Aspen Skiing Company (2018); Ecosign Resort Planners (2018); Eldora Mountain Resort (2011); Loveland Ski Area (2013); Mount Sunapee Resort (2020); Wolf Creek Ski Area (2012) (full entries in [References](#references-apa-7th-edition) at the end of this file).
- Used by: docs/plan; models/resort/objective (planned)
- Added by / date: Claude (Evan's objective-model session) 2026-12-10, recording the team's plan; width evidence added the same day at Evan's request (docs/LOG.md)

### A30. The 20 / 40 / 40 mix is measured as each color's share of total trail length, not of trail count. (Amended 2026-12-12: the color used is each trail's effective color $c^*$, A60.)
- Justification: The problem's mix requirement (COMAP, 2017) sits next to the "at least 160 km of slopes" requirement, which is a length, so the mix is read as a share of that length. **Data in the repo (added 2026-12-12):** the comparison spreadsheet the problem provides reports each resort's difficulty mix as kilometres of green, blue and black slopes (data/ski_slope_comparison.csv, columns `green_km`, `blue_km`, `black_km`; COMAP, 2017), so measuring the mix by length is how the problem's own data measures it. Measuring by count would let many short trails of one color satisfy the mix while most of the skiable length is another color. The plan's Q1 term uses length shares (docs/plan/1_objective.md, Section 3). Replaces A10, A13 (archived). Incomplete parts: the tolerance around each target (A42).
- Source (if any): docs/PROBLEM.md; docs/plan/1_objective.md, Section 3. **APA references:** COMAP (2017) (full entries in [References](#references-apa-7th-edition) at the end of this file).
- Used by: docs/plan; models/resort/objective (planned)
- Added by / date: Claude (Evan's objective-model session) 2026-12-10, recording the team's plan

### A32. Lifts are straight lines placed by hand from a lift bottom (or the base) to a platform. They are not optimized and don't cross each other. Trails may pass under lift lines but stay out of a keep-out zone around each bottom station, except trails meant to end there.
- Justification: Placing lifts by hand takes lift design out of the optimization entirely, which keeps the search small (docs/plan/2_optimization.md, Section 2.2). Crossing is checked once, by hand. **Why straight (added 2026-12-12):** a chairlift's haul rope runs in a straight line between its bottom and top terminals; a bend needs an extra angle station, which is uncommon. The lift tables of two real master plans list every lift as a single span with one slope length and one vertical rise (Loveland Ski Area, 2013, Table 4-1, p. IV-3; Wolf Creek Ski Area, 2012, Table D-1, p. 23, and Table E-1, pp. 49–50). **Why no crossing (added 2026-12-12):** two lift lines that cross would each need clearance for the other's chairs, cable and towers at the crossing point; requiring that they don't cross keeps that out of the model, at the cost of one check by hand. Trails under lifts: a chairlift's cable is high above the ground, and only stations and towers occupy ground. **Source (added 2026-12-11):** four of the seven master plans in data/trail_widths_7_resorts.csv list official runs named for the lift line they follow: Aspen Mountain 2018 ("Lift 1A Liftline", four segments), Wolf Creek 2012 ("D Boyce Lift Line", "Gyro (Alberta Lift Line)"), Eldora 2011 ("Liftline", "Challenge Liftline") and Mount Sunapee 2020 ("Liftline"), so runs under lifts are normal practice (Aspen Skiing Company, 2018; Eldora Mountain Resort, 2011; Mount Sunapee Resort, 2020; Wolf Creek Ski Area, 2012). (Recorded by Claude, Evan's constants-research session, 2026-12-11, approved by Evan; this part is no longer unverified.) Replaces A15 (archived). Incomplete parts: the lift layout itself (A52, for the humans), and the keep-out zone size (A53).
- Source (if any): docs/plan/2_optimization.md, Section 2.2. **APA references:** Aspen Skiing Company (2018); Eldora Mountain Resort (2011); Loveland Ski Area (2013); Mount Sunapee Resort (2020); Wolf Creek Ski Area (2012) (full entries in [References](#references-apa-7th-edition) at the end of this file).
- Used by: docs/plan; models/resort/optimization (planned)
- Added by / date: Claude (Evan's objective-model session) 2026-12-10, recording the team's plan

### A33. Platforms (lift tops), the base and lift bottoms are placed by hand using a stated rule, and at least one platform is high enough for an Olympic downhill course. Every main slope starts at a platform.
- Justification: Fixed start and end points make the maps from different runs comparable, which the medoid step needs (docs/plan/2_optimization.md, Sections 2.1 and 8). The placement is a judgement call, so the plan requires a stated rule and a **sensitivity check (if time allows)**: rerun the whole optimization with a second platform layout and report how much the results change. Replaces A7, A17 (archived). Incomplete parts: the placement rule and the layout (A52, for the humans).
- Source (if any): docs/plan/2_optimization.md, Section 2.1. **APA references:** none (an argument from the model's own rules; no outside source) (full entries in [References](#references-apa-7th-edition) at the end of this file).
- Used by: docs/plan; models/resort/optimization (planned)
- Added by / date: Claude (Evan's objective-model session) 2026-12-10, recording the team's plan

### A34. "Could host the Olympics" means alpine events only, checked by having one course per alpine event whose vertical drop fits that event's FIS range. Courses are fall-line routes from the platforms, chosen automatically before the optimization and then locked.
- Justification: The problem says the resort "could perhaps host the Winter Olympics" (COMAP, 2017), so treating it as a pass/fail condition is the team's interpretation, and the paper should say so (docs/plan/1_objective.md, Section 8.2). Limiting it to alpine events is a team scope decision (2026-12-09). **Why alpine only (added 2026-12-12):** the problem asks the team to "identify potential ski slopes and trails on the property" (COMAP, 2017), and the alpine events (downhill, super-G, giant slalom, slalom and combined) are the Olympic events raced on such slopes (International Ski and Snowboard Federation [FIS], 2026, arts. 701, 801, 901, 1001, 1101). Ski jumping, cross-country skiing, biathlon and the freestyle and snowboard park events use purpose-built venues (jump hills, Nordic trail networks, halfpipes and parks) that are not part of a slope design. So checking alpine courses tests the part of "could host the Olympics" that the design controls; the paper should say the other venues are out of scope. Choosing courses first and locking them avoids a search that gets stuck or bends the course to make room for other trails (docs/plan/2_optimization.md, Section 4). The property's 4,750 ft drop (docs/PROBLEM.md) is well above a downhill course's drop, so the condition is expected to be easy to meet. Replaces A9 (archived). The FIS drop ranges were completed 2026-12-11 with a cited source (A55).
- Source (if any): docs/PROBLEM.md; docs/plan/2_optimization.md, Section 4. **APA references:** COMAP (2017); International Ski and Snowboard Federation (2026) (full entries in [References](#references-apa-7th-edition) at the end of this file).
- Used by: docs/plan; models/resort/optimization (planned)
- Added by / date: Claude (Evan's objective-model session) 2026-12-10, recording the team's plan

### A35. A valid map's quality is measured as variety: more variety in difficulty, slope length, number of trails and location is better, plus one term for how consistently each trail matches its color.
- Justification: The problem gives no definition of a "top" resort beyond its listed requirements. The team's position is that a more varied resort appeals to more kinds of skiers (docs/plan/1_objective.md, Section 1, team 2026-12-09). This is a value judgement that data can't confirm, so it is **unverified**. Its effect is tested through the weights (A36): the final map is checked across many weightings of the five terms, and the paper reports how much the map changes.
- Source (if any): docs/plan/1_objective.md, Sections 1 and 3. **APA references:** none (an argument from the model's own rules; no outside source) (full entries in [References](#references-apa-7th-edition) at the end of this file).
- Used by: docs/plan; models/resort/objective (planned)
- Added by / date: Claude (Evan's objective-model session) 2026-12-10, recording the team's plan

### A36. With no evidence that one acceptable weighting of the quality terms is more correct than another, every weighting within the bounds is equally likely: weights are drawn uniformly from the simplex (Dirichlet(1, ..., 1)) and draws outside the bounds are discarded.
- Justification: The weights express how much each kind of quality matters, and nothing in the problem or the data ranks one acceptable weighting above another. The uniform distribution is the one that adds no preference; any other shape would need a reason the team doesn't have. The plan rejects bounding weights by real-resort data (archived A19), because lifts are hand-placed and Q2, Q4 and Q5 can't be measured for real resorts (docs/plan/1_objective.md, Section 5). Check: with five terms and the plan's suggested bounds of 0.05 to 0.40, about 19 % of draws fall inside the bounds (one million draws, 2026-12-10), so rejection sampling is cheap. Replaces A20 (archived). Incomplete parts: the bounds $w_{\min}$, $w_{\max}$ (critical, for the humans), whether Q1 to Q3 get a combined minimum, and the number of weightings (all A51).
- Source (if any): docs/plan/1_objective.md, Section 5. **APA references:** none (an argument from the model's own rules; no outside source) (full entries in [References](#references-apa-7th-edition) at the end of this file).
- Used by: docs/plan; models/resort/objective (planned)
- Added by / date: Claude (Evan's objective-model session) 2026-12-10, recording the team's plan

### A48. Q5 (trail consistency) measures a stated ski-area design principle: each run should have a fairly consistent grade that matches its rating.
- Justification: **Cited source:** SE Group's run-design criteria state that "each run must have a relatively consistent grade corresponding with the identified ability level" (SE Group, 2024, p. 7). The Arapahoe Basin plan likewise rates a run by its sustained gradient: short steeper pitches don't change the rating, a sustained steeper pitch can (Arapahoe Basin Ski Area, 2025, p. 14). Q5's share-in-band formula is the team's own measure of that principle (docs/plan/1_objective.md, Section 4), so the principle is sourced and the formula is a modeling choice; its effect is tested by the plan's drop-one test (Section 6). Not labelled unverified. Details: [docs/notes/constants_research.md](notes/constants_research.md).
- Source (if any): SE Group, *Giants Ridge Mountain Operations Assessment*, Oct 2024, p. 7, https://mn.gov/irrrb/assets/2024%20Giants%20Ridge%20Mountain%20Operations%20Assessment%20FINAL_tcm1047-767841.pdf; Arapahoe Basin *Master Development Plan*, 2025, p. 14, https://www.fs.usda.gov/media/255839. **APA references:** Arapahoe Basin Ski Area (2025); SE Group (2024) (full entries in [References](#references-apa-7th-edition) at the end of this file).
- Used by: docs/plan; models/resort (planned)
- Added by / date: Claude (Evan's objective-model session) 2026-12-10 as [INCOMPLETE]; completed by Claude (Evan's constants-research session) 2026-12-11; values approved by Evan 2026-12-11 (rounded at his request)

### A52. [INCOMPLETE] The rule for placing platforms, the base and lift bottoms, the layout it gives, the lift layout, and a second layout for the sensitivity check (if time allows) (A32, A33).
- Justification: **Incomplete: no value chosen yet.** Controls: where every main slope starts and ends, and where lifts run. Still open because: for the humans. Archived candidate: A7, A17 (automatic placement; the plan replaced these). The justification is written when the value is chosen.
- Source (if any): docs/plan/2_optimization.md §2, §10; task in docs/TASKS.md: For the humans: "Place the platforms, base and lifts"
- Used by: none until completed (no model code may use it); planned for models/resort
- Added by / date: Claude (Evan's objective-model session) 2026-12-10, at Evan's request

### A60. Beginner access by relabeling (Evan, 2026-12-12): a trail's **effective color** is the harder of its own rating (A29) and the hardest color a skier must ski on the easiest route to it from the base. The mix, the per-color counts and the Part IV check use effective colors. Branches may be easier than the trail they leave.
- Justification: **What it controls.** Branch trails start partway down an existing trail (docs/plan/2_optimization.md, Section 2.3), so a green branch off a black slope is green ground that only a black-level skier can get to. The earlier design had this problem badly: only 6 of 41 km of green was beginner-reachable (models/objective_weights/results/SKIER_MIX.md). This entry decides what color such a trail counts as.
  **Definitions.** Colors are ordered $c = 1, 2, 3$ for green, blue, black, and $c(t)$ is trail $t$'s own rating from its steepest section (A29). Lifts carry skiers up and need no ski ability. A route to $t$ is a sequence of lift rides and trails that starts at the base and reaches the point where $t$ starts; $\Pi(t)$ is the set of such routes. The hardest color on a route $\pi$ is the largest $c(u)$ of the trails $u$ on it, or 0 if it uses only lifts. The **access color** and the **effective color** are
  $$a(t) = \min_{\pi \in \Pi(t)} \ \max\Big(\{0\} \cup \{\, c(u) : u \in \pi \,\}\Big), \qquad c^*(t) = \max\big(c(t),\ a(t)\big).$$
  So $a(t)$ is the hardest color on the *easiest* way to get there. It is a standard "minimax path" on the lift-and-trail network, computed with a version of Dijkstra's algorithm in which a route's cost is its largest color instead of its total length.
  **Where each color is used.** Things about *who can ski a trail* use $c^*$: the mix in Q1 and its pass/fail tolerance (A30, A42), the per-color version of Q2 (A46), and the Part IV capacity check (A63). Things about *the slope itself* use $c$: the skiable-grade limits (A41), trail consistency Q5 (A48, a trail's grade is compared with its own rating), and the Olympic courses (A34, A55). Maps report both colors.
  **Why relabel (reasoning).** The 20/40/40 mix exists so that each ability group has its share of terrain, and in the problem's rating system a beginner skis only green (COMAP, 2017; the same ability rule as A63). A green that can only be reached over black serves no beginner, so counting it as green overstates the beginner terrain. Counting it at its access color keeps the mix honest about who can actually use each kilometre. It needs no extra constant, condition or weight (simplest model).
  **What it departs from.** Ski areas rate a run by its own gradient (Arapahoe Basin Ski Area, 2025, p. 14), and the problem rates a trail "by its most difficult part" (COMAP, 2017). Here the problem's rule still sets $c(t)$; $c^*(t)$ is the team's reading of what the 20/40/40 mix should count, and the paper should say so. A trail's signed color on the map would still be $c(t)$.
  **Worked example 1 (a small network).** A lift runs from the base to platform $P$. From $P$, a green main slope $G_1$ and a black main slope $K_1$ run to the base; a green branch $G_2$ leaves $K_1$ 600 m below $P$; a blue branch $U$ leaves $G_1$. Then $a(G_1) = a(K_1) = 0$ (lift only), so $c^*(G_1)$ = green and $c^*(K_1)$ = black; $a(U) = 1$ (via $G_1$), so $c^*(U) = \max(2, 1)$ = blue; $a(G_2) = 3$ (via $K_1$), so $c^*(G_2) = \max(1, 3)$ = **black**.
  **Worked example 2 (effect on Q1).** Own-color totals 40 / 80 / 80 km. If 10 km of green is reachable only over blue (6 km) or black (4 km), the effective totals are 30 / 86 / 84 km, shares $m = (0.15, 0.43, 0.42)$, so $D = \tfrac12(0.05 + 0.03 + 0.02) = 0.05$ and $Q_1 = 1 - 0.05/0.05 = 0$ with $\delta = 0.05$ (A42): the map sits at the edge of failing the mix. So the search is pushed to put greens where beginners can reach them, which is the point.
  **Rejected alternative 1, strict branch rule** (drafted 2026-12-12): a branch may not be easier than the trail it leaves, and no trail may end on a harder one. It forbids every green branch off blue or black; in the earlier design that would have removed about 35 of 41 km of green, pushing the map toward too much hard terrain ("too difficult", Evan, 2026-12-12).
  **Rejected alternative 2, own colors plus a reach check** (in this entry 2026-12-12, replaced the same day by Evan's choice): keep $c(t)$ for everything and require that at least $\rho_{\min} = 0.5$ of green length be reachable on lifts and green alone. Rejected because the mix would still count unreachable greens as beginner terrain, and it needs an extra constant ($\rho_{\min}$) that the team would have to justify and confirm.
  **Limits.** (i) A route's trails count at their whole-trail rating even if the skier leaves a trail above its steepest section, so $a(t)$ can be one color too hard (conservative). (ii) Only the way *to* a trail is checked, not the way back down from it; A63 still requires a way back for capacity. (iii) Relabeling only ever makes trails harder, so it can only lower the green share. **Sensitivity check (if time allows):** report the final map's mix under both $c$ and $c^*$.
- Source (if any): docs/PROBLEM.md (rating rule, mix, ability levels); models/objective_weights/results/SKIER_MIX.md (6 of 41 km); Arapahoe Basin 2025 MDP p. 14 (resort practice it departs from); docs/plan/2_optimization.md §2.3; docs/TASKS.md, Evan's 2026-12-08 question on "reachability-adjusted" difficulty. **APA references:** Arapahoe Basin Ski Area (2025); COMAP (2017) (full entries in [References](#references-apa-7th-edition) at the end of this file).
- Used by: docs/plan (Q1, mix tolerance, Q2 per-color, Part IV); models/resort (planned)
- Added by / date: Claude (Evan's objective-model session) 2026-12-10 as [INCOMPLETE], at Evan's request; completed 2026-12-12 by Claude (Evan's blocker-recommendations session) first as a 50 % reach check, then **rewritten the same day to Evan's relabel rule, his choice on a decision card (2026-12-12)**. The earlier version is in git history (commit bcc881b) and summarized above as rejected alternative 2.

### A64. Trail width is not modeled. Each trail is output as its guide-point center line with a corridor of constant width centred on it, set by its type: $w_{\text{main}}$ for every main slope and $w_{\text{sec}}$ for every branch trail, with $w_{\text{sec}} < w_{\text{main}}$ (both in m). The corridor width is a margin for the trail builders, who choose the actual trail width inside it; it is not a decided trail width, it is not optimized, and it doesn't change a trail's rating. The corridor is the trail's footprint for the no-overlap check and the map-similarity measure.
- Justification: **Why width isn't a modeled parameter.** The only reason to model width would be its effect on difficulty, and real-resort data shows no such effect: at 7 real resorts (380 runs), no resort rates narrower runs harder; the Spearman correlation of width with rating runs from $-0.11$ to $+0.83$ by resort and is $r_s \approx +0.25$ pooled, so where there is a link, harder runs are *wider* (A29; data/trail_width_correlations.csv, from Anchorage Ski Club, 2023; Aspen Skiing Company, 2018; Ecosign Resort Planners, 2018; Eldora Mountain Resort, 2011; Loveland Ski Area, 2013; Mount Sunapee Resort, 2020; Wolf Creek Ski Area, 2012; [docs/notes/trail_width.md](notes/trail_width.md)). Width is also a resort's choice, not set by terrain, so optimizing it adds a free variable with nothing to limit it; when the team tried it, the optimizer pushed widths to an extreme (docs/plan/1_objective.md, Sections 2 and 8.2). **Why a corridor instead of a width.** The actual width of a real trail depends on ground data the model doesn't have, such as rock locations and tree density, which the elevation grid can't resolve. So the model fixes where each trail goes and reserves room around it, and the people building the trails choose the width inside that room (Evan, 2026-12-11). Because the no-overlap check uses the whole corridor, a trail built at any width inside it can't run into another. A consequence: the model doesn't report a trail's actual area; $\sum_i w_i L_i$, with $L_i$ trail $i$'s length (m), is the area reserved, an upper bound on cut trail area. **Why two corridor widths.** A main slope starts at a platform, so it takes skiers straight off a lift; a branch trail takes only the skiers who turn off an existing trail (docs/plan/2_optimization.md, Section 2.3). So a main slope carries at least as much traffic as any branch leaving it, and is given the larger corridor. The values are A65 and A66. **Sensitivity check (if time allows):** the planned width sensitivity check (docs/TASKS.md, Part 3) is to be reworked for $w_{\text{main}}$ and $w_{\text{sec}}$ once they are chosen. The strip (corridor) representation is the team's adopted design (Evan, docs/LOG.md 2026-12-08; docs/plan/2_optimization.md, Section 3). Replaces A31 and A39 (retired 2026-12-11). Values: A65 (70 m), A66 (45 m), completed 2026-12-11.
- Source (if any): docs/DECISIONS.md (Evan, 2026-12-11, two entries); docs/plan/1_objective.md, Section 2; docs/plan/2_optimization.md, Sections 2.3, 3, 8.3 and 10; data/trail_widths_7_resorts.csv (width evidence). **APA references:** Anchorage Ski Club (2023); Aspen Skiing Company (2018); Ecosign Resort Planners (2018); Eldora Mountain Resort (2011); Loveland Ski Area (2013); Mount Sunapee Resort (2020); Wolf Creek Ski Area (2012) (full entries in [References](#references-apa-7th-edition) at the end of this file).
- Used by: docs/plan; models/resort (planned)
- Added by / date: Claude (Evan's trail-width session) 2026-12-11, at Evan's request; restated the same day after Evan clarified that the assigned width is the margin (separate margin A67 retired; docs/LOG.md)

## 3. Constants in the pass/fail rules

Numbers that decide whether a map is valid.

### A40. A trail's grade at any point is its mean grade over a window of $\ell = 100$ m of trail centred there. The rating (A29) uses the steepest such window, and Q5 uses the same window.
- Justification: **Definition.** With $s$ the distance along the trail (m) and $z$ the ground elevation (m), the window grade is $\bar g(s) = \lvert z(s-\ell/2) - z(s+\ell/2)\rvert / \ell$. **Why a window at all (source):** ski areas rate a run by its "maximum sustained gradient", and "short sections of a trail can be more or less steep without affecting the overall run designation"; only "a sustained steeper pitch" moves a trail up a rating (Arapahoe Basin Ski Area, 2025, p. 14). The source gives no length for "sustained", so the window makes it precise. **Why 100 m (derivation):** a window grade uses two elevations, each with error $\sigma$ (m), so its error is about $\varepsilon \approx \sqrt{2}\,\sigma/\ell$. The two elevation grids compared in [docs/notes/elevation_data.md](notes/elevation_data.md) (check 5) differ by a median of 2.4 m, which corresponds to $\sigma \approx 2.5$ m per grid; that gives about 7 percentage points of grade error at $\ell = 50$ m and 3.5 points at $\ell = 100$ m. The blue band is 15 points wide (25 to 40 %), so 100 m keeps the error well inside one band. This is an upper bound, since the 10 m USGS data alone is likely more accurate and nearby errors are correlated. **Worked example:** a 400 m trail at 30 % with one 40 m pitch at 50 % has a steepest 50 m window of $(40 \times 0.50 + 10 \times 0.30)/50 = 46\,\%$ (black) and a steepest 100 m window of $(40 \times 0.50 + 60 \times 0.30)/100 = 38\,\%$ (blue); the source above would rate it by its sustained grade, blue. **Fit with other values:** $\ell$ equals the minimum trail length (A44), so every trail has at least one full window. **Effect:** a longer window rates trails easier, so the window should be stated plainly in the paper. **Sensitivity check (if time allows):** rerun with $\ell = 50$ m (the earlier models' A4 and the A43 turn window) and report the change in the color mix and the final map.
- Source (if any): Arapahoe Basin Ski Area Master Development Plan (SE Group), USDA Forest Service, 2025, p. 14, https://www.fs.usda.gov/media/255839; docs/notes/elevation_data.md check 5 (elevation differences). **APA references:** Arapahoe Basin Ski Area (2025) (full entries in [References](#references-apa-7th-edition) at the end of this file).
- Used by: docs/plan; models/resort (planned)
- Added by / date: Claude (Evan's objective-model session) 2026-12-10 as [INCOMPLETE], at Evan's request; completed 2026-12-12 by Claude (Evan's blocker-recommendations session), value approved by Evan ("commit", 2026-12-12) after a detailed write-up of each option

### A41. Every section of every trail has a grade between $g_{\min} = 6\,\%$ and $g_{\max} = 80\,\%$ (grade measured over the A40 window).
- Justification: **Minimum:** $6\,\%$ is the problem's own lower edge of the green band (COMAP, 2017), so no section is flatter than the gentlest terrain the problem rates. **Maximum:** SE Group's ski-terrain criteria put expert terrain at "over 55% (maximum of 80%)" (SE Group, 2024, p. 16). Check against data in the repo: across 385 runs at 7 resorts (data/trail_widths_7_resorts.csv, roads under 15 m removed; Anchorage Ski Club, 2023; Aspen Skiing Company, 2018; Ecosign Resort Planners, 2018; Eldora Mountain Resort, 2011; Loveland Ski Area, 2013; Mount Sunapee Resort, 2020; Wolf Creek Ski Area, 2012), the 99th percentile of a run's maximum grade is $79\,\%$ (largest $92\,\%$), and the 1st percentile of a run's average grade is $6.8\,\%$. **Sensitivity check (if time allows):** rerun with $g_{\min} = 8\,\%$ (SE Group's lower edge for beginner terrain, same source) and with $g_{\max} = 70\,\%$ (the "extreme terrain" threshold in Arapahoe Basin Ski Area, 2025, p. 17), and report the change in the color mix and the final map. Replaces archived A8 (6 % to 100 %, no source). Details and bibliography: [docs/notes/constants_research.md](notes/constants_research.md).
- Source (if any): docs/PROBLEM.md; SE Group, *Giants Ridge Mountain Operations Assessment*, Oct 2024, p. 16, https://mn.gov/irrrb/assets/2024%20Giants%20Ridge%20Mountain%20Operations%20Assessment%20FINAL_tcm1047-767841.pdf; Arapahoe Basin Ski Area *Master Development Plan* (SE Group), USDA Forest Service, 2025, p. 17, https://www.fs.usda.gov/media/255839; data/trail_widths_7_resorts.csv. **APA references:** Arapahoe Basin Ski Area (2025); COMAP (2017); SE Group (2024); Anchorage Ski Club (2023); Aspen Skiing Company (2018); Ecosign Resort Planners (2018); Eldora Mountain Resort (2011); Loveland Ski Area (2013); Mount Sunapee Resort (2020); Wolf Creek Ski Area (2012) (full entries in [References](#references-apa-7th-edition) at the end of this file).
- Used by: docs/plan; models/resort (planned)
- Added by / date: Claude (Evan's objective-model session) 2026-12-10 as [INCOMPLETE]; completed by Claude (Evan's constants-research session) 2026-12-11; values approved by Evan 2026-12-11 (rounded at his request)

### A42. The 20 / 40 / 40 mix passes when each color's share of total trail length is within 5 percentage points of its target: green 15 to 25 %, blue 35 to 45 %, black 35 to 45 % (A30). Q1 uses the matching tolerance $\delta = 0.05$.
- Justification: **How it is used.** With $m_k$ color $k$'s share of length and $t_k$ its target, $D = \tfrac12 \sum_k \lvert m_k - t_k\rvert$ and $Q_1 = 1 - D/\delta$ (docs/plan/1_objective.md, Section 4). If every color is within 5 points, $D \le 0.05$ (for example 25/35/40 gives $D = 0.05$), so $Q_1$ runs from 0 at the edge of the tolerance to 1 for an exact match. **Why 5 points (logic):** the problem asks for "approximately" 20/40/40 (COMAP, 2017), and those targets are stated to the nearest 10 %. A share within 5 points of its target still rounds to that target at the nearest 10 %, so any passing map can honestly be described as 20/40/40; a map at 28 % green would round to 30 %. The design chooses every trail, so it can control its mix closely, unlike a real resort whose mix comes from its mountain. **Worked example:** 22/38/40 gives $D = 0.02$ and $Q_1 = 0.60$; 24/36/40 gives $D = 0.04$ and $Q_1 = 0.20$; 28/35/37 fails. **Feasibility:** inside the ranch boundary read from the topo map, 33 % of the ground is 6 to 25 %, 26 % is 25 to 40 % and 40 % is steeper (10 m data), and a trail can run at a blue grade across steeper ground by traversing it ($g = S\cos\theta$, docs/plan/1_objective.md, Section 3), so 40 % blue is expected to be reachable. **Fallback, fixed now:** if the calibration runs cannot stay within 5 points, the tolerance becomes 10 points (archived A13) and the reason is logged. **Sensitivity check (if time allows):** rerun at 10 points and report the change in the final map.
- Source (if any): docs/PROBLEM.md; docs/plan/1_objective.md §2, §4, §7. **APA references:** COMAP (2017) (full entries in [References](#references-apa-7th-edition) at the end of this file).
- Used by: docs/plan; models/resort/objective (planned)
- Added by / date: Claude (Evan's objective-model session) 2026-12-10 as [INCOMPLETE], at Evan's request; completed 2026-12-12 by Claude (Evan's blocker-recommendations session), value approved by Evan ("commit", 2026-12-12) after a detailed write-up of each option

### A43. A trail's center line never turns more sharply than radius $r_{\min} = w/2$, where $w$ is the trail's corridor width ($w_{\text{main}}$ or $w_{\text{sec}}$, A65, A66). Equivalently, its direction changes by at most $\Delta\theta_{\max}(s) = 2s/w$ radians within any stretch of length $s$; the check uses $s = 50$ m.
- Justification: **Derivation (no ski-area source gives a turning limit for downhill runs).** A trail is a corridor of width $w$ centred on its center line (A64). Where the center line turns with radius $r$, the inner edge of the corridor turns with radius $r - w/2$; for $r < w/2$ that radius is negative, so the inner edge folds over itself and the corridor overlaps itself. So $r_{\min} = w/2$ is the sharpest turn a corridor of width $w$ can make. An arc of length $s$ at radius $r$ turns through $s/r$ radians, which gives $\Delta\theta_{\max}(s) = 2s/w$. With $w_{\text{sec}} = 45$ m and $s = 50$ m this is about $2.2$ rad, about $130^\circ$, so a full switchback ($180^\circ$) needs at least about $70$ m of trail: switchbacks stay possible, zigzags are ruled out, as the plan requires (docs/plan/1_objective.md, Section 2). For comparison, Nordic trail guidance allows an inside turning radius of 20 to 30 ft (New York State Department of Environmental Conservation & Adirondack Park Agency, 2018, p. 7), much looser than this limit, so the limit is not stricter than ski-trail practice requires of the trail itself. **Sensitivity check (if time allows):** rerun with $r_{\min} = w$ and report the change in the final map. Details: [docs/notes/constants_research.md](notes/constants_research.md).
- Source (if any): derivation above; docs/plan/1_objective.md §2; NYS DEC / Adirondack Park Agency, *Management Guidance: Cross Country Ski Trail Design, Construction and Maintenance on Forest Preserve Lands in the Adirondack Park* (draft), Oct 2018, p. 7, https://apa.ny.gov/meeting/2018/12/StateLand/SkiTrailDraftGuidance.pdf. **APA references:** New York State Department of Environmental Conservation & Adirondack Park Agency (2018) (full entries in [References](#references-apa-7th-edition) at the end of this file).
- Used by: docs/plan; models/resort (planned)
- Added by / date: Claude (Evan's objective-model session) 2026-12-10 as [INCOMPLETE]; completed by Claude (Evan's constants-research session) 2026-12-11; values approved by Evan 2026-12-11 (rounded at his request)

### A44. Every trail is at least $L_{\min} = 100$ m long.
- Justification: **Data in the repo:** of 385 real runs at 7 resorts (data/trail_widths_7_resorts.csv, roads removed; Anchorage Ski Club, 2023; Aspen Skiing Company, 2018; Ecosign Resort Planners, 2018; Eldora Mountain Resort, 2011; Loveland Ski Area, 2013; Mount Sunapee Resort, 2020; Wolf Creek Ski Area, 2012), $6\,\%$ are shorter than $100$ m and $25\,\%$ shorter than $250$ m; the median is $381$ m. Q3's targets (A47) come from resorts' full run counts, which include short runs, so the cut-off is set low enough that the design counts trails the way resorts do. $100$ m still rules out the $50$ m connectors the plan wants to stop counting as trails (docs/plan/1_objective.md, Section 2). It is also the lower end of Q2's length bins. Must stay greater than the Q5 run-out (A45). **Sensitivity check (if time allows):** rerun with $L_{\min} = 250$ m (the 25th percentile) and report the change in trail count and the final map. Details: [docs/notes/constants_research.md](notes/constants_research.md).
- Source (if any): data/trail_widths_7_resorts.csv (master-plan terrain tables listed in data/README.md). **APA references:** Anchorage Ski Club (2023); Aspen Skiing Company (2018); Ecosign Resort Planners (2018); Eldora Mountain Resort (2011); Loveland Ski Area (2013); Mount Sunapee Resort (2020); Wolf Creek Ski Area (2012) (full entries in [References](#references-apa-7th-edition) at the end of this file).
- Used by: docs/plan; models/resort (planned)
- Added by / date: Claude (Evan's objective-model session) 2026-12-10 as [INCOMPLETE]; completed by Claude (Evan's constants-research session) 2026-12-11; values approved by Evan 2026-12-11 (rounded at his request)

### A53. **Unverified.** Each lift bottom station has a circular keep-out zone of radius $r_k = 50$ m (A32). No trail corridor may enter it, except trails meant to end at that station.
- Justification: **What it is for.** Trails may pass under lift lines (A32), but not through the ground around a bottom station, where skiers queue and load. The zone applies to a trail's whole corridor (A64), so a main slope's centre line passes at least $r_k + w_{\text{main}}/2 = 50 + 35 = 85$ m from a station, and a branch trail's at least $50 + 22.5 = 72.5$ m (A65, A66). The zone covers $\pi r_k^2 \approx 7{,}850$ m$^2$ (about 0.8 ha). It is enforced through the no-overlap penalty during the search and must be zero on the final map (docs/plan/2_optimization.md, Sections 2.2 and 5.1). **Facts from sources:** the Arapahoe Basin master plan lists "the need for circulation space at the lower and upper terminal sites" as a lift-design consideration (Arapahoe Basin Ski Area, 2025, p. 15), but gives no size. The Alta environmental assessment gives the disturbance footprint "for both terminals" of a small fixed-grip lift as "approximately 110 feet long and 75 feet wide" (U.S. Department of Agriculture, Forest Service, 2018, p. 23), about $34 \times 23$ m, so a terminal fits inside the zone with roughly 30 m or more to spare on every side for the loading area and queue. **The choice:** no source found sizes the loading area and queue (checked: Arapahoe Basin 2025, Monarch 2011, Loveland 2013, Wolf Creek 2012, Snowmass EA, Alta EA 2018). So $50$ m is a round number chosen to be a little wider than the $45$ m branch-trail corridor (A66), and the entry is labelled **unverified**, as CLAUDE.md requires. Expected effect is small: only trails passing close to a few stations are affected, and trails ending at a station are exempt. **Sensitivity check (if time allows):** rerun with $r_k = 25$ m and $r_k = 100$ m and report how much the final map changes. **Open:** find a source for the size of the queue and loading area (task in docs/TASKS.md); if one is found, revise $r_k$ and remove the unverified label.
- Source (if any): Arapahoe Basin Ski Area Master Development Plan (SE Group), USDA Forest Service, 2025, p. 15, https://www.fs.usda.gov/media/255839; USDA Forest Service, Uinta-Wasatch-Cache National Forest, *Environmental Assessment: Alta Master Development Plan Improvement Projects*, April 2018, p. 23 (Section 2.4.4.1, Flora Lift), https://files.skimap.org/ak1tmtvddn0la5juasuq2cm9vlyi.pdf. **APA references:** Arapahoe Basin Ski Area (2025); U.S. Department of Agriculture, Forest Service (2018) (full entries in [References](#references-apa-7th-edition) at the end of this file).
- Used by: none yet; planned for models/resort/optimization
- Added by / date: Claude (Evan's objective-model session) 2026-12-10, at Evan's request; completed 2026-12-12 by Claude (Evan's blocker-recommendations session): Evan asked that the value be recorded and noted as unverified, with a source to be found (docs/LOG.md)

### A55. A fall-line route qualifies as an Olympic course for an event if its vertical drop $\Delta z$ (m) lies in the FIS men's range for Olympic Winter Games: downhill $800 \le \Delta z \le 1100$, super-G $400 \le \Delta z \le 650$, giant slalom $300 \le \Delta z \le 450$, slalom $180 \le \Delta z \le 220$. Alpine combined needs no separate course.
- Justification: **Cited source (facts):** FIS International Competition Rules, Book IV, November 2026 edition (International Ski and Snowboard Federation [FIS], 2026). For Olympic Winter Games, World Championships and World Cups: downhill men 800 m (exceptionally 750 m) to 1100 m, women 450 to 800 m (art. 701.1); slalom men 180 to 220 m, women 140 to 220 m (art. 801.1); giant slalom men 250 to 450 m, women 250 to 400 m, with an Olympic minimum of 300 m for both (art. 901.1); super-G men 400 to 650 m, women 400 to 600 m (art. 1001.1). Alpine combined is a downhill or super-G run plus a slalom run on courses homologated for those events (art. 1101), so it reuses those courses. **Choice:** the men's range is used. In every event the women's minimum drop is no higher than the men's, so a route that fits the men's range can also serve a women's race by starting lower on it (the women's downhill maximum is 800 m). Also from the source: Olympic slalom slopes are about 33 % to 45 %, above about 52 % only in very short parts (art. 802.1.1), which a check of the chosen slalom route can report. Replaces archived A9 (no source). Details: [docs/notes/constants_research.md](notes/constants_research.md).
- Source (if any): International Ski and Snowboard Federation (FIS), *The International Ski and Snowboard Competition Rules (ICR), Book IV: Joint Regulations for Alpine Skiing*, Nov 2026 edition, arts. 701.1, 801.1, 802.1.1, 901.1, 1001.1, 1101, https://assets.fis-ski.com/f/252177/x/aaa441df78/icr-17-11-2026.pdf. **APA references:** International Ski and Snowboard Federation (2026) (full entries in [References](#references-apa-7th-edition) at the end of this file).
- Used by: docs/plan; models/resort (planned)
- Added by / date: Claude (Evan's objective-model session) 2026-12-10 as [INCOMPLETE]; completed by Claude (Evan's constants-research session) 2026-12-11; values approved by Evan 2026-12-11 (rounded at his request)

### A65. Every main slope has corridor width $w_{\text{main}} = 70$ m (A64).
- Justification: **Data in the repo:** run widths at 7 resorts (385 runs, data/trail_widths_7_resorts.csv, roads removed; Anchorage Ski Club, 2023; Aspen Skiing Company, 2018; Ecosign Resort Planners, 2018; Eldora Mountain Resort, 2011; Loveland Ski Area, 2013; Mount Sunapee Resort, 2020; Wolf Creek Ski Area, 2012) have quartiles of $31$, $45$ and $71$ m. The corridor is room for the builders, who choose the actual width inside it (A64), so it should hold most real run widths: $75\,\%$ of real runs are $70$ m wide or less. Main slopes get the larger corridor because they carry more traffic (A64). Rounded from the upper quartile at Evan's request. **Sensitivity check (if time allows):** rerun with $w_{\text{main}} = 45$ m, $w_{\text{sec}} = 30$ m (median and lower quartile, rounded), which fits more trails but leaves less room for builders. Details: [docs/notes/constants_research.md](notes/constants_research.md).
- Source (if any): data/trail_widths_7_resorts.csv; docs/notes/trail_width.md. **APA references:** Anchorage Ski Club (2023); Aspen Skiing Company (2018); Ecosign Resort Planners (2018); Eldora Mountain Resort (2011); Loveland Ski Area (2013); Mount Sunapee Resort (2020); Wolf Creek Ski Area (2012) (full entries in [References](#references-apa-7th-edition) at the end of this file).
- Used by: docs/plan; models/resort (planned)
- Added by / date: Claude (Evan's trail-width session) 2026-12-11 as [INCOMPLETE]; completed by Claude (Evan's constants-research session) 2026-12-11; values approved by Evan 2026-12-11 (rounded at his request)

### A66. Every branch (secondary) trail has corridor width $w_{\text{sec}} = 45$ m, so $w_{\text{sec}} < w_{\text{main}}$ (A64, A65).
- Justification: **Data in the repo:** $45$ m is the median width of 385 real runs (data/trail_widths_7_resorts.csv, roads removed; Anchorage Ski Club, 2023; Aspen Skiing Company, 2018; Ecosign Resort Planners, 2018; Eldora Mountain Resort, 2011; Loveland Ski Area, 2013; Mount Sunapee Resort, 2020; Wolf Creek Ski Area, 2012); $51\,\%$ of real runs are $45$ m wide or less. A branch carries less traffic than the main slope it leaves (A64), so it gets the typical run width rather than the upper-quartile one. **Sensitivity check (if time allows):** the paired rerun in A65 ($45$ / $30$ m). Details: [docs/notes/constants_research.md](notes/constants_research.md).
- Source (if any): data/trail_widths_7_resorts.csv. **APA references:** Anchorage Ski Club (2023); Aspen Skiing Company (2018); Ecosign Resort Planners (2018); Eldora Mountain Resort (2011); Loveland Ski Area (2013); Mount Sunapee Resort (2020); Wolf Creek Ski Area (2012) (full entries in [References](#references-apa-7th-edition) at the end of this file).
- Used by: docs/plan; models/resort (planned)
- Added by / date: Claude (Evan's trail-width session) 2026-12-11 as [INCOMPLETE]; completed by Claude (Evan's constants-research session) 2026-12-11; values approved by Evan 2026-12-11 (rounded at his request)

## 4. Constants in the objective and the weights

Numbers inside the quality terms Q1 to Q5 and the weight sampling.

### A45. Q5 leaves out the last $R = 50$ m of each trail (the bottom run-out).
- Justification: **What it is for.** Most trails flatten in their last stretch as they reach the base or a lift bottom, and Q5 should not penalize that normal finish (docs/plan/1_objective.md, Section 3). With $C_i$ trail $i$'s in-band share, $C_i = (\text{in-band length of trail } i \text{ above its last } R) / (L_i - R)$. **Why 50 m (logic):** (1) the plan requires $R$ to be shorter than the minimum trail length, $L_{\min} = 100$ m (A44); 50 m is half of it, so even the shortest trail keeps half its length in Q5. (2) With the 100 m window (A40), the window grades in the last 50 m are the ones that straddle the flat finish, so leaving out the last 50 m removes exactly the windows pulled down by the run-out. (3) A trail that goes flat well above its end still loses Q5 for that stretch, so the exception cannot excuse a badly placed trail. **Worked example:** a 600 m blue trail, in band for 520 m and then at 15 % for 80 m, has $C = 520/600 = 0.87$ with $R = 0$ and $C = 520/550 = 0.95$ with $R = 50$ m. **Sensitivity check (if time allows):** rerun with $R = 0$ and report the change in the final map.
- Source (if any): docs/plan/1_objective.md §3, §4, §7; A40, A44. **APA references:** none (an argument from the model's own rules).
- Used by: docs/plan; models/resort/objective (planned)
- Added by / date: Claude (Evan's objective-model session) 2026-12-10 as [INCOMPLETE], at Evan's request; completed 2026-12-12 by Claude (Evan's blocker-recommendations session), value approved by Evan ("commit", 2026-12-12) after a detailed write-up of each option

### A46. Q2 uses $B = 5$ equal-width length bins, from $L_{\min} = 100$ m to the longest run the terrain allows, with colors pooled. It switches to the per-color version only if every color has at least 25 main slopes. If the calibration runs give fewer than 25 main slopes in total, $B$ drops to 4 (20 needed) or 3 (15), fixed before the main runs.
- Justification: **How it is used.** $Q_2 = -\sum_b p_b \ln p_b / \ln B$, with $p_b$ the share of main slopes in bin $b$ (docs/plan/1_objective.md, Section 4): 1 when main slopes are spread equally over the bins, 0 when all are in one. **Why at least 5 per bin (source):** evenness is estimated from counts in bins, and Cochran's rule for binned counts asks for an expected count of at least 5 in at least 80 % of the bins (Cochran, 1954, p. 420). With 5 bins that needs about $5 \times 5 = 25$ main slopes. **Why 5 bins:** it is the most bins that a resort with a handful of platforms, each with several main slopes, can fill under that rule, and it is the plan's suggested value. Fewer bins only separate short, medium and long. **Revert rule:** by the same rule, the per-color version needs at least 25 main slopes of each color. This is fixed before any runs, as the plan requires, so it cannot be chosen after seeing results. **Worked example (30 main slopes):** counts (6, 6, 6, 6, 6) give $Q_2 = 1.00$; (12, 8, 5, 3, 2) give 0.89; (10, 10, 10, 0, 0) give 0.68; all in one bin gives 0. **Sensitivity check (if time allows):** report $Q_2$ of the final map with $B = 3$ and $B = 7$.
- Source (if any): Cochran, W. G. (1954), Biometrics 10(4), p. 420; docs/plan/1_objective.md §4, §7. **APA references:** Cochran (1954) (full entries in [References](#references-apa-7th-edition) at the end of this file).
- Used by: docs/plan; models/resort/objective (planned)
- Added by / date: Claude (Evan's objective-model session) 2026-12-10 as [INCOMPLETE], at Evan's request; completed 2026-12-12 by Claude (Evan's blocker-recommendations session), value approved by Evan ("commit", 2026-12-12) after a detailed write-up of each option

### A47. The Q3 trail-count trapezoid is $(N_{\min}, N_{25}, N_{75}, N_{\max}) = (100, 175, 250, 350)$ trails.
- Justification: **Data in the repo:** data/resorts_wikipedia_comparison.csv (Wikipedia contributors, n.d.) gives run counts $N_{\text{runs}}$ and skiable acres $A$ for 35 resorts. Each resort's density is $d = 1000\,N_{\text{runs}}/A$ (runs per 1,000 acres), scaled to the property as $N = 5.5\,d$ (5,500 acres; COMAP, 2017), as the plan specifies (docs/plan/1_objective.md, Section 4). Only resorts of at least 2,500 acres (25 resorts) are used, about half the property's size or more: the three smallest resorts (Whiteface 314, Stowe 485, Mont Tremblant 627 acres) pack 150 to 277 runs per 1,000 acres, which scaled to 5,500 acres would give $N_{\max} \approx 1{,}500$ runs; a small resort's density doesn't carry over to a large one. The 25 resorts give minimum, quartiles and maximum of $108$, $175$, $258$, $354$ trails, rounded to $(100, 175, 250, 350)$. **Sensitivity check (if time allows):** rerun with all resorts of at least 1,000 acres (32 resorts: $108$, $183$, $295$, $565$, rounded to $(100, 175, 300, 550)$). Details: [docs/notes/constants_research.md](notes/constants_research.md).
- Source (if any): data/resorts_wikipedia_comparison.csv (Wikipedia, "Comparison of North American ski resorts", retrieved 2026-11-30); docs/plan/1_objective.md §4. **APA references:** COMAP (2017); Wikipedia contributors (n.d.) (full entries in [References](#references-apa-7th-edition) at the end of this file).
- Used by: docs/plan; models/resort (planned)
- Added by / date: Claude (Evan's objective-model session) 2026-12-10 as [INCOMPLETE]; completed by Claude (Evan's constants-research session) 2026-12-11; values approved by Evan 2026-12-11 (rounded at his request)

### A49. [INCOMPLETE] The scaling constants that map each quality term Q1 to Q5 to 0–1.
- Justification: **Incomplete: no value chosen yet.** Controls: makes each weight do what's intended by scaling to the range valid maps actually reach. Still open because: set from the calibration runs, which don't exist yet. Archived candidate: none. The justification is written when the value is chosen.
- Source (if any): docs/plan/1_objective.md §4, §7; task in docs/TASKS.md: Part 1 sub-task: scaling constants
- Used by: none until completed (no model code may use it); planned for models/resort
- Added by / date: Claude (Evan's objective-model session) 2026-12-10, at Evan's request

### A51. [INCOMPLETE] The weight bounds $w_{\min}$ and $w_{\max}$, whether Q1 to Q3 get a combined minimum, and the number of weightings (A36).
- Justification: **Incomplete: no value chosen yet.** Controls: which weightings are sampled, and how many optimized maps feed the medoid. Still open because: bounds and the combined minimum are for the humans (critical; suggested 0.05 to 0.40 and 0.5). The number (about 50 to 100) is set from runtime. Archived candidate: A19, A20 (methods the plan replaced). The justification is written when the value is chosen.
- Source (if any): docs/plan/1_objective.md §5, §7; task in docs/TASKS.md: For the humans: "CRITICAL: choose the weight ranges"; Part 1 sub-task: number of weightings
- Used by: none until completed (no model code may use it); planned for models/resort
- Added by / date: Claude (Evan's objective-model session) 2026-12-10, at Evan's request

## 5. Algorithm

Settings of the search procedure (docs/plan/2_optimization.md).

### A54. [INCOMPLETE] The sampling distance along trail segments.
- Justification: **Incomplete: no value chosen yet.** Controls: how finely grades are measured between guide points, so a segment can't hide a gully. Still open because: the plan suggests about 15 m but hasn't justified it. Archived candidate: none. The justification is written when the value is chosen.
- Source (if any): docs/plan/2_optimization.md §3, §10; task in docs/TASKS.md: Part 2 sub-task: sampling distance
- Used by: none until completed (no model code may use it); planned for models/resort
- Added by / date: Claude (Evan's objective-model session) 2026-12-10, at Evan's request

### A56. [INCOMPLETE] The annealing settings: starting temperature, cooling factor, number of steps, and penalty schedule.
- Justification: **Incomplete: no value chosen yet.** Controls: how long and how widely each optimization run searches. Still open because: set from the test run. Archived candidate: none. The justification is written when the value is chosen.
- Source (if any): docs/plan/2_optimization.md §5.2, §6, §10; task in docs/TASKS.md: Part 2 sub-task: annealing settings
- Used by: none until completed (no model code may use it); planned for models/resort
- Added by / date: Claude (Evan's objective-model session) 2026-12-10, at Evan's request

### A57. [INCOMPLETE] The number of starting maps per weighting.
- Justification: **Incomplete: no value chosen yet.** Controls: how many independent runs each weighting gets. Still open because: set from the test run's runtime. Archived candidate: none. The justification is written when the value is chosen.
- Source (if any): docs/plan/2_optimization.md §6.6, §10; task in docs/TASKS.md: Part 2 sub-task: starting maps
- Used by: none until completed (no model code may use it); planned for models/resort
- Added by / date: Claude (Evan's objective-model session) 2026-12-10, at Evan's request

### A58. [INCOMPLETE] The move settings: nudge distance and how it shrinks with temperature; $k$ and so $p_{\text{trail}}$.
- Justification: **Incomplete: no value chosen yet.** Controls: how the search changes a map at each step. Still open because: $k$ is computed from the starting maps; the nudge distance is left open. Archived candidate: none. The justification is written when the value is chosen.
- Source (if any): docs/plan/2_optimization.md §3.2, §10; task in docs/TASKS.md: Part 2 sub-task: move settings
- Used by: none until completed (no model code may use it); planned for models/resort
- Added by / date: Claude (Evan's objective-model session) 2026-12-10, at Evan's request

### A59. [INCOMPLETE] The hill-climb step sizes.
- Justification: **Incomplete: no value chosen yet.** Controls: the fine-tuning after annealing. Still open because: the plan leaves it open. Archived candidate: none. The justification is written when the value is chosen.
- Source (if any): docs/plan/2_optimization.md §7, §10; task in docs/TASKS.md: Part 2 sub-task: hill-climb
- Used by: none until completed (no model code may use it); planned for models/resort
- Added by / date: Claude (Evan's objective-model session) 2026-12-10, at Evan's request

## 6. Analysis of the result

Checks and comparisons run on the final map (docs/plan/3_analysis.md).

### A50. Two quality terms are called redundant when the absolute value of their correlation across the optimized maps is 0.7 or more, $\lvert r \rvert \ge 0.7$.
- Justification: **How it is used.** The plan computes the correlation $r$ between every pair of quality terms across the optimized maps (one per weighting), and also across random valid maps as a baseline (docs/plan/1_objective.md, Section 6). A flagged pair is merged, one term is dropped, or both are kept with an explanation in the paper; the drop-one test then shows whether each term changes the final map. **Why 0.7 (source):** in a large simulation study of correlated variables, the common rule of thumb of a pairwise correlation of 0.7 "was an appropriate indicator for when collinearity begins to severely distort model estimation" (Dormann et al., 2013). Their setting is regression rather than a weighted objective, but the concern is the same: two variables that move together blur what each one contributes, and their shared idea gets double weight. **In plain terms:** at $\lvert r\rvert = 0.7$ one term accounts for about half the variation of the other ($0.7^2 = 0.49$). **Limit:** correlation only detects straight-line links, which is why the plan pairs it with the drop-one test. **Sensitivity check (if time allows):** report which pairs would be flagged at 0.5 and at 0.8.
- Source (if any): Dormann, C. F., et al. (2013), Ecography 36, 27–46, https://doi.org/10.1111/j.1600-0587.2012.07348.x; docs/plan/1_objective.md §6, §7. **APA references:** Dormann et al. (2013) (full entries in [References](#references-apa-7th-edition) at the end of this file).
- Used by: docs/plan; models/resort/objective (planned)
- Added by / date: Claude (Evan's objective-model session) 2026-12-10 as [INCOMPLETE], at Evan's request; completed 2026-12-12 by Claude (Evan's blocker-recommendations session), value approved by Evan ("commit", 2026-12-12) after a detailed write-up of each option

### A61. [INCOMPLETE] The ranking criteria, and whether lifts, km and the mix count.
- Justification: **Incomplete: no value chosen yet.** Controls: which spreadsheet categories the design is ranked on and in which direction. Still open because: team discussion. Archived candidate: A21 (min-max method the plan replaced). The justification is written when the value is chosen.
- Source (if any): docs/plan/3_analysis.md §3.4, §5; task in docs/TASKS.md: Open questions: "Ranking criteria"; Part 3: "Implement the ranking"
- Used by: none until completed (no model code may use it); planned for models/resort
- Added by / date: Claude (Evan's objective-model session) 2026-12-10, at Evan's request

### A62. The final map is compared with six conventional-wisdom checks, each a measured number fixed before results exist: (1) ridges, (2) aspect, (3) pods, (4) beginner terrain near the base, (5) fall-line alignment by color, (6) size. A ridge cell is a grid cell higher than both its neighbours along at least one of the grid's two axes.
- Justification: Each check's expected result has a cited source (docs/plan/3_analysis.md, Section 2 requires one):
  1. **Ridges:** share of trail length on ridge cells; expected low. Windward ridge crests lose snow to the wind and lee slopes hold about twice the windward snow depth (Föhn & Meister, 1983).
  2. **Aspect:** share of trail length on slopes facing north to east, compared with the share of the ranch's own ground facing that way; expected higher. North- and northeast-facing slopes are described as ideal for snow retention (Arapahoe Basin Ski Area, 2025, p. 18); Giants Ridge's terrain faces east and northeast "to maximize snow retention" (SE Group, 2024, p. 13); Big White's plan expects north-facing slopes to hold a high-quality snowpack (Brent Harley and Associates, n.d., p. 4-9).
  3. **Pods:** trail length per platform's area, number of separate trail groups, and gaps; expected clusters around lifts. Ski areas are planned as "pods", the runs around each lift (SE Group, 2024, p. 7).
  4. **Beginner terrain:** mean distance and elevation above the base, by color; expected greens nearest the base. Big White's goals include providing "beginner terrain near the primary staging areas" (Brent Harley and Associates, n.d., p. 4-3).
  5. **Fall line:** mean alignment $\cos\theta = g/S$ by color ($g$ trail grade, $S$ terrain grade, both in %); expected blacks closest to the fall line. Supported, not proven, by SE Group's rule to minimize "non-fall-line alignments" (SE Group, 2024, p. 7) combined with the identity $g = S\cos\theta$ (docs/plan/1_objective.md, Section 3).
  6. **Size:** km of trail per 1,000 acres; expected within the comparison resorts' range, 24 to 103 (data/resorts_wikipedia_comparison.csv; Wikipedia contributors, n.d.).
  The plan's "difficulty versus terrain" check (ground steepness by color) follows from the rating rule (A29), so it is reported but not counted as an independent test. The ridge-cell rule is the simplest local-maximum test on the elevation grid; **sensitivity check (if time allows):** report check 1 with ridge cells found by comparing each cell with the cells two steps away instead of one. Details: [docs/notes/constants_research.md](notes/constants_research.md).
- Source (if any): Föhn, P. M. B., and Meister, R. (1983), Distribution of snow drifts on ridge slopes: measurements and theoretical approximations, *Annals of Glaciology* 4, 52–57, https://doi.org/10.3189/S0260305500005231; Arapahoe Basin MDP 2025, p. 18, https://www.fs.usda.gov/media/255839; SE Group 2024, pp. 7, 13 (Giants Ridge, link in A41); Brent Harley and Associates, *Big White Ski Resort Master Plan (Draft), Section 4*, Province of British Columbia, pp. 4-3, 4-9, https://www2.gov.bc.ca/assets/gov/farming-natural-resources-and-industry/natural-resource-use/all-seasons-resorts/big-white-project-review/big_white_ski_resort_master_plan_draft_section_4.pdf; docs/plan/3_analysis.md §2. **APA references:** Arapahoe Basin Ski Area (2025); Brent Harley and Associates (n.d.); Föhn & Meister (1983); SE Group (2024); Wikipedia contributors (n.d.) (full entries in [References](#references-apa-7th-edition) at the end of this file).
- Used by: docs/plan; models/resort/analysis (planned)
- Added by / date: Claude (Evan's objective-model session) 2026-12-10 as [INCOMPLETE]; completed by Claude (Evan's constants-research session) 2026-12-11; values approved by Evan 2026-12-11 (rounded at his request)

### A63. The Part IV skier-mix check on the final map uses terrain capacity: (1) beginners ski only green, intermediates green and blue, advanced skiers all trails, each group only on trails it can reach from the base and ski back down from without harder terrain (archived A22); colors are effective colors (A60, amended 2026-12-12), so every effective green is already reachable on green and this step only removes greens with no green way back; (2) planning densities of 12, 6 and 4 skiers per acre at one time on green, blue and black (archived A23); (3) the most skiers $N_{\max}$ the terrain holds for a customer mix; (4) the resort accommodates the 50 / 35 / 15 survey mix adequately if its $N_{\max}$ is at least that of a typical 20 / 60 / 20 market (archived A24). The earlier lift check (archived A25) is not used.
- Justification: **Step 3, the formula.** With $C_g$, $C_b$, $C_k$ the skiers the green, blue and black terrain hold at once (area times density; area is trail length times corridor width, A64 to A66), and $f_1$, $f_2$ the shares of beginners and of beginners plus intermediates: $N_{\max} = \min\left(C_g/f_1,\ (C_g + C_b)/f_2,\ C_g + C_b + C_k\right)$. The three conditions are necessary (each group can only use its colors) and sufficient (place beginners on green, then intermediates on the remaining green and blue, then advanced skiers anywhere). For the survey mix $f_1 = 0.50$, $f_2 = 0.85$; for the typical market $f_1 = 0.20$, $f_2 = 0.80$. **Sources for the kept parts:** the ability rule follows the problem's rating system (COMAP, 2017); the densities are the low (planning) end of Aspen's ranges by ability, Table II-3, and the typical market is Aspen's market table, Table IV-4, combined into three groups (Aspen Skiing Company, 2018). **Why step 4 has no threshold:** "adequate" is read as "the survey mix does not reduce how many skiers the resort can hold, compared with a typical market", so no extra constant is needed. **Why the lift check is dropped:** its key assumption (every skier rides lifts equally often) has no source and was labelled unverified, and it was only a supporting check. **Worked example (illustration):** 200 km at exactly 20/40/40 with a 55 m average corridor gives $C_g = C_b = 6{,}523$ and $C_k = 4{,}349$; the survey mix holds 13,046 skiers (beginners bind) and the typical market 16,308 (intermediates bind), so the answer there would be no. **Limits to state:** corridor area overstates trail area (A64), but widths do not depend on color, so the comparison in step 4 is affected much less than the totals; densities from one resort are applied to another; the check counts skiers at one moment, not per day. Which trails each group can reach depends on the branch-trail rule (A60, being handled by a teammate). **Sensitivity check (if time allows):** repeat with the high end of Aspen's density ranges (25, 15, 10, archived A23). Done last, on the final map (docs/plan/3_analysis.md, Section 4).
- Source (if any): docs/PROBLEM.md (Part IV); Aspen Mountain Master Development Plan 2018, Tables II-3 and IV-4, https://www.fs.usda.gov/media/233284 and https://www.fs.usda.gov/media/233288; models/objective_weights/results/SKIER_MIX.md (earlier method). **APA references:** Aspen Skiing Company (2018); COMAP (2017) (full entries in [References](#references-apa-7th-edition) at the end of this file).
- Used by: docs/plan; models/resort/analysis (planned)
- Added by / date: Claude (Evan's objective-model session) 2026-12-10 as [INCOMPLETE], at Evan's request; completed 2026-12-12 by Claude (Evan's blocker-recommendations session), value approved by Evan ("commit", 2026-12-12) after a detailed write-up of each option

## Retired plan assumptions (A31, A39, A67)

Assumptions of the plan's model that a later team decision replaced. Kept word for word with a **[RETIRED]** line, as this file requires.

### A31. [RETIRED] Every trail has the same constant width. A trail's footprint is a strip of that width centred on its guide-point line, and the footprint is used for the no-overlap check and for skiable acreage.
- Retired 2026-12-11 by Claude (Evan's trail-width session), at Evan's request: Evan decided main slopes and branch trails get different widths, and the model outputs center lines with a margin for the trail builders (docs/DECISIONS.md, 2026-12-11). One constant width no longer holds. Replaced by A64.
- Justification: Width is a resort's choice, not set by terrain. Letting each trail choose its width adds a free variable with nothing to limit it (docs/plan/1_objective.md, Sections 2 and 8.2); when the team tried it, the optimizer made trails ever wider. Real-resort data gives no reason to tie width to difficulty or steepness instead (A29; [docs/notes/trail_width.md](notes/trail_width.md)), so width is a fixed value, not optimized (Evan, 2026-12-10, docs/DECISIONS.md). A constant width also removes width from the rating (A29), so difficulty can still vary through steepness. The strip representation is the team's adopted design (Evan, docs/LOG.md 2026-12-08; docs/plan/2_optimization.md, Section 3). Replaces A6 (already retired), A14, A26 (archived). The value is A39 (45 m).
- Source (if any): docs/plan/1_objective.md, Section 2; docs/plan/2_optimization.md, Sections 3 and 10
- Used by: docs/plan; models/resort (planned)
- Added by / date: Claude (Evan's objective-model session) 2026-12-10, recording the team's plan

### A39. [RETIRED] Every run is $w = 45$ m wide (A31), and width is not optimized.
- Retired 2026-12-11 by Claude (Evan's trail-width session), at Evan's request: Evan decided main slopes and branch trails get different widths, and the model outputs center lines with a margin for the trail builders (docs/DECISIONS.md, 2026-12-11). The single 45 m width is replaced by three values still to choose: A65 ($w_{\text{main}}$), A66 ($w_{\text{sec}}$) and A67 ($m$). The 7-resort width data it used stays a candidate source for them.
- Justification: 45 m is the median width of 380 runs at 7 real resorts (roads and cat-tracks removed), with width computed as $w = A/L$ from each trail's slope area $A$ and slope length $L$; the median of the seven resorts' own medians is 46 m, so the choice of summary barely matters. Half the runs are between 31 and 71 m wide (data/trail_width_correlations.csv). The rating doesn't depend on width (A29), so width only affects footprints (no-overlap check) and acreage. **Sensitivity check (planned):** on the final map, give each trail $i$ a width $w_i$ drawn at random from the 380 real run widths, 200 times, and report total trail area $\sum_i w_i L_i$, new overlap, and the ranking; also rerun the full optimization with every trail at 31 m and at 71 m. Task in docs/TASKS.md (Part 3). Full reasoning in [docs/notes/trail_width.md](notes/trail_width.md).
- Source (if any): data/trail_widths_7_resorts.csv (master-plan terrain tables of Aspen Mountain, Loveland, Wolf Creek, Eldora, Mount Sunapee, Arctic Valley, Tahoe Donner); Evan's decision 2026-12-10 (docs/DECISIONS.md)
- Used by: docs/plan; models/resort (planned)
- Added by / date: Claude (Evan's objective-model session) 2026-12-10 as [INCOMPLETE]; completed 2026-12-10 at Evan's request

### A67. [RETIRED] [INCOMPLETE] The margin $m$ (m) on each side of a trail's width, so the corridor is $w + 2m$ wide (A64).
- Retired 2026-12-11 by Claude (Evan's trail-width session): Evan clarified that the margin and the width are the same value, so there is no separate margin. The corridor widths are A65 and A66 under A64.
- Justification: **Incomplete: no value chosen yet.** Controls: how much room the trail builders have to set the final width, and so how far apart trails must be (the no-overlap check uses the corridor). Still open because: Evan's 2026-12-11 decision (A64) set the structure but not the value. Candidate source: none yet. The justification is written when the value is chosen.
- Source (if any): docs/plan/2_optimization.md §10; task in docs/TASKS.md: Part 2 sub-task: margin $m$
- Used by: none until completed (no model code may use it); planned for models/resort
- Added by / date: Claude (Evan's trail-width session) 2026-12-11, at Evan's request

## Archive: earlier models' assumptions (A1 to A28)

These belong to the two earlier models, `models/trail_design/` (A1 to A10, A26 to A28) and `models/objective_weights/` (A11 to A25). They are kept word for word so those models' writeups still make sense. **They don't apply to the plan's model** unless a value is carried over as a new active assumption. Moved here 2026-12-10 at Evan's request.

| Old | Relation to the plan |
|---|---|
| A1 | Earlier model. Candidate for the grid resolution (A37). |
| A2, A3 | The plan's leading boundary option; waits on the boundary decision. |
| A4 | Replaced by A29. Its 50 m window is a candidate for the rating window. |
| A5 | Replaced by A29: the plan bans sharp turns instead of scoring them. |
| A6 | Already retired. Width is now A64 (A31 retired 2026-12-11). |
| A7 | Replaced by A33 (hand-placed platforms). |
| A8 | Was the candidate for the min/max grade; superseded by A41 (completed 2026-12-11). |
| A9 | Replaced by A34. Its drop ranges were superseded by the sourced A55 (2026-12-11). |
| A10 | Replaced by A30. |
| A11 | Earlier model. Candidate for elevation data; its brochure outline is not the plan's favoured boundary. |
| A12 | Replaced by A29. Its window is a candidate for the rating window. |
| A13 | Replaced by A30. Its ±10 tolerance is a candidate. |
| A14 | Replaced by A64 (two widths by trail type; A31 retired 2026-12-11). |
| A15 | Replaced by A32 (hand-placed lifts). |
| A16 | Earlier model only: snow quality is not a term in the plan. |
| A17 | Replaced by A33 (hand-placed base). |
| A18 | Earlier model only: snowfall is not used by the plan. |
| A19 | Earlier model only: the plan rejects bounding weights by real-resort ratios (1_objective.md, Section 5). |
| A20 | Replaced by A36, which adds bounds. |
| A21 | Earlier model only: the plan ranks by averaging category ranks (3_analysis.md, Section 3). |
| A22 to A25 | Earlier model. Candidates for the Part IV redo, after review. |
| A26 | Replaced by A29 and A64 (fixed widths by trail type; A31 retired 2026-12-11). |
| A27 | Replaced by A29 (every trail groomed). |
| A28 | Earlier model only: the plan's no-overlap condition is a penalty with no fixed share. |

<details>
<summary>Show archived entries A1 to A28 (unchanged text)</summary>

### A1. The ground surface is represented by AWS Terrain Tiles resampled to a 15 m grid in local flat (east/north metre) coordinates.
- Justification: Public, free, and about 14 m native resolution here. Over a ~25 km box the flat-earth (equirectangular) error is under 0.1 %. The highest cell, 2,957 m, matches Thurston Peak (2,958 m).
- Source (if any): https://registry.opendata.aws/terrain-tiles/ (USGS 3DEP / NED, SRTM)
- Used by: models/trail_design
- Added by / date: Claude (vigilant-mccarthy session) 2026-12-07

### A2. Trails may use only the main ranch parcel outlined on WasatchPeaksTopoMap.pdf, minus the outparcel; the three small detached parcels are left out.
- Justification: The detached squares are about 17 acres each and isolated, too small to ski. The outparcel is marked as not part of the ranch. The traced area (13,503 acres) and the relief inside it (4,757 ft) match the problem statement (almost 13,000 acres, 4,750 ft drop).
- Source (if any): WasatchPeaksTopoMap.pdf; docs/PROBLEM.md
- Used by: models/trail_design
- Added by / date: Claude (vigilant-mccarthy session) 2026-12-07

### A3. The topographic map is north-up, and its thin red grid lines are Public Land Survey section lines exactly 1 mile apart.
- Justification: Section lines are surveyed 1 mile apart on north-south / east-west lines. The measured spacing is identical in both directions (186 px at 220 dpi), which is consistent with a north-up map at uniform scale. The position fit from stream lines lands within 85 m of the Francis Peak anchor.
- Source (if any): US Public Land Survey System conventions
- Used by: models/trail_design (boundary.py)
- Added by / date: Claude (vigilant-mccarthy session) 2026-12-07

### A4. A trail's slope rating is set by its steepest 50 m stretch (mean grade over the stretch), not its steepest single point.
- Justification: The problem says a trail is rated by its most difficult part. A 50 m window (several DEM cells) keeps single-cell elevation noise from setting the rating.
- Source (if any): docs/PROBLEM.md (note on difficulty)
- Used by: models/trail_design (grading.py)
- Added by / date: Claude (vigilant-mccarthy session) 2026-12-07

### A5. Turns add difficulty only beyond 90 degrees of heading change within 50 m, in proportion to the grade where the turn happens; difficulty D = G_max + 0.5 K_max + 0.5 R.
- Justification: The problem lists sharpest turns and roughness as secondary factors. Gentle curves are normal on every trail, and a hairpin on a flat traverse is easy. The 0.5 weights are a judgement call, not calibrated.
- Source (if any): docs/PROBLEM.md (note on difficulty)
- Used by: models/trail_design (grading.py)
- Added by / date: Claude (vigilant-mccarthy session) 2026-12-07

### A6. [RETIRED] Every trail is 40 m wide and groomed.
- Retired 2026-12-08 by Claude (vigilant-mccarthy session): the human asked that trails not be assumed to share one width and grooming. Replaced by A26 and A27 (width and grooming are per-trail choices that change the rating).
- Justification: Keeps width and grooming out of the rating, so ratings depend on terrain alone. 40 m is used only to measure overlap between trails.
- Source (if any): none (modeling choice)
- Used by: models/trail_design
- Added by / date: Claude (vigilant-mccarthy session) 2026-12-07

### A7. Trails start from a 450 m lattice of points over the upper 65 % (by elevation) of the bounded area.
- Justification: Stands in for lift-top locations without designing a lift network. The spacing gives about 180 start points, enough for trails to cover the mountain.
- Source (if any): none (modeling choice)
- Used by: models/trail_design (trails.py)
- Added by / date: Claude (vigilant-mccarthy session) 2026-12-07

### A8. Skiable ground has a grade between 6 % and 100 %; trails only go downhill.
- Justification: 6 % is the problem's lower bound for a beginner slope; below it skiers must pole. Above 100 % (45 degrees) is treated as a cliff.
- Source (if any): docs/PROBLEM.md (note on difficulty)
- Used by: models/trail_design (trails.py)
- Added by / date: Claude (vigilant-mccarthy session) 2026-12-07

### A9. A design can host the Olympic alpine events if five distinct black trails have vertical drops in these windows: downhill men 800 to 1,100 m, downhill women 450 to 800 m, super-G 400 to 650 m, giant slalom 250 to 450 m, slalom 140 to 220 m.
- Justification: Vertical drop is the main course requirement in the alpine competition rules. Other requirements (course width, gates, finish area) are left out.
- Source (if any): International Ski Federation (FIS), International Ski Competition Rules, alpine course specifications
- Used by: models/trail_design (objective.py)
- Added by / date: Claude (vigilant-mccarthy session) 2026-12-07

### A10. The 20 / 40 / 40 difficulty split is measured as a share of total trail length, not of trail count.
- Justification: The 160 km requirement is also about length, and counting short trails equally with long ones would misstate how much terrain each level gets. Using count instead is a one-line change in objective.py.
- Source (if any): none (interpretation of docs/PROBLEM.md)
- Used by: models/trail_design (objective.py)
- Added by / date: Claude (vigilant-mccarthy session) 2026-12-07

### A11. Terrain is the USGS 3DEP elevation model on a 30 m grid, and the ranch is an approximate outline traced from the sale brochure map.
- Justification: 3DEP is the standard public US elevation data. A 30 m grid is fine enough for trail grades and keeps path-finding fast. No public parcel file was reachable, so the outline is approximate: it encloses about 14,400 acres against the problem's "almost 13,000", so ranch-wide totals are good to about ±15 %. Trails and lifts may run up to 2 cells (60 m) outside the outline.
- Source (if any): USGS 3D Elevation Program via AWS Terrain Tiles (https://registry.opendata.aws/terrain-tiles/); data/wasatch_elevation_30m.csv
- Used by: models/objective_weights
- Added by / date: Claude (Evan's objective-model session), 2026-12-07

### A12. A trail's rating is the grade of its steepest section of 3 grid steps (about 90 to 130 m): 6 to 25 % green, 25 to 40 % blue, over 40 % black. Ground steeper than 100 % (45°) is treated as cliff.
- Justification: The problem says a trail is rated by its most difficult part and gives these grade bands. Averaging over about 100 m keeps single noisy grid cells from setting the rating. The model ignores width, turns, roughness and grooming.
- Source (if any): docs/PROBLEM.md
- Used by: models/objective_weights
- Added by / date: Claude (Evan's objective-model session), 2026-12-07

### A13. The 20 / 40 / 40 split is measured by trail length and counts as met when each share is within 10 percentage points of its target.
- Justification: The problem says "approximately". Measuring by length matches how the comparison spreadsheet reports difficulty (km per colour). This is the same choice as A10 on the trail-design branch.
- Source (if any): docs/PROBLEM.md; data/ski_slope_comparison.csv
- Used by: models/objective_weights
- Added by / date: Claude (Evan's objective-model session), 2026-12-07

### A14. Cut trails are 50 m wide (green), 45 m (blue) and 35 m (black). Skiable acres are trail length times width, with no bowls or glades counted.
- Justification: These are typical widths for groomed North American runs. Trail-only acreage is a lower bound, because real resorts' skiable acres include open bowls and tree skiing.
- Source (if any): estimate
- Used by: models/objective_weights (skiable acres, admissibility, ranking)
- Added by / date: Claude (Evan's objective-model session), 2026-12-07

### A15. Lifts are straight lines with 200 to 900 m of rise, 0.5 to 3.5 km horizontal length and a mean grade up to 80 %. Each costs $5 M plus $4 M per km of slope length.
- Justification: These are rough 2020s figures for detachable chairlifts. Only relative costs matter to the objective. Lift capacity is not modelled.
- Source (if any): estimate
- Used by: models/objective_weights
- Added by / date: Claude (Evan's objective-model session), 2026-12-07

### A16. Snow quality of a cell = 0.6 × (elevation rank within the ranch) + 0.4 × (1 + cos(aspect − 22.5°)) / 2.
- Justification: Higher ground is colder and gets more snowfall from the mountains lifting moist air. North- and north-east-facing slopes get the least sun in the northern hemisphere and keep snow longest. The 0.6 / 0.4 split is a judgement call.
- Source (if any): estimate
- Used by: models/objective_weights
- Added by / date: Claude (Evan's objective-model session), 2026-12-07

### A17. A base area can be at any of the 3 lowest cells with grade ≤ 12 % and elevation ≥ 1,600 m that are at least 2 km apart. The model tries each one and keeps the best.
- Justification: A village needs gentle ground, and below about 1,600 m (5,250 ft) snow is unreliable. Road access, water and parcel limits are not modelled.
- Source (if any): estimate
- Used by: models/objective_weights
- Added by / date: Claude (Evan's objective-model session), 2026-12-07

### A18. Annual snowfall at the ranch is 300 inches.
- Justification: Snowbasin, the neighbouring resort on the same ridge, reports about 325 inches. This is used only in the Wikipedia-based sensitivity ranking.
- Source (if any): Wikipedia, "Comparison of North American ski resorts" (Snowbasin row)
- Used by: models/objective_weights (sensitivity ranking only)
- Added by / date: Claude (Evan's objective-model session), 2026-12-07

### A19. A set of objective weights is admissible only if the design it produces has acres per lift, km of slope per lift and acres per vertical foot inside the 5th to 95th percentile range of the 16 North American resorts in the comparison spreadsheet.
- Justification: Real resorts publish what they built, not how they weighed their priorities, so the data can't set the weights directly. It can rule out weightings that produce a resort unlike any real one.
- Source (if any): data/ski_slope_comparison.csv
- Used by: models/objective_weights
- Added by / date: Claude (Evan's objective-model session), 2026-12-07

### A20. With no other information, every weight vector on the simplex is equally likely (uniform Dirichlet), for both the design objective and the ranking score.
- Justification: This is the least-informative choice. The team can replace it once they decide on priorities.
- Source (if any): standard modelling choice
- Used by: models/objective_weights
- Added by / date: Claude (Evan's objective-model session), 2026-12-07

### A21. Ranking features are min-max scaled over the comparison set. A higher peak elevation, more vertical, more acres, more km and more lifts are better, and a mix closer to 20 / 40 / 40 is better.
- Justification: Lift count stands in for uphill capacity, which isn't published. Peak elevation stands in for snow reliability. The 20 / 40 / 40 target is the client's stated preference.
- Source (if any): data/ski_slope_comparison.csv; docs/PROBLEM.md
- Used by: models/objective_weights
- Added by / date: Claude (Evan's objective-model session), 2026-12-07

### A22. A skier's ability group sets the hardest rating they will ski: beginners ski only green, intermediates green and blue, advanced skiers all trails. No one rides a lift down.
- Justification: This is how the problem's rating system is meant to be read. Green, blue and black tell a skier which trails match their ability (docs/PROBLEM.md, NOTE). Ruling out riding down is a strict reading; resorts allow it at some lifts, which would give beginners slightly more terrain than the model counts.
- Source (if any): docs/PROBLEM.md
- Used by: models/objective_weights/skier_mix.py (Part IV)
- Added by / date: Claude (Evan's objective-model session), 2026-12-08

### A23. Comfortable skier density on a trail, used for planning: green 12, blue 6, black 4 skiers per acre at one time. Sensitivity uses 25, 15 and 10.
- Justification: Aspen Mountain's 2018 Master Development Plan (US Forest Service filing), Table II-3, gives density ranges by ability: beginner 25–35, novice 12–25, low intermediate 8–20, intermediate 6–15, advanced 4–10, expert 2–5 skiers per acre. The plan says to use the low end for planning. Its Table II-1 gradients line up with our classes: novice terrain runs to 25 %, which matches our green band (6–25 %; median hardest section of our green trails is 24 %, so novice, not beginner). Intermediate runs to 45 %, matching our blue (25–40 %). Advanced and expert are over 45 %, matching our black (over 40 %; median hardest section 51 %). So each class takes the low end of the matching range. The high-end sensitivity (25/15/10) roughly doubles absolute capacity but leaves the conclusion unchanged (results/SKIER_MIX.md).
- Source (if any): Aspen Skiing Company, *Aspen Mountain Master Development Plan*, January 2018, Tables II-1 and II-3, https://www.fs.usda.gov/media/233284
- Used by: models/objective_weights/skier_mix.py (Part IV)
- Added by / date: Claude (Evan's objective-model session), 2026-12-08

### A24. A typical North American destination-resort market is 20 % beginner, 60 % intermediate and 20 % advanced. This is only the comparison case for Part IV.
- Justification: Aspen Mountain's 2018 Master Development Plan, Table IV-4 ("Relevant Skier/Rider Market"), gives beginner 5 %, novice 15 %, low intermediate 25 %, intermediate 35 %, advanced 15 %, expert 5 %. Combining them into our three groups gives 20 / 60 / 20. It is one resort's market, used only to show how much capacity the survey mix costs against a mix the trail split was built for.
- Source (if any): https://www.fs.usda.gov/media/233288
- Used by: models/objective_weights/skier_mix.py (Part IV)
- Added by / date: Claude (Evan's objective-model session), 2026-12-08

### A25. **Unverified:** for the lift check, every skier rides lifts about equally often, so each group's share of lift rides equals its share of customers.
- Justification: No source in the repo gives ride frequency by ability. Beginners probably ride less (slower descents, more breaks), so this overstates their lift demand. Sensitivity: if beginners ride half as often as others, their share of rides drops from 50 % to about 33 %, which is still 2.5 times their share of usable lifts (2 of 15). The lift result is a supporting check; the main Part IV answer rests on terrain capacity (A23).
- Source (if any): none (unverified)
- Used by: models/objective_weights/skier_mix.py (Part IV, lift check only)
- Added by / date: Claude (Evan's objective-model session), 2026-12-08

### A26. Trail width is a per-trail design choice of 20, 40 or 60 m, and it shifts the difficulty score by 0.10 × (40 − W) / 40 (+0.05 at 20 m, 0 at 40 m, −0.05 at 60 m).
- Justification: The problem statement lists trail width as a rating factor, and the width a trail is cut to is decided by the resort, so the model lets the optimiser choose it. A narrower trail leaves less room to turn and control speed, so it should rate harder; that sets the sign. The three widths and the size of the shift (at most half the 0.10 gap between the 0.25 and 0.40 thresholds) are **unverified**: no source was found that converts width into a slope-equivalent difficulty. Sensitivity: models/trail_design/results/SENSITIVITY.md reruns with the coefficient at 0 and doubled (0.20).
- Source (if any): docs/PROBLEM.md (note on difficulty)
- Used by: models/trail_design (grading.py, trails.py)
- Added by / date: Claude (vigilant-mccarthy session) 2026-12-08

### A27. Grooming is a per-trail design choice; an ungroomed trail's difficulty score is 0.05 higher than the same trail groomed.
- Justification: The problem statement lists "whether the resort regularly grooms the trail" as a rating factor, and grooming is the resort's decision. Ungroomed snow keeps moguls and crust, which makes a trail harder, so the sign is clear. The size, 0.05, is **unverified**. Sensitivity: models/trail_design/results/SENSITIVITY.md reruns with 0 and 0.10.
- Source (if any): docs/PROBLEM.md (note on difficulty)
- Used by: models/trail_design (grading.py)
- Added by / date: Claude (vigilant-mccarthy session) 2026-12-08

### A28. In a valid design, no trail shares more than 35 % of its footprint (a strip as wide as the trail) with other trails of the design.
- Justification: Trails must merge and cross, so some sharing must be allowed, and without a limit the optimiser would stack trails on the same ground to raise the trail count. The rule is order-independent, so every valid design can be reached by the search, and the versions of one centreline (A26, A27) can never appear together. The 35 % value is **unverified**. Sensitivity: models/trail_design/results/SENSITIVITY.md reruns at 20 % and 50 %.
- Source (if any): none (modeling choice)
- Used by: models/trail_design (search.py, optimize.py)
- Added by / date: Claude (vigilant-mccarthy session) 2026-12-08

</details>

## References (APA 7th edition)

Every outside source cited by an active or completed entry above, in APA 7th edition, alphabetical. The entries that use each source are in brackets. Corporate authors are used where a report names no person. Added 2026-12-12 at Evan's request; archived entries (A1 to A28) keep their original citations and are not covered. Two details still need a human check against the PDF covers, marked *Check*.

Anchorage Ski Club. (2023). *Arctic Valley master plan 2023* [Prepared by Huddle AK, SE Group, Interior Trails, & McKinley Research Group]. https://arcticvalley.org/wp/wp-content/uploads/2024/11/231009-Arctic-Valley-Master-Plan-Final.pdf [A29, A41, A44, A64, A65, A66]

Arapahoe Basin Ski Area. (2025). *Arapahoe Basin Ski Area master development plan* [Prepared by SE Group]. USDA Forest Service, White River National Forest. https://www.fs.usda.gov/media/255839 [A40, A41, A48, A53, A60, A62]

Aspen Skiing Company. (2018). *Aspen Mountain master development plan 2018*. USDA Forest Service. https://www.fs.usda.gov/media/233276 (Tables II-3 and IV-4 are in the parts at https://www.fs.usda.gov/media/233284 and https://www.fs.usda.gov/media/233288) [A29, A32, A41, A44, A60, A63, A64, A65, A66] *Check: the cover names no author; Aspen Skiing Company holds the Aspen Mountain permit.*

Brent Harley and Associates. (n.d.). *Big White Ski Resort master plan (draft), Section 4: Ski resort master plan*. Province of British Columbia, Mountain Resorts Branch. https://www2.gov.bc.ca/assets/gov/farming-natural-resources-and-industry/natural-resource-use/all-seasons-resorts/big-white-project-review/big_white_ski_resort_master_plan_draft_section_4.pdf [A62]

Cochran, W. G. (1954). Some methods for strengthening the common χ² tests. *Biometrics, 10*(4), 417–451. https://doi.org/10.2307/3001616 [A46]

COMAP. (2017). *HiMCM 2017 problems: Problem B, Ski slope*. https://www.contest.comap.com/highschool/contests/himcm/2017problems.html (copied verbatim in docs/PROBLEM.md; provided data in data/ski_slope_comparison.csv) [A29, A30, A34, A41, A42, A47, A60, A63]

Dormann, C. F., Elith, J., Bacher, S., Buchmann, C., Carl, G., Carré, G., García Marquéz, J. R., Gruber, B., Lafourcade, B., Leitão, P. J., Münkemüller, T., McClean, C., Osborne, P. E., Reineking, B., Schröder, B., Skidmore, A. K., Zurell, D., & Lautenbach, S. (2013). Collinearity: A review of methods to deal with it and a simulation study evaluating their performance. *Ecography, 36*(1), 27–46. https://doi.org/10.1111/j.1600-0587.2012.07348.x [A50]

Ecosign Resort Planners. (2018). *Tahoe Donner phase 1–4 technical assessment and resort concept*. https://www.tahoedonner.com/wp-content/uploads/2018/05/Ecosign-Report-for-Tahoe-Donner-2018-04-24.pdf [A29, A41, A44, A64, A65, A66]

Eldora Mountain Resort. (2011). *2011 master plan* [Prepared by SE Group]. https://files.skimap.org/k32v057cdjnm54pq97a24gzr15a4.pdf [A29, A32, A41, A44, A64, A65, A66]

Föhn, P. M. B., & Meister, R. (1983). Distribution of snow drifts on ridge slopes: Measurements and theoretical approximations. *Annals of Glaciology, 4*, 52–57. https://doi.org/10.3189/S0260305500005231 [A62]

International Ski and Snowboard Federation. (2026). *The international ski and snowboard competition rules (ICR), Book IV: Joint regulations for alpine skiing* (November 2026 ed.). https://assets.fis-ski.com/f/252177/x/aaa441df78/icr-17-11-2026.pdf [A34, A55]

Loveland Ski Area. (2013). *Loveland Ski Area 2013 master plan*. https://skiloveland.com/wp-content/uploads/2015/07/Loveland-Ski-Area-2013-Master-Plan.pdf [A29, A32, A41, A44, A64, A65, A66]

Mount Sunapee Resort. (2020). *Five-year master development plan (2020–2025)*. https://www.nhstateparks.org/getmedia/329167c7-9ae7-444e-80ae-922a997b2a74/Mount-Sunapee_2020-2025-Master-Development-Plan_FINALpg1-55_1.pdf [A29, A32, A41, A44, A64, A65, A66] *Check: the cover's author line did not come through in the text.*

National Geodetic Survey. (n.d.). *New datums*. National Oceanic and Atmospheric Administration. Retrieved December 11, 2026, from https://geodesy.noaa.gov/datums/newdatums/index.shtml [A69]

New York State Department of Environmental Conservation & Adirondack Park Agency. (2018). *Management guidance: Cross country ski trail design, construction and maintenance on Forest Preserve lands in the Adirondack Park* [Draft]. https://apa.ny.gov/meeting/2018/12/StateLand/SkiTrailDraftGuidance.pdf [A43]

SE Group. (2024). *Giants Ridge mountain operations assessment*. Minnesota Iron Range Resources and Rehabilitation. https://mn.gov/irrrb/assets/2024%20Giants%20Ridge%20Mountain%20Operations%20Assessment%20FINAL_tcm1047-767841.pdf [A41, A48, A62]

U.S. Department of Agriculture, Forest Service. (2018). *Environmental assessment: Alta master development plan improvement projects*. Uinta-Wasatch-Cache National Forest, Salt Lake Ranger District. https://files.skimap.org/ak1tmtvddn0la5juasuq2cm9vlyi.pdf [A53]

U.S. Geological Survey. (2024). *USGS 1/3 arc second n42w112 20240130* [Data set]. https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/13/TIFF/historical/n42w112/USGS_13_n42w112_20240130.tif [A68]

U.S. Geological Survey. (2026). *USGS 1/3 arc second n41w112 20260519* [Data set]. https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/13/TIFF/historical/n41w112/USGS_13_n41w112_20260519.tif [A68]

Wikipedia contributors. (n.d.). Comparison of North American ski resorts. In *Wikipedia*. Retrieved November 30, 2026, from https://en.wikipedia.org/wiki/Comparison_of_North_American_ski_resorts [A47, A62]

Wolf Creek Ski Area. (2012). *Wolf Creek Ski Area master development plan: Appendices*. USDA Forest Service, Rio Grande National Forest. https://www.fs.usda.gov/sites/nfs/files/legacy-media/riogrande/WCSA%20MDP%20Appendices.pdf [A29, A32, A41, A44, A64, A65, A66]
