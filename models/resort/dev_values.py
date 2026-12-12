"""DEVELOPMENT VALUES ONLY. Not results, not assumptions.

These stand in for values docs/ASSUMPTIONS.md marks [INCOMPLETE], so the code can be
tested and timed before the team chooses them (models/resort/IMPLEMENTATION_PLAN.md,
Section 4.1). They are used only with `--dev`; such runs write to results/dev/ and are
stamped as development runs. None of them may be cited in the paper. Each will be
replaced by the team's value (same name, in config.py) when its entry is completed.
"""
ELEVATION_SOURCE = "usgs_10m"   # A37 candidate (docs/notes/elevation_data.md)
GRID_M = 30.0                   # A37: one 30 m grid for everything (simplified search)
BOUNDARY_SOURCE = "geopdf"      # A38 candidate
LAYOUT_FILE = "layout_dev.csv"  # A52: a provisional hand-placed layout, models/resort/layout_dev.csv
SKI_AREA_MIN_Y = -4650.0        # A52: ski area = property north of this y (m), largest piece
TERM_SCALE = {"Q2": (0.0, 1.0), "Q3": (0.0, 1.0), "Q4": (0.0, 1.0), "Q5": (0.0, 1.0)}  # A49
WEIGHT_BOUNDS = (0.05, 0.40)    # A51: the setup session's suggestion in 1_objective.md
N_WEIGHTINGS = 4                # A51
ANNEAL = dict(steps=30000, t_start_accept=0.5, t_end_ratio=1e-3,
              lambda_start=1.0, lambda_end=100.0, repair_steps=5000)           # A56
N_STARTS = 1                    # A57
MOVES = dict(target_grades=(0.15, 0.32, 0.55),   # A58: one per color (only the color is used)
             grade_cost=100.0,    # K in the route cost length x (1 + K d), d = distance outside the band (10 before 2026-12-12; Section 8, finding 18)
             band_margin=0.02,    # band narrowed by this on each side (unverified dev value)
             start_stall=1000)     # starting map stops after this many failed additions in a row
