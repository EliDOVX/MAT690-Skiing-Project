# Part 3: analyzing the optimization's output

Part of the [modeling plan](README.md). This part takes what [Part 2](2_optimization.md) produces (the final map, the medoid of all valid runs, plus every valid run) and evaluates it. It covers Part II of the problem (the ranking) and the team's Part IV (skier mix). It also covers the analysis against conventional wisdom.

The quality-term checks (correlation and drop-one) belong to [Part 1](1_objective.md), Section 6, and the checks on the search itself to [Part 2](2_optimization.md), Section 9.

---

## 1. What this part receives

- The final map: the medoid of the valid runs ([Part 2](2_optimization.md), Section 8).
- All the valid maps, one per weighting, for analyses that show spread across weightings, such as the coverage heat map.
- The elevation grid and the boundary used by Parts 1 and 2.

---

## 2. The final map against conventional wisdom (decided)

The team agreed that the paper analyzes the final map alongside the ranking, to see whether it matches conventional wisdom about ski areas. This tests the model against things it was never told, which is strong evidence that it works.

**Rules:**
- **Fix the list of checks before looking at the results,** and make each one a measured number where possible. Otherwise it's easy to pick the checks the map happens to pass.
- **Don't quietly tune the model to pass a check.** If a check shows something clearly unrealistic and the model is changed because of it, say in the paper which check prompted the change. Keep at least some checks that were never used to change the model.
- Comparing with real resort trail maps is allowed. Rule 1 only rules out material about solving this contest problem.
- Each "conventional expectation" below needs a source before it's used in the paper.

**Candidate checks:**

| Check | How to measure | Conventional expectation (to confirm with a source) |
|---|---|---|
| Ridge lines | Find ridge cells from the elevation data; share of trail length on them | Ridges are windy and often have thin snow, so trails tend to sit on the faces below them. Lifts and access routes often use ridges. |
| Which way slopes face | Share of trail length on north- and east-facing slopes | These hold snow better in the northern hemisphere. A good test, since the model ignores snow. |
| Clustering versus cohesion | Trail coverage on the grid: separate groups of trails, gaps, distances between them | Resorts are usually grouped around each lift. Clusters around platforms are expected; clusters elsewhere, or big gaps, are suspect. |
| Beginner terrain | Average distance and elevation from the base, by color | Greens are usually near the base. |
| Difficulty versus terrain | Steepness of the ground under each color | Blacks on the steepest faces. |
| Shape by color | Fall-line alignment by color | Blacks near the fall line; greens traversing. |
| Size | The design's km of trail per 1,000 acres, against the comparison resorts (24 to 103, median about 45) | Within the range of real resorts. Total length has no quality term, so this checks it ([Part 1](1_objective.md), Section 4, Q3). |
| Ranking | The rank and what drives it | Does the reason it ranks well or badly match what the map shows? |

---

## 3. Ranking against existing resorts (Part II of the problem)

**Method decided (team, 2026-12-09). The ranking criteria are still to be discussed.**

### 3.1 What the problem asks

- Part II: "Rank your proposed ski area against existing ski areas/resorts in North American."
- Part III: the memo reports "the ranking of your proposed ski area."

The problem doesn't ask for a full numbered list of resorts, and doesn't specify a method. But it says "rank" twice, so the result must include a rank for the design, not only a comparison. That's the reason for the overall rank in step 2.

### 3.2 Why not rank with the design's own objective

The design was optimized for that objective, so it would score well by construction. The ranking uses external criteria instead: the comparison data the problem provides.

### 3.3 Method

1. **Rank within each category.** For each ranking criterion, sort the comparison resorts together with the design, and report the design's position, for example "3rd of 17 in vertical drop." This is a step-by-step profile of where the design is strong and weak, and every number in it is an actual rank. Show the full table, criterion by criterion, in the paper.
2. **Overall rank: the simple average of the design's category ranks.** Every category counts equally. That's the only weighting assumption, and it's stated plainly in the paper. This is the number the memo reports. The overall ranking places every resort by its average rank, and the design's position in that list is the reported result.
3. **Leave-one-out check:** recompute the overall rank with each category left out in turn. If it barely moves, no single category is driving it. Report the range.

**Ties:** resorts with equal values in a category share the average of the positions they occupy.

Deliberately left out to keep it simple: dominance counts, random-weight rank distributions, and weights fitted to expert ratings.

### 3.4 Ranking criteria (to be discussed)

Candidates are the columns of the comparison spreadsheet (`data/ski_slope_comparison.csv`):
- vertical drop (from peak and base elevation)
- skiable acres
- total km of slopes
- number of lifts
- peak elevation
- difficulty mix

**Issues the discussion has to settle:**
- **Measure the design the same way the real resorts are measured.**
  - Skiable acres: real resorts count bowls, glades and trees, not only cut trails. The design's trail footprint would understate it. Either estimate a comparable figure or leave acres out, and say which.
  - Vertical drop: the design's lift-served vertical, from the highest platform to the base.
  - Lifts: the hand-placed lifts. Decide whether more lifts counts as better (capacity) or worse (cost).
- **Km and the 20/40/40 mix** are pass/fail conditions in the design, so its values sit near the minimum and the target by construction. Decide whether these categories go in the average.
- Only quantities that can be measured for real resorts can be used. The quality terms Q2, Q4 and Q5 can't ([Part 1](1_objective.md), Section 3).

### 3.5 Other points

- **Comparison set:** the problem's "partial list of North American ski resorts with comparison data" (the 16 North American rows of `data/ski_slope_comparison.csv`). The earlier objective-weights model ranked 5th of 17 against this set but 17th of 36 against a larger one, so the paper should say the rank depends on the set. The "Don't mass-collect data" standard in `CLAUDE.md` applies to any additions.
- **Limits to state in the paper:** the design is a plan and the others exist. Things that drive real-world ratings, such as snow, lodging, crowds and reputation, aren't measured here.
- **Olympic venues:** the spreadsheet also lists three Olympic venues. Comparing the design's Olympic courses with them on vertical drop is a natural separate check.
- The ranking is analyzed together with the conventional-wisdom checks (Section 2): does the reason the design ranks well or badly match what the map shows?

---

## 4. Skier mix (Part IV, added by the team)

**Do this only after everything else is done** (team, 2026-12-09). It analyzes the result rather than being part of the model, so it belongs in this part, but it gets its own section in the paper.

Part IV ([`docs/PROBLEM.md`](../PROBLEM.md)) asks whether the resort can serve a customer mix of 50 % beginner, 35 % intermediate and 15 % advanced without changing the trail mix. A check already exists for the earlier objective-weights design (`models/objective_weights/skier_mix.py`, results in `models/objective_weights/results/SKIER_MIX.md`). **It has to be redone on the final map from this plan.** Its method is a reasonable starting point, but it needs reviewing against the standards in `CLAUDE.md` first.

**Method chosen 2026-12-12 (A63):** a capacity check that uses Aspen's planning densities and typical market (the values the earlier objective-weights model used) and drops that model's lift check. The resort copes if the number of skiers it can hold under the survey mix is at least the number under the 20/40/40 mix. Colors are effective colors (A60, 2026-12-12), so every green counted is already reachable on green; the check still needs a green way back.

---

## 5. Values still to choose

Each needs a justification that meets the standard in `CLAUDE.md`, or an **unverified** label and a sensitivity check. Once a value is chosen, number it in [`docs/ASSUMPTIONS.md`](../ASSUMPTIONS.md).

- How ridge cells and slope faces are defined for the analysis in Section 2. **Chosen 2026-12-11 (A62).**
- The source for each conventional expectation in Section 2. **Chosen 2026-12-11 (A62).**
- The ranking criteria (Section 3.4), and for each one how the design's value is measured so it's comparable with the real resorts. **[INCOMPLETE] (A61, Section 5.1; deferred).**
- Whether lifts count as better or worse, and whether km and the mix are included (Section 3.4).

### 5.1 Analysis settings (moved from docs/ASSUMPTIONS.md, 2026-12-12)

The rules for analysing the final map. Moved here from [`docs/ASSUMPTIONS.md`](../ASSUMPTIONS.md) at Evan's request (2026-12-12), like the constants moved into [Part 1](1_objective.md) and [Part 2](2_optimization.md). Each keeps its number and full text; ASSUMPTIONS.md keeps a stub. A50's threshold is applied in [Part 1](1_objective.md), Section 6, to the quality terms. **A61 is [INCOMPLETE]** (deferred by Evan, 2026-12-12): no value yet, and no model code may use it. Outside sources are in [References](#references-apa-7th-edition) at the end of this document.

| No. | Rule | Value | Status |
|---|---|---|---|
| A50 | Redundancy threshold for quality terms | $\lvert r\rvert \ge 0.7$ | Chosen |
| A61 | Ranking criteria; whether lifts, km and the mix count | none yet (deferred) | **[INCOMPLETE]** |
| A62 | Conventional-wisdom checks | six measured checks, fixed before results | Chosen |
| A63 | Part IV skier-mix method | terrain capacity, survey vs typical market | Chosen |

#### A50. Two quality terms are called redundant when the absolute value of their correlation across the optimized maps is 0.7 or more, $\lvert r \rvert \ge 0.7$.
- Justification: **How it is used.** The plan computes the correlation $r$ between every pair of quality terms across the optimized maps (one per weighting), and also across random valid maps as a baseline (docs/plan/1_objective.md, Section 6). A flagged pair is merged, one term is dropped, or both are kept with an explanation in the paper; the drop-one test then shows whether each term changes the final map. **Why 0.7 (source):** in a large simulation study of correlated variables, the common rule of thumb of a pairwise correlation of 0.7 "was an appropriate indicator for when collinearity begins to severely distort model estimation" (Dormann et al., 2013). Their setting is regression rather than a weighted objective, but the concern is the same: two variables that move together blur what each one contributes, and their shared idea gets double weight. **In plain terms:** at $\lvert r\rvert = 0.7$ one term accounts for about half the variation of the other ($0.7^2 = 0.49$). **Limit:** correlation only detects straight-line links, which is why the plan pairs it with the drop-one test. **Sensitivity check (if time allows):** report which pairs would be flagged at 0.5 and at 0.8.
- Source (if any): Dormann, C. F., et al. (2013), Ecography 36, 27–46, https://doi.org/10.1111/j.1600-0587.2012.07348.x; docs/plan/1_objective.md §6, §7. **APA references:** Dormann et al. (2013) (full entries in [References](#references-apa-7th-edition) at the end of this file).
- Used by: docs/plan; models/resort/objective (planned)
- Added by / date: Claude (Evan's objective-model session) 2026-12-10 as [INCOMPLETE], at Evan's request; completed 2026-12-12 by Claude (Evan's blocker-recommendations session), value approved by Evan ("commit", 2026-12-12) after a detailed write-up of each option
- Moved: from docs/ASSUMPTIONS.md to this document on 2026-12-12 at Evan's request (text unchanged; links adjusted). The number stays A50; ASSUMPTIONS.md keeps a stub.

#### A61. [INCOMPLETE] The ranking criteria, and whether lifts, km and the mix count.
- Justification: **Incomplete: no value chosen yet.** Controls: which spreadsheet categories the design is ranked on and in which direction. Still open because: team discussion. Archived candidate: A21 (min-max method the plan replaced). The justification is written when the value is chosen.
- Source (if any): docs/plan/3_analysis.md §3.4, §5; task in docs/TASKS.md: Open questions: "Ranking criteria"; Part 3: "Implement the ranking"
- Used by: none until completed (no model code may use it); planned for models/resort
- Added by / date: Claude (Evan's objective-model session) 2026-12-10, at Evan's request
- Moved: from docs/ASSUMPTIONS.md to this document on 2026-12-12 at Evan's request (text unchanged; links adjusted). The number stays A61; ASSUMPTIONS.md keeps a stub.

#### A62. The final map is compared with six conventional-wisdom checks, each a measured number fixed before results exist: (1) ridges, (2) aspect, (3) pods, (4) beginner terrain near the base, (5) fall-line alignment by color, (6) size. A ridge cell is a grid cell higher than both its neighbours along at least one of the grid's two axes.
- Justification: Each check's expected result has a cited source (docs/plan/3_analysis.md, Section 2 requires one):
  1. **Ridges:** share of trail length on ridge cells; expected low. Windward ridge crests lose snow to the wind and lee slopes hold about twice the windward snow depth (Föhn & Meister, 1983).
  2. **Aspect:** share of trail length on slopes facing north to east, compared with the share of the ranch's own ground facing that way; expected higher. North- and northeast-facing slopes are described as ideal for snow retention (Arapahoe Basin Ski Area, 2025, p. 18); Giants Ridge's terrain faces east and northeast "to maximize snow retention" (SE Group, 2024, p. 13); Big White's plan expects north-facing slopes to hold a high-quality snowpack (Brent Harley and Associates, n.d., p. 4-9).
  3. **Pods:** trail length per platform's area, number of separate trail groups, and gaps; expected clusters around lifts. Ski areas are planned as "pods", the runs around each lift (SE Group, 2024, p. 7).
  4. **Beginner terrain:** mean distance and elevation above the base, by color; expected greens nearest the base. Big White's goals include providing "beginner terrain near the primary staging areas" (Brent Harley and Associates, n.d., p. 4-3).
  5. **Fall line:** mean alignment $\cos\theta = g/S$ by color ($g$ trail grade, $S$ terrain grade, both in %); expected blacks closest to the fall line. Supported, not proven, by SE Group's rule to minimize "non-fall-line alignments" (SE Group, 2024, p. 7) combined with the identity $g = S\cos\theta$ (docs/plan/1_objective.md, Section 3).
  6. **Size:** km of trail per 1,000 acres; expected within the comparison resorts' range, 24 to 103 (data/resorts_wikipedia_comparison.csv; Wikipedia contributors, n.d.).
  The plan's "difficulty versus terrain" check (ground steepness by color) follows from the rating rule (A29), so it is reported but not counted as an independent test. The ridge-cell rule is the simplest local-maximum test on the elevation grid; **sensitivity check (if time allows):** report check 1 with ridge cells found by comparing each cell with the cells two steps away instead of one. Details: [docs/notes/constants_research.md](../notes/constants_research.md).
- Source (if any): Föhn, P. M. B., and Meister, R. (1983), Distribution of snow drifts on ridge slopes: measurements and theoretical approximations, *Annals of Glaciology* 4, 52–57, https://doi.org/10.3189/S0260305500005231; Arapahoe Basin MDP 2025, p. 18, https://www.fs.usda.gov/media/255839; SE Group 2024, pp. 7, 13 (Giants Ridge, link in A41); Brent Harley and Associates, *Big White Ski Resort Master Plan (Draft), Section 4*, Province of British Columbia, pp. 4-3, 4-9, https://www2.gov.bc.ca/assets/gov/farming-natural-resources-and-industry/natural-resource-use/all-seasons-resorts/big-white-project-review/big_white_ski_resort_master_plan_draft_section_4.pdf; docs/plan/3_analysis.md §2. **APA references:** Arapahoe Basin Ski Area (2025); Brent Harley and Associates (n.d.); Föhn & Meister (1983); SE Group (2024); Wikipedia contributors (n.d.) (full entries in [References](#references-apa-7th-edition) at the end of this file).
- Used by: docs/plan; models/resort/analysis (planned)
- Added by / date: Claude (Evan's objective-model session) 2026-12-10 as [INCOMPLETE]; completed by Claude (Evan's constants-research session) 2026-12-11; values approved by Evan 2026-12-11 (rounded at his request)
- Moved: from docs/ASSUMPTIONS.md to this document on 2026-12-12 at Evan's request (text unchanged; links adjusted). The number stays A62; ASSUMPTIONS.md keeps a stub.

#### A63. The Part IV skier-mix check on the final map uses terrain capacity: (1) beginners ski only green, intermediates green and blue, advanced skiers all trails, each group only on trails it can reach from the base and ski back down from without harder terrain (from the earlier objective-weights model); colors are effective colors (A60, amended 2026-12-12), so every effective green is already reachable on green and this step only removes greens with no green way back; (2) planning densities of 12, 6 and 4 skiers per acre at one time on green, blue and black (Aspen Skiing Company, 2018, Table II-3, low end); (3) the most skiers $N_{\max}$ the terrain holds for a customer mix; (4) the resort accommodates the 50 / 35 / 15 survey mix adequately if its $N_{\max}$ is at least that of a typical 20 / 60 / 20 market (Aspen Skiing Company, 2018, Table IV-4, grouped). The earlier model's lift check is not used.
- Justification: **Step 3, the formula.** With $C_g$, $C_b$, $C_k$ the skiers the green, blue and black terrain hold at once (area times density; area is trail length times corridor width, A64 to A66), and $f_1$, $f_2$ the shares of beginners and of beginners plus intermediates: $N_{\max} = \min\left(C_g/f_1,\ (C_g + C_b)/f_2,\ C_g + C_b + C_k\right)$. The three conditions are necessary (each group can only use its colors) and sufficient (place beginners on green, then intermediates on the remaining green and blue, then advanced skiers anywhere). For the survey mix $f_1 = 0.50$, $f_2 = 0.85$; for the typical market $f_1 = 0.20$, $f_2 = 0.80$. **Sources for the kept parts:** the ability rule follows the problem's rating system (COMAP, 2017); the densities are the low (planning) end of Aspen's ranges by ability, Table II-3, and the typical market is Aspen's market table, Table IV-4, combined into three groups (Aspen Skiing Company, 2018). **Why step 4 has no threshold:** "adequate" is read as "the survey mix does not reduce how many skiers the resort can hold, compared with a typical market", so no extra constant is needed. **Why the lift check is dropped:** its key assumption (every skier rides lifts equally often) has no source and was labelled unverified, and it was only a supporting check. **Worked example (illustration):** 200 km at exactly 20/40/40 with a 55 m average corridor gives $C_g = C_b = 6{,}523$ and $C_k = 4{,}349$; the survey mix holds 13,046 skiers (beginners bind) and the typical market 16,308 (intermediates bind), so the answer there would be no. **Limits to state:** corridor area overstates trail area (A64), but widths do not depend on color, so the comparison in step 4 is affected much less than the totals; densities from one resort are applied to another; the check counts skiers at one moment, not per day. Which trails each group can reach depends on the branch-trail rule (A60, being handled by a teammate). **Sensitivity check (if time allows):** repeat with the high end of Aspen's density ranges (25, 15, 10 skiers per acre). Done last, on the final map (docs/plan/3_analysis.md, Section 4).
- Source (if any): docs/PROBLEM.md (Part IV); Aspen Mountain Master Development Plan 2018, Tables II-3 and IV-4, https://www.fs.usda.gov/media/233284 and https://www.fs.usda.gov/media/233288; models/objective_weights/results/SKIER_MIX.md (earlier method). **APA references:** Aspen Skiing Company (2018); COMAP (2017) (full entries in [References](#references-apa-7th-edition) at the end of this file).
- Used by: docs/plan; models/resort/analysis (planned)
- Added by / date: Claude (Evan's objective-model session) 2026-12-10 as [INCOMPLETE], at Evan's request; completed 2026-12-12 by Claude (Evan's blocker-recommendations session), value approved by Evan ("commit", 2026-12-12) after a detailed write-up of each option
- Moved: from docs/ASSUMPTIONS.md to this document on 2026-12-12 at Evan's request (text unchanged; links adjusted). The number stays A63; ASSUMPTIONS.md keeps a stub.

## References (APA 7th edition)

Outside sources used by the entries in Section 5.1, in APA 7th edition, alphabetical, with the entries that use each in brackets. Copied from [`docs/ASSUMPTIONS.md`](../ASSUMPTIONS.md) on 2026-12-12; add new sources for these entries here.

Arapahoe Basin Ski Area. (2025). *Arapahoe Basin Ski Area master development plan* [Prepared by SE Group]. USDA Forest Service, White River National Forest. https://www.fs.usda.gov/media/255839 [A62]

Aspen Skiing Company. (2018). *Aspen Mountain master development plan 2018*. USDA Forest Service. https://www.fs.usda.gov/media/233276 (Tables II-3 and IV-4 are in the parts at https://www.fs.usda.gov/media/233284 and https://www.fs.usda.gov/media/233288) [A63] *Check: the cover names no author; Aspen Skiing Company holds the Aspen Mountain permit.*

Brent Harley and Associates. (n.d.). *Big White Ski Resort master plan (draft), Section 4: Ski resort master plan*. Province of British Columbia, Mountain Resorts Branch. https://www2.gov.bc.ca/assets/gov/farming-natural-resources-and-industry/natural-resource-use/all-seasons-resorts/big-white-project-review/big_white_ski_resort_master_plan_draft_section_4.pdf [A62]

COMAP. (2017). *HiMCM 2017 problems: Problem B, Ski slope*. https://www.contest.comap.com/highschool/contests/himcm/2017problems.html (copied verbatim in docs/PROBLEM.md; provided data in data/ski_slope_comparison.csv) [A63]

Dormann, C. F., Elith, J., Bacher, S., Buchmann, C., Carl, G., Carré, G., García Marquéz, J. R., Gruber, B., Lafourcade, B., Leitão, P. J., Münkemüller, T., McClean, C., Osborne, P. E., Reineking, B., Schröder, B., Skidmore, A. K., Zurell, D., & Lautenbach, S. (2013). Collinearity: A review of methods to deal with it and a simulation study evaluating their performance. *Ecography, 36*(1), 27–46. https://doi.org/10.1111/j.1600-0587.2012.07348.x [A50]

Föhn, P. M. B., & Meister, R. (1983). Distribution of snow drifts on ridge slopes: Measurements and theoretical approximations. *Annals of Glaciology, 4*, 52–57. https://doi.org/10.3189/S0260305500005231 [A62]

SE Group. (2024). *Giants Ridge mountain operations assessment*. Minnesota Iron Range Resources and Rehabilitation. https://mn.gov/irrrb/assets/2024%20Giants%20Ridge%20Mountain%20Operations%20Assessment%20FINAL_tcm1047-767841.pdf [A62]

Wikipedia contributors. (n.d.). Comparison of North American ski resorts. In *Wikipedia*. Retrieved November 30, 2026, from https://en.wikipedia.org/wiki/Comparison_of_North_American_ski_resorts [A62]
