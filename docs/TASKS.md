# Task board

Format: `- [ ] Task description | claimed by: <agent/session> <date> | output: <files>`
Mark finished tasks `- [x]` and move them to Done.

## Open
- [ ] Set `main` as the default branch in GitHub repo settings, then delete claude/hopeful-mccarthy-lnlvah (human)
- [ ] Add the Wasatch Peaks Ranch Brochure (problem attachment) to the repo (human)
- [ ] Describe the contents of WasatchPeaksTopoMap.pdf in Markdown (features, scale, elevations), saved in data/

## Claimed / in progress
- [ ] Export SkiSlopeComparison.xlsx to CSV in data/ and describe its columns | claimed by: Claude (Evan's objective-model session) 2026-12-07 | output: data/ski_slope_comparison.csv, data/README.md
- [ ] Alternative Part I model + Part II ranking: objective function with weights bounded by real resorts, minimax-regret choice across weightings, rank distribution vs SkiSlopeComparison resorts (requested by Evan) | claimed by: Claude (Evan's objective-model session) 2026-12-07 | output: models/objective_weights/, data/, figures/objective_weights/
- [ ] Part I trail-design model: elevation data, grading function, objective, weight-sampling optimiser; outputs a bounded area and a set of trails | claimed by: Claude (vigilant-mccarthy session) 2026-12-07 | output: models/trail_design/, data/, figures/

## Done
- [x] Copy the verbatim Problem B statement into docs/PROBLEM.md | Claude (setup session) 2026-12-07 | output: docs/PROBLEM.md

## Open questions for the humans
