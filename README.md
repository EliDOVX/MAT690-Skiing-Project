# Designing a ski resort on Wasatch Peaks Ranch

Our team's work on HiMCM 2017 Problem B (Ski Slope), for MAT\*690\*E: design a ski area on the Wasatch Peaks Ranch property in Utah, rank it against North American resorts, and (a teacher's added question) check whether it can serve a beginner-heavy market.

**Start here: the paper, [paper/final_paper.pdf](paper/final_paper.pdf)** (also as [Markdown](paper/final_paper.md)). Everything else in this repository is the model, data and records behind it.

> **Note:** the paper in this repository is a slightly outdated version. The final, submitted paper is the team's Google Doc, which may include later edits that are not reflected here.

![The final map](figures/resort/final_map.png)

*The final design (paper Figure 6.1): 160.3 km of trail in 122 trails, 14 lifts, and courses for the four Olympic alpine events. Made by `models/resort/run.py`.*

## What is where

| Folder | Contents | Guide |
|---|---|---|
| [paper/](paper/) | The paper: one Markdown file per section, the assembled paper (`.md`, `.docx`, `.pdf`) and the script that builds it | [paper/README.md](paper/README.md) |
| [models/resort/](models/resort/) | The model: `objective/` (rules and score), `optimization/` (drawing trails and the search), `analysis/` (ranking and skier mix), and `results/` (one folder per weighting; `run_w1_s0` is the final map) | [README.md](models/resort/README.md) (code, how to run), [PROCEDURE.md](models/resort/PROCEDURE.md) (the method step by step) |
| [models/paper_figures/](models/paper_figures/) | Tables and maps made only for the paper's appendices | [README.md](models/paper_figures/README.md) |
| [data/](data/) | Data derived from the provided files and public sources (CSV), with the scripts that made them | [data/README.md](data/README.md) |
| [figures/](figures/) | Every figure, with what it shows and the command that makes it | [figures/README.md](figures/README.md) |
| [docs/](docs/) | The problem statement, the modeling plan, assumptions, decisions, and the team's task board and log | [docs/README.md](docs/README.md) |
| `SkiSlopeComparison.xlsx`, `WasatchPeaksTopoMap.pdf` | The problem's original attachments, unchanged (the spreadsheet is also in [data/ski_slope_comparison.csv](data/ski_slope_comparison.csv)) | |

## Rerunning the work

Everything runs from the repository root with Python 3 and numpy, scipy, pandas and matplotlib (the data scripts also use Pillow and pypdf; the paper build uses pandoc). Every result is already saved as Markdown, CSV or PNG, so nothing has to be run to read it.

| Step | Command | Time |
|---|---|---|
| The model: all 20 weightings and the final map | `python3 -m models.resort.run --all` | about 10 minutes on 4 cores |
| The analysis of the final map (ranking, skier mix) | see [models/resort/analysis/README.md](models/resort/analysis/README.md#how-to-run) | seconds |
| The paper's appendix tables and maps | `python3 -m models.paper_figures.appendix_tables` and `python3 -m models.paper_figures.appendix_maps` | seconds |
| The assembled paper | `python3 paper/build_paper.py` | seconds |

## Names used in this repository

- **Problem Part 1, 2, 4:** the contest's questions, plus the teacher's added skier-mix question (Part 4, called the "Teacher extension" in the paper).
- **A-numbers (A29, A51, ...):** numbered assumptions and modeling decisions, each with its justification, in [docs/ASSUMPTIONS.md](docs/ASSUMPTIONS.md) and [docs/plan/](docs/plan/README.md). The paper states them in words without the numbers.
- **Weighting $k$, `run_w<k>_s0`:** the model is run once for each of 20 sets of weights on its quality terms; the final map is the one most like the others (weighting 1).

## How this repository was made

The team worked with Claude (Anthropic). Claude sessions wrote the code, processed the data and drafted the paper in this repository, and the team made every modeling choice; the paper's AI Use Statement describes how the work was checked. [CLAUDE.md](CLAUDE.md) (and [AGENTS.md](AGENTS.md)) are the rules the agents followed, including not looking at past solutions to this contest problem. [docs/LOG.md](docs/LOG.md) records what was done and when.
