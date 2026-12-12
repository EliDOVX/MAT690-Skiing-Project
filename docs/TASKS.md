# Task board

Format: `- [ ] Task description | claimed by: <agent/session> <date> | output: <files>`
Mark finished tasks `- [x]` and move them to Done.

## Open

### For the humans
- [ ] **CRITICAL: choose the weight ranges** for the quality terms ($w_{\min}$, $w_{\max}$), qualitatively, with a stated principle. Suggestion: 0.05 to 0.40 each. Also decide whether the problem terms Q1 to Q3 get a combined minimum weight (suggested 0.5). See docs/plan/1_objective.md, Section 5. The main runs can't start until this is done. [A51]
- [ ] (If time allows; Evan, 2026-12-11) Place the platforms, base and lifts by a stated rule, and a second layout for the sensitivity check (docs/plan/2_optimization.md, Section 2). [A52]
- [ ] Set `main` as the default branch in GitHub repo settings (Settings → General → Default branch). After that, claude/hopeful-mccarthy-lnlvah can be deleted.
- [ ] Add the Wasatch Peaks Ranch Brochure (problem attachment) to the repo.
- [ ] Delete the branches agent/objective-weights, agent/skier-mix, agent/assumptions-cleanup, agent/width-classes and claude/vigilant-mccarthy-ub5xk2. All of them are fully merged into main, but agents in this setup aren't allowed to delete branches.

### The model: Part 1, objective and valid weights (docs/plan/1_objective.md)
- [ ] Implement Part 1 in `models/resort/objective/`: pass/fail checks, quality terms Q1 to Q5, scaling, and weight sampling. The objective is **provisional**, so make terms easy to add, remove or redefine. Don't implement items marked open.
- [x] Find a source (targeted research only) for the trail-consistency term (Q5, Section 3), or mark it unverified with a sensitivity check. [A48] | claimed by: Claude (Evan's constants-research session) 2026-12-11 | output: docs/ASSUMPTIONS.md, docs/notes/constants_research.md | done 2026-12-11, values approved by Evan
- [x] Research real resorts' run counts to set the Q3 trapezoid ($N_{\min}$, $N_{25}$, $N_{75}$, $N_{\max}$, as runs per 1,000 skiable acres times 5,500 acres; Section 4). Targeted research only; check first whether data/resorts_wikipedia_comparison.csv is enough. [A47] | claimed by: Claude (Evan's constants-research session) 2026-12-11 | output: docs/ASSUMPTIONS.md, docs/notes/constants_research.md | done 2026-12-11, values approved by Evan
- [ ] Choose and justify the values in Section 7 and add them to docs/ASSUMPTIONS.md. Each value is listed below (Evan, 2026-12-10), with its [INCOMPLETE] entry number in docs/ASSUMPTIONS.md. Weight ranges, Q3 and Q5 are separate tasks above.
  - [x] Minimum and maximum skiable grade (Section 7; archived A8 is a candidate). [A41] | claimed by: Claude (Evan's constants-research session) 2026-12-11 | output: docs/ASSUMPTIONS.md, docs/notes/constants_research.md | done 2026-12-11, values approved by Evan
  - [x] Tolerance for the 20/40/40 mix (Section 7; archived A13's ±10 points is a candidate). [A42] | done 2026-12-12 (Claude, value approved by Evan), see docs/ASSUMPTIONS.md
  - [x] Turn-sharpness limit: maximum change of direction and the distance it's measured over (Section 2 and 7). [A43] | claimed by: Claude (Evan's constants-research session) 2026-12-11 | output: docs/ASSUMPTIONS.md, docs/notes/constants_research.md | done 2026-12-11, values approved by Evan
  - [x] Minimum trail length (Section 2 and 7). [A44] | claimed by: Claude (Evan's constants-research session) 2026-12-11 | output: docs/ASSUMPTIONS.md, docs/notes/constants_research.md | done 2026-12-11, values approved by Evan
  - [x] Grade window for the steepest-section rating and for Q5 (Section 7; archived A4 and A12 are candidates). [A40] | done 2026-12-12 (Claude, value approved by Evan), see docs/ASSUMPTIONS.md
  - [x] Length of the bottom run-out excluded from Q5 (Section 3 and 7). [A45] | done 2026-12-12 (Claude, value approved by Evan), see docs/ASSUMPTIONS.md
  - [x] Number of length bins $B$ for Q2, and the per-color count that triggers the revert rule (Section 4 and 7). [A46] | done 2026-12-12 (Claude, value approved by Evan), see docs/ASSUMPTIONS.md
  - [ ] Scaling constants for Q1 to Q5, from the calibration runs (Section 4 and 7). [A49]
  - [x] Correlation threshold for calling two quality terms redundant (Section 6 and 7). [A50] | done 2026-12-12 (Claude, value approved by Evan), see docs/ASSUMPTIONS.md
  - [ ] Number of weightings to sample (Section 5; about 50 to 100, from runtime). [A51]
- [ ] Suggestion (Evan, 2026-12-11): more data to strengthen the width-vs-difficulty evidence (pooled $r_s \approx +0.25$ from 7 resorts, data/trail_width_correlations.csv). Targeted only: a few more resorts' master-plan terrain tables, within the "Don't mass-collect data" standard.
- [ ] (If time allows; Evan, 2026-12-11) Suggestion (from Evan's 2026-12-08 discussion): sensitivity check of trail ratings to the 6 / 25 / 40 % thresholds and to the steepest-section window.

### The model: Part 2, optimization (docs/plan/2_optimization.md)
- [ ] Implement Part 2 in `models/resort/optimization/`: trail representation, Olympic stage, annealing with growing penalties, repair, hill-climb, strict check, medoid. Needs Part 1, and the platform layout from the humans.
- [ ] Choose and justify the values in Section 10 and add them to docs/ASSUMPTIONS.md. Platform placement is for the humans (above). Each value is listed below (Evan, 2026-12-10), with its [INCOMPLETE] entry number in docs/ASSUMPTIONS.md. Grid resolution is under Shared inputs; the branch-trail rule is an open question below.
  - [x] Size of the keep-out zone around lift bottom stations (Section 2.2). [A53] | claimed by: Claude (Evan's blocker-recommendations session) 2026-12-12 | output: docs/ASSUMPTIONS.md | done 2026-12-12: $r_k = 50$ m, **unverified** (Evan asked to record it as unverified)
  - [ ] Find a source for the size of the loading area and queue at a lift bottom station, to verify or revise A53 ($r_k = 50$ m, unverified). Checked so far without a size: Arapahoe Basin 2025 (p. 15), Monarch 2011, Loveland 2013, Wolf Creek 2012, Snowmass EA, Alta EA 2018 (terminal footprint only). [A53]
  - [x] Source for "trails may cross under lifts": a real resort trail map showing runs under lifts (Section 2.2; assumption A32 is unverified until then). | claimed by: Claude (Evan's constants-research session) 2026-12-11 | output: docs/ASSUMPTIONS.md, docs/notes/constants_research.md | done 2026-12-11, values approved by Evan
  - [x] The one trail width used for every trail (Section 10). **Paused by Evan 2026-12-10** pending more specific instructions. [A39] Done 2026-12-10: 45 m (A39, docs/notes/trail_width.md). **Superseded 2026-12-11** by two widths and a margin (tasks below).
  - [x] Corridor width of every main slope, $w_{\text{main}}$ (m): a margin for the trail builders, not a decided trail width; not optimized (Section 10; Evan, 2026-12-11). Candidate source: the 7-resort width data (data/trail_widths_7_resorts.csv). [A65] | claimed by: Claude (Evan's constants-research session) 2026-12-11 | output: docs/ASSUMPTIONS.md, docs/notes/constants_research.md | done 2026-12-11, values approved by Evan
  - [x] Corridor width of every branch (secondary) trail, $w_{\text{sec}}$ (m), with $w_{\text{sec}} < w_{\text{main}}$ (Section 10; Evan, 2026-12-11). [A66] | claimed by: Claude (Evan's constants-research session) 2026-12-11 | output: docs/ASSUMPTIONS.md, docs/notes/constants_research.md | done 2026-12-11, values approved by Evan
  - [x] ~~Margin $m$ on each side of a trail's width~~ Dropped 2026-12-11: Evan clarified the assigned width *is* the margin (A67 retired).
  - [ ] Sampling distance along trail segments, about 15 m (Section 3). [A54]
  - [x] FIS vertical-drop range for each alpine event, with a cited source (Section 4; archived A9 is a candidate). [A55] | claimed by: Claude (Evan's constants-research session) 2026-12-11 | output: docs/ASSUMPTIONS.md, docs/notes/constants_research.md | done 2026-12-11, values approved by Evan
  - [ ] Annealing settings: starting temperature, cooling factor, number of steps, and penalty schedule (Sections 5.2 and 6). [A56]
  - [ ] Number of starting maps per weighting, from the test run's runtime (Section 6.6). [A57]
  - [ ] Move settings: nudge distance and how it shrinks with temperature; $k$ and so $p_{\text{trail}}$, from the starting maps (Section 3.2). [A58]
  - [ ] Hill-climb step sizes (Section 7). [A59]

### The model: Part 3, analysis of the output (docs/plan/3_analysis.md)
- [x] Before any final results exist, fix the list of conventional-wisdom checks (Section 2), define each as a measured number, and find a source for each expected result. [A62] | claimed by: Claude (Evan's constants-research session) 2026-12-11 | output: docs/ASSUMPTIONS.md, docs/notes/constants_research.md | done 2026-12-11, values approved by Evan
- [ ] Implement the ranking (Section 3): rank within each category, then the overall rank as the simple average of category ranks, plus the leave-one-out check. **Blocked** until the ranking criteria are decided (Section 3.4). [A61]
- [ ] (If time allows; Evan, 2026-12-11) Width sensitivity check on the final map (A64, formerly A39; docs/notes/trail_width.md, Section 6): in `models/resort/analysis/width_sensitivity.py`, give each trail a width drawn at random from the 380 real run widths (data/trail_widths_7_resorts.csv, roads removed), 200 times, and report total trail area, footprint overlap and the ranking; also rerun the full optimization with every trail at 31 m and at 71 m. Needs the final map. [A64] (2026-12-11: rework this for the two corridor widths $w_{\text{main}}$, $w_{\text{sec}}$ once they're chosen.)
- [ ] Redo the Part IV skier-mix check on the final map (Section 4), after reviewing the existing method against the standards in CLAUDE.md. **Do this last**, only after everything else is done (team, 2026-12-09); it gets its own section in the paper. [A63] Method fixed 2026-12-12 in A63 (capacity check with archived A22 to A24; A25 dropped); the run itself is still to do.

### Shared inputs
- [ ] **IMPORTANT: fix the model's inputs in the plan** (docs/plan/README.md): which elevation data, which grid resolution and which ranch boundary the model uses. **Update 2026-12-11:** a 10 m candidate is ready and checked against the topo map (USGS 3DEP 1/3 arc-second, `data/elevation_10m_grid.csv`; docs/notes/elevation_data.md). Still to decide: adopt it, and native 10.3 × 7.8 m grid or resampled to square cells. The two earlier models disagree on all three, and everything else depends on them. Settling the boundary disagreement below is part of this. [A37] **Update 2026-12-11 (check 5 in docs/notes/elevation_data.md):** the data choice matters for the ratings: on the 10 m data the trail-design model's trails come out about 0.06 steeper at their steepest 50 m than on its 15 m grid (estimate).
- [ ] **Ranch boundary disagreement.** The two earlier models use different ranch outlines. About 30 % of the objective-weights outline (A11, traced from the brochure, which isn't in the repo) falls outside the outline traced from the provided `WasatchPeaksTopoMap.pdf` (A2, `data/bounded_area_outline.csv`). About 25 % of the objective-weights design's trail points and 43 % of its lift endpoints land outside the traced outline. The traced outline matches the problem's acreage and drop, so it's the better-supported one. Settle which outline the model uses. [A38] **Update 2026-12-11:** the topo map is a GeoPDF, so its outline can be read exactly from the PDF's vector layer: `data/ranch_boundary_geopdf.csv` (12,939 acres; Jaccard index 0.95 with the traced outline, edges at most 122 m apart; docs/notes/elevation_data.md). Recommended as the model's boundary; the team decides. **Update 2026-12-11:** the outline traced from the topo map (A2) is itself about 590 acres (5 %) too big, because the trace includes the red line's 82 m width (check 5 in docs/notes/elevation_data.md); the PDF's vector outline avoids this.
- [ ] Describe the contents of WasatchPeaksTopoMap.pdf in Markdown (features, scale, elevations), saved in data/.
- [x] Suggestion (from Evan's 2026-12-08 discussion): spot-check peak elevations in the elevation data against WasatchPeaksTopoMap.pdf. Done 2026-12-11 for the 10 m data: the three legible spot heights agree within 2.1 m (docs/notes/elevation_data.md, check 2).

### Earlier models (`models/objective_weights/`, `models/trail_design/`)
These tasks matter only if the earlier models are kept or reused; see the open question below.
- [ ] Objective-weights model: the elevation grid `data/wasatch_elevation_30m.csv` and its outline were built outside this repo, and their build scripts aren't here. Make them reproducible, or replace them with the trail-design model's elevation pipeline (`models/trail_design/src/dem.py`).
- [ ] Objective-weights model: in `figures/objective_weights/fig1_final_design.png`, some trails are perfectly straight east-west lines and many lifts cross each other. Check whether these are artifacts of the method.
- [ ] Objective-weights model: the Part II ranking counts more lifts as better, but the design objective counts lifts as a cost. Make the two consistent, or justify the difference.
- [ ] Objective-weights model: require that green trails be reachable by beginners from the base (green-only route up and down). Part IV found only 6 of 41 km of green is beginner-reachable.
- [ ] Objective-weights model: the 35-resort Wikipedia table (`data/resorts_wikipedia_comparison.csv`) and its estimated difficulty shares likely go beyond the "Don't mass-collect data" standard. Decide whether to keep it.
- [ ] Trail-design model: add a counterweight to the number-of-trails term, such as overlap/crowding or excess length. See `models/trail_design/README.md`, "Sensitivity check."
- [ ] Trail-design model: make trails end at a base area or join another trail.
- [ ] Trail-design model: its winning design is 26 % black against a 40 % target. Bring it within the requirement. (Update 2026-12-08, vigilant-mccarthy: after the optimiser and width/grooming changes the split is 11 / 43 / 46, so black is now met and green, 11 % against 20 %, is the short one.)
- [ ] Bring the earlier models' assumptions up to the justification standard in CLAUDE.md. A5 and A14 to A17 are labelled only "estimate" or "judgement call." Mark them unverified with sensitivity checks, or cite sources.
- [ ] Simplicity review: for each earlier model, list the parts that don't serve a requirement in PROBLEM.md or a recorded decision, and propose what to remove.

### Not started
- [ ] Paper draft in `paper/`: 8 to 20 pages, plus appendices, references, table of contents and similar, which don't count toward the limit (team, 2026-12-09). The team's deliverables differ from the contest's; the team will give any others when needed.

## Claimed / in progress


## Done
- [x] Audit the justifications of all active and completed assumptions; strengthen A30, A32, A34, A69; add APA in-text citations and a full APA bibliography at the end of docs/ASSUMPTIONS.md (Evan, 2026-12-12). | claimed by: Claude (Evan's blocker-recommendations session) 2026-12-12 | output: docs/ASSUMPTIONS.md, paper/references.md | done 2026-12-12: 14 entries solid, A35 and A53 labelled unverified, A30/A32/A34/A69 strengthened; 19 sources in APA 7th edition
- [ ] Check two author lines for the APA references against the PDF covers: Aspen Mountain MDP 2018 and Mount Sunapee MDP 2020 (marked *Check* in docs/ASSUMPTIONS.md, References).
- [x] Compare the new 10 m elevation data and exact boundary with the trail-design model's maps (vigilant-mccarthy session), at the human's request. Result: same ground, no overall offset (median elevation difference 2.4 m); the traced ranch is about 590 acres too big (it includes the red line's 82 m width); 2.7 % of the trail pixels fall outside the exact outline; the 10 m data makes the trails' steepest pitches about 0.06 steeper, enough to change roughly 80 of 258 ratings (estimate) | claimed by: Claude (setup session) 2026-12-11 | output: docs/notes/elevation_data.md (check 5), data/trail_design_*.csv, figures/inputs/trail_design_comparison.png
- [x] Get one 10 m elevation dataset for the model, record its source exactly, and check that it lines up with `WasatchPeaksTopoMap.pdf` (position and elevations), at the human's request. Includes the peak spot-check suggestion below. | claimed by: Claude (setup session) 2026-12-11 | output: docs/notes/elevation_data.md, data/elevation_10m_grid.csv, data/ranch_boundary_geopdf.csv, data/topo_map_*.csv, data/elevation_10m_*.csv, data/scripts/elevation_10m.py, figures/inputs/, docs/ASSUMPTIONS.md (A68, A69; candidates noted in A37, A38)
- [x] Apply Evan's clarification that the assigned width is the margin (corridor), not a trail width: drop the separate margin $m$, rewrite A64, retire A67 | Claude (Evan's trail-width session) 2026-12-11 | output: docs/plan/, docs/ASSUMPTIONS.md, docs/TASKS.md
- [x] Update docs/ASSUMPTIONS.md for the 2026-12-11 width decision: retire A31 and A39, add A64 (two widths by type, corridor with margin) and [INCOMPLETE] A65 to A67, at Evan's request | claimed by: Claude (Evan's trail-width session) 2026-12-11 | output: docs/ASSUMPTIONS.md, docs/TASKS.md
- [x] Record the 2026-12-11 width decision (main/secondary widths, center lines with a margin for implementers) in the plan docs, at Evan's request | claimed by: Claude (Evan's trail-width session) 2026-12-11 | output: docs/plan/, docs/DECISIONS.md, docs/TASKS.md
- [x] Record the trail-width decision: 7-resort width data, A29/A31/A39, plan docs, design note docs/notes/trail_width.md, at Evan's request | claimed by: Claude (Evan's objective-model session) 2026-12-10 | output: data/, figures/trail_width/, docs/
- [x] Reformat active and incomplete assumptions to the standard bullet format and add a list of incomplete entries, at Evan's request | claimed by: Claude (Evan's objective-model session) 2026-12-10 | output: docs/ASSUMPTIONS.md
- [x] List each still-to-choose value in docs/ASSUMPTIONS.md as a numbered [INCOMPLETE] entry (A37 onward), at Evan's request | claimed by: Claude (Evan's objective-model session) 2026-12-10 | output: docs/ASSUMPTIONS.md, docs/TASKS.md
- [x] Clean up docs/ASSUMPTIONS.md to match the plan (new A29 to A36, archive A1 to A28 unchanged) and list each still-to-choose constant as a task, at Evan's request | claimed by: Claude (Evan's objective-model session) 2026-12-10 | output: docs/ASSUMPTIONS.md, docs/TASKS.md
- [x] Suggestion (from Evan's 2026-12-08 discussion): store trails as guide-point lines with width as a buffered corridor, giving acreage and a no-overlap constraint. Adopted into the plan: docs/plan/2_optimization.md, Sections 3 and 8.3.
- [x] Trail-design model: explicit optimiser (simulated annealing) and per-trail width and grooming, at the human's request (2026-12-08) | claimed by: Claude (vigilant-mccarthy session) 2026-12-08 | output: models/trail_design/, figures/trail_design/, docs/ASSUMPTIONS.md (A6 retired, A26-A28). Merged into main 2026-12-09 by the setup session.
- [x] Part I trail-design model: elevation data, grading function, objective, weight-sampling optimiser; outputs a bounded area and a set of trails | Claude (vigilant-mccarthy session) 2026-12-07 | output: models/trail_design/, data/bounded_area_outline.csv, data/georeference.csv, figures/trail_design/, docs/ASSUMPTIONS.md (A1-A10). Merged into main 2026-12-08 by the setup session.
- [x] Part IV skier-mix check for the objective-weights design (50/35/15 customers, trail mix unchanged) | Claude (Evan's objective-model session) 2026-12-08 | output: models/objective_weights/skier_mix.py, models/objective_weights/results/SKIER_MIX.md, skier_mix_*.csv, figures/objective_weights/fig6_skier_mix.png, docs/ASSUMPTIONS.md (A22-A25)
- [x] Alternative Part I model + Part II ranking: objective function with weights bounded by real resorts, minimax-regret choice across weightings, rank distribution vs SkiSlopeComparison resorts (requested by Evan) | Claude (Evan's objective-model session) 2026-12-07 | output: models/objective_weights/, data/wasatch_elevation_30m.csv, data/resorts_wikipedia_comparison.csv, figures/objective_weights/, docs/ASSUMPTIONS.md (A11-A21)
- [x] Export SkiSlopeComparison.xlsx to CSV in data/ and describe its columns | Claude (Evan's objective-model session) 2026-12-07 | output: data/ski_slope_comparison.csv, data/README.md
- [x] Copy the verbatim Problem B statement into docs/PROBLEM.md | Claude (setup session) 2026-12-07 | output: docs/PROBLEM.md

## Open questions for the humans

### The model (docs/plan/)
- [A61] **Ranking criteria** (docs/plan/3_analysis.md, Section 3.4): which spreadsheet categories to use, how to measure the design comparably (especially skiable acres), whether lifts count as better or worse, and whether km and the mix are included.
- Open suggestion: require the three problem terms (Q1 to Q3) to have a combined weight of at least 0.5 (docs/plan/1_objective.md, Section 5).
- [A60] Branch trails: should a branch be required to be no easier than the trail it leaves, so beginners can reach it? (docs/plan/2_optimization.md, Section 2.3; beginner access in docs/plan/1_objective.md, Section 2) | claimed by: Claude (Evan's blocker-recommendations session) 2026-12-12, writing the beginner-reach rule into A60 at Evan's request (a teammate was also drafting A60 on another branch: reconcile)
- (Evan, 2026-12-08) Should trail difficulty be "reachability-adjusted", meaning the hardest segment on the easiest route from the base to the trail, rather than the trail's own steepest section? This ties to the Part IV finding that most green trails are only reachable via blue or black.
- (Evan, 2026-12-08) Rate trails on 10 m elevation data while still planning routes on the 30 m grid?
- (Evan, 2026-12-08) Should trail ratings be checked against real resorts' published ratings, and if so, which resort and data?

### Earlier models
- Now that the team has a modeling plan (docs/plan/), are the earlier models (`models/trail_design/`, `models/objective_weights/`) superseded, or are parts of them reused? docs/plan/README.md lists the parts that may be reusable.
- Trail-design model: should the 20/40/40 split be measured by trail length (current, A10) or by trail count? (The plan measures it by length: docs/plan/1_objective.md, Section 4, Q1.)
- Trail-design model: are additional objective terms wanted (overlap/crowding, excess length, lift count), or only the five in the original plan?
- Trail-design model: should the 160 km and Olympic checks be hard constraints in the optimiser rather than weighted terms? Some optimised designs drop below 160 km when that term gets a small weight. (The plan handles both: 160 km as a growing penalty plus a strict final check, Olympic courses chosen first and locked; docs/plan/2_optimization.md, Sections 4 and 5.)
