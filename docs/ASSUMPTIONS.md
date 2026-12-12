# Modeling assumptions

Things that must be true for the team's model (`models/resort/`, planned in [`docs/plan/`](plan/README.md)). Only assumptions live here: claims about the world the results depend on. **Modeling decisions** (rules, constants, methods) live in the plan, each next to the step that uses it, with its justification (Evan, 2026-12-12); they keep their A-numbers. Rules for this file (see also "Standards for modeling work" in `CLAUDE.md`):

- **Numbers are permanent.** Never reuse a number. Change an entry in place under its number and log the change in `docs/LOG.md`.
- **Every entry needs a real reason:** a cited source, data, a derivation, or a check. If it has none, label it **unverified** and give a sensitivity check.
- **[INCOMPLETE]** means no value is chosen yet; no model code may use it. Each has a task in [`docs/TASKS.md`](TASKS.md).
- **Outside sources** are cited as (Author, year, page) and listed in APA style under [References](#references-apa-7th-edition).

Entry format:

```
#### A<n>. <short title>
**Rule:** <the assumption, precise enough to test>
**Why:**
- <one reason per bullet>
**Source:** <files, documents, APA citations>
**Used by:** <documents or code>
**Added:** <who, when, approval>
```

## Where the other numbered entries live

Modeling decisions moved into the plan on 2026-12-12 (Evan), unchanged in wording, each where it comes up:
- [Part 1, objective](plan/1_objective.md): A30, A34, A36, A38, A40 to A47, A48, A49, A50, A51, A53, A55, A60, A64, A65, A66, A79 to A82.
- [Part 2, optimization](plan/2_optimization.md): A32, A33, A37, A52, A54, A56 to A59, A68, A69, A83.
- A70 to A78 are reserved for an unmerged branch (docs/TASKS.md, "Assumption numbers clash"); A70 to A72 above are in use on main.
- [Part 3, analysis](plan/3_analysis.md): A61, A62, A63, A84.

**Deleted 2026-12-12 (Evan):** the earlier models' assumptions A1 to A28 and the retired plan assumptions A31, A39 and A67. Their numbers are not reused. Their full text is in git history: see `docs/ASSUMPTIONS.md` at commit `6b3d300`. The two earlier models (`models/trail_design/`, `models/objective_weights/`) still cite A1 to A28.

## Assumptions

#### A35. Quality means variety
**Rule:** A valid map's quality is measured as variety: more variety in difficulty, slope length, number of trails and location is better, plus one term for how consistently each trail matches its color (A48).

**Why:**
- The problem gives no definition of a "top" resort beyond its listed requirements. The team's position is that a more varied resort appeals to more kinds of skiers (docs/plan/1_objective.md, Section 1, team 2026-12-09).
- This is a value judgement that data can't confirm, so it is **unverified**.
- **Check:** its effect is tested through the weights (A36). The final map is checked across many weightings of the five terms, and the paper reports how much it changes.

**Source:** docs/plan/1_objective.md, Sections 1 and 3. No outside source.
**Used by:** docs/plan; models/resort/objective (planned).
**Added:** Claude, 2026-12-10, recording the team's plan.

#### A29. Only steepness determines difficulty
**Rule:** A trail's difficulty depends only on its steepness (grade). In particular, its width does not change how hard it is.

**Why:**
- The problem says gradient is "the primary consideration" in a rating (COMAP, 2017).
- **Width has no effect on difficulty in real data:** at 7 resorts (380 runs), no resort rates narrower runs harder. The Spearman correlation of width with rating runs from $-0.11$ to $+0.83$ by resort and is $r_s \approx +0.25$ pooled, so where there is a link, harder runs are *wider* (open expert bowls and faces). Data: data/trail_width_correlations.csv, from the terrain tables of seven master plans (Anchorage Ski Club, 2023; Aspen Skiing Company, 2018; Ecosign Resort Planners, 2018; Eldora Mountain Resort, 2011; Loveland Ski Area, 2013; Mount Sunapee Resort, 2020; Wolf Creek Ski Area, 2012); [docs/notes/trail_width.md](notes/trail_width.md).
- The problem's other rating factors are covered elsewhere: grooming by A70, sharp turns are ruled out by the turn-sharpness rule (A43), and roughness can't be resolved by the elevation data, so it is left to the paper's discussion of weaknesses (Evan, 2026-12-12).
- How steepness becomes a color (the problem's bands applied to the steepest 100 m window) is a modeling decision: [docs/plan/1_objective.md](plan/1_objective.md), Section 2.5.

**Source:** docs/PROBLEM.md; data/trail_widths_7_resorts.csv; [docs/notes/trail_width.md](notes/trail_width.md). APA entries listed below.
**Used by:** every rating (docs/plan/1_objective.md, Section 2.5); A64.
**Added:** Claude, 2026-12-10, as "own color from the steepest section"; restated 2026-12-12 as an assumption (Evan): the color rule moved to the plan, the width evidence moved here from A64.

#### A70. Snow conditions are good and the same on every trail
**Rule:** There is enough snow across the whole property for every trail, and the resort grooms every trail, so snow never limits where a trail can go and never changes how hard a trail is.

**Why:**
- The model uses no snow data and has no snow term (docs/plan/1_objective.md, Section 3), so its results hold only if snow is not better in some places than others.
- Grooming is one of the factors the problem lists as affecting a rating (COMAP, 2017). With every trail groomed it is the same everywhere and can't change a rating.
- **Unverified:** no snow data for the ranch is used. The conventional-wisdom checks report the final map's aspect, since north- and east-facing slopes keep snow longer (A62).

**Source:** docs/PROBLEM.md. COMAP (2017).
**Used by:** A29; docs/plan/1_objective.md (no snow term).
**Added:** Claude, 2026-12-12, from Evan's discussion (grooming and adequate snow are "two parts to the same assumption").

#### A71. Skiers stay within their ability
**Rule:** A skier skis only trails at or below their own ability: a beginner skis only green trails, an intermediate green and blue, an advanced skier any trail.

**Why:**
- The problem's 20 / 40 / 40 mix and the Problem Part 4 survey both split skiers into three ability groups matched to the three colors (COMAP, 2017; docs/PROBLEM.md).
- The effective-color rule (A60) and the Problem Part 4 capacity check (A63) depend on it: a green trail that can only be reached over a black one serves no beginner.
- **Unverified:** some skiers try harder trails. **Sensitivity check (if time allows):** in the Problem Part 4 check, let a share of intermediates ski black and report the change.

**Source:** docs/PROBLEM.md. COMAP (2017).
**Used by:** A60; A63.
**Added:** Claude, 2026-12-12, from Evan's discussion.

#### A72. The topography can't be changed
**Rule:** The mountain's ground surface is not reshaped: trails are cut into the ground as it is, so a trail's grade is the grade of the land under it.

**Why:**
- Every grade, rating and length in the model comes from the elevation data (A37). That is right only if the ground is not reshaped.
- The problem asks the team to "identify potential ski slopes and trails on the property" (COMAP, 2017), not to reshape the mountain.
- **Limit:** real trail building smooths small bumps; that is not modeled.

**Source:** docs/PROBLEM.md. COMAP (2017).
**Used by:** A37; every grade and rating (docs/plan/1_objective.md, Section 2.5).
**Added:** Claude, 2026-12-12, from Evan's discussion ("we cannot change the topography of the mountain").

## References (APA 7th edition)

Outside sources cited by the entries in this file, alphabetical, with the entries that use each in brackets. 

Anchorage Ski Club. (2023). *Arctic Valley master plan 2023* [Prepared by Huddle AK, SE Group, Interior Trails, & McKinley Research Group]. https://arcticvalley.org/wp/wp-content/uploads/2024/11/231009-Arctic-Valley-Master-Plan-Final.pdf [A29]

Aspen Skiing Company. (2018). *Aspen Mountain master development plan 2018*. USDA Forest Service. https://www.fs.usda.gov/media/233276 (Tables II-3 and IV-4 are in the parts at https://www.fs.usda.gov/media/233284 and https://www.fs.usda.gov/media/233288) (The cover names no author, checked 2026-12-12; Aspen Skiing Company, which holds the Aspen Mountain permit, is used as the group author.) [A29]

COMAP. (2017). *HiMCM 2017 problems: Problem B, Ski slope*. https://www.contest.comap.com/highschool/contests/himcm/2017problems.html (copied verbatim in docs/PROBLEM.md; provided data in data/ski_slope_comparison.csv) [A29, A70, A71, A72]

Ecosign Resort Planners. (2018). *Tahoe Donner phase 1–4 technical assessment and resort concept*. https://www.tahoedonner.com/wp-content/uploads/2018/05/Ecosign-Report-for-Tahoe-Donner-2018-04-24.pdf [A29]

Eldora Mountain Resort. (2011). *2011 master plan* [Prepared by SE Group]. https://files.skimap.org/k32v057cdjnm54pq97a24gzr15a4.pdf [A29]

Loveland Ski Area. (2013). *Loveland Ski Area 2013 master plan*. https://skiloveland.com/wp-content/uploads/2015/07/Loveland-Ski-Area-2013-Master-Plan.pdf [A29]

Mount Sunapee Resort. (2020). *Five-year master development plan (2020–2025)*. https://www.nhstateparks.org/getmedia/329167c7-9ae7-444e-80ae-922a997b2a74/Mount-Sunapee_2020-2025-Master-Development-Plan_FINALpg1-55_1.pdf (The cover's "Prepared by" line is blank, checked 2026-12-12; the resort is used as the group author.) [A29]

Wolf Creek Ski Area. (2012). *Wolf Creek Ski Area master development plan: Appendices*. USDA Forest Service, Rio Grande National Forest. https://www.fs.usda.gov/sites/nfs/files/legacy-media/riogrande/WCSA%20MDP%20Appendices.pdf [A29]
