# Task board

Format: `- [ ] Task description | claimed by: <agent/session> <date> | output: <files>`
Mark finished tasks `- [x]` and move them to Done.

## Open
- [ ] Set `main` as the default branch in GitHub repo settings, then delete claude/hopeful-mccarthy-lnlvah (human)
- [ ] Add the Wasatch Peaks Ranch Brochure (problem attachment) to the repo (human)
- [ ] Export SkiSlopeComparison.xlsx to CSV in data/ and describe its columns
- [ ] Describe the contents of WasatchPeaksTopoMap.pdf in Markdown (features, scale, elevations), saved in data/
- [ ] Trail-design model: add a counterweight to the number-of-trails term (for example an overlap/crowding or excess-length term); see models/trail_design/README.md, Sensitivity check
- [ ] Trail-design model: make trails end at a base area or join another trail
- [ ] Part II: rank the designed area against SkiSlopeComparison.xlsx resorts

## Claimed / in progress
- [x] Part I trail-design model: elevation data, grading function, objective, weight-sampling optimiser; outputs a bounded area and a set of trails | claimed by: Claude (vigilant-mccarthy session) 2026-12-07 | output: models/trail_design/, data/, figures/ | **needs merge to main** (work is on branch claude/vigilant-mccarthy-ub5xk2; this session may push only to its own branch)

## Done
- [x] Copy the verbatim Problem B statement into docs/PROBLEM.md | Claude (setup session) 2026-12-07 | output: docs/PROBLEM.md

## Open questions for the humans
- Trail-design model: should the 20/40/40 split be measured by trail length (current, A10) or by trail count?
- Trail-design model: are additional objective terms wanted (overlap/crowding, excess length, lift count), or only the five in the original plan?
