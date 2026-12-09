# MAT690 Skiing Project: HiMCM 2017 Problem B

Team working space for HiMCM 2017 Problem B (Ski Slope): design a ski area on Wasatch Peaks Ranch, Utah, and rank it against North American resorts.

## Where to look

| What | Where |
|---|---|
| The problem (plus the team's added Part IV) | [docs/PROBLEM.md](docs/PROBLEM.md) |
| What's done, in progress, and open | [docs/TASKS.md](docs/TASKS.md) |
| What each agent did, in order | [docs/LOG.md](docs/LOG.md) |
| Modeling assumptions (A1 to A25) | [docs/ASSUMPTIONS.md](docs/ASSUMPTIONS.md) |
| Team decisions | [docs/DECISIONS.md](docs/DECISIONS.md) |
| Plan for the Part I optimization (agreed 2026-12-09) | [docs/optimization_plan.md](docs/optimization_plan.md) |
| Rules for AI agents | [CLAUDE.md](CLAUDE.md) (and [AGENTS.md](AGENTS.md)) |

## Models

| Model | Covers | Write-up | Results |
|---|---|---|---|
| Trail design | Part I: ranch boundary traced from the provided map; trail set | [models/trail_design/README.md](models/trail_design/README.md) | [results](models/trail_design/results/RESULTS.md) |
| Objective weights | Part I: lift and trail network; Part II ranking; Part IV skier mix | [models/objective_weights/README.md](models/objective_weights/README.md) | [results](models/objective_weights/results/RESULTS.md), [Part IV](models/objective_weights/results/SKIER_MIX.md) |

Neither model follows the agreed optimization plan yet; see [docs/optimization_plan.md](docs/optimization_plan.md), Section 12. The two models also disagree on the ranch boundary. See the first modeling task in [docs/TASKS.md](docs/TASKS.md).

## Files

- `SkiSlopeComparison.xlsx`, `WasatchPeaksTopoMap.pdf`: original problem attachments, unchanged.
- `data/`: data derived from those files and from public sources. Each file is described in [data/README.md](data/README.md).
- `figures/`: figures, one subfolder per model.
- `paper/`: the final write-up (not started).

All shared work lives on the `main` branch.
