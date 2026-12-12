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

**Method chosen 2026-12-12 (A63):** a capacity check that reuses the earlier per-color densities (archived A22 to A24) and drops the old reach rule (A25). The resort copes if the number of skiers it can hold under the survey mix is at least the number under the 20/40/40 mix. Colors are effective colors (A60, 2026-12-12), so every green counted is already reachable on green; the check still needs a green way back.

---

## 5. Values still to choose

Each needs a justification that meets the standard in `CLAUDE.md`, or an **unverified** label and a sensitivity check. Once a value is chosen, number it in [`docs/ASSUMPTIONS.md`](../ASSUMPTIONS.md).

- How ridge cells and slope faces are defined for the analysis in Section 2. **Chosen 2026-12-11 (A62).**
- The source for each conventional expectation in Section 2. **Chosen 2026-12-11 (A62).**
- The ranking criteria (Section 3.4), and for each one how the design's value is measured so it's comparable with the real resorts.
- Whether lifts count as better or worse, and whether km and the mix are included (Section 3.4).
