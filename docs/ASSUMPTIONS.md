# Modeling assumptions

The assumptions of the team's model (`models/resort/`, planned in [`docs/plan/`](plan/README.md)). Rules for this file (see also "Standards for modeling work" in `CLAUDE.md`):

- **Numbers are permanent.** Never reuse a number. Change an entry in place under its number and log the change in `docs/LOG.md`.
- **Every entry needs a real reason:** a cited source, data, a derivation, or a check. If it has none, label it **unverified** and give a sensitivity check.
- **[INCOMPLETE]** means no value is chosen yet; no model code may use it. Each has a task in [`docs/TASKS.md`](TASKS.md).
- **Outside sources** are cited as (Author, year, page) and listed in APA style under [References](#references-apa-7th-edition).

Entry format:

```
### A<n>. <short title>
**Rule:** <the assumption, precise enough to test>
**Why:**
- <one reason per bullet>
**Source:** <files, documents, APA citations>
**Used by:** <documents or code>
**Added:** <who, when, approval>
```

## Where each assumption lives

Only categories 1 and 2 are kept in full in this file. The rules and settings in categories 3 to 6 are part of how the model works, so their full entries moved into the plan on 2026-12-12 (Evan); they keep their numbers, and each plan document has its own APA references.

**In this file:**
- **1. Data and the property:** A37 elevation data, A38 ranch boundary, A68 topo map georeference, A69 one datum.
- **2. Modeling choices:** A29 own color, A30 mix by length, A32 lifts, A33 platforms, A34 Olympics, A35 quality as variety (**unverified**), A36 weightings, A48 Q5 consistency, A52 layout (**[INCOMPLETE]**, deferred), A60 effective color, A64 corridors.

**Exploratory analyses and phase 1** (in this file, not used by the plan's trail model): A70 minimum width of developed land, A71 nothing below the main base (models/development_area); A72 number of lifts and split, A73 lift length and rise, A74 ways down and candidate terminals, A75 transition height (replaced by A78), A76 traverses and switchbacks, A77 connected network, A78 mountain zone (models/layout, phase 1). All **unverified** except A77, which states a requirement.

**In the plan** (full entries, values and references there):
- **3. Pass/fail rules,** [Part 1, §2.1](plan/1_objective.md#21-rules-for-a-valid-map): A40 grade window, A41 grade limits, A42 mix tolerance, A43 turn radius, A44 minimum length, A53 keep-out radius (**unverified**), A55 Olympic drops, A65 and A66 corridor widths.
- **4. Objective and weights,** [Part 1, §5.1](plan/1_objective.md#51-constants-of-the-quality-terms-and-weights): A45 run-out, A46 length bins, A47 trail-count trapezoid, A49 scaling (**[INCOMPLETE]**), A51 weight bounds (**[INCOMPLETE]**, deferred).
- **5. Algorithm,** [Part 2, §10.1](plan/2_optimization.md#101-algorithm-settings): A54 sampling distance, A56 annealing, A57 starting maps, A58 moves, A59 hill-climb (all **[INCOMPLETE]**).
- **6. Analysis,** [Part 3, §5](plan/3_analysis.md#5-analysis-settings): A50 redundancy threshold, A61 ranking criteria (**[INCOMPLETE]**, deferred), A62 conventional-wisdom checks, A63 Problem Part 4 method.

**Deleted 2026-12-12 (Evan):** the earlier models' assumptions A1 to A28 and the retired plan assumptions A31, A39 and A67. Their numbers are not reused. Their full text is in git history: see `docs/ASSUMPTIONS.md` at commit `6b3d300`. The two earlier models (`models/trail_design/`, `models/objective_weights/`) still cite A1 to A28.

## 1. Data and the property

**Single sources of truth (Evan, 2026-12-12):** the model uses exactly two data files for the ground and the property, `data/elevation_10m_grid.csv` (A37) and `data/ranch_boundary_geopdf.csv` (A38). No other elevation or boundary data may be used.

### A37. Elevation data
**Rule:** The model's only elevation data is `data/elevation_10m_grid.csv` (USGS 3DEP 1/3 arc-second), used on its native grid without resampling. Elevation between cell centres comes from bilinear interpolation. Horizontal distances come from latitude and longitude by the formula below.

**Why:**
- **What it controls:** every grade, rating, length and footprint in the model.
- **Why this file:** it is the standard public US elevation model (U.S. Geological Survey, 2024, 2026), taken straight from USGS as two dated tiles that never change, so it can be rebuilt exactly (data/README.md). Its fit to the provided topo map is A68. The ranch's drop on it is 4,724 ft, against the problem's "4750 foot drop" (docs/notes/elevation_data.md, check 3).
- **Contents:** 1,786 rows by 1,303 columns; elevation in metres (NAVD88) at cell centres; about 40.98° to 41.15° N and 111.876° to 111.755° W (all parcels plus 1 km).
- **Why no resampling:** a resampled copy would differ slightly from the source. The native grid keeps one source and loses nothing.
- **Distances:** cells are $1/3$ arc-second apart, which is not square on the ground. With latitude $\varphi$ and longitude $\lambda$ in radians, mean latitude $\bar\varphi$ and $R = 6{,}371{,}000$ m, the east, north and straight-line distances (m) between two points are
  $$\Delta x = R\cos\bar\varphi\,\Delta\lambda, \qquad \Delta y = R\,\Delta\varphi, \qquad d = \sqrt{\Delta x^2 + \Delta y^2}.$$
- **Check of the formula:** one cell is $\Delta y = 6{,}371{,}000 \times (1/3 \times \pi/648{,}000) = 10.3$ m north-south and $\Delta x = 10.3 \times \cos 41.06^\circ = 7.8$ m east-west, the spacing in data/README.md. Using a sphere instead of the WGS 84 ellipsoid changes distances by under 0.3 %, so a 40 % grade reads at most about 40.1 %.
- **Why bilinear interpolation:** trail points don't fall on cell centres. Taking the nearest cell could shift a point's elevation by up to half a cell times the grade, about $0.8 \times 5 = 4$ m on the steepest allowed ground (A41), a 4-point error over the 100 m grade window (A40). Interpolating between the four surrounding cell centres removes that jump and adds no data of its own.
- **Worked example:** two points $0.0009^\circ$ apart in latitude and $0.0005^\circ$ in longitude at $41.06^\circ$ N are $\Delta y = 100.1$ m and $\Delta x = 41.9$ m apart, so $d = 108.5$ m. If their elevations differ by 43.4 m, the mean grade is $43.4/108.5 = 40\,\%$ (black, A29).
- **Limits:** bare-earth data, with no trees, rocks or buildings (docs/notes/elevation_data.md). Older grids in `data/` (`wasatch_elevation_30m.csv` and the earlier models' tiles) are not used.

**Source:** data/elevation_10m_grid.csv and data/README.md (made by data/scripts/elevation_10m.py); docs/notes/elevation_data.md, checks 1 to 3. U.S. Geological Survey (2024, 2026); COMAP (2017).
**Used by:** models/resort (planned): every grade, length and rating.
**Added:** Claude, 2026-12-10, as [INCOMPLETE]; completed 2026-12-12 after Evan chose the file as the single source of truth ("can we treat those two documents as our single two sources of truth"). The file was made 2026-12-11 by Claude (setup session).

### A38. Ranch boundary
**Rule:** The model's only ranch boundary is `data/ranch_boundary_geopdf.csv`. The property is the union of its three main shapes (`main_south_and_centre`, `main_northwest_block`, `main_north_strip`) minus the `outparcel`: 12,939 acres. The three detached parcels are left out. A point is on the property when it is inside at least one main shape and not inside the outparcel.

**Why:**
- **What it controls:** where guide points, trails and lift ends may go (the "inside the property" condition, docs/plan/1_objective.md, Section 2).
- **Why this file:** it is the outline exactly as drawn in the vector layer of the provided `WasatchPeaksTopoMap.pdf`, converted with the map's own georeference (A68). Nothing is traced or fitted by hand.
- **Check against the problem:** 12,939 acres matches "almost 13,000 acre ranch", and the drop is 4,724 ft against "a 4750 foot drop" (COMAP, 2017; docs/notes/elevation_data.md, check 3).
- **Why the three main shapes count together:** they are drawn separately but sit about 14 m and 70 m apart (about one line width), and only together do they give the stated acreage.
- **Why the detached parcels are left out:** they total 110 acres (under 1 %) and are separate from the main ranch, so a trail or lift there could not connect to the resort without leaving the property. Adding them later changes only which shapes count.
- **Why the outparcel is removed:** the map marks it as not part of the ranch.
- **Worked example:** the earlier traced outline (`data/bounded_area_outline.csv`) covers 13,503 acres, and 637 acres of it lie outside this outline, mostly the 82 m width of the map's red line (check 5). Trails placed with it could leave the property.
- **Datum:** the outline is in WGS 84 and the elevation grid in NAD83; see A69.

**Source:** data/ranch_boundary_geopdf.csv and data/README.md; WasatchPeaksTopoMap.pdf; docs/notes/elevation_data.md, checks 3 and 5. COMAP (2017).
**Used by:** models/resort (planned): the "inside the property" condition.
**Added:** Claude, 2026-12-10, as [INCOMPLETE]; completed 2026-12-12 after Evan chose the file as the single source of truth. Leaving out the detached parcels was Claude's recommendation, not addressed by Evan; it can be revisited.

### A68. Topo map georeference
**Rule:** The topo map's embedded georeference (it is a GeoPDF) places it correctly on the ground. A page position converts to latitude/longitude by linear interpolation in Web Mercator between the page corners the PDF lists.

**Why:**
- The georeference is written into `WasatchPeaksTopoMap.pdf` itself (page `/VP` → `/Measure`, by Esri ArcMap), so it isn't fitted by us.
- **Contour test:** against the independent USGS 10 m data (U.S. Geological Survey, 2024, 2026), the map's 50 m contours fit best at a shift of 0 m east and 0 m north, out of every shift up to ±300 m in 10 m steps. Each quarter of the map agrees within 10 m.
- **Spot heights:** the three clearly legible ones agree within 2.1 m.

**Source:** [docs/notes/elevation_data.md](notes/elevation_data.md), checks 1 and 2; data/elevation_10m_checks.csv. U.S. Geological Survey (2024, 2026).
**Used by:** data/scripts/elevation_10m.py (makes the A38 boundary file); models/resort (planned), through A37 and A38.
**Added:** Claude (setup session), 2026-12-11, at the human's request.

### A69. One datum
**Rule:** The map's coordinates (WGS 84) and the elevation data's (NAD83) are treated as the same datum.

**Why:**
- **Main reason, the contour test (A68):** if the datum difference mattered, the map would fit the elevation data best at some shift. It fits best at 0 m east, 0 m north, within the 5 to 10 m steps searched.
- **Supporting context:** NOAA's National Geodetic Survey states that "NAD 83 is misaligned to the earth's center by about 2.2 meters", and by "two to four meters (depending on the frame)" (National Geodetic Survey, n.d.), while WGS 84 is Earth-centred. That is less than half of one elevation cell (7.8 × 10.3 m) and under a third of one pixel of the scanned map (about 13 m).
- **Limit:** the NGS statement bounds NAD 83's offset from the Earth's centre, not the NAD 83 to WGS 84 difference directly; no NGS page read on 2026-12-11 gives that number.

**Source:** [docs/notes/elevation_data.md](notes/elevation_data.md), check 1; data/elevation_10m_contour_shift_search.csv. National Geodetic Survey (n.d.).
**Used by:** data/scripts/elevation_10m.py; models/resort (planned), through A37 and A38.
**Added:** Claude (setup session), 2026-12-11; main reason restated 2026-12-12.

## 2. Modeling choices

How the model reads and simplifies the problem.

### A29. Own color from the steepest section
**Rule:** A trail's own color $c(t)$ is set only by the grade of its steepest section, using the problem's bands: green 6 to 25 %, blue 25 to 40 %, black 40 % and over. Width, grooming, turns and roughness don't change it. The mix and the problem Part 4 check use the effective color $c^*(t)$ of A60, which can be harder.

**Why:**
- The problem says gradient is "the primary consideration" and that "a trail will be rated by its most difficult part" (COMAP, 2017).
- The other factors the problem lists are held fixed or ruled out, so they can't change a rating: width is not modeled (A64, with the evidence that narrower runs are not rated harder), every trail is groomed, sharp turns are banned (A43), and roughness can't be resolved by the elevation grid.
- So difficulty is controlled by one measurable quantity instead of free design variables with nothing to limit them (docs/plan/1_objective.md, Section 2).
- **Sensitivity check (if time allows):** the bands are a "rule of thumb" in the problem, so shift the band edges by ±5 percentage points and report how the mix and the final map change.

**Source:** docs/PROBLEM.md; docs/plan/1_objective.md, Section 2 (team, 2026-12-09). COMAP (2017).
**Used by:** docs/plan; models/resort/objective (planned). Grade window: A40; grade limits: A41.
**Added:** Claude, 2026-12-10, recording the team's plan; amended 2026-12-12 for A60.

### A30. Mix measured by length
**Rule:** The 20 / 40 / 40 mix is each color's share of total trail length, not of trail count, using each trail's effective color $c^*$ (A60).

**Why:**
- The mix requirement sits next to "at least 160 km of slopes", which is a length (COMAP, 2017).
- The comparison spreadsheet the problem provides reports each resort's mix as km of green, blue and black (data/ski_slope_comparison.csv, `green_km`, `blue_km`, `black_km`), so this is how the problem's own data measures it.
- Counting trails would let many short trails of one color meet the mix while most of the length is another color.

**Source:** docs/PROBLEM.md; docs/plan/1_objective.md, Section 4 (Q1). COMAP (2017).
**Used by:** Q1 and the mix tolerance (A42); models/resort/objective (planned).
**Added:** Claude, 2026-12-10, recording the team's plan; data reason added and amended for A60, 2026-12-12.

### A32. Lifts
**Rule:** Lifts are straight lines placed by hand from a lift bottom (or the base) to a platform. They are not optimized and don't cross each other. Trails may pass under lift lines but stay out of a keep-out zone around each bottom station (A53), except trails meant to end there.

**Why:**
- **By hand:** takes lift design out of the optimization, which keeps the search small (docs/plan/2_optimization.md, Section 2.2). Crossing is checked once, by hand.
- **Straight:** a chairlift's haul rope runs straight between its terminals; a bend needs an extra angle station, which is uncommon. Two master plans list every lift as one span with one slope length and one rise (Loveland Ski Area, 2013, Table 4-1, p. IV-3; Wolf Creek Ski Area, 2012, Table D-1, p. 23, and Table E-1, pp. 49–50).
- **No crossing:** crossing lift lines would each need clearance for the other's chairs, cable and towers; forbidding it keeps that out of the model.
- **Trails under lifts:** the cable is high above the ground, and only stations and towers occupy ground. Four of seven master plans list official runs named for the lift line they follow: Aspen Mountain ("Lift 1A Liftline"), Wolf Creek ("D Boyce Lift Line"), Eldora ("Liftline", "Challenge Liftline") and Mount Sunapee ("Liftline") (Aspen Skiing Company, 2018; Eldora Mountain Resort, 2011; Mount Sunapee Resort, 2020; Wolf Creek Ski Area, 2012).

**Source:** docs/plan/2_optimization.md, Section 2.2; data/trail_widths_7_resorts.csv (run names). APA entries listed above.
**Used by:** docs/plan; models/resort/optimization (planned). Layout: A52.
**Added:** Claude, 2026-12-10, recording the team's plan; trails-under-lifts source 2026-12-11 (approved by Evan); straight and no-crossing reasons 2026-12-12.

### A33. Platforms, base and lift bottoms
**Rule:** Platforms (lift tops), the base and lift bottoms are placed by hand using a stated rule (A52), and at least one platform is high enough for an Olympic downhill course. Every main slope starts at a platform.

**Why:**
- Fixed start and end points make the maps from different runs comparable, which the medoid step needs (docs/plan/2_optimization.md, Sections 2.1 and 8).
- The placement is a choice, so the plan requires a stated rule and a **sensitivity check (if time allows):** rerun with a second platform layout and report how much the results change.

**Source:** docs/plan/2_optimization.md, Section 2.1. No outside source (an argument from the model's own rules).
**Used by:** docs/plan; models/resort/optimization (planned).
**Added:** Claude, 2026-12-10, recording the team's plan.

### A34. Olympics means alpine courses
**Rule:** "Could host the Olympics" means alpine events only. It is checked by having one course per alpine event whose vertical drop fits that event's FIS range (A55). Courses are fall-line routes from the platforms, chosen automatically before the optimization and then locked.

**Why:**
- The problem says the resort "could perhaps host the Winter Olympics" (COMAP, 2017), so making it pass/fail is the team's interpretation; the paper should say so.
- **Alpine only:** the problem asks the team to "identify potential ski slopes and trails", and the alpine events (downhill, super-G, giant slalom, slalom, combined) are the Olympic events raced on such slopes (International Ski and Snowboard Federation [FIS], 2026, arts. 701, 801, 901, 1001, 1101). Jumping, cross-country, biathlon and the freestyle and snowboard park events use purpose-built venues that are not part of a slope design.
- **Chosen first, then locked:** avoids a search that gets stuck or bends a course to make room for other trails (docs/plan/2_optimization.md, Section 4).
- The property's 4,750 ft drop is well above a downhill course's drop, so the condition should be easy to meet.

**Source:** docs/PROBLEM.md; docs/plan/2_optimization.md, Section 4. COMAP (2017); International Ski and Snowboard Federation (2026).
**Used by:** docs/plan; models/resort/optimization (planned).
**Added:** Claude, 2026-12-10, recording the team's plan (scope decision, team 2026-12-09); alpine-only reason added 2026-12-12.

### A35. Quality means variety
**Rule:** A valid map's quality is measured as variety: more variety in difficulty, slope length, number of trails and location is better, plus one term for how consistently each trail matches its color (A48).

**Why:**
- The problem gives no definition of a "top" resort beyond its listed requirements. The team's position is that a more varied resort appeals to more kinds of skiers (docs/plan/1_objective.md, Section 1, team 2026-12-09).
- This is a value judgement that data can't confirm, so it is **unverified**.
- **Check:** its effect is tested through the weights (A36). The final map is checked across many weightings of the five terms, and the paper reports how much it changes.

**Source:** docs/plan/1_objective.md, Sections 1 and 3. No outside source.
**Used by:** docs/plan; models/resort/objective (planned).
**Added:** Claude, 2026-12-10, recording the team's plan.

### A36. Weightings equally likely
**Rule:** Every weighting of the quality terms within the bounds (A51) is equally likely: weights are drawn uniformly from the simplex (Dirichlet(1, ..., 1)), and draws outside the bounds are discarded.

**Why:**
- Nothing in the problem or the data ranks one acceptable weighting above another. The uniform distribution adds no preference; any other shape would need a reason the team doesn't have.
- Bounding weights by real-resort data was rejected, because lifts are hand-placed and Q2, Q4 and Q5 can't be measured for real resorts (docs/plan/1_objective.md, Section 5).
- **Check:** with five terms and bounds of 0.05 to 0.40, about 19 % of draws fall inside (one million draws, 2026-12-10), so rejection sampling is cheap.

**Source:** docs/plan/1_objective.md, Section 5. No outside source.
**Used by:** docs/plan; models/resort/objective (planned).
**Added:** Claude, 2026-12-10, recording the team's plan.

### A48. Q5 measures trail consistency
**Rule:** Q5 (trail consistency) measures a stated ski-area design principle: each run should have a fairly consistent grade that matches its rating.

**Why:**
- SE Group's run-design criteria state that "each run must have a relatively consistent grade corresponding with the identified ability level" (SE Group, 2024, p. 7).
- The Arapahoe Basin plan rates a run by its sustained gradient: short steeper pitches don't change the rating, a sustained steeper pitch can (Arapahoe Basin Ski Area, 2025, p. 14).
- The principle is sourced; Q5's share-in-band formula is the team's own measure of it (docs/plan/1_objective.md, Section 4). Its effect is tested by the drop-one test (Section 6). Not unverified.

**Source:** [docs/notes/constants_research.md](notes/constants_research.md). SE Group (2024); Arapahoe Basin Ski Area (2025).
**Used by:** docs/plan; models/resort (planned).
**Added:** Claude, 2026-12-10, as [INCOMPLETE]; completed 2026-12-11, approved by Evan.

### A52. [INCOMPLETE] Platform and lift layout
**Rule:** Not chosen yet. It covers the rule for placing platforms, the base and lift bottoms, the layout it gives, the lift layout, and a second layout for the sensitivity check (if time allows) (A32, A33).

**What it controls:** where every main slope starts and ends, and where lifts run. Open because it is for the humans; deferred by Evan (2026-12-12). Task: docs/TASKS.md, "Place the platforms, base and lifts".
**Used by:** none until completed (no model code may use it).
**Added:** Claude, 2026-12-10, at Evan's request.

### A60. Beginner access: effective color
**Rule:** A trail's **effective color** is the harder of its own color (A29) and the hardest color a skier must ski on the easiest route to it from the base. The mix, the per-color counts and the problem Part 4 check use effective colors. Branches may be easier than the trail they leave.

**Definitions:**
- Colors are ordered $c = 1, 2, 3$ for green, blue, black; $c(t)$ is trail $t$'s own color (A29).
- Lifts carry skiers up and need no ski ability.
- A route to $t$ is a sequence of lift rides and trails from the base to the point where $t$ starts; $\Pi(t)$ is the set of such routes.
- The **access color** and the **effective color** are
  $$a(t) = \min_{\pi \in \Pi(t)} \ \max\Big(\{0\} \cup \{\, c(u) : u \in \pi \,\}\Big), \qquad c^*(t) = \max\big(c(t),\ a(t)\big).$$
- So $a(t)$ is the hardest color on the *easiest* way there (0 if only lifts are needed). It is a "minimax path" on the lift-and-trail network, found with a version of Dijkstra's algorithm in which a route's cost is its largest color.

**Where each color is used:**
- $c^*$ (who can ski it): Q1 and the mix tolerance (A30, A42), per-color Q2 (A46), problem Part 4 (A63).
- $c$ (the slope itself): grade limits (A41), Q5 (A48), Olympic courses (A34, A55). Maps report both.

**Why:**
- **The problem:** branch trails start partway down another trail (docs/plan/2_optimization.md, Section 2.3), so a green branch off a black slope is green ground only a black-level skier can reach. The earlier design had only 6 of 41 km of green beginner-reachable (models/objective_weights/results/SKIER_MIX.md).
- **Reasoning:** the mix exists so each ability group has its share of terrain, and a beginner skis only green (COMAP, 2017; the ability rule of A63). A green reachable only over black serves no beginner, so counting it at its access color keeps the mix honest. No extra constant, condition or weight is needed.
- **What it departs from:** resorts rate a run by its own gradient (Arapahoe Basin Ski Area, 2025, p. 14), and the problem rates a trail "by its most difficult part" (COMAP, 2017). That rule still sets $c(t)$ and the color signed on the map; $c^*(t)$ is the team's reading of what the mix should count, and the paper should say so.

**Worked example 1 (a small network):** a lift runs from the base to platform $P$. From $P$, green main slope $G_1$ and black main slope $K_1$ run to the base; green branch $G_2$ leaves $K_1$ 600 m below $P$; blue branch $U$ leaves $G_1$.
- $a(G_1) = a(K_1) = 0$, so $c^*(G_1)$ = green and $c^*(K_1)$ = black.
- $a(U) = 1$ (via $G_1$), so $c^*(U) = \max(2, 1)$ = blue.
- $a(G_2) = 3$ (via $K_1$), so $c^*(G_2) = \max(1, 3)$ = **black**.

**Worked example 2 (effect on Q1):** own-color totals 40 / 80 / 80 km. If 10 km of green is reachable only over blue (6 km) or black (4 km), the effective totals are 30 / 86 / 84 km, shares $m = (0.15, 0.43, 0.42)$, so $D = \tfrac12(0.05 + 0.03 + 0.02) = 0.05$ and $Q_1 = 1 - 0.05/0.05 = 0$ with $\delta = 0.05$ (A42). The map is at the edge of failing the mix, so the search is pushed to put greens where beginners can reach them.

**Rejected alternatives:**
- **Strict branch rule:** a branch may not be easier than the trail it leaves, and no trail may end on a harder one. It forbids every green branch off blue or black; in the earlier design that would have removed about 35 of 41 km of green, making the map too difficult (Evan, 2026-12-12).
- **Own colors plus a reach check:** keep $c(t)$ and require at least $\rho_{\min} = 0.5$ of green length reachable on lifts and green alone. The mix would still count unreachable greens as beginner terrain, and it needs an extra constant.

**Limits:**
- A route's trails count at their whole-trail color even if the skier leaves above the steepest section, so $a(t)$ can be one color too hard (conservative).
- Only the way *to* a trail is checked, not the way back down; A63 still requires a way back.
- Relabeling only makes trails harder, so it can only lower the green share.
- **Sensitivity check (if time allows):** report the final map's mix under both $c$ and $c^*$.

**Source:** docs/PROBLEM.md; models/objective_weights/results/SKIER_MIX.md; docs/plan/2_optimization.md, Section 2.3. Arapahoe Basin Ski Area (2025); COMAP (2017).
**Used by:** docs/plan (Q1, mix tolerance, per-color Q2, problem Part 4); models/resort (planned).
**Added:** Claude, 2026-12-10, as [INCOMPLETE]; completed 2026-12-12 as a reach check, then rewritten the same day to Evan's relabel rule (his choice on a decision card). Earlier version: commit bcc881b.

### A64. Width not modeled; corridors
**Rule:** Trail width is not modeled. Each trail is output as its center line with a corridor of constant width centred on it: $w_{\text{main}}$ (m) for every main slope and $w_{\text{sec}}$ (m) for every branch trail, with $w_{\text{sec}} < w_{\text{main}}$ (values A65 = 70 m, A66 = 45 m). The corridor is a margin for the trail builders, who choose the actual width inside it. It is not optimized and doesn't change a trail's color. It is the trail's footprint for the no-overlap check and the map-similarity measure.

**Why:**
- **Width has no effect on difficulty in real data:** at 7 resorts (380 runs), no resort rates narrower runs harder. The Spearman correlation of width with rating runs from $-0.11$ to $+0.83$ by resort and is $r_s \approx +0.25$ pooled, so where there is a link, harder runs are *wider* (open expert bowls and faces). Data: data/trail_width_correlations.csv, from the terrain tables of seven master plans (Anchorage Ski Club, 2023; Aspen Skiing Company, 2018; Ecosign Resort Planners, 2018; Eldora Mountain Resort, 2011; Loveland Ski Area, 2013; Mount Sunapee Resort, 2020; Wolf Creek Ski Area, 2012); [docs/notes/trail_width.md](notes/trail_width.md).
- **Width is free:** it is a resort's choice, not set by terrain, so optimizing it adds a variable with nothing to limit it. When the team tried, the optimizer pushed widths to an extreme (docs/plan/1_objective.md, Sections 2 and 8.2).
- **Why a corridor:** a real trail's width depends on ground data the model lacks (rocks, tree density). The model fixes where each trail goes and reserves room; builders choose the width inside it (Evan, 2026-12-11). Because no-overlap uses the whole corridor, a trail built at any width inside it can't run into another.
- **Consequence:** $\sum_i w_i L_i$, with $L_i$ trail $i$'s length (m), is the area reserved, an upper bound on cut trail area, not the actual area.
- **Why two widths:** a main slope takes skiers straight off a lift; a branch takes only those who turn off an existing trail (docs/plan/2_optimization.md, Section 2.3). So a main slope carries at least as much traffic as any branch leaving it and gets the larger corridor.
- **Sensitivity check (if time allows):** the width check in docs/TASKS.md (Part 3) is to be reworked for $w_{\text{main}}$ and $w_{\text{sec}}$.

**Source:** docs/DECISIONS.md (Evan, 2026-12-11, two entries); docs/plan/1_objective.md, Section 2; docs/plan/2_optimization.md, Sections 2.3, 3, 8.3 and 10; data/trail_widths_7_resorts.csv. APA entries listed above.
**Used by:** docs/plan; models/resort (planned).
**Added:** Claude (trail-width session), 2026-12-11, at Evan's request; restated the same day after Evan clarified that the width is the margin.

## Exploratory analyses and phase 1 (not used by the plan's trail model)

Assumptions of side analyses and of phase 1 (the resort layout: base, lifts, valid area; docs/DECISIONS.md, 2026-12-12). They are kept here because every assumption must be recorded (CLAUDE.md). If the team adopts one, it moves to a category above.

### A70. Minimum width of developed land
**Rule:** Only ranch land (A38) at least $D = 800$ m wide is developed: a cell is kept if some disk of diameter 800 m lying entirely inside the ranch covers it (a morphological opening), and only the largest piece left is kept. **Unverified.**

**Why:**
- **Reason for the rule:** a ski area is organized in groups of trails served by one lift. A strip narrower than $D$ holds only one or two trails side by side but would still need its own lift, so it adds little terrain per lift.
- **The problem allows leaving land out:** only about 5,500 of the ranch's almost 13,000 acres are potential ski slopes (COMAP, 2017).
- **The value 800 m has no cited source**, so it is unverified. **Sensitivity check** (models/development_area/results/summary.csv): for $D$ = 600, 800, 1,000 and 1,200 m the kept area is 8,656, 8,449, 8,329 and 8,232 acres, the kept slope mix moves by under 1 point, the base doesn't move, and the same blocks drop out (the southern strip, the NW block, the Weber Canyon strip).
- **Check that enough is left:** at the comparison resorts' median of about 45 km of trail per 1,000 skiable acres (data/ski_slope_comparison.csv), 160 km needs about 3,600 acres; the kept area is at least 2.3 times that.

**Source:** models/development_area/README.md and results/summary.csv; docs/PROBLEM.md. COMAP (2017).
**Used by:** models/development_area only.
**Added:** Claude (vigilant-mccarthy session), 2026-12-11, at a team member's request; renumbered from A68 and rerun on A37/A38 on 2026-12-12 (A68 and A69 were taken on main).

### A71. Nothing below the main base
**Rule:** With one main base (the largest patch under 15 % grade in the A70 area), terrain more than $\tau = 30$ m below the base patch's median elevation, or not connected to the base through terrain at or above that level, is not developed. **Unverified** (the value of $\tau$).

**Why:**
- **Reason for the rule:** every main slope ends at the base or a lift bottom (docs/plan/2_optimization.md, Section 2.3), and skiers can't ski uphill, so land below the base can't be skied back to it without an extra lift.
- **Why a tolerance:** the base patch itself isn't level; its gentle ground spans several tens of metres of elevation.
- **The value 30 m has no cited source.** **Sensitivity check** ($D$ = 800 m, models/development_area/results/tolerance_sensitivity.csv): for $\tau$ = 0, 30, 60 and 100 m, the land dropped below the base is 1,076, 698, 407 and 154 acres and the kept area 8,071, 8,449, 8,740 and 8,993 acres (within 7 % of the 30 m case). The kept area's green-grade share moves from 38 % to 40 %; the base and its vertical (1,224 m) don't change. The dropped land is low (1,510 to 1,652 m for 30 m) and fairly gentle (mean grade 24 %), so $\tau$ mostly decides how much low beginner ground near the base is kept.

**Source:** models/development_area/README.md and results/tolerance_sensitivity.csv; docs/plan/2_optimization.md, Section 2.3.
**Used by:** models/development_area only.
**Added:** Claude (vigilant-mccarthy session), 2026-12-11; renumbered from A69 and rerun on A37/A38 on 2026-12-12.

### A72. Phase 1: number of lifts and split by level
**Rule:** Phase 1 places $N = 20$ lifts: 4 green, 8 blue and 8 black ($0.2N$, $0.4N$, $0.4N$). A lift's level is the level of terrain it is chosen to serve; a level-$L$ lift must be usable by a level-$L$ skier (A77), and may also be usable by easier levels. **Unverified** (the split).

**Why:**
- **Total:** at the 16 comparison resorts the median is 9.3 km of trail per lift (25th to 75th percentile 6.6 to 9.7 km), so 160 km needs about 17 to 24 lifts (models/development_area/results/lift_count_benchmarks.csv). 20 is inside that range.
- **Split:** if every lift carries about the same length of trail, the share of lifts per level equals the share of trail length per level, which the problem sets at about 20 / 40 / 40 (COMAP, 2017). Real resorts don't assign lifts to one level, so this is a modeling device, not a fact; it has no cited source.
- **Sensitivity check** (models/layout/results/sensitivity.csv): rerun with $N$ = 17 and 24.

**Source:** models/development_area/results/lift_count_benchmarks.csv; data/ski_slope_comparison.csv; docs/PROBLEM.md. COMAP (2017).
**Used by:** models/layout (phase 1).
**Added:** Claude (vigilant-mccarthy session), 2026-12-12, building phase 1 at a team member's request (greedy lift choice, reduced area, lifts by level). **Changed** the same day: the level is now the terrain the lift is chosen for, not the easiest level with a way down from its top (with A76's switchbacks nearly every top has a green way down, so the old meaning made almost every lift green).

### A73. Phase 1: lift length and rise
**Rule:** A lift is a straight line inside the valid area (A70, A71) with horizontal length at most 2,500 m and rise at least 100 m. **Unverified.**

**Why:**
- **Straight, inside the area:** A32.
- **2,500 m and 100 m have no cited source in the repo.** The limit matters: in the main run 7 of 20 lifts are longer than 2,300 m (9 of 20 before the 2026-12-12 redesign), so the greedy choice presses against it. **Sensitivity check:** rerun with 2,000 m and 3,000 m (models/layout/results/sensitivity.csv).
- **To do:** a lift-length source, for example the lift tables in the master plans already cited in A32.

**Source:** models/layout/results/sensitivity.csv.
**Used by:** models/layout (phase 1).
**Added:** Claude (vigilant-mccarthy session), 2026-12-12.

### A74. Phase 1: ways down, candidate terminals
**Rule:** A **way down** at level green, blue or black is a path through nearby cells of the A37 grid (16 neighbours since A76: the 8 adjacent cells and the 8 a knight's move away; inside the valid area) that is lower at every step, with every step's grade (drop over run, after the 3 × 3 smoothing of models/development_area/terrain.py) at most 25 %, 40 % or 80 %. Lift ends are chosen from a lattice of points 250 m apart, plus the base. A way down reaches a lift bottom if it ends within 50 m of it, and reaches the base if it ends anywhere in the base area (the base patch of A71 inside the valid area, 133 acres). **Unverified** (the 250 m and 50 m).

**Why:**
- **Grade limits:** the problem's color bands, with A41's 80 % maximum for black.
- **Step by step, not over A40's 100 m window:** a ways-down check only has to show that phase 2 *can* connect two points; a path that keeps every 10 m step within the band also keeps every 100 m window within it, so the check is conservative.
- **Lattice and zone:** a choice of method to keep the search to about 540 points (about 3 × 540 × 2 graph searches). Neither value has a source. Not yet varied (sensitivity check if time allows).

**Source:** models/layout/layout.py; docs/PROBLEM.md; docs/plan/1_objective.md (A41).
**Used by:** models/layout (phase 1).
**Added:** Claude (vigilant-mccarthy session), 2026-12-12. **Changed** the same day: 8 neighbours became 16 (A76), at the team member's request that switchbacks be allowed (logged in docs/LOG.md).

### A75. Phase 1: green lifts below the transition height, black lifts above
**Replaced by A78 on 2026-12-12** (the team member asked that lifts be in the mountains; models/layout no longer uses this rule). Kept for the record; the number is not reused. The transition height $z_T$ defined here is still used, by A78.

**Rule (old):** The **transition height** $z_T$ is the lowest edge of a tenth of the ranch's vertical above which every tenth has at least 70 % black chunks (models/development_area/results/slope_by_height.csv); it is 2,042 m. Green lifts top out at or below $z_T$; black lifts top out above it; blue lifts may top out anywhere. **Unverified** (the 70 %).

**Why:**
- **The data:** below 2,042 m, 16 % to 37 % of 50 m chunks are green-grade; above it, 74 % to 99 % are black (slope_by_height.csv). So green terrain is low and black terrain high, and the team member suggested lifts follow that shift.
- **What it changes:** without the rule, the greedy choice sends green lifts higher, up to 2,241 m (median top 2,067 m against 1,970 m), into ground that is mostly black; green, blue and black coverage change by under 7 % (sensitivity check below).
- **Why blue may go anywhere:** with blue lifts also kept below $z_T$ (rule "all"), blue lifts serve far less blue terrain, because about 20 % of the chunks above $z_T$ are blue (sensitivity check, models/layout/results/sensitivity.csv).
- **Sensitivity check:** rerun with no rule and with the "all" rule (same file).

**Source:** models/development_area/results/slope_by_height.csv; models/layout/results/sensitivity.csv.
**Used by:** models/layout (phase 1).
**Added:** Claude (vigilant-mccarthy session), 2026-12-12, from a team member's suggestion that lifts follow the change from green and blue to black terrain.

### A76. Phase 1: trails may traverse the slope (switchbacks)
**Rule:** (a) A way down (A74) may step to any of 16 nearby cells: the 8 adjacent ones and the 8 a knight's move away (1 cell one way, 2 the other). So a way down can run across the slope at about 27°, 45° or 63° to the grid axes, not only along them. (b) For choosing lifts, a cell's **terrain level** is set by $g_{\text{trail}} = g \cos\theta$, where $g$ is the cell's steepest grade (after the 3 × 3 smoothing of models/development_area/terrain.py) and $\theta = 30°$ is how far a trail may run off the fall line: green if $g_{\text{trail}} < 0.25$, blue if $0.25 \le g_{\text{trail}} < 0.40$, black if $0.40 \le g_{\text{trail}} \le 0.80$. **Unverified** ($\theta$).

**Why:**
- **The team member's point:** coloring a cell by its steepest grade overstates how hard a trail through it is, because a trail can cut across the slope and switch back.
- **Geometry:** on a plane of steepest grade $g$, a line at angle $\theta$ to the fall line has grade $g\cos\theta$. The plan already measures a trail's grade along the trail (A40 grade window, A29 own color), so phase 1 should not judge terrain by a steeper measure than phase 2 will use.
- **Why 16 neighbours:** with 8 neighbours a path can only turn in 45° steps, so on a slope facing between two grid directions it can't hold a line at a steady angle to the fall line. Knight's moves add the in-between directions. They skip one cell, which is at most 21 m on this grid.
- **Why 30°:** no cited source, so it is unverified. A trail that runs at most 30° off the fall line still descends at 87 % of the steepest grade, a modest reduction. **Sensitivity check** (models/layout/results/sensitivity.csv): $\theta$ = 0° (steepest grade, the old colors), 30° and 45° change the mountain zone's terrain mix from 18 / 33 / 48 % (green / blue / black of the cells at 30°) to 13 / 24 / 60 % at 0° and 28 / 47 / 25 % at 45°; the sensitivity file gives the effect on the layout. With 8 neighbours instead of 16: also in the file.
- **What it does not claim:** a way down can zigzag at cell scale, which a real trail can't. A way down only shows that phase 2 *can* build a trail of that level between two points; phase 2 checks the real trail's grade (A40, A41).

**Source:** models/layout/layout.py and results/sensitivity.csv; docs/plan/1_objective.md (A29, A40).
**Used by:** models/layout (phase 1).
**Added:** Claude (vigilant-mccarthy session), 2026-12-12, at a team member's request.

### A77. Phase 1: one connected network of lifts and runs
**Rule:** Every lift must be **reachable** from the base and must **lead back** to it, at its own level, using only lifts and **runs**: a run is a way down (A74, A76) from the base or a lift top to any point (to reach a point), or from any point to the base or a lift bottom (to get back). Formally, for each lattice point $p$ the reach level $a(p)$ and return level $r(p)$ are minimax-path levels (the hardest level on the easiest route), as in A60:
$$a(p) = \min\Big(a_{\text{lift}}(p),\ \min_{s \in \{0\} \cup T} \max\big(a(s), \ell(s \to p)\big)\Big), \qquad r(p) = \min\Big(r_{\text{lift}}(p),\ \min_{q \in \{0\} \cup B} \max\big(\ell(p \to q), r(q)\big)\Big),$$
with $a(0) = r(0) = 0$ at the base, $T$ the lift tops, $B$ the lift bottoms, $\ell(u \to v)$ the easiest level of a way down from $u$ to within 50 m of $v$, $a_{\text{lift}}(t) = a(b)$ for the top $t$ of a lift with bottom $b$ (riding up needs no skill) and $r_{\text{lift}}(b) = r(t)$. A lift $b \to t$ may be chosen as a level-$L$ lift only if $\max(a(b), r(t)) \le L$. **Not a numeric assumption;** it states the team member's requirement as a rule.

**Why:**
- **The team member's requirement** (2026-12-12): "need to connect all lifts. that is #1 priority. any one can get from the base to any other place and back."
- **The plan:** every trail ends at the base or a lift bottom (docs/plan/2_optimization.md, Section 2.3), and lifts carry skiers back up, so this is the network phase 2 can build.
- **What it replaced, and why:** the first version (2026-12-12) linked lifts by any way down at the black level, so lift bottoms could be 7.7 km from the nearest lift, joined only through the eastern lowland. A stricter rule, where each lift's runs must end at *its own* bottom (a tree of lifts), was tried and dropped: it could never reach 103 of the 234 lattice points in the mountain zone (the whole southern block, north 7,000 to 10,750 m), because a run can't continue below the lift bottom it ends at.
- **Check:** models/layout/results/checks.csv, `connected` and `each_lift_usable_at_its_level`. The straight-line length of the run that reaches each lift bottom is in handoff/lifts.csv (`access_run_straight_m`).

**Source:** docs/DECISIONS.md (2026-12-12); docs/plan/2_optimization.md, Section 2.3; A60.
**Used by:** models/layout (phase 1).
**Added:** Claude (vigilant-mccarthy session), 2026-12-12, at a team member's request.

### A78. Phase 1: lifts and served terrain in the mountain zone
**Rule:** The **mountain zone** is the valid area at or above the transition height $z_T = 2{,}042$ m (defined in A75). Every lift top must be in it, and only terrain in it counts as terrain a lift serves when lifts are chosen. Lift bottoms may be lower. **Unverified** (the height).

**Why:**
- **The team member's point** (2026-12-12): the east half of the valid area is not mountainous, and very few lifts or trails should lie entirely in it.
- **Data** (A37, inside the valid area of A70 and A71): the east half (east of 5,500 m) has elevation 1,685 / 1,771 / 1,982 m at its 10th / 50th / 90th percentiles; the west half 1,806 / 2,170 / 2,516 m. Above $z_T$, 74 to 99 % of 50 m chunks are black (models/development_area/results/slope_by_height.csv). The zone holds 3,588 acres, 152 of them east of 5,500 m.
- **Why lift bottoms may be lower:** the base is at 1,682 m, 360 m below $z_T$, and the foot of the mountain is below it. With bottoms there, runs come down to them, as at real resorts, and no lift lies entirely in the lowland (14 of 20 bottoms are below $z_T$; all 20 tops are above).
- **Sensitivity check** (models/layout/results/sensitivity.csv): mountain height 1,900 m (4,925 acres) and no rule.

**Source:** data/elevation_10m_grid.csv (A37); models/development_area/results/slope_by_height.csv; models/layout/results/sensitivity.csv.
**Used by:** models/layout (phase 1).
**Added:** Claude (vigilant-mccarthy session), 2026-12-12, at a team member's request.

## References (APA 7th edition)

Outside sources cited by the entries in this file, alphabetical, with the entries that use each in brackets. Sources used only by entries that moved into the plan are listed in the plan documents' own References. *Check* marks an author line still to confirm.

Anchorage Ski Club. (2023). *Arctic Valley master plan 2023* [Prepared by Huddle AK, SE Group, Interior Trails, & McKinley Research Group]. https://arcticvalley.org/wp/wp-content/uploads/2024/11/231009-Arctic-Valley-Master-Plan-Final.pdf [A64]

Arapahoe Basin Ski Area. (2025). *Arapahoe Basin Ski Area master development plan* [Prepared by SE Group]. USDA Forest Service, White River National Forest. https://www.fs.usda.gov/media/255839 [A48, A60]

Aspen Skiing Company. (2018). *Aspen Mountain master development plan 2018*. USDA Forest Service. https://www.fs.usda.gov/media/233276 (Tables II-3 and IV-4 are in the parts at https://www.fs.usda.gov/media/233284 and https://www.fs.usda.gov/media/233288) [A32, A64] *Check: the cover names no author; Aspen Skiing Company holds the Aspen Mountain permit.*

COMAP. (2017). *HiMCM 2017 problems: Problem B, Ski slope*. https://www.contest.comap.com/highschool/contests/himcm/2017problems.html (copied verbatim in docs/PROBLEM.md; provided data in data/ski_slope_comparison.csv) [A29, A30, A34, A37, A38, A60]

Ecosign Resort Planners. (2018). *Tahoe Donner phase 1–4 technical assessment and resort concept*. https://www.tahoedonner.com/wp-content/uploads/2018/05/Ecosign-Report-for-Tahoe-Donner-2018-04-24.pdf [A64]

Eldora Mountain Resort. (2011). *2011 master plan* [Prepared by SE Group]. https://files.skimap.org/k32v057cdjnm54pq97a24gzr15a4.pdf [A32, A64]

International Ski and Snowboard Federation. (2026). *The international ski and snowboard competition rules (ICR), Book IV: Joint regulations for alpine skiing* (November 2026 ed.). https://assets.fis-ski.com/f/252177/x/aaa441df78/icr-17-11-2026.pdf [A34]

Loveland Ski Area. (2013). *Loveland Ski Area 2013 master plan*. https://skiloveland.com/wp-content/uploads/2015/07/Loveland-Ski-Area-2013-Master-Plan.pdf [A32, A64]

Mount Sunapee Resort. (2020). *Five-year master development plan (2020–2025)*. https://www.nhstateparks.org/getmedia/329167c7-9ae7-444e-80ae-922a997b2a74/Mount-Sunapee_2020-2025-Master-Development-Plan_FINALpg1-55_1.pdf [A32, A64] *Check: the cover's author line did not come through in the text.*

National Geodetic Survey. (n.d.). *New datums*. National Oceanic and Atmospheric Administration. Retrieved December 11, 2026, from https://geodesy.noaa.gov/datums/newdatums/index.shtml [A69]

SE Group. (2024). *Giants Ridge mountain operations assessment*. Minnesota Iron Range Resources and Rehabilitation. https://mn.gov/irrrb/assets/2024%20Giants%20Ridge%20Mountain%20Operations%20Assessment%20FINAL_tcm1047-767841.pdf [A48]

U.S. Geological Survey. (2024). *USGS 1/3 arc second n42w112 20240130* [Data set]. https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/13/TIFF/historical/n42w112/USGS_13_n42w112_20240130.tif [A37, A68]

U.S. Geological Survey. (2026). *USGS 1/3 arc second n41w112 20260519* [Data set]. https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/13/TIFF/historical/n41w112/USGS_13_n41w112_20260519.tif [A37, A68]

Wolf Creek Ski Area. (2012). *Wolf Creek Ski Area master development plan: Appendices*. USDA Forest Service, Rio Grande National Forest. https://www.fs.usda.gov/sites/nfs/files/legacy-media/riogrande/WCSA%20MDP%20Appendices.pdf [A32, A64]
