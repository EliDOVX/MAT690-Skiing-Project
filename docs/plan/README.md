# Modeling plan

Agreed by the team in discussions with the setup session (2026-12-09). It is the reference for any agent implementing or changing the model. Earlier versions were a single file, `docs/optimization_plan.md`; that file now only points here.

The model has three separate parts. Keep them separate in the documents, the code and the task board.

| Part | What it does | Document | Status |
|---|---|---|---|
| 1. Objective and valid weights | Defines what counts as a valid map, how valid maps are scored, and the range of weights to sample | [1_objective.md](1_objective.md) | Provisionally decided; weight ranges still to choose |
| 2. Optimization | Builds and searches maps under each sampled weighting, then combines the results into one final map | [2_optimization.md](2_optimization.md) | Decided |
| 3. Analysis of the output | Analyzes the final map: the ranking (problem Part 2), skier mix (team's problem Part 4), and comparison with conventional wisdom | [3_analysis.md](3_analysis.md) | Decided, except the ranking criteria |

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

## Relation to the existing models

Neither earlier model follows this plan:
- `models/objective_weights/` places lifts by optimization and combines runs by minimax regret.
- `models/trail_design/` uses annealing, but it adds, removes and swaps trails from a fixed set of pre-drawn candidates instead of moving guide points. It has no lifts, and its trails aren't connected.

Parts that may be reusable:
- The traced boundary and elevation pipeline from `models/trail_design/`.
- The trail-rating code from either model.
- The annealing loop in `models/trail_design/src/search.py`.
