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
| Paper | Appendix map of grade bands inside the property | [models/paper_figures/README.md](models/paper_figures/README.md); figure [figures/paper/grade_bands.png](figures/paper/grade_bands.png) |
| 3 | Analysis of the final map: Problem Part 4 skier mix, category ranking (Problem Part 2), conventional-wisdom checks (A62) | [models/resort/analysis/README.md](models/resort/analysis/README.md); report: [final_map_analysis.md](models/resort/analysis/report/final_map_analysis.md); checks: [conventional_checks.md](models/resort/analysis/conventional_checks.md) |

**Earlier models** (`models/trail_design/`, `models/objective_weights/`), built before the plan, were removed from main 2026-12-12; in git history at commit eda133c.

## Files

- `SkiSlopeComparison.xlsx`, `WasatchPeaksTopoMap.pdf`: original problem attachments, unchanged.
- `data/`: data derived from those files and from public sources. Each file is described in [data/README.md](data/README.md).
- `figures/`: figures, one subfolder per model.
- `paper/`: the paper, one Markdown file per section (see `paper/outline.md`). [`paper/references.md`](paper/references.md) is its APA reference list. The whole paper in one file is [`paper/final_paper.md`](paper/final_paper.md), with [`paper/final_paper.docx`](paper/final_paper.docx) for import into Google Docs and [`paper/final_paper.pdf`](paper/final_paper.pdf) for reading; rebuild all three from the section files with `python3 paper/build_paper.py`.

All shared work lives on the `main` branch.
