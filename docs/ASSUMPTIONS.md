# Modeling assumptions

Number them sequentially and never reuse a number. Every justification has to give a real reason (a cited source, data, a derivation, or a sensitivity check). If it can't, label the assumption **unverified** and give a sensitivity check. See "Standards for modeling work" in CLAUDE.md. If an assumption is dropped, mark it **[RETIRED]** with the reason instead of deleting it.

Format:
```
### A<n>. <short statement>
- Justification:
- Source (if any):
- Used by:
- Added by / date:
```

## How this file is organized (2026-12-10)

Several AI sessions each added assumptions for their own earlier models, so many of A1 to A28 overlapped or disagreed with each other and with the team's plan ([`docs/plan/`](plan/README.md), decided 2026-12-09). At Evan's request (2026-12-10) the file now has three parts:

1. **Active assumptions (A29 onward):** the assumptions the plan's model (`models/resort/`) makes. Only these apply to new work.
2. **Still to choose:** values the plan needs but hasn't fixed. Each one is a task in [`docs/TASKS.md`](TASKS.md). Once a value is chosen and justified, it gets the next number here.
3. **Archive (A1 to A28):** the earlier models' assumptions, kept word for word and unrenumbered, because `models/trail_design/` and `models/objective_weights/` still cite them. Nothing was deleted. A table at the start of the archive says how each old entry relates to the plan.

## Active assumptions (the plan's model)

### A29. A trail's color is set only by the grade of its steepest section, using the problem's bands: green 6 to 25 %, blue 25 to 40 %, black 40 % and over. Width, grooming, turns and roughness don't change the rating.
- Justification: The problem says gradient is "the primary consideration" and that "a trail will be rated by its most difficult part" (docs/PROBLEM.md). The other factors the problem lists are held fixed or ruled out, so they can't change a rating: one constant width for every trail (A31), every trail groomed, sharp turns banned by the turn-sharpness condition, and roughness not modeled because the elevation grid can't resolve moguls or rocks. The team chose this so difficulty is controlled by one measurable quantity instead of free design variables with nothing to limit them (docs/plan/1_objective.md, Section 2). The bands are a "rule of thumb" in the problem, so they are tested: **sensitivity check**, shift the band edges by ±5 percentage points and report how much the color mix and the final map change.
- Source (if any): docs/PROBLEM.md (bands and "most difficult part"); docs/plan/1_objective.md, Section 2 (team, 2026-12-09)
- Still to choose: the length of the "steepest section" window, the minimum and maximum skiable grade (see "Still to choose").
- Replaces: A4, A5, A12, A26, A27 (archived)
- Used by: docs/plan; models/resort/objective (planned)
- Added by / date: Claude (Evan's objective-model session) 2026-12-10, recording the team's plan

### A30. The 20 / 40 / 40 mix is measured as each color's share of total trail length, not of trail count.
- Justification: The problem's mix requirement sits next to the "at least 160 km of slopes" requirement, which is a length, so the mix is read as a share of that length. Measuring by count would let many short trails of one color satisfy the mix while most of the skiable length is another color. The plan's Q1 term uses length shares (docs/plan/1_objective.md, Section 3).
- Source (if any): docs/PROBLEM.md; docs/plan/1_objective.md, Section 3
- Still to choose: the tolerance around each target.
- Replaces: A10, A13 (archived)
- Used by: docs/plan; models/resort/objective (planned)
- Added by / date: Claude (Evan's objective-model session) 2026-12-10, recording the team's plan

### A31. Every trail has the same constant width. A trail's footprint is a strip of that width centred on its guide-point line, and the footprint is used for the no-overlap check and for skiable acreage.
- Justification: Width is a resort's choice, not set by terrain. Letting each trail choose its width adds a free variable with nothing to limit it (docs/plan/1_objective.md, Sections 2 and 8.2). A constant width also removes width from the rating (A29), so difficulty can still vary through steepness. The strip representation is the team's adopted design (Evan, docs/LOG.md 2026-12-08; docs/plan/2_optimization.md, Section 3).
- Source (if any): docs/plan/1_objective.md, Section 2; docs/plan/2_optimization.md, Sections 3 and 10
- Still to choose: the width value (paused by Evan on 2026-12-10 pending more specific instructions).
- Replaces: A6 (already retired), A14, A26 (archived)
- Used by: docs/plan; models/resort (planned)
- Added by / date: Claude (Evan's objective-model session) 2026-12-10, recording the team's plan

### A32. Lifts are straight lines placed by hand from a lift bottom (or the base) to a platform. They are not optimized and don't cross each other. Trails may pass under lift lines but stay out of a keep-out zone around each bottom station, except trails meant to end there.
- Justification: Placing lifts by hand takes lift design out of the optimization entirely, which keeps the search small (docs/plan/2_optimization.md, Section 2.2). Crossing is checked once, by hand. Trails under lifts: a chairlift's cable is high above the ground, and only stations and towers occupy ground. **Justification still needed:** the plan asks for a real resort trail map showing runs under lifts as the source; until one is added, the "trails under lifts" part is **unverified**.
- Source (if any): docs/plan/2_optimization.md, Section 2.2
- Still to choose: the lift layout itself (task for the humans), and the keep-out zone size.
- Replaces: A15 (archived)
- Used by: docs/plan; models/resort/optimization (planned)
- Added by / date: Claude (Evan's objective-model session) 2026-12-10, recording the team's plan

### A33. Platforms (lift tops), the base and lift bottoms are placed by hand using a stated rule, and at least one platform is high enough for an Olympic downhill course. Every main slope starts at a platform.
- Justification: Fixed start and end points make the maps from different runs comparable, which the medoid step needs (docs/plan/2_optimization.md, Sections 2.1 and 8). The placement is a judgement call, so the plan requires a stated rule and a **sensitivity check**: rerun the whole optimization with a second platform layout and report how much the results change.
- Source (if any): docs/plan/2_optimization.md, Section 2.1
- Still to choose: the placement rule and the layout (task for the humans).
- Replaces: A7, A17 (archived)
- Used by: docs/plan; models/resort/optimization (planned)
- Added by / date: Claude (Evan's objective-model session) 2026-12-10, recording the team's plan

### A34. "Could host the Olympics" means alpine events only, checked by having one course per alpine event whose vertical drop fits that event's FIS range. Courses are fall-line routes from the platforms, chosen automatically before the optimization and then locked.
- Justification: The problem says the resort "could perhaps host the Winter Olympics", so treating it as a pass/fail condition is the team's interpretation, and the paper should say so (docs/plan/1_objective.md, Section 8.2). Limiting it to alpine events is a team scope decision (2026-12-09). Choosing courses first and locking them avoids a search that gets stuck or bends the course to make room for other trails (docs/plan/2_optimization.md, Section 4). The property's 4,750 ft drop (docs/PROBLEM.md) is well above a downhill course's drop, so the condition is expected to be easy to meet.
- Source (if any): docs/PROBLEM.md; docs/plan/2_optimization.md, Section 4
- Still to choose: the FIS drop range for each event, with a cited source.
- Replaces: A9 (archived)
- Used by: docs/plan; models/resort/optimization (planned)
- Added by / date: Claude (Evan's objective-model session) 2026-12-10, recording the team's plan

### A35. A valid map's quality is measured as variety: more variety in difficulty, slope length, number of trails and location is better, plus one term for how consistently each trail matches its color.
- Justification: The problem gives no definition of a "top" resort beyond its listed requirements. The team's position is that a more varied resort appeals to more kinds of skiers (docs/plan/1_objective.md, Section 1, team 2026-12-09). This is a value judgement that data can't confirm, so it is **unverified**. Its effect is tested through the weights (A36): the final map is checked across many weightings of the five terms, and the paper reports how much the map changes.
- Source (if any): docs/plan/1_objective.md, Sections 1 and 3
- Replaces: none
- Used by: docs/plan; models/resort/objective (planned)
- Added by / date: Claude (Evan's objective-model session) 2026-12-10, recording the team's plan

### A36. With no evidence that one acceptable weighting of the quality terms is more correct than another, every weighting within the bounds is equally likely: weights are drawn uniformly from the simplex (Dirichlet(1, ..., 1)) and draws outside the bounds are discarded.
- Justification: The weights express how much each kind of quality matters, and nothing in the problem or the data ranks one acceptable weighting above another. The uniform distribution is the one that adds no preference; any other shape would need a reason the team doesn't have. The plan rejects bounding weights by real-resort data (archived A19), because lifts are hand-placed and Q2, Q4 and Q5 can't be measured for real resorts (docs/plan/1_objective.md, Section 5). Check: with five terms and the plan's suggested bounds of 0.05 to 0.40, about 19 % of draws fall inside the bounds (one million draws, 2026-12-10), so rejection sampling is cheap.
- Source (if any): docs/plan/1_objective.md, Section 5
- Still to choose: the bounds $w_{\min}$, $w_{\max}$ (critical, for the humans), whether Q1 to Q3 get a combined minimum, and the number of weightings.
- Replaces: A20 (archived)
- Used by: docs/plan; models/resort/objective (planned)
- Added by / date: Claude (Evan's objective-model session) 2026-12-10, recording the team's plan

## Still to choose

The plan needs these values but hasn't fixed them. Each is a task in [`docs/TASKS.md`](TASKS.md). They are open for one of four reasons: the plan leaves the value open on purpose; it needs a source or research; it has to be set from test runs; or it waits on a team decision. An archived entry may hold a candidate value, but it doesn't apply until someone justifies it and adds it here with a new number.

| Value | Plan section | Why it's open | Candidate in the archive |
|---|---|---|---|
| Elevation data and grid resolution | plan/README.md; 2_optimization.md §10 | Team decision (the two earlier models disagree) | A1 (15 m), A11 (30 m) |
| Ranch boundary | 1_objective.md §2 | Team decision (boundary disagreement in TASKS.md) | A2, A3 |
| Trail width value | 2_optimization.md §10 | Paused by Evan (2026-12-10) | A14, A26 |
| Steepest-section window for ratings and Q5 | 1_objective.md §7 | Plan leaves it open | A4 (50 m), A12 (3 cells) |
| Minimum and maximum skiable grade | 1_objective.md §7 | Plan leaves it open | A8 (6 % to 100 %) |
| Mix tolerance | 1_objective.md §7 | Plan leaves it open | A13 (±10 points) |
| Turn-sharpness limit | 1_objective.md §7 | Plan leaves it open | none |
| Minimum trail length | 1_objective.md §7 | Plan leaves it open | none (trail-design model used 400 m) |
| Q5 run-out length | 1_objective.md §7 | Plan leaves it open | none |
| Q2 length bins and revert count | 1_objective.md §7 | Plan leaves it open | none |
| Q3 trail-count range | 1_objective.md §4, §7 | Needs research | none |
| Q5 source | 1_objective.md §3, §7 | Needs a source, or the unverified label | none |
| Scaling constants for Q1 to Q5 | 1_objective.md §4, §7 | Set from calibration runs | none |
| Correlation threshold for redundant terms | 1_objective.md §6, §7 | Plan leaves it open | none |
| Weight bounds, Q1 to Q3 minimum, number of weightings | 1_objective.md §5, §7 | Humans (critical); number from runtime | A19, A20 (methods the plan replaced) |
| Platform rule and layout; lift layout | 2_optimization.md §2 | Humans | A7, A17 |
| Keep-out zone size at bottom stations | 2_optimization.md §2.2, §10 | Plan leaves it open | none |
| Sampling distance along segments | 2_optimization.md §3, §10 | Plan suggests about 15 m; not yet justified | none |
| FIS drop range per alpine event | 2_optimization.md §4, §10 | Needs a cited source | A9 |
| Annealing settings and penalty schedule | 2_optimization.md §6, §10 | Set from the test run | none |
| Starting maps per weighting | 2_optimization.md §6.6, §10 | Set from the test run | none |
| Move settings: nudge distance, $k$ and $p_{\text{trail}}$ | 2_optimization.md §3.2, §10 | Set from the starting maps | none |
| Hill-climb step sizes | 2_optimization.md §7, §10 | Plan leaves it open | none |
| Branch-trail difficulty rule (beginner access) | 2_optimization.md §2.3 | Team decision (open question) | none |
| Ranking criteria, and whether lifts, km and mix count | 3_analysis.md §3.4, §5 | Team discussion | A21 (method the plan replaced) |
| Conventional-wisdom checks, their sources, ridge and face definitions | 3_analysis.md §2, §5 | Plan leaves it open | none |
| Part IV method for the final map | 3_analysis.md §4 | Redone last; method to be reviewed | A22 to A25 |

## Archive: earlier models' assumptions (A1 to A28)

These belong to the two earlier models, `models/trail_design/` (A1 to A10, A26 to A28) and `models/objective_weights/` (A11 to A25). They are kept word for word so those models' writeups still make sense. **They don't apply to the plan's model** unless a value is carried over as a new active assumption. Moved here 2026-12-10 at Evan's request.

| Old | Relation to the plan |
|---|---|
| A1 | Earlier model. Candidate for the grid resolution (still to choose). |
| A2, A3 | The plan's leading boundary option; waits on the boundary decision. |
| A4 | Replaced by A29. Its 50 m window is a candidate for the rating window. |
| A5 | Replaced by A29: the plan bans sharp turns instead of scoring them. |
| A6 | Already retired. Width is now A31. |
| A7 | Replaced by A33 (hand-placed platforms). |
| A8 | Candidate for the min/max grade (still to choose). |
| A9 | Replaced by A34. Its drop ranges are candidates but need a source. |
| A10 | Replaced by A30. |
| A11 | Earlier model. Candidate for elevation data; its brochure outline is not the plan's favoured boundary. |
| A12 | Replaced by A29. Its window is a candidate for the rating window. |
| A13 | Replaced by A30. Its ±10 tolerance is a candidate. |
| A14 | Replaced by A31 (one constant width). |
| A15 | Replaced by A32 (hand-placed lifts). |
| A16 | Earlier model only: snow quality is not a term in the plan. |
| A17 | Replaced by A33 (hand-placed base). |
| A18 | Earlier model only: snowfall is not used by the plan. |
| A19 | Earlier model only: the plan rejects bounding weights by real-resort ratios (1_objective.md, Section 5). |
| A20 | Replaced by A36, which adds bounds. |
| A21 | Earlier model only: the plan ranks by averaging category ranks (3_analysis.md, Section 3). |
| A22 to A25 | Earlier model. Candidates for the Part IV redo, after review. |
| A26 | Replaced by A29 and A31 (constant width). |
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
