# Task board

Format: `- [ ] Task description | claimed by: <agent/session> <date> | output: <files>`
Mark finished tasks `- [x]` and move them to Done.

## Open

### For the humans
- [ ] **CRITICAL: choose the weight ranges** for the quality terms ($w_{\min}$, $w_{\max}$), qualitatively, with a stated principle. Suggestion: 0.05 to 0.40 each. Also decide whether the problem terms Q1 to Q3 get a combined minimum weight (suggested 0.5). See docs/optimization_plan.md, Section 1.2, "Weights." The main runs can't start until this is done.
- [ ] Set `main` as the default branch in GitHub repo settings (Settings → General → Default branch). After that, claude/hopeful-mccarthy-lnlvah can be deleted.
- [ ] Add the Wasatch Peaks Ranch Brochure (problem attachment) to the repo.
- [ ] Delete the branches agent/objective-weights, agent/skier-mix and claude/vigilant-mccarthy-ub5xk2. All three are fully merged into main, but agents in this setup aren't allowed to delete branches.

### Modeling
- [ ] **Ranch boundary disagreement (blocks the objective-weights results).** The two models use different ranch outlines. About 30 % of the objective-weights outline (A11, traced from the brochure, which isn't in the repo) falls outside the outline traced from the provided `WasatchPeaksTopoMap.pdf` (A2, `data/bounded_area_outline.csv`). About 25 % of the recommended design's trail points and 43 % of its lift endpoints land outside the traced outline. Check which outline is right, then rerun the objective-weights model on it. The traced outline matches the problem's acreage and drop, so it's the better-supported one.
- [ ] Objective-weights model: the elevation grid `data/wasatch_elevation_30m.csv` and its outline were built outside this repo, and their build scripts aren't here. Make them reproducible, or replace them with the trail-design model's elevation pipeline (`models/trail_design/src/dem.py`).
- [ ] Objective-weights model: in `figures/objective_weights/fig1_final_design.png`, some trails are perfectly straight east-west lines and many lifts cross each other. Check whether these are artifacts of the method.
- [ ] Objective-weights model: the Part II ranking counts more lifts as better, but the design objective counts lifts as a cost. Make the two consistent, or justify the difference.
- [ ] Objective-weights model: require that green trails be reachable by beginners from the base (green-only route up and down). Part IV found only 6 of 41 km of green is beginner-reachable.
- [ ] Objective-weights model: the 35-resort Wikipedia table (`data/resorts_wikipedia_comparison.csv`) and its estimated difficulty shares likely go beyond the "Don't mass-collect data" standard. Decide whether to keep it.
- [ ] Trail-design model: add a counterweight to the number-of-trails term, such as overlap/crowding or excess length. See `models/trail_design/README.md`, "Sensitivity check."
- [ ] Trail-design model: make trails end at a base area or join another trail.
- [ ] Trail-design model: its winning design is 26 % black against a 40 % target. Bring it within the requirement. (Update 2026-12-08, vigilant-mccarthy: after the optimiser and width/grooming changes the split is 11 / 43 / 46, so black is now met and green, 11 % against 20 %, is the short one.)
- [ ] Bring all assumptions up to the justification standard in CLAUDE.md. A5 and A14 to A17 are labelled only "estimate" or "judgement call." Mark them unverified with sensitivity checks, or cite sources.
- [ ] Simplicity review: for each model, list the parts that don't serve a requirement in PROBLEM.md or a recorded decision, and propose what to remove.
- [ ] Describe the contents of WasatchPeaksTopoMap.pdf in Markdown (features, scale, elevations), saved in data/.

### Optimization plan (docs/optimization_plan.md)
- [ ] Implement the Part I model following docs/optimization_plan.md. The objective in Section 1.2 is **provisional**: build it so quality terms are easy to add, remove or redefine. Don't implement items marked "open" until they're decided.
- [ ] Find a source (targeted research only) for the trail-consistency quality term (Q5 in docs/optimization_plan.md, Section 1.2), or mark it unverified with a sensitivity check.
- [ ] Research real resorts' run counts to set $N_0$ for Q3 (docs/optimization_plan.md, Section 1.2). Targeted research only; check first whether data/resorts_wikipedia_comparison.csv is enough.
- [ ] Before any final results exist, fix the list of conventional-wisdom checks (docs/optimization_plan.md, Section 10.3), define each as a measured number, and find a source for each expected result.
- [ ] Choose and justify the values listed in Section 11 of docs/optimization_plan.md, and add them to docs/ASSUMPTIONS.md. Platform placement is for the humans.

### Not started
- [ ] Part III: two-page memo to Ms. Mogul.
- [ ] One-page summary sheet.
- [ ] Paper draft in `paper/`.

- [ ] Suggestion (from Evan's 2026-12-08 discussion): sensitivity check of trail ratings to the 6 / 25 / 40 % thresholds and to the ~100 m steepest-section window (A12)
- [ ] Suggestion (from Evan's 2026-12-08 discussion): spot-check peak elevations in data/wasatch_elevation_30m.csv against WasatchPeaksTopoMap.pdf
- [ ] Suggestion (from Evan's 2026-12-08 discussion): team proposal to store trails as guidepoint polylines (Ramer-Douglas-Peucker simplification of least-cost paths, then recheck grades) with width as a buffered corridor, giving acreage and a no-overlap constraint (shapely)

## Claimed / in progress

## Done
- [x] Trail-design model: explicit optimiser (simulated annealing) and per-trail width and grooming, at the human's request (2026-12-08) | claimed by: Claude (vigilant-mccarthy session) 2026-12-08 | output: models/trail_design/, figures/trail_design/, docs/ASSUMPTIONS.md (A6 retired, A26-A28). Merged into main 2026-12-09 by the setup session.
- [x] Part I trail-design model: elevation data, grading function, objective, weight-sampling optimiser; outputs a bounded area and a set of trails | Claude (vigilant-mccarthy session) 2026-12-07 | output: models/trail_design/, data/bounded_area_outline.csv, data/georeference.csv, figures/trail_design/, docs/ASSUMPTIONS.md (A1-A10). Merged into main 2026-12-08 by the setup session.
- [x] Part IV skier-mix check for the objective-weights design (50/35/15 customers, trail mix unchanged) | Claude (Evan's objective-model session) 2026-12-08 | output: models/objective_weights/skier_mix.py, models/objective_weights/results/SKIER_MIX.md, skier_mix_*.csv, figures/objective_weights/fig6_skier_mix.png, docs/ASSUMPTIONS.md (A22-A25)
- [x] Alternative Part I model + Part II ranking: objective function with weights bounded by real resorts, minimax-regret choice across weightings, rank distribution vs SkiSlopeComparison resorts (requested by Evan) | Claude (Evan's objective-model session) 2026-12-07 | output: models/objective_weights/, data/wasatch_elevation_30m.csv, data/resorts_wikipedia_comparison.csv, figures/objective_weights/, docs/ASSUMPTIONS.md (A11-A21)
- [x] Export SkiSlopeComparison.xlsx to CSV in data/ and describe its columns | Claude (Evan's objective-model session) 2026-12-07 | output: data/ski_slope_comparison.csv, data/README.md
- [x] Copy the verbatim Problem B statement into docs/PROBLEM.md | Claude (setup session) 2026-12-07 | output: docs/PROBLEM.md

## Open questions for the humans
- Open suggestion: require the three problem terms (Q1 to Q3) to have a combined weight of at least 0.5. (docs/optimization_plan.md, Section 1.2, "Weights")
- Branch trails: should a branch be required to be no easier than the trail it leaves, so beginners can reach it? (docs/optimization_plan.md, Section 3.3)
- (Evan, 2026-12-08) Should trail difficulty be "reachability-adjusted", meaning the hardest segment on the easiest route from the base to the trail, rather than the trail's own steepest section? This ties to the Part IV finding that most green trails are only reachable via blue or black.
- (Evan, 2026-12-08) Rate trails on 10 m elevation data while still planning routes on the 30 m grid?
- (Evan, 2026-12-08) Should trail ratings be checked against real resorts' published ratings, and if so, which resort and data?
- Two Part I models now exist: `models/trail_design/` and `models/objective_weights/`. Which one goes in the paper, or should they be combined (for example, the trail-design boundary with the objective-weights lift network and ranking)?
- Trail-design model: should the 20/40/40 split be measured by trail length (current, A10) or by trail count?
- Trail-design model: are additional objective terms wanted (overlap/crowding, excess length, lift count), or only the five in the original plan?
- Trail-design model: should the 160 km and Olympic checks be hard constraints in the optimiser rather than weighted terms? Some optimised designs drop below 160 km when that term gets a small weight.
