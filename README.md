# MAT690 Skiing Project: HiMCM 2017 Problem B

Team working space for HiMCM 2017 Problem B (Ski Slope): design a ski area on Wasatch Peaks Ranch, Utah, and rank it against North American resorts.

## Where to look

| What | Where |
|---|---|
| The problem (plus the team's added problem Part 4) | [docs/PROBLEM.md](docs/PROBLEM.md) |
| What's done, in progress, and open | [docs/TASKS.md](docs/TASKS.md) |
| What each agent did, in order | [docs/LOG.md](docs/LOG.md) |
| Modeling assumptions: A29, A35, A70 to A72 (modeling decisions, with their A-numbers, are in docs/plan/) | [docs/ASSUMPTIONS.md](docs/ASSUMPTIONS.md) |
| Team decisions | [docs/DECISIONS.md](docs/DECISIONS.md) |
| Input note: 10 m elevation data (USGS 3DEP), the topo map's georeference and exact boundary, and checks that they line up | [docs/notes/elevation_data.md](docs/notes/elevation_data.md); data [data/elevation_10m_grid.csv](data/elevation_10m_grid.csv), [data/ranch_boundary_geopdf.csv](data/ranch_boundary_geopdf.csv), figures [figures/inputs/](figures/inputs/topo_map_with_10m_contours.png) |
| Design note: trail width (why one fixed 45 m width; 7-resort evidence) | [docs/notes/trail_width.md](docs/notes/trail_width.md); data [data/trail_widths_7_resorts.csv](data/trail_widths_7_resorts.csv), results [data/trail_width_correlations.csv](data/trail_width_correlations.csv), figure [figures/trail_width/](figures/trail_width/width_vs_rating_7_resorts.png) |
| Design note: outside-research constants (FIS drops, grades, turns, trail length, Q3 counts, Q5 source, checks, corridor widths) with bibliography | [docs/notes/constants_research.md](docs/notes/constants_research.md) |
| **Modeling plan** (agreed 2026-12-09), in three parts | [docs/plan/README.md](docs/plan/README.md) |
| &nbsp;&nbsp;1. Objective function and valid weights | [docs/plan/1_objective.md](docs/plan/1_objective.md) |
| &nbsp;&nbsp;2. Optimization | [docs/plan/2_optimization.md](docs/plan/2_optimization.md) |
| &nbsp;&nbsp;3. Analysis of the output, including the ranking | [docs/plan/3_analysis.md](docs/plan/3_analysis.md) |
| **Preliminary plan for the team** (all three parts in one document, in reading order; draft of 2026-12-09) | [docs/plan/preliminary_plan.md](docs/plan/preliminary_plan.md), PDF: [docs/plan/preliminary_plan.pdf](docs/plan/preliminary_plan.pdf) |
| Rules for AI agents | [CLAUDE.md](CLAUDE.md) (and [AGENTS.md](AGENTS.md)) |

## Models

**The plan's model** is in `models/resort/`, split into `objective/`, `optimization/` and `analysis/` to match the three parts of the plan.

| Part | What | Where |
|---|---|---|
| 1 and 2 | Objective and search: 20 weightings, all valid; the final map is their medoid | Procedure: [models/resort/PROCEDURE.md](models/resort/PROCEDURE.md); code: [models/resort/README.md](models/resort/README.md); results: [models/resort/results/summary.md](models/resort/results/summary.md); final map: [run_w1_s0](models/resort/results/run_w1_s0/summary.md) |
| 3 | Analysis: so far only the Problem Part 4 skier-mix check, run on a development map | [models/resort/analysis/README.md](models/resort/analysis/README.md); results: [planned 20/40/40](models/resort/analysis/results/skier_mix_planned.md), [dev map run_w0_s2](models/resort/analysis/results/skier_mix_dev_run_w0_s2.md) |

**Earlier models**, built before the plan. Neither follows it; see [docs/plan/README.md](docs/plan/README.md) for the differences and the parts that may be reusable.

| Model | Covers | Write-up | Results |
|---|---|---|---|
| Trail design | Problem Part 1: ranch boundary traced from the provided map; trail set | [models/trail_design/README.md](models/trail_design/README.md) | [results](models/trail_design/results/RESULTS.md) |
| Objective weights | Problem Part 1: lift and trail network; Problem Part 2 ranking; Problem Part 4 skier mix | [models/objective_weights/README.md](models/objective_weights/README.md) | [results](models/objective_weights/results/RESULTS.md), [Problem Part 4](models/objective_weights/results/SKIER_MIX.md) |

The two earlier models disagree on the ranch boundary. See "Shared inputs" in [docs/TASKS.md](docs/TASKS.md).

## Files

- `SkiSlopeComparison.xlsx`, `WasatchPeaksTopoMap.pdf`: original problem attachments, unchanged.
- `data/`: data derived from those files and from public sources. Each file is described in [data/README.md](data/README.md).
- `figures/`: figures, one subfolder per model.
- `paper/`: the paper, one Markdown file per section (see `paper/outline.md`). [`paper/references.md`](paper/references.md) is its APA reference list.

All shared work lives on the `main` branch.
