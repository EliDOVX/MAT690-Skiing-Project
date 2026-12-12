"""DEVELOPMENT VALUES ONLY. Not results, not assumptions.

These stand in for values docs/ASSUMPTIONS.md marks [INCOMPLETE], so the code can be
tested and timed before the team chooses them (models/resort/IMPLEMENTATION_PLAN.md,
Section 4.1). They are used only with `--dev`; such runs write to results/dev/ and are
stamped as development runs. None of them may be cited in the paper. Each will be
replaced by the team's value (same name, in config.py) when its entry is completed.
"""
ELEVATION_SOURCE = "usgs_10m"   # A37 candidate (docs/notes/elevation_data.md)
GRID_M = 10.0                   # A37 candidate: about the data's own spacing
BOUNDARY_SOURCE = "geopdf"      # A38 candidate
LAYOUT_FILE = "layout_dev.csv"  # A52: a provisional layout, models/resort/layout_dev.csv
SAMPLE_M = 15.0                 # A54: the plan's "about 15 m"
TERM_SCALE = {"Q2": (0.0, 1.0), "Q3": (0.0, 1.0), "Q4": (0.0, 1.0), "Q5": (0.0, 1.0)}  # A49
WEIGHT_BOUNDS = (0.05, 0.40)    # A51: the setup session's suggestion in 1_objective.md
N_WEIGHTINGS = 4                # A51
ANNEAL = dict(steps=4000, t_start_accept=0.5, t_end_ratio=1e-3,
              lambda_start=1.0, lambda_end=100.0)                              # A56
N_STARTS = 2                    # A57
MOVES = dict(guide_spacing_m=45.0, nudge_start_m=60.0, nudge_end_m=5.0,
             route_grid_m=30.0, grade_cost=10.0,
             p_trail=None)      # A58: p_trail None = 1 / (k + 1) from the starting maps
POLISH = dict(step_start_m=20.0, step_min_m=5.0)                               # A59
