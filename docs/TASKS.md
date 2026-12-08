# Task board

Format: `- [ ] Task description | claimed by: <agent/session> <date> | output: <files>`
Mark finished tasks `- [x]` and move them to Done.

## Open
- [ ] Delete the branch agent/objective-weights (already merged into main; the objective-model session's environment isn't allowed to delete remote branches) (human)
- [ ] Set `main` as the default branch in GitHub repo settings, then delete claude/hopeful-mccarthy-lnlvah (human)
- [ ] Add the Wasatch Peaks Ranch Brochure (problem attachment) to the repo (human)
- [ ] Describe the contents of WasatchPeaksTopoMap.pdf in Markdown (features, scale, elevations), saved in data/
- [ ] Trail-design model: add a counterweight to the number-of-trails term (for example an overlap/crowding or excess-length term); see models/trail_design/README.md, Sensitivity check
- [ ] Trail-design model: make trails end at a base area or join another trail
- [ ] Trail-design model: bring A5 and A7 (turn/roughness weights, start-node lattice) up to the new assumption standard: justify them or label them unverified with a sensitivity check
- [ ] Part II: rank the designed area against SkiSlopeComparison.xlsx resorts

## Claimed / in progress
- [ ] Part IV skier-mix check for the objective-weights design (50/35/15 customers, trail mix unchanged) | claimed by: Claude (Evan's objective-model session) 2026-12-08 | output: models/objective_weights/skier_mix.py, models/objective_weights/results/SKIER_MIX.md, figures/objective_weights/
- [ ] Part I trail-design model: elevation data, grading function, objective, weight-sampling optimiser; outputs a bounded area and a set of trails. 2026-12-08: adding an explicit optimiser (simulated annealing) and per-trail width and grooming, at the human's request | claimed by: Claude (vigilant-mccarthy session) 2026-12-07 | output: models/trail_design/, data/, figures/ | **needs merge to main** (work is on branch claude/vigilant-mccarthy-ub5xk2; this session may push only to its own branch)

## Done
- [x] Alternative Part I model + Part II ranking: objective function with weights bounded by real resorts, minimax-regret choice across weightings, rank distribution vs SkiSlopeComparison resorts (requested by Evan) | Claude (Evan's objective-model session) 2026-12-07 | output: models/objective_weights/, data/wasatch_elevation_30m.csv, data/resorts_wikipedia_comparison.csv, figures/objective_weights/, docs/ASSUMPTIONS.md (A11-A21)
- [x] Export SkiSlopeComparison.xlsx to CSV in data/ and describe its columns | Claude (Evan's objective-model session) 2026-12-07 | output: data/ski_slope_comparison.csv, data/README.md
- [x] Copy the verbatim Problem B statement into docs/PROBLEM.md | Claude (setup session) 2026-12-07 | output: docs/PROBLEM.md

## Open questions for the humans
- Two Part I models now exist: models/trail_design/ (branch claude/vigilant-mccarthy-ub5xk2, not yet on main) and models/objective_weights/ (on main). Which one goes in the paper, or should they be combined?
- Trail-design model: should the 20/40/40 split be measured by trail length (current, A10) or by trail count?
- Trail-design model: are additional objective terms wanted (overlap/crowding, excess length, lift count), or only the five in the original plan?
- Trail-design model: should the 160 km and Olympic checks be hard constraints in the optimiser rather than weighted terms? Some optimised designs drop below 160 km when that term gets a small weight.
