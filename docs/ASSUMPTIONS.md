# Modeling assumptions

Number them sequentially and never reuse a number. Every justification has to give a real reason (a cited source, data, a derivation, or a sensitivity check). If it can't, label the assumption **unverified** and give a sensitivity check. See "Standards for modeling work" in CLAUDE.md. If an assumption is dropped, mark it **[RETIRED]** with the reason instead of deleting it. An entry tagged **[INCOMPLETE]** names a value that hasn't been chosen yet: it has no value or justification, and no model code may use it until it is completed (see "Incomplete assumptions" below).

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

1. **Active assumptions (A29 to A36, and A64 from 2026-12-11):** the assumptions the plan's model (`models/resort/`) makes. Only these apply to new work.
2. **Incomplete assumptions (A37 to A63, except those since completed, such as A39, and A65, A66 from 2026-12-11):** values the plan needs but hasn't fixed, each numbered and tagged **[INCOMPLETE]**, with a matching task in [`docs/TASKS.md`](TASKS.md). They are summarized in "What is incomplete" just below. Model code may not use an incomplete entry. When a value is chosen, the same entry is completed (same number) and the change is logged in `docs/LOG.md`.
3. **Retired plan assumptions (A31, A39, A67, retired 2026-12-11)**, kept word for word with the reason. **Archive (A1 to A28):** the earlier models' assumptions, kept word for word and unrenumbered, because `models/trail_design/` and `models/objective_weights/` still cite them. Nothing was deleted. A table at the start of the archive says how each old entry relates to the plan.

## What is incomplete

Values the plan needs but hasn't chosen yet. Each has a full entry under "Incomplete assumptions" below and a task in docs/TASKS.md.

- **A37.** The model's elevation data and grid resolution.
- **A38.** The ranch boundary the model uses.
- **A40.** The length of the steepest-section window used for ratings (A29) and for Q5.
- **A41.** The minimum and maximum skiable grade.
- **A42.** The tolerance around each 20 / 40 / 40 target.
- **A43.** The turn-sharpness limit: the largest change of direction allowed within a stretch of set length.
- **A44.** The minimum trail length.
- **A45.** The length of the bottom run-out excluded from Q5.
- **A46.** The number of length bins for Q2, and the per-color count that triggers the revert rule.
- **A47.** The trail-count range for Q3 ($N_{\min}$, $N_{25}$, $N_{75}$, $N_{\max}$).
- **A48.** The source for the trail-consistency term Q5.
- **A49.** The scaling constants that map each quality term Q1 to Q5 to 0–1.
- **A50.** The correlation threshold for calling two quality terms redundant.
- **A51.** The weight bounds $w_{\min}$ and $w_{\max}$, whether Q1 to Q3 get a combined minimum, and the number of weightings.
- **A52.** The rule for placing platforms, the base and lift bottoms, the layout it gives, the lift layout, and a second layout for the sensitivity check.
- **A53.** The size of the keep-out zone around each lift bottom station.
- **A54.** The sampling distance along trail segments.
- **A55.** The FIS vertical-drop range for each alpine event.
- **A56.** The annealing settings: starting temperature, cooling factor, number of steps, and penalty schedule.
- **A57.** The number of starting maps per weighting.
- **A58.** The move settings: nudge distance and how it shrinks with temperature; $k$ and so $p_{\text{trail}}$.
- **A59.** The hill-climb step sizes.
- **A60.** The branch-trail difficulty rule (beginner access).
- **A61.** The ranking criteria, and whether lifts, km and the mix count.
- **A62.** The conventional-wisdom checks, how ridge cells and slope faces are defined, and the source for each expected result.
- **A63.** The method for the Part IV skier-mix check on the final map.
- **A65.** The corridor width $w_{\text{main}}$ of every main slope.
- **A66.** The corridor width $w_{\text{sec}}$ of every branch trail.

Two active assumptions also have an unverified part: A32 (trails may pass under lifts; needs a source) and A35 (quality as variety; a value judgement).

## Active assumptions (the plan's model)

### A29. A trail's color is set only by the grade of its steepest section, using the problem's bands: green 6 to 25 %, blue 25 to 40 %, black 40 % and over. Width, grooming, turns and roughness don't change the rating.
- Justification: The problem says gradient is "the primary consideration" and that "a trail will be rated by its most difficult part" (docs/PROBLEM.md). The other factors the problem lists are held fixed or ruled out, so they can't change a rating: two fixed widths by trail type, not optimized (A64), every trail groomed, sharp turns banned by the turn-sharpness condition, and roughness not modeled because the elevation grid can't resolve moguls or rocks. The team chose this so difficulty is controlled by one measurable quantity instead of free design variables with nothing to limit them (docs/plan/1_objective.md, Section 2). **Width is left out of the rating on evidence (2026-12-10):** at 7 real resorts (380 runs), no resort rates narrower runs harder; the Spearman correlation of width with rating is between $-0.11$ and $+0.83$, and $+0.25$ pooled, so where there is a link harder runs are *wider*, because expert terrain there is open bowls and faces (data/trail_width_correlations.csv; [docs/notes/trail_width.md](notes/trail_width.md)). The bands are a "rule of thumb" in the problem, so they are tested: **sensitivity check**, shift the band edges by ±5 percentage points and report how much the color mix and the final map change. Replaces A4, A5, A12, A26, A27 (archived). Incomplete parts: the rating window (A40) and the minimum and maximum skiable grade (A41).
- Source (if any): docs/PROBLEM.md (bands and "most difficult part"); docs/plan/1_objective.md, Section 2 (team, 2026-12-09); data/trail_widths_7_resorts.csv (width evidence)
- Used by: docs/plan; models/resort/objective (planned)
- Added by / date: Claude (Evan's objective-model session) 2026-12-10, recording the team's plan; width evidence added the same day at Evan's request (docs/LOG.md)

### A30. The 20 / 40 / 40 mix is measured as each color's share of total trail length, not of trail count.
- Justification: The problem's mix requirement sits next to the "at least 160 km of slopes" requirement, which is a length, so the mix is read as a share of that length. Measuring by count would let many short trails of one color satisfy the mix while most of the skiable length is another color. The plan's Q1 term uses length shares (docs/plan/1_objective.md, Section 3). Replaces A10, A13 (archived). Incomplete parts: the tolerance around each target (A42).
- Source (if any): docs/PROBLEM.md; docs/plan/1_objective.md, Section 3
- Used by: docs/plan; models/resort/objective (planned)
- Added by / date: Claude (Evan's objective-model session) 2026-12-10, recording the team's plan

### A32. Lifts are straight lines placed by hand from a lift bottom (or the base) to a platform. They are not optimized and don't cross each other. Trails may pass under lift lines but stay out of a keep-out zone around each bottom station, except trails meant to end there.
- Justification: Placing lifts by hand takes lift design out of the optimization entirely, which keeps the search small (docs/plan/2_optimization.md, Section 2.2). Crossing is checked once, by hand. Trails under lifts: a chairlift's cable is high above the ground, and only stations and towers occupy ground. **Justification still needed:** the plan asks for a real resort trail map showing runs under lifts as the source; until one is added, the "trails under lifts" part is **unverified**. Replaces A15 (archived). Incomplete parts: the lift layout itself (A52, for the humans), and the keep-out zone size (A53).
- Source (if any): docs/plan/2_optimization.md, Section 2.2
- Used by: docs/plan; models/resort/optimization (planned)
- Added by / date: Claude (Evan's objective-model session) 2026-12-10, recording the team's plan

### A33. Platforms (lift tops), the base and lift bottoms are placed by hand using a stated rule, and at least one platform is high enough for an Olympic downhill course. Every main slope starts at a platform.
- Justification: Fixed start and end points make the maps from different runs comparable, which the medoid step needs (docs/plan/2_optimization.md, Sections 2.1 and 8). The placement is a judgement call, so the plan requires a stated rule and a **sensitivity check**: rerun the whole optimization with a second platform layout and report how much the results change. Replaces A7, A17 (archived). Incomplete parts: the placement rule and the layout (A52, for the humans).
- Source (if any): docs/plan/2_optimization.md, Section 2.1
- Used by: docs/plan; models/resort/optimization (planned)
- Added by / date: Claude (Evan's objective-model session) 2026-12-10, recording the team's plan

### A34. "Could host the Olympics" means alpine events only, checked by having one course per alpine event whose vertical drop fits that event's FIS range. Courses are fall-line routes from the platforms, chosen automatically before the optimization and then locked.
- Justification: The problem says the resort "could perhaps host the Winter Olympics", so treating it as a pass/fail condition is the team's interpretation, and the paper should say so (docs/plan/1_objective.md, Section 8.2). Limiting it to alpine events is a team scope decision (2026-12-09). Choosing courses first and locking them avoids a search that gets stuck or bends the course to make room for other trails (docs/plan/2_optimization.md, Section 4). The property's 4,750 ft drop (docs/PROBLEM.md) is well above a downhill course's drop, so the condition is expected to be easy to meet. Replaces A9 (archived). Incomplete parts: the FIS drop range for each event, with a cited source (A55).
- Source (if any): docs/PROBLEM.md; docs/plan/2_optimization.md, Section 4
- Used by: docs/plan; models/resort/optimization (planned)
- Added by / date: Claude (Evan's objective-model session) 2026-12-10, recording the team's plan

### A35. A valid map's quality is measured as variety: more variety in difficulty, slope length, number of trails and location is better, plus one term for how consistently each trail matches its color.
- Justification: The problem gives no definition of a "top" resort beyond its listed requirements. The team's position is that a more varied resort appeals to more kinds of skiers (docs/plan/1_objective.md, Section 1, team 2026-12-09). This is a value judgement that data can't confirm, so it is **unverified**. Its effect is tested through the weights (A36): the final map is checked across many weightings of the five terms, and the paper reports how much the map changes.
- Source (if any): docs/plan/1_objective.md, Sections 1 and 3
- Used by: docs/plan; models/resort/objective (planned)
- Added by / date: Claude (Evan's objective-model session) 2026-12-10, recording the team's plan

### A36. With no evidence that one acceptable weighting of the quality terms is more correct than another, every weighting within the bounds is equally likely: weights are drawn uniformly from the simplex (Dirichlet(1, ..., 1)) and draws outside the bounds are discarded.
- Justification: The weights express how much each kind of quality matters, and nothing in the problem or the data ranks one acceptable weighting above another. The uniform distribution is the one that adds no preference; any other shape would need a reason the team doesn't have. The plan rejects bounding weights by real-resort data (archived A19), because lifts are hand-placed and Q2, Q4 and Q5 can't be measured for real resorts (docs/plan/1_objective.md, Section 5). Check: with five terms and the plan's suggested bounds of 0.05 to 0.40, about 19 % of draws fall inside the bounds (one million draws, 2026-12-10), so rejection sampling is cheap. Replaces A20 (archived). Incomplete parts: the bounds $w_{\min}$, $w_{\max}$ (critical, for the humans), whether Q1 to Q3 get a combined minimum, and the number of weightings (all A51).
- Source (if any): docs/plan/1_objective.md, Section 5
- Used by: docs/plan; models/resort/objective (planned)
- Added by / date: Claude (Evan's objective-model session) 2026-12-10, recording the team's plan

### A64. Trail width is not modeled. Each trail is output as its guide-point center line with a corridor of constant width centred on it, set by its type: $w_{\text{main}}$ for every main slope and $w_{\text{sec}}$ for every branch trail, with $w_{\text{sec}} < w_{\text{main}}$ (both in m). The corridor width is a margin for the trail builders, who choose the actual trail width inside it; it is not a decided trail width, it is not optimized, and it doesn't change a trail's rating. The corridor is the trail's footprint for the no-overlap check and the map-similarity measure.
- Justification: **Why width isn't a modeled parameter.** The only reason to model width would be its effect on difficulty, and real-resort data shows no such effect: at 7 real resorts (380 runs), no resort rates narrower runs harder; the Spearman correlation of width with rating runs from $-0.11$ to $+0.83$ by resort and is $r_s \approx +0.25$ pooled, so where there is a link, harder runs are *wider* (A29; data/trail_width_correlations.csv; [docs/notes/trail_width.md](notes/trail_width.md)). Width is also a resort's choice, not set by terrain, so optimizing it adds a free variable with nothing to limit it; when the team tried it, the optimizer pushed widths to an extreme (docs/plan/1_objective.md, Sections 2 and 8.2). **Why a corridor instead of a width.** The actual width of a real trail depends on ground data the model doesn't have, such as rock locations and tree density, which the elevation grid can't resolve. So the model fixes where each trail goes and reserves room around it, and the people building the trails choose the width inside that room (Evan, 2026-12-11). Because the no-overlap check uses the whole corridor, a trail built at any width inside it can't run into another. A consequence: the model doesn't report a trail's actual area; $\sum_i w_i L_i$, with $L_i$ trail $i$'s length (m), is the area reserved, an upper bound on cut trail area. **Why two corridor widths.** A main slope starts at a platform, so it takes skiers straight off a lift; a branch trail takes only the skiers who turn off an existing trail (docs/plan/2_optimization.md, Section 2.3). So a main slope carries at least as much traffic as any branch leaving it, and is given the larger corridor. The values are A65 and A66. **Sensitivity check:** the planned width sensitivity check (docs/TASKS.md, Part 3) is to be reworked for $w_{\text{main}}$ and $w_{\text{sec}}$ once they are chosen. The strip (corridor) representation is the team's adopted design (Evan, docs/LOG.md 2026-12-08; docs/plan/2_optimization.md, Section 3). Replaces A31 and A39 (retired 2026-12-11). Incomplete parts: A65, A66.
- Source (if any): docs/DECISIONS.md (Evan, 2026-12-11, two entries); docs/plan/1_objective.md, Section 2; docs/plan/2_optimization.md, Sections 2.3, 3, 8.3 and 10; data/trail_widths_7_resorts.csv (width evidence)
- Used by: docs/plan; models/resort (planned)
- Added by / date: Claude (Evan's trail-width session) 2026-12-11, at Evan's request; restated the same day after Evan clarified that the assigned width is the margin (separate margin A67 retired; docs/LOG.md)

### A37. [INCOMPLETE] The model's elevation data and grid resolution.
- Justification: **Incomplete: no value chosen yet.** Controls: every grade, rating and footprint is computed on this grid. Still open because: team decision: the two earlier models use different data and grids. Archived candidate: A1 (15 m), A11 (USGS 3DEP, 30 m). The justification is written when the value is chosen.
- Source (if any): docs/plan/README.md; 2_optimization.md §10; task in docs/TASKS.md: Shared inputs: "fix the model's inputs"
- Used by: none until completed (no model code may use it); planned for models/resort
- Added by / date: Claude (Evan's objective-model session) 2026-12-10, at Evan's request

### A38. [INCOMPLETE] The ranch boundary the model uses.
- Justification: **Incomplete: no value chosen yet.** Controls: where guide points may be placed (pass/fail condition "inside the property"). Still open because: team decision: the boundary disagreement in TASKS.md. Archived candidate: A2, A3 (topo-map outline, the plan's leading option). The justification is written when the value is chosen.
- Source (if any): docs/plan/1_objective.md §2; task in docs/TASKS.md: Shared inputs: "Ranch boundary disagreement"
- Used by: none until completed (no model code may use it); planned for models/resort
- Added by / date: Claude (Evan's objective-model session) 2026-12-10, at Evan's request

### A40. [INCOMPLETE] The length of the steepest-section window used for ratings (A29) and for Q5.
- Justification: **Incomplete: no value chosen yet.** Controls: which stretch counts as a trail's "most difficult part"; stops single noisy grid cells from deciding a color. Still open because: the plan leaves it open (example: 50 m). Archived candidate: A4 (50 m), A12 (3 grid steps). The justification is written when the value is chosen.
- Source (if any): docs/plan/1_objective.md §4, §7; task in docs/TASKS.md: Part 1 sub-task: grade window
- Used by: none until completed (no model code may use it); planned for models/resort
- Added by / date: Claude (Evan's objective-model session) 2026-12-10, at Evan's request

### A41. [INCOMPLETE] The minimum and maximum skiable grade.
- Justification: **Incomplete: no value chosen yet.** Controls: pass/fail condition "skiable grade": no section flatter or steeper than these. Still open because: the plan leaves it open. The problem's 6 % lower green edge is a natural candidate for the minimum but still needs a stated justification. Archived candidate: A8 (6 % to 100 %). The justification is written when the value is chosen.
- Source (if any): docs/plan/1_objective.md §2, §7; task in docs/TASKS.md: Part 1 sub-task: min/max grade
- Used by: none until completed (no model code may use it); planned for models/resort
- Added by / date: Claude (Evan's objective-model session) 2026-12-10, at Evan's request

### A42. [INCOMPLETE] The tolerance around each 20 / 40 / 40 target (A30).
- Justification: **Incomplete: no value chosen yet.** Controls: pass/fail condition "mix near 20/40/40" and the scaling of Q1. Still open because: the plan leaves it open; the problem says only "approximately". Archived candidate: A13 (±10 percentage points). The justification is written when the value is chosen.
- Source (if any): docs/plan/1_objective.md §2, §7; task in docs/TASKS.md: Part 1 sub-task: mix tolerance
- Used by: none until completed (no model code may use it); planned for models/resort
- Added by / date: Claude (Evan's objective-model session) 2026-12-10, at Evan's request

### A43. [INCOMPLETE] The turn-sharpness limit: the largest change of direction allowed within a stretch of set length.
- Justification: **Incomplete: no value chosen yet.** Controls: built into the moves; bans zigzags while allowing switchbacks. Still open because: the plan leaves it open (form: at most X° within 50 m). Archived candidate: none. The justification is written when the value is chosen.
- Source (if any): docs/plan/1_objective.md §2, §7; 2_optimization.md §3; task in docs/TASKS.md: Part 1 sub-task: turn-sharpness limit
- Used by: none until completed (no model code may use it); planned for models/resort
- Added by / date: Claude (Evan's objective-model session) 2026-12-10, at Evan's request

### A44. [INCOMPLETE] The minimum trail length.
- Justification: **Incomplete: no value chosen yet.** Controls: pass/fail; stops short connectors counting as trails and inflating Q3; lower end of Q2's bins. Still open because: the plan leaves it open. Archived candidate: none (the trail-design model used 400 m). The justification is written when the value is chosen.
- Source (if any): docs/plan/1_objective.md §2, §7; task in docs/TASKS.md: Part 1 sub-task: minimum trail length
- Used by: none until completed (no model code may use it); planned for models/resort
- Added by / date: Claude (Evan's objective-model session) 2026-12-10, at Evan's request

### A45. [INCOMPLETE] The length of the bottom run-out excluded from Q5.
- Justification: **Incomplete: no value chosen yet.** Controls: how much flat finish at the bottom of a trail is ignored when checking it skis like its color. Still open because: the plan leaves it open. Archived candidate: none. The justification is written when the value is chosen.
- Source (if any): docs/plan/1_objective.md §3, §7; task in docs/TASKS.md: Part 1 sub-task: Q5 run-out
- Used by: none until completed (no model code may use it); planned for models/resort
- Added by / date: Claude (Evan's objective-model session) 2026-12-10, at Evan's request

### A46. [INCOMPLETE] The number of length bins for Q2, and the per-color count that triggers the revert rule.
- Justification: **Incomplete: no value chosen yet.** Controls: how main-slope length variety is measured. Still open because: the plan leaves it open. Archived candidate: none. The justification is written when the value is chosen.
- Source (if any): docs/plan/1_objective.md §4, §7; task in docs/TASKS.md: Part 1 sub-task: Q2 bins
- Used by: none until completed (no model code may use it); planned for models/resort
- Added by / date: Claude (Evan's objective-model session) 2026-12-10, at Evan's request

### A47. [INCOMPLETE] The trail-count range for Q3 ($N_{\min}$, $N_{25}$, $N_{75}$, $N_{\max}$).
- Justification: **Incomplete: no value chosen yet.** Controls: what counts as "plenty of trails" for a resort of 5,500 acres. Still open because: needs targeted research on real resorts' run counts. Archived candidate: none. The justification is written when the value is chosen.
- Source (if any): docs/plan/1_objective.md §4, §7; task in docs/TASKS.md: Part 1: "Research real resorts' run counts"
- Used by: none until completed (no model code may use it); planned for models/resort
- Added by / date: Claude (Evan's objective-model session) 2026-12-10, at Evan's request

### A48. [INCOMPLETE] The source for the trail-consistency term Q5.
- Justification: **Incomplete: no value chosen yet.** Controls: whether Q5 is backed by a source or labelled unverified with a sensitivity check. Still open because: needs a source. Archived candidate: none. The justification is written when the value is chosen.
- Source (if any): docs/plan/1_objective.md §3, §7; task in docs/TASKS.md: Part 1: "Find a source ... (Q5)"
- Used by: none until completed (no model code may use it); planned for models/resort
- Added by / date: Claude (Evan's objective-model session) 2026-12-10, at Evan's request

### A49. [INCOMPLETE] The scaling constants that map each quality term Q1 to Q5 to 0–1.
- Justification: **Incomplete: no value chosen yet.** Controls: makes each weight do what's intended by scaling to the range valid maps actually reach. Still open because: set from the calibration runs, which don't exist yet. Archived candidate: none. The justification is written when the value is chosen.
- Source (if any): docs/plan/1_objective.md §4, §7; task in docs/TASKS.md: Part 1 sub-task: scaling constants
- Used by: none until completed (no model code may use it); planned for models/resort
- Added by / date: Claude (Evan's objective-model session) 2026-12-10, at Evan's request

### A50. [INCOMPLETE] The correlation threshold for calling two quality terms redundant.
- Justification: **Incomplete: no value chosen yet.** Controls: which pairs of quality terms must be merged or explained in the paper. Still open because: the plan leaves it open. Archived candidate: none. The justification is written when the value is chosen.
- Source (if any): docs/plan/1_objective.md §6, §7; task in docs/TASKS.md: Part 1 sub-task: correlation threshold
- Used by: none until completed (no model code may use it); planned for models/resort
- Added by / date: Claude (Evan's objective-model session) 2026-12-10, at Evan's request

### A51. [INCOMPLETE] The weight bounds $w_{\min}$ and $w_{\max}$, whether Q1 to Q3 get a combined minimum, and the number of weightings (A36).
- Justification: **Incomplete: no value chosen yet.** Controls: which weightings are sampled, and how many optimized maps feed the medoid. Still open because: bounds and the combined minimum are for the humans (critical; suggested 0.05 to 0.40 and 0.5). The number (about 50 to 100) is set from runtime. Archived candidate: A19, A20 (methods the plan replaced). The justification is written when the value is chosen.
- Source (if any): docs/plan/1_objective.md §5, §7; task in docs/TASKS.md: For the humans: "CRITICAL: choose the weight ranges"; Part 1 sub-task: number of weightings
- Used by: none until completed (no model code may use it); planned for models/resort
- Added by / date: Claude (Evan's objective-model session) 2026-12-10, at Evan's request

### A52. [INCOMPLETE] The rule for placing platforms, the base and lift bottoms, the layout it gives, the lift layout, and a second layout for the sensitivity check (A32, A33).
- Justification: **Incomplete: no value chosen yet.** Controls: where every main slope starts and ends, and where lifts run. Still open because: for the humans. Archived candidate: A7, A17 (automatic placement; the plan replaced these). The justification is written when the value is chosen.
- Source (if any): docs/plan/2_optimization.md §2, §10; task in docs/TASKS.md: For the humans: "Place the platforms, base and lifts"
- Used by: none until completed (no model code may use it); planned for models/resort
- Added by / date: Claude (Evan's objective-model session) 2026-12-10, at Evan's request

### A53. [INCOMPLETE] The size of the keep-out zone around each lift bottom station (A32).
- Justification: **Incomplete: no value chosen yet.** Controls: ground trails must avoid near stations, through the no-overlap penalty. Still open because: the plan leaves it open. Archived candidate: none. The justification is written when the value is chosen.
- Source (if any): docs/plan/2_optimization.md §2.2, §10; task in docs/TASKS.md: Part 2 sub-task: keep-out zone
- Used by: none until completed (no model code may use it); planned for models/resort
- Added by / date: Claude (Evan's objective-model session) 2026-12-10, at Evan's request

### A54. [INCOMPLETE] The sampling distance along trail segments.
- Justification: **Incomplete: no value chosen yet.** Controls: how finely grades are measured between guide points, so a segment can't hide a gully. Still open because: the plan suggests about 15 m but hasn't justified it. Archived candidate: none. The justification is written when the value is chosen.
- Source (if any): docs/plan/2_optimization.md §3, §10; task in docs/TASKS.md: Part 2 sub-task: sampling distance
- Used by: none until completed (no model code may use it); planned for models/resort
- Added by / date: Claude (Evan's objective-model session) 2026-12-10, at Evan's request

### A55. [INCOMPLETE] The FIS vertical-drop range for each alpine event (A34).
- Justification: **Incomplete: no value chosen yet.** Controls: which fall-line routes qualify as Olympic courses. Still open because: needs a cited source. Archived candidate: A9 (ranges with no cited source). The justification is written when the value is chosen.
- Source (if any): docs/plan/2_optimization.md §4, §10; task in docs/TASKS.md: Part 2 sub-task: FIS ranges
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

### A60. [INCOMPLETE] The branch-trail difficulty rule (beginner access).
- Justification: **Incomplete: no value chosen yet.** Controls: whether a branch may be easier than the trail it leaves, which decides whether beginners can reach every green. Still open because: team decision (open question in TASKS.md). Archived candidate: none. The justification is written when the value is chosen.
- Source (if any): docs/plan/1_objective.md §2; 2_optimization.md §2.3; task in docs/TASKS.md: Open questions: "Branch trails"
- Used by: none until completed (no model code may use it); planned for models/resort
- Added by / date: Claude (Evan's objective-model session) 2026-12-10, at Evan's request

### A61. [INCOMPLETE] The ranking criteria, and whether lifts, km and the mix count.
- Justification: **Incomplete: no value chosen yet.** Controls: which spreadsheet categories the design is ranked on and in which direction. Still open because: team discussion. Archived candidate: A21 (min-max method the plan replaced). The justification is written when the value is chosen.
- Source (if any): docs/plan/3_analysis.md §3.4, §5; task in docs/TASKS.md: Open questions: "Ranking criteria"; Part 3: "Implement the ranking"
- Used by: none until completed (no model code may use it); planned for models/resort
- Added by / date: Claude (Evan's objective-model session) 2026-12-10, at Evan's request

### A62. [INCOMPLETE] The conventional-wisdom checks, how ridge cells and slope faces are defined, and the source for each expected result.
- Justification: **Incomplete: no value chosen yet.** Controls: how the final map is judged against what ski-area design normally looks like. Still open because: the plan leaves it open; must be fixed before final results exist. Archived candidate: none. The justification is written when the value is chosen.
- Source (if any): docs/plan/3_analysis.md §2, §5; task in docs/TASKS.md: Part 3: "fix the list of conventional-wisdom checks"
- Used by: none until completed (no model code may use it); planned for models/resort
- Added by / date: Claude (Evan's objective-model session) 2026-12-10, at Evan's request

### A63. [INCOMPLETE] The method for the Part IV skier-mix check on the final map.
- Justification: **Incomplete: no value chosen yet.** Controls: whether the final map can serve a 50 / 35 / 15 customer mix. Still open because: redone last; the earlier method must be reviewed against CLAUDE.md first. Archived candidate: A22 to A25. The justification is written when the value is chosen.
- Source (if any): docs/plan/3_analysis.md §4; task in docs/TASKS.md: Part 3: "Redo the Part IV skier-mix check"
- Used by: none until completed (no model code may use it); planned for models/resort
- Added by / date: Claude (Evan's objective-model session) 2026-12-10, at Evan's request

### A65. [INCOMPLETE] The corridor width $w_{\text{main}}$ (m) of every main slope (A64).
- Justification: **Incomplete: no value chosen yet.** Controls: each main slope's footprint (corridor) and the area it reserves. Still open because: Evan's 2026-12-11 decision (A64) set the structure but not the value. Candidate source: the 7-resort run widths in data/trail_widths_7_resorts.csv (median 45 m, half between 31 and 71 m), from retired A39. The justification is written when the value is chosen.
- Source (if any): docs/plan/2_optimization.md §10; task in docs/TASKS.md: Part 2 sub-task: width of every main slope
- Used by: none until completed (no model code may use it); planned for models/resort
- Added by / date: Claude (Evan's trail-width session) 2026-12-11, at Evan's request

### A66. [INCOMPLETE] The corridor width $w_{\text{sec}}$ (m) of every branch (secondary) trail, with $w_{\text{sec}} < w_{\text{main}}$ (A64).
- Justification: **Incomplete: no value chosen yet.** Controls: each branch trail's footprint (corridor) and the area it reserves. Still open because: Evan's 2026-12-11 decision (A64) set the structure but not the value. Candidate source: the same 7-resort data (data/trail_widths_7_resorts.csv). The justification is written when the value is chosen.
- Source (if any): docs/plan/2_optimization.md §10; task in docs/TASKS.md: Part 2 sub-task: width of every branch (secondary) trail
- Used by: none until completed (no model code may use it); planned for models/resort
- Added by / date: Claude (Evan's trail-width session) 2026-12-11, at Evan's request

## Development-area analysis (A68, A69): proposals, not adopted by the plan

These are used only by the exploratory analysis in `models/development_area/` (the candidate development area with one main base). They are not part of the plan's model. If the team adopts them, they would bear on A38 (boundary) and A52 (base placement).

### A68. Only ranch land at least D = 800 m wide is developed: a cell is kept if some disk of diameter 800 m that lies entirely inside the ranch covers it (a morphological opening), and only the largest piece left is kept. **Unverified.**
- Justification: A ski area is organized as pods, each one lift with trails fanned out beside it. A strip narrower than D holds only one or two trails side by side yet would still need its own lift, so it adds little terrain per lift. The problem says only about 5,500 of the ranch's 13,000 acres are potential ski slopes, so leaving land out is part of the task. **The value 800 m has no cited source,** so it is labeled unverified. Sensitivity (models/development_area/results/summary.csv): for D = 600, 800, 1,000, 1,200 m the kept area is 8,900, 8,814, 8,575 and 8,433 acres; the slope mix of the kept area changes by under 1 point; the base does not move; the same blocks (the southern strip, the NW block, the Weber Canyon slivers) are dropped every time. Even at 1,200 m the kept area is about 2.3 times the roughly 3,600 acres that 160 km needs at the comparison resorts' median density of about 45 km per 1,000 acres.
- Source (if any): docs/PROBLEM.md (5,500 acres); data/ski_slope_comparison.csv (km per acre); models/development_area/results/summary.csv
- Used by: models/development_area
- Added by / date: Claude (vigilant-mccarthy session) 2026-12-11

### A69. With one main base, terrain more than 30 m below the base's median elevation, or not connected to the base through terrain at or above that level, is not developed. **Unverified** (the 30 m).
- Justification: Every trail must end at the base, and skiers cannot ski uphill, so land below the base cannot be skied back to it without an extra lift. The 30 m tolerance allows for the base patch itself not being level (its gentle ground spans several tens of metres of elevation). The tolerance has no cited source. Sensitivity (D = 800 m, run by hand with TOL changed in run.py): for a tolerance of 0, 30, 60 and 100 m, the land dropped as below the base is 1,164, 741, 440 and 173 acres, and the kept area is 8,392, 8,814, 9,116 and 9,382 acres (within 6 % of the 30 m case). The kept slope mix moves by at most 1.3 points (green-grade share 39 % to 42 %), and the base and its vertical (1,228 m) do not change. The dropped land is low (1,510 to 1,655 m for 30 m) and mostly gentle (mean grade 23 %), so the tolerance mostly decides how much low beginner terrain near the base is kept.
- Source (if any): models/development_area/results/summary.csv
- Used by: models/development_area
- Added by / date: Claude (vigilant-mccarthy session) 2026-12-11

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
| A8 | Candidate for the min/max grade (A41). |
| A9 | Replaced by A34. Its drop ranges are candidates but need a source. |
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
