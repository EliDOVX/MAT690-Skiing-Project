# The paper

The final write-up. **To read it, open [final_paper.pdf](final_paper.pdf)** (or [final_paper.md](final_paper.md) on GitHub). The version submitted is the Google Doc made from [final_paper.docx](final_paper.docx).

> **Note:** the paper in this repository is a slightly outdated version. The final, submitted paper is the team's Google Doc, which may include later edits that are not reflected here.

## Files

| File | What it is |
|---|---|
| `final_paper.md`, `.docx`, `.pdf` | The whole paper in one file, built from the section files below. Don't edit these by hand. |
| `build_paper.py` | Builds the three files above: `python3 paper/build_paper.py` (needs pandoc and the pre-installed Chromium/Playwright). The .docx is formatted for Google Docs: open it in Drive (File > Open > Upload), not the PDF, or the equations and tables break. |
| `0_cover.md`, `0_table_of_contents.md`, `0_ai_use_statement.md`, `0_executive_summary.md` | Front matter (outside the 20-page limit) |
| `1_key_terms.md` to `8_strengths_weaknesses_conclusion.md` | Sections 1 to 8, the main report |
| `references.md` | APA reference list |
| `appendix_a_terrain.md` to `appendix_e_layout.md` | Appendices A (terrain), B (weightings), C (main slopes and Olympic courses), D (full ranking), E (layout: platforms, terminals, lifts) |
| `outline.md` | The outline the paper was written from, with the style rules |
| `final_map_analysis.pdf` | A copy of the working analysis report on the final map ([source](../models/resort/analysis/report/final_map_analysis.md)); background, not part of the paper |
| `cut/` | Appendices cut from earlier drafts, kept for the record ([cut/README.md](cut/README.md)) |

## Where the paper's results come from

| Paper | Source in the repository |
|---|---|
| Section 3, Appendix A (terrain) | [data/README.md](../data/README.md), [docs/notes/elevation_data.md](../docs/notes/elevation_data.md), [models/paper_figures/](../models/paper_figures/README.md) |
| Sections 4 and 5 (rules, score, search) | Plan: [docs/plan/](../docs/plan/README.md); code: [models/resort/](../models/resort/README.md); step by step: [PROCEDURE.md](../models/resort/PROCEDURE.md) |
| Section 6, Appendices B to E (final map, weightings, ranking) | [models/resort/results/summary.md](../models/resort/results/summary.md), final map [run_w1_s0](../models/resort/results/run_w1_s0/summary.md), ranking [analysis/](../models/resort/analysis/README.md), tables [models/paper_figures/appendix_tables.md](../models/paper_figures/appendix_tables.md) |
| Section 7 (teacher extension, skier mix) | [skier_mix_final_w1.md](../models/resort/analysis/results/skier_mix_final_w1.md) and the [final-map analysis report](../models/resort/analysis/report/final_map_analysis.md) |
| Every figure | [figures/README.md](../figures/README.md) |

**Names that differ between the paper and the working documents:** the paper's "Teacher extension" is "Problem Part 4" in `docs/` and `models/`. The paper numbers the pass/fail rules 1 to 9; the plan lists 10 conditions (see [docs/plan/README.md](../docs/plan/README.md)). The paper does not cite the A-numbers that the working documents use for assumptions and decisions.
