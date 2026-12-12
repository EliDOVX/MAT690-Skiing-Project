# Paper handoff (2026-12-12, Evan's paper-draft session)

Written at Evan's request so another Claude session can continue the paper. Everything below is already on `main`; nothing is uncommitted.

## Deliverable
- Paper for MAT\*690\*E (the asterisks are literal), Dr. Jarad Schofer, Phillips Exeter Academy. Due **December 14, 2026**, submitted as a Google Doc.
- Title: "Designing a Ski Resort for the Wasatch Peaks Ranch". Authors: Evan Garcia, Maxwell Lisuwandi, Eli Orbach, Alex Ren. Claude was the only AI tool used.
- Course guidelines:
  - Cover page.
  - AI Use Statement, under 1 page.
  - Executive Summary, at most 1 page; it also serves as the introduction.
  - Report of 8 to 20 pages.
  - References and appendices, which don't count toward the limit.
- Problem: HiMCM 2017 B, Problem Parts 1, 2 and 4. Part 4 is the teacher's skier-mix question. The memo (Part 3) is NOT required.

## Where things are
- `paper/` holds one Markdown file per section. `paper/outline.md` has the outline and writing order; `paper/0_table_of_contents.md` has the table of contents.
- Done:
  - `0_cover.md` (APA 7 student title page)
  - `0_ai_use_statement.md`
  - `1_key_terms.md`, `2_assumptions.md`, `3_data.md`, `4_objective.md`, `5_optimization.md` (all match the final model)
  - `8_strengths_weaknesses_conclusion.md`: 8.1 and 8.2 done; the results-based points and 8.3 Conclusion are blank
  - `appendix_a_trail_width.md`, `appendix_b_terrain.md`, `appendix_c_weightings.md`
  - `references.md` (APA)
- Final model:
  - Procedure: `models/resort/PROCEDURE.md`
  - Results: `models/resort/results/summary.md` and `run_w1_s0/` (the medoid map)
  - Analysis (ranking, skier mix, conventional-wisdom checks): `models/resort/analysis/` and `analysis/report/final_map_analysis.md`, written by another session
- Task board: `docs/TASKS.md`. Log: `docs/LOG.md`.

## What is left (in order)
1. **Section 6, results and ranking (Problem Part 2).** Memory says a teammate owns Sections 6 and 7; ask Evan before writing either.
   - Use `models/resort/results/` and `models/resort/analysis/results/rank_final_w1.csv`.
   - The category ranks are: vertical 5 of 17, skiable acres 12 of 17, terrain per lift 4 of 17.
   - A61 (the ranking criteria) is still listed as undecided in TASKS. Confirm the criteria with the team.
2. **Section 7, skier mix (Problem Part 4),** with a teammate. See `analysis/results/skier_mix_final_w1.md`.
3. **Section 8:** the results-based strengths and weaknesses, and the 8.3 Conclusion (short answers to Problem Parts 1, 2 and 4).
4. **Executive Summary,** at most 1 page, written last. An earlier draft was deleted at Evan's request.
5. **References:** add every new source cited.
6. **Table of contents:** add the subsections of Sections 6 to 8.
7. **Final assembly** in the Google Doc.

## Open items for the humans
- **Conventional-wisdom failures** (TASKS, Open questions): greens are not nearer the base, and blacks are not closer to the fall line. The team must choose: report these as limitations, or change the model.
- **Duplicate resort in the spreadsheet:** `data/ski_slope_comparison.csv` has two "Breckenridge" rows, one of them in British Columbia. Mention it in Section 6.
- **DOIs to confirm by hand** (doi.org is blocked from Claude's network): Jaccard (1912), Kaufman & Rousseeuw (1990), Dijkstra (1959), Zanaga et al. (2022).
- **Keep Table 8.2 up to date:** the "Some values rest on judgment" row and Sections 4.2 and 4.5 must stay in step if any unverified value changes. The unverified values are A53, A79's 30° angle, A49, the A58 margin, A56 and A51.

## Evan's rules for the paper (follow them)
- Keep it as simple as possible, and make only the changes he asks for. Explain any edit to a shared doc in plain terms first. He usually approves a list before anything is written.
- **Numbering:** Arabic numerals only, and "Problem Part N".
- **Reader and style:**
  - Assume the reader knows only basic math.
  - Use plain technical words, no figurative ones (for example, say "optimization", not "the search").
  - No massive paragraphs. Bullets and moderate tables are fine; huge tables are not.
- **Math:**
  - LaTeX everywhere, percentages included (`$25\%$`). Write "percentage points".
  - In chat, Evan can't read plain `$` math, so put math in a KaTeX widget.
- **Tables and figures:**
  - Every section or appendix that uses variables ends with a variable table (variable, meaning, unit).
  - Number the tables and figures by section, for example "Table 4.1" and "Figure B.2".
- **Citations:** APA author-date, no footnotes. Long evidence goes in an appendix, cited as "(see Appendix X)".
- **Symbols, one meaning each:**

  | Symbol | Meaning |
  |---|---|
  | $j$ | quality term |
  | $h$ | platform |
  | $k$ | color |
  | $n$ | trail piece |
  | $A$, $B$ | maps |
  | $M$ | Q2 bins |
  | $P$ | number of platforms |
  | $\Pr(\text{accept})$ | annealing acceptance probability |
  | $\alpha_j$ | weights |
  | $\mu$ | penalty weight |
  | $F = J - \mu V$ | score used during annealing |

  "Rule N" is written lower case.
- **After every paper change:** run a consistency check (symbols, numbering, cross-references, citations in references.md, wording). Update `docs/TASKS.md` and `docs/LOG.md` in the same push.
- **Repo rules** (`CLAUDE.md`): never look at past solutions to this contest, and never name it in web searches. Claim tasks on main. LOG is append-only. Never force-push main.

## Decisions made today that the paper reflects
- The paper was updated to the approved simplified model (Sections 1, 3, 4, 5 and 8).
- Q2 keeps 5 bins (Evan, decision card), recorded in DECISIONS. The paper names it as a weakness.
- Appendix B shows terrain only. Evan said the model does not use tree data, so the land-cover map was removed.
- The terrain shares on the final boundary are $32\%$ green, $25\%$ blue and $41\%$ black ($2\%$ too flat), from `models/paper_figures/results.md`.

## Status update (2026-12-12, hopeful-mccarthy session)
Items 1, 2, 3, 5 and 6 of "What is left" are done, at a team member's request: `paper/6_results_and_ranking.md`, `paper/7_skier_mix.md`, Section 8 (new Table 8.3 and 8.3 Conclusion), the references (Brent Harley and Associates; Föhn & Meister) and the table of contents. Still left: the Executive Summary and final assembly. The conventional-wisdom question is answered: limitations, with the aspect check not counted (docs/DECISIONS.md).
