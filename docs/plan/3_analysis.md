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
| Ranking | The rank and what drives it | Does the reason it ranks well or badly match what the map shows? |

---

## 3. Ranking against existing resorts (Part II of the problem; under discussion)

**Not decided.** The team is discussing how to rank the design (2026-12-09).

Agreed so far:
- Ranking with the design's own objective alone makes limited sense. The design was optimized for that objective, so it would score well by construction.
- The ranking is analyzed together with the conventional-wisdom checks (Section 2).

Constraints that apply whatever method is chosen:
- The problem provides the comparison set: the "partial list of North American ski resorts with comparison data" (`data/ski_slope_comparison.csv`).
- Only quantities that can be measured for real resorts can be used. The quality terms Q2, Q4 and Q5 can't ([Part 1](1_objective.md), Section 3).
- The "Don't mass-collect data" standard in `CLAUDE.md` applies.

---

## 4. Skier mix (Part IV, added by the team)

Part IV ([`docs/PROBLEM.md`](../PROBLEM.md)) asks whether the resort can serve a customer mix of 50 % beginner, 35 % intermediate and 15 % advanced without changing the trail mix. A check already exists for the earlier objective-weights design (`models/objective_weights/skier_mix.py`, results in `models/objective_weights/results/SKIER_MIX.md`). **It has to be redone on the final map from this plan.** Its method is a reasonable starting point, but it needs reviewing against the standards in `CLAUDE.md` first.

---

## 5. Values still to choose

Each needs a justification that meets the standard in `CLAUDE.md`, or an **unverified** label and a sensitivity check. Once a value is chosen, number it in [`docs/ASSUMPTIONS.md`](../ASSUMPTIONS.md).

- How ridge cells and slope faces are defined for the analysis in Section 2.
- The source for each conventional expectation in Section 2.
- The ranking method and its inputs (Section 3), once decided.
