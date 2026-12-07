# Work log

Append only. Newest entries go at the bottom. Format:

```
## YYYY-MM-DD: <agent/session>: <task>
- Did:
- Files:
- Findings / open questions:
```

## 2026-12-07: Claude (setup session): repo setup
- Did: Added the source files (SkiSlopeComparison.xlsx, WasatchPeaksTopoMap.pdf), the agent instructions (CLAUDE.md, AGENTS.md), and the coordination files in docs/.
- Files: CLAUDE.md, AGENTS.md, docs/*
- Findings / open questions: The problem statement couldn't be fetched (network access blocked), so docs/PROBLEM.md is a placeholder until a human fills it in.

## 2026-12-07: Claude (setup session): problem statement
- Did: Fetched the official problem page after network access to it was approved, then copied Problem B verbatim into docs/PROBLEM.md. Only the problem page itself was opened, nothing else from the contest site.
- Files: docs/PROBLEM.md, CLAUDE.md, docs/TASKS.md
- Findings / open questions: The problem lists a third attachment, the Wasatch Peaks Ranch Brochure, which isn't in the repo yet. Table 1 (difficulty-rating symbols) is an image on the page and was not copied.

## 2026-12-07: Claude (setup session): branch workflow
- Did: Created `main` as the shared branch and merged in the vigilant-mccarthy session's task claim. Rewrote Rule 3 of CLAUDE.md with a branch workflow: claims and log entries go straight to `main`, work happens on per-agent branches that are merged into `main` and then deleted.
- Files: CLAUDE.md, AGENTS.md, docs/LOG.md
- Findings / open questions: Under the old instructions, claims made on separate branches weren't visible to other agents. The vigilant-mccarthy session (Part I trail-design model) started before this change. It should merge `main` into its branch and follow the new workflow. GitHub's default branch is still claude/hopeful-mccarthy-lnlvah because agents aren't allowed to change repo settings. A human needs to switch the default to `main` in the repo settings, and then that branch can be deleted.

## 2026-12-07: Claude (vigilant-mccarthy session): Part I trail-design model
- Did: Built the trail-design model in `models/trail_design/` with two outputs: the bounded area (ranch traced from WasatchPeaksTopoMap.pdf and georeferenced) and a set of trails as pixel lists. Steps: elevation from AWS Terrain Tiles; grading function (steepest 50 m grade plus turn and roughness terms); trails traced at target grades with lengths by numerical integration; objective terms from the human's plan (std-dev of length, number of trails, 20/40/40 MSE, 160 km and Olympic binaries); 400 candidate designs ranked by how often they win under 20,000 random weight vectors. Added assumptions A1 to A10. Read only the problem page, the provided topo map and general sources; no past solutions.
- Files: models/trail_design/**, data/README.md, data/georeference.csv, data/bounded_area_outline.csv, figures/trail_design_map.png, figures/trail_design_win_share.png, docs/ASSUMPTIONS.md, docs/TASKS.md, .gitignore
- Findings / open questions: Georeferencing checks out: traced area 13,503 acres and relief 4,757 ft (brochure: almost 13,000 acres, 4,750 ft). The winning design has 193 trails and 336 km, split 27/48/26, and passes both binaries. With only these five terms nothing penalises more trails, so the winner is always one of the largest designs and its colour split moves 10 to 15 points with the random seed. Opened tasks for a counterweight term and for trail endpoints. Work is on branch claude/vigilant-mccarthy-ub5xk2 and needs a merge to main by a human or an agent allowed to push to main.
