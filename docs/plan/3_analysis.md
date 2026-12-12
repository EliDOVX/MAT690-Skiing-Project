# Part 3: analyzing the optimization's output

Part of the [modeling plan](README.md). This part evaluates what [Part 2](2_optimization.md) produces. It covers:

- the final map against conventional wisdom (Section 2);
- Problem Part 2, the ranking (Section 3);
- the team's problem Part 4, the skier mix (Section 4).

Checks on the quality terms (correlation, drop-one, and the redundancy threshold A50) are in [Part 1](1_objective.md), Section 6; checks on the search itself are in [Part 2](2_optimization.md), Section 9.

---

## 1. What this part receives

- **The final map:** the medoid of the valid runs ([Part 2](2_optimization.md), Section 8).
- **All valid maps,** one per weighting, for analyses of spread across weightings (such as the coverage heat map).
- **The elevation grid and boundary** (A37, A38).

---

## 2. The final map against conventional wisdom (decided)

The paper compares the final map with conventional wisdom about ski areas. This tests the model against things it was never told, which is strong evidence that it works.

**Rules:**
- **Fix the checks before looking at the results,** each as a measured number. Otherwise it is easy to pick checks the map happens to pass.
- **Don't quietly tune the model to pass a check.** If a check prompts a model change, say so in the paper. Keep some checks that never changed the model.
- **Real resort trail maps may be used.** Rule 1 only rules out material about solving this contest problem.
- **Each expectation needs a source.**

**The checks:** six, chosen 2026-12-11, each with a sourced expectation ([A62](#a62-conventional-wisdom-checks)): ridges, aspect, pods, beginner terrain near the base, fall-line alignment by color, and size.

**Result (2026-12-12):** on the final map, 3 of the 5 counted checks are met (ridges, pods, size), and 2 fail (beginner terrain, fall line). The team reports the failures as limitations. Check 2 (aspect) passes but is not counted: the team judged it not useful, because the ranch gives trails essentially one natural direction (decision 2026-12-12). Write-up: [models/resort/analysis/conventional_checks.md](../../models/resort/analysis/conventional_checks.md). Measurement details: A84.

**Also reported, not counted as independent tests:**
- **Difficulty versus terrain** (ground steepness by color): it follows from the rating rule (A29).
- **Ranking:** does the reason the design ranks well or badly match what the map shows (Section 3)?

#### A62. Conventional-wisdom checks
**Rule:** The final map is compared with six checks, each a measured number fixed before results exist. A **ridge cell** is a grid cell higher than both its neighbours along at least one of the grid's two axes.

| # | Check | Measure | Expected | Source |
|---|---|---|---|---|
| 1 | Ridges | share of trail length on ridge cells | low | Föhn & Meister (1983) |
| 2 | Aspect | share of trail length facing north to east, vs the ranch's own share | higher | Arapahoe Basin Ski Area (2025, p. 18); SE Group (2024, p. 13); Brent Harley and Associates (n.d., p. 4-9) |
| 3 | Pods | trail length per platform area; number of separate trail groups; gaps | clusters around lifts | SE Group (2024, p. 7) |
| 4 | Beginner terrain | mean distance and elevation above the base, by color | greens nearest the base | Brent Harley and Associates (n.d., p. 4-3) |
| 5 | Fall line | mean $\cos\theta = g/S$ by color | blacks closest to the fall line | SE Group (2024, p. 7), with $g = S\cos\theta$ |
| 6 | Size | km of trail per 1,000 acres | within 24 to 103 | Wikipedia contributors (n.d.) |

**What the sources say:**
1. Windward ridge crests lose snow to the wind; lee slopes hold about twice the windward depth.
2. North- and northeast-facing slopes are "ideal" for snow retention (Arapahoe Basin); Giants Ridge faces east and northeast "to maximize snow retention"; Big White expects north-facing slopes to hold a high-quality snowpack.
3. Ski areas are planned as "pods", the runs around each lift.
4. Big White's goals include "beginner terrain near the primary staging areas".
5. SE Group's rule to minimize "non-fall-line alignments", combined with the identity $g = S\cos\theta$ ($g$ trail grade, $S$ terrain grade, both in %, $\theta$ the angle from the fall line; [Part 1](1_objective.md), Section 3). Supported, not proven.
6. The comparison resorts' range (data/resorts_wikipedia_comparison.csv).

**Notes:**
- The ridge rule is the simplest local-maximum test on the grid. **Sensitivity check (if time allows):** recompute check 1 comparing each cell with cells two steps away.
- Details: [docs/notes/constants_research.md](../notes/constants_research.md).

**Added:** Claude, 2026-12-10, as [INCOMPLETE]; completed 2026-12-11, approved by Evan.

#### A84. How the A62 checks are measured
**Rule:** A62 fixes what each check measures and what is expected. These details fix how, in `models/resort/analysis/conventional_checks.py`:
- **Trail pieces.** Each trail polyline is cut into pieces of at most 5 m. Shares and means are weighted by horizontal length. Colors are effective colors (A60), as in the skier-mix check (A63); own colors (A29) are reported beside checks 4 and 5 but don't decide them.
- **Ground values.** Ridge flag and aspect come from the 30 m cell containing the piece. Aspect is the direction of steepest descent from central differences; "north to east" is 0° to 90°. Ground grade $S$ (m/m) is bilinear between cell centres. Trail grade $g$ (m/m) is the elevation change over the horizontal length of the grid step the piece lies on.
- **Ranch share** (checks 1 and 2) uses every cell of the property, as A62 says ("the ranch's own share"). The ski-area share (A52 cut) is reported beside it.
- **Check 3.** Trail km per km² of ski area in bands 0–0.25, 0.25–0.5, 0.5–1, 1–2 and over 2 km from the nearest lift line (straight segment from lift bottom to lift top). It is met if the density never rises from one band to the next. Also reported: the number of trail groups (trails linked by trail-to-trail junctions or a shared start platform) and the distance from ski-area cells to the nearest trail (gaps).
- **Check 4.** "The base" is the `base` terminal in layout.csv, the only lift bottom with four lifts. It is met if green has both the smallest mean horizontal distance from it and the smallest mean height above it.
- **Check 5.** $\cos\theta = \min(g/S, 1)$ per piece. It is met if black has the largest mean.
- **Check 6.** Total trail length divided by the problem's 5,500 acres of potential ski slopes (docs/PROBLEM.md). The comparison resorts' range is per skiable acre, and A46 scales by the same number.

**Why:**
- Ranch, base and 5,500 acres are the readings of A62's own words, or the numbers the rest of the model already uses (A46).
- Length weighting makes each check about where skiers are, not about how many trails there are.
- The 5 m step is 1/6 of a cell, so each piece lies in one cell up to rounding. Halving it to 2.5 m moves no share by more than 0.1 percentage point and changes no verdict (checked 2026-12-12; largest change: ridge share 12.39 % to 12.31 %).
- The bands for check 3 double in width. A62's expectation is a pattern (clusters), so the rule is a trend, not a threshold.
- **These details were written after the final map existed.** They are the plainest reading of A62. They were not changed after the results were seen: the run of 2026-12-12 is the first and only one. Two checks fail under them.
- **Sensitivity check.** The same rules were run on all 20 weightings' maps (`--all`). Checks 1, 2, 3 and 6 are met by all 20, check 4 by 6, check 5 by none. By own color instead of effective color, check 5 still fails on the final map: cos θ is 0.61, 0.61 and 0.62, nearly equal.

**Added:** Claude (hopeful-mccarthy session), 2026-12-12.

---

## 3. Ranking against existing resorts (Problem Part 2)

**Method decided (team, 2026-12-09); criteria set 2026-12-12 ([A61](#a61-ranking-criteria)).** What was actually done differs from Section 3.3 in two ways, both recorded in A61: there is **no overall rank** (a rank per category only), and stability is checked **across the 20 valid maps** instead of by leaving categories out.

### 3.1 What the problem asks

- Problem Part 2: "Rank your proposed ski area against existing ski areas/resorts in North American" (COMAP, 2017).
- Problem Part 3: the memo reports "the ranking of your proposed ski area."
- No method is specified, and a full numbered list isn't required. But "rank" appears twice, so the result must include a rank for the design (step 2 below).

### 3.2 Why not rank with the design's own objective

The design was optimized for that objective, so it would score well by construction. The ranking uses external criteria: the comparison data the problem provides.

### 3.3 Method

1. **Rank within each category.** For each criterion, sort the comparison resorts with the design and report the design's position (e.g. "3rd of 17 in vertical drop"). Show the full table, criterion by criterion, in the paper.
2. **Overall rank = simple average of the category ranks.** Every category counts equally; that is the only weighting assumption, stated plainly. The design's position in the list of average ranks is the reported result.
3. **Leave-one-out check:** recompute the overall rank with each category left out in turn, and report the range.

- **Ties:** resorts with equal values share the average of their positions.
- **Left out for simplicity:** dominance counts, random-weight rank distributions, weights fitted to expert ratings.

### 3.4 Ranking criteria (to be discussed, A61)

**Candidates** (columns of `data/ski_slope_comparison.csv`): vertical drop, skiable acres, total km, number of lifts, peak elevation, difficulty mix.

**Issues to settle:**
- **Measure the design like the real resorts:**
  - *Skiable acres:* resorts count bowls, glades and trees, not just cut trails, so the trail footprint understates it. Estimate a comparable figure or leave acres out.
  - *Vertical drop:* the lift-served vertical, highest platform to base.
  - *Lifts:* decide whether more is better (capacity) or worse (cost).
- **Km and the mix** are pass/fail in the design, so its values sit near 160 km and 20/40/40 by construction. Decide whether they count.
- **Only quantities measurable for real resorts** can be used; Q2, Q4 and Q5 can't ([Part 1](1_objective.md), Section 3).

#### A61. Ranking criteria
**Rule:** the design is ranked against the 16 North American resorts of `data/ski_slope_comparison.csv` in three categories, each separately. Higher is better in all three, and ties share a rank.

| Category | Resorts | Design |
|---|---|---|
| Vertical drop (m) | `peak_elev_m` − `base_elev_m` | highest minus lowest point of its trails |
| Skiable acres | `skiable_acres` | land within $\omega/2$ of any trail center line, overlaps counted once; $\omega = 89$ m, the resorts' median of skiable acres × 4,046.86 / (km of trail × 1,000) |
| Terrain per lift (km) | `slopes_total_km` / `lifts` | km of trail / 14 lifts |

- **Not ranked:** total km and the color mix, because the design meets them by construction (pass/fail rules). Peak elevation and the number of lifts on its own are not ranked either; the analysis uses vertical drop and terrain per lift instead.
- **No overall rank:** the categories measure different things, and averaging their ranks would add a weighting with no source.
- **Stability:** every one of the 20 valid maps is ranked the same way. The skiable-acres width is also varied to the 25th and 75th percentile (72 and 119 m).
- **Implemented in** `models/resort/analysis/rank.py`; results in `models/resort/analysis/report/final_map_analysis.md`, Section 2, and paper Section 6.3–6.4.

**Why:**
- Each category uses only spreadsheet columns plus the map, so the design is measured the same way as the resorts (Section 3.4).
- Calibrating $\omega$ on the resorts counts the design's trails the way the resorts' acreage relates to their trails. The resorts' acres include glades and bowls, so the raw corridor area would understate the design.
- Lifts are measured per km of trail, so more terrain per lift counts as better. This leaves out lift capacity, which the spreadsheet lacks; the paper states it as a limit.

**Added:** Claude, 2026-12-10, at Evan's request, as [INCOMPLETE]. **Completed 2026-12-12:** a teammate's session (vigilant-mccarthy) built the ranking with these criteria. A team member asked this session ("find what the ranking criteria are from what our teammate did") to record them as A61 (docs/DECISIONS.md).

### 3.5 Other points

- **Comparison set:** the problem's 16 North American resorts (`data/ski_slope_comparison.csv`). The earlier objective-weights model ranked 5th of 17 against it but 17th of 36 against a larger set, so the paper should say the rank depends on the set. "Don't mass-collect data" (`CLAUDE.md`) applies to any additions.
- **Limits:** the design is a plan and the others exist. Snow, lodging, crowds and reputation aren't measured.
- **Olympic venues:** the spreadsheet also lists three; comparing the design's Olympic courses with them on vertical drop is a natural separate check.

---

## 4. Skier mix (Problem Part 4, added by the team)

**Do this last** (team, 2026-12-09). It analyzes the result rather than being part of the model, and gets its own section in the paper.

- **The question:** can the resort serve a 50 % beginner, 35 % intermediate, 15 % advanced customer mix without changing the trail mix ([`docs/PROBLEM.md`](../PROBLEM.md))?
- **Method:** a terrain-capacity check ([A63](#a63-problem-part-4-skier-mix-method)). The resort copes if it can hold at least as many skiers under the survey mix as under a typical 20 / 60 / 20 market.
- **Colors:** effective colors (A60), so every green counted is reachable on green and has a green way back.
- **Earlier version:** `models/objective_weights/skier_mix.py`, results in `models/objective_weights/results/SKIER_MIX.md` (removed from main 2026-12-12; in git history at commit eda133c). It must be redone on the final map from this plan.

#### A63. Problem Part 4 skier-mix method
**Rule:** The problem Part 4 check on the final map uses terrain capacity:
1. **Ability:** beginners ski only green, intermediates green and blue, advanced skiers everything; each group only on trails it can reach from the base and ski back down from without harder terrain. Colors are effective colors (A60), so every effective green is reachable on green and has a green way back down; this step removes no trail.
2. **Densities:** 12, 6 and 4 skiers per acre at one time on green, blue and black (Aspen Skiing Company, 2018, Table II-3, low end).
3. **Capacity:** the most skiers $N_{\max}$ the terrain holds for a customer mix (formula below).
4. **Test:** the resort accommodates the 50 / 35 / 15 survey mix if its $N_{\max}$ is at least that of a typical 20 / 60 / 20 market (Aspen Skiing Company, 2018, Table IV-4, grouped).

**The formula:** with $C_g$, $C_b$, $C_k$ the skiers the green, blue and black terrain hold at once (area × density; area = trail length × corridor width, A64 to A66), and $f_1$, $f_2$ the shares of beginners and of beginners plus intermediates,
$$N_{\max} = \min\left(\frac{C_g}{f_1},\ \frac{C_g + C_b}{f_2},\ C_g + C_b + C_k\right).$$
- **Necessary:** each group can only use its colors.
- **Sufficient:** place beginners on green, then intermediates on the remaining green and blue, then advanced skiers anywhere.
- Survey mix: $f_1 = 0.50$, $f_2 = 0.85$. Typical market: $f_1 = 0.20$, $f_2 = 0.80$.

**Why:**
- The ability rule follows the problem's rating system (COMAP, 2017).
- The densities and typical market come from Aspen's master plan (Aspen Skiing Company, 2018); these are the values the earlier objective-weights model used.
- **No threshold in step 4:** "adequate" is read as "the survey mix doesn't reduce how many skiers the resort can hold, compared with a typical market".
- **The earlier lift check is dropped:** its key assumption (every skier rides lifts equally often) had no source and was only a supporting check.

**Worked example (illustration):** 200 km at exactly 20/40/40 with a 55 m average corridor gives $C_g = C_b = 6{,}523$ and $C_k = 4{,}349$. The survey mix holds 13,046 skiers (beginners bind); the typical market holds 16,308 (intermediates bind). So the answer there would be no.

**Limits:**
- Corridor area overstates trail area (A64), but widths don't depend on color, so the comparison is affected much less than the totals.
- One resort's densities are applied to another.
- It counts skiers at one moment, not per day.
- **Sensitivity check (if time allows):** repeat with Aspen's high densities (25, 15, 10 skiers per acre).

**Source:** docs/PROBLEM.md (Problem Part 4); Aspen Tables II-3 and IV-4 (https://www.fs.usda.gov/media/233284, https://www.fs.usda.gov/media/233288); models/objective_weights/results/SKIER_MIX.md (removed from main 2026-12-12; in git history at commit eda133c).
**Added:** Claude, 2026-12-10, as [INCOMPLETE]; completed 2026-12-12, approved by Evan ("commit"); amended for A60 the same day.

## References (APA 7th edition)

Outside sources cited in this document, alphabetical, with the entries that use each in brackets. 

Arapahoe Basin Ski Area. (2025). *Arapahoe Basin Ski Area master development plan* [Prepared by SE Group]. USDA Forest Service, White River National Forest. https://www.fs.usda.gov/media/255839 [A62]

Aspen Skiing Company. (2018). *Aspen Mountain master development plan 2018*. USDA Forest Service. https://www.fs.usda.gov/media/233276 (Tables II-3 and IV-4 are in the parts at https://www.fs.usda.gov/media/233284 and https://www.fs.usda.gov/media/233288) (The cover names no author, checked 2026-12-12; Aspen Skiing Company, which holds the Aspen Mountain permit, is used as the group author.) [A63]

Brent Harley and Associates. (n.d.). *Big White Ski Resort master plan (draft), Section 4: Ski resort master plan*. Province of British Columbia, Mountain Resorts Branch. https://www2.gov.bc.ca/assets/gov/farming-natural-resources-and-industry/natural-resource-use/all-seasons-resorts/big-white-project-review/big_white_ski_resort_master_plan_draft_section_4.pdf [A62]

COMAP. (2017). *HiMCM 2017 problems: Problem B, Ski slope*. https://www.contest.comap.com/highschool/contests/himcm/2017problems.html (copied verbatim in docs/PROBLEM.md; provided data in data/ski_slope_comparison.csv) [A62, A63]

Föhn, P. M. B., & Meister, R. (1983). Distribution of snow drifts on ridge slopes: Measurements and theoretical approximations. *Annals of Glaciology, 4*, 52–57. https://doi.org/10.3189/S0260305500005231 [A62]

SE Group. (2024). *Giants Ridge mountain operations assessment*. Minnesota Iron Range Resources and Rehabilitation. https://mn.gov/irrrb/assets/2024%20Giants%20Ridge%20Mountain%20Operations%20Assessment%20FINAL_tcm1047-767841.pdf [A62]

Wikipedia contributors. (n.d.). Comparison of North American ski resorts. In *Wikipedia*. Retrieved November 30, 2026, from https://en.wikipedia.org/wiki/Comparison_of_North_American_ski_resorts [A62]
