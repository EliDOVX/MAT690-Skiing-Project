# Task board

Format: `- [ ] Task description | claimed by: <agent/session> <date> | output: <files>`
Mark finished tasks `- [x]` and move them to Done.

## Open
- [ ] Delete the branches agent/objective-weights and agent/skier-mix (both already merged into main; the objective-model session's environment isn't allowed to delete remote branches) (human)
- [ ] Set `main` as the default branch in GitHub repo settings, then delete claude/hopeful-mccarthy-lnlvah (human)
- [ ] Add the Wasatch Peaks Ranch Brochure (problem attachment) to the repo (human)
- [ ] Describe the contents of WasatchPeaksTopoMap.pdf in Markdown (features, scale, elevations), saved in data/

- [ ] Suggestion (objective-weights model): require that green trails be reachable by beginners from the base (green-only route up and down). Part IV found only 6 of 41 km of green is beginner-reachable, so the current design serves beginners poorly whatever the customer mix.
- [ ] Suggestion (objective-weights model): bring A14-A17 up to the new justification standard in CLAUDE.md (they are labelled "estimate" or "judgement call"); mark them unverified with sensitivity checks or cite sources.

## Claimed / in progress
- [ ] Part I trail-design model: elevation data, grading function, objective, weight-sampling optimiser; outputs a bounded area and a set of trails | claimed by: Claude (vigilant-mccarthy session) 2026-12-07 | output: models/trail_design/, data/, figures/

## Done
- [x] Part IV skier-mix check for the objective-weights design (50/35/15 customers, trail mix unchanged) | Claude (Evan's objective-model session) 2026-12-08 | output: models/objective_weights/skier_mix.py, models/objective_weights/results/SKIER_MIX.md, skier_mix_*.csv, figures/objective_weights/fig6_skier_mix.png, docs/ASSUMPTIONS.md (A22-A25)
- [x] Alternative Part I model + Part II ranking: objective function with weights bounded by real resorts, minimax-regret choice across weightings, rank distribution vs SkiSlopeComparison resorts (requested by Evan) | Claude (Evan's objective-model session) 2026-12-07 | output: models/objective_weights/, data/wasatch_elevation_30m.csv, data/resorts_wikipedia_comparison.csv, figures/objective_weights/, docs/ASSUMPTIONS.md (A11-A21)
- [x] Export SkiSlopeComparison.xlsx to CSV in data/ and describe its columns | Claude (Evan's objective-model session) 2026-12-07 | output: data/ski_slope_comparison.csv, data/README.md
- [x] Copy the verbatim Problem B statement into docs/PROBLEM.md | Claude (setup session) 2026-12-07 | output: docs/PROBLEM.md

## Open questions for the humans
- Two Part I models now exist: models/trail_design/ (branch claude/vigilant-mccarthy-ub5xk2, not yet on main) and models/objective_weights/ (on main). Which one goes in the paper, or should they be combined?
