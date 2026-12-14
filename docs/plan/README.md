# Modeling plan

Agreed by the team in discussions with the setup session (2026-12-09). It is the reference for any agent implementing or changing the model. Earlier versions were a single file, `docs/optimization_plan.md` (removed 2026-12-12).

**Note for readers of the final paper:** the paper lists 9 pass/fail rules, numbered 1 to 9; this plan lists 10 conditions, the sixth being "rated by steepest section", which the paper treats as the definition of a trail's color rather than a rule. The paper also calls Problem Part 4 the "Teacher extension" and letters its appendices A to E. The paper does not cite A-numbers; they are used only in the working documents (`docs/`, `models/`).

The model has three separate parts. Keep them separate in the documents, the code and the task board.

| Part | What it does | Document | Status |
|---|---|---|---|
| 1. Objective and valid weights | Defines what counts as a valid map, how valid maps are scored, and the range of weights to sample | [1_objective.md](1_objective.md) | Decided; weight ranges chosen 2026-12-12 (A51) |
| 2. Optimization | Builds and searches maps under each sampled weighting, then combines the results into one final map | [2_optimization.md](2_optimization.md) | Decided |
| 3. Analysis of the output | Analyzes the final map: the ranking (problem Part 2), skier mix (team's problem Part 4), and comparison with conventional wisdom | [3_analysis.md](3_analysis.md) | Decided; carried out on the final map (ranking in three categories, A61) |

**How the parts connect:**
1. Part 1 provides: the pass/fail conditions, the quality terms $Q_1$ to $Q_5$ with their scaling, and the rule for sampling weightings.
2. Part 2 uses those to produce one optimized map per weighting, discards invalid ones, and takes the medoid as the final map.
3. Part 3 takes the final map, and all valid maps where needed, and evaluates them.

Decisions behind the plan are in [`docs/DECISIONS.md`](../DECISIONS.md). Each modeling decision (rule, constant or setting) is written in the part that uses it, with its A-number and justification; each part ends with a short list of values still open. Only assumptions, claims about the world the results depend on, are in [`docs/ASSUMPTIONS.md`](../ASSUMPTIONS.md) (Evan, 2026-12-12).

## The whole plan in one document

[preliminary_plan.md](preliminary_plan.md) (and its PDF, [preliminary_plan.pdf](preliminary_plan.pdf)) puts all three parts into one document in reading order, for sharing with the team. It's a summary of the files above as of 2026-12-09. **If it and the part files disagree, the part files win.** When the plan changes, update the part files first, then this document, and rebuild the PDF with `bash docs/plan/build_preliminary_plan.sh` (needs pandoc, Node with Playwright, and network access for KaTeX).

## Code layout for the model

When the model is built, put it in `models/resort/` with one folder per part. Each folder's README says which section of the plan it implements.

```
models/resort/
  README.md         write-up of the whole model, linking to each part
  objective/        Part 1: pass/fail checks, quality terms, scaling, weight sampling
  optimization/     Part 2: platforms, lifts, trail representation, Olympic stage,
                    annealing, repair, hill-climb, strict check, medoid
  analysis/         Part 3: conventional-wisdom checks, ranking, skier mix
  results/          outputs (CSV and Markdown), with subfolders by part if needed
```

Figures go in `figures/resort/`.

## Relation to the earlier models

The two earlier models (`models/objective_weights/`, `models/trail_design/`) did not follow this plan, and the plan's model (`models/resort/`) reuses none of their code. They were removed from main 2026-12-12; in git history at commit eda133c.

