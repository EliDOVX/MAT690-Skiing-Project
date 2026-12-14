# Paper figures

Figures and tables made only for the paper's appendices, from saved model output. File names carry the paper's appendix letter (letters as in the final paper; the appendices were relettered on 2026-12-12 and the files renamed on 2026-12-14).

`appendix_maps.py` draws the grade-band map for the paper's Appendix A. Run from the repository root (Python 3 with numpy and matplotlib):

```bash
python3 -m models.paper_figures.appendix_maps
```

- **figures/paper/grade_bands.png:** grade at every point of the 10 m elevation grid inside the property, in the problem's color bands. Gives paper Section 3.1's shares: 32 % green, 25 % blue, 41 % black, 2 % too flat.

The numbers are in [results.md](results.md). The map is for the paper only; the model does not use it.

`appendix_tables.py` makes the tables and the figure for the paper's appendices from the final map's saved files (no new model run):

```bash
python3 -m models.paper_figures.appendix_tables
```

- **appendix_tables.md:** every table, as Markdown, headed by the paper's appendix letter: C main slopes and Olympic courses, D the full ranking, E platforms, terminals and lifts. It also keeps the numbers for the optimization-progress figure, which was cut from the paper (see `paper/cut/`).
- **appendix_c_main_slopes.csv** (`rank_by_length, start, end, own_color, effective_color, length_m, drop_m, olympic_course_on_it`), **appendix_c_olympic.csv** (`event, start, fis_range_m, course_drop_m, course_length_m, mean_grade_pct`), **appendix_e_lifts.csv** (`bottom, top, horizontal_m, rise_m, length_m`).
- **figures/paper/optimization_progress.png** (not in the paper since the cut): the quality score, the score used during optimization, the rule breaking and the total length over the 30,000 annealing steps of weighting 1 (from `models/resort/results/run_w1_s0/trace.csv`).
