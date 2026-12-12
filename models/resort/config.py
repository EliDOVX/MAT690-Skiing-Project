"""Every constant of the resort model, each with its entry in the plan (docs/plan/) or
docs/ASSUMPTIONS.md.

The values that were open (A37, A38, A49, A51, A52, A56 to A58) were set on
2026-12-12 by team decision (docs/DECISIONS.md) to the values the development runs
used and tested (models/resort/IMPLEMENTATION_PLAN.md, Section 8). Development runs
from before then were removed from main 2026-12-12; in git history at commit eda133c (models/resort/results/dev/).
"""
from pathlib import Path

MODEL = Path(__file__).resolve().parent            # models/resort
REPO = MODEL.parents[1]
DATA = REPO / "data"
CACHE = DATA / "cache"                             # binary caches, not committed
RESULTS = MODEL / "results"
FIGURES = REPO / "figures" / "resort"

# ---------------------------------------------------------------------------------
# Inputs
# ---------------------------------------------------------------------------------
ELEVATION_SOURCE = "usgs_10m"   # A37: data/elevation_10m_grid.csv
GRID_M = 30.0                   # A37: one 30 m grid for everything (simplified search)
BOUNDARY_SOURCE = "geopdf"      # A38: data/ranch_boundary_geopdf.csv
LAYOUT_FILE = "layout.csv"      # A52: hand-placed platforms, terminals and lifts (models/resort/layout.csv)
SKI_AREA_MIN_Y = -4650.0   # A52: the ski area is the property north of this y (m), largest piece

# ---------------------------------------------------------------------------------
# Trails (Part 1, Section 2; Part 2, Section 3)
# ---------------------------------------------------------------------------------
GREEN_MAX = 0.25           # A29: green below 25 %, blue 25 to 40 %, black 40 % and over
BLUE_MAX = 0.40            # A29
GRADE_WINDOW_M = 100.0     # A40: grade = mean grade over a 100 m window
GRADE_MIN = 0.06           # A41
GRADE_MAX = 0.80           # A41
TURN_STRETCH_M = 50.0      # A43: turn checked within any stretch of s = 50 m
TURN_R_FRAC = 0.25         # A43: radius at least w / 4, so at most s / (w / 4) radians
MIN_TRAIL_M = 100.0        # A44
W_MAIN = 70.0              # A65: corridor of a trail that starts at a platform (m)
W_SEC = 45.0               # A66: corridor of a trail that starts on another trail (m)
KEEPOUT_R = 50.0           # A53 (unverified): keep-out radius around lift bottoms (m)
JUNCTION_R = W_MAIN + W_SEC  # A79: within 115 m of a trail's end points, and of every
                             #      platform and terminal, trails may meet
                             #      (optimization/network.py)

# ---------------------------------------------------------------------------------
# Objective (Part 1)
# ---------------------------------------------------------------------------------
MIN_TOTAL_KM = 160.0       # problem statement
MIX_TARGET = {"green": 0.20, "blue": 0.40, "black": 0.40}   # problem statement, A30
MIX_TOL = 0.05             # A42
Q2_BINS = 5                # A46
Q2_REVERT_PER_COLOR = 25   # A46
Q3_TRAPEZOID = (100, 175, 250, 350)   # A47
OLYMPIC_DROP_M = {         # A55: FIS men's Olympic vertical-drop ranges (m)
    "downhill": (800, 1100),
    "super_g": (400, 650),
    "giant_slalom": (300, 450),
    "slalom": (180, 220),
}
TERM_SCALE = {"Q2": (0.0, 1.0), "Q3": (0.0, 1.0), "Q4": (0.0, 1.0), "Q5": (0.0, 1.0)}  # A49: unscaled
WEIGHT_BOUNDS = (0.05, 0.40)    # A51
N_WEIGHTINGS = 20          # A51: as many as one batch runs in about 10 minutes on 4 cores (run.py --all)

# ---------------------------------------------------------------------------------
# Search (Part 2)
# ---------------------------------------------------------------------------------
ANNEAL = dict(steps=30000, t_start_accept=0.5, t_end_ratio=1e-3,
              lambda_start=1.0, lambda_end=100.0, repair_steps=5000)   # A56
N_STARTS = 1               # A57: one starting map, shared by every weighting
MOVES = dict(target_grades=(0.15, 0.32, 0.55),   # A58: one per color (only the color is used)
             grade_cost=100.0,    # K in the route cost length x (1 + K d), d = distance outside the band
             band_margin=0.02,    # band narrowed by this on each side
             start_stall=1000)    # starting map stops after this many failed additions in a row
N_WORKERS = 4              # weightings run at the same time (one per processor core here)


class Settings:
    """The values one run uses (this file)."""

    def __init__(self):
        self.__dict__.update({k: v for k, v in globals().items() if k.isupper()})

    def require(self, *names):
        """Stop if any named value is missing (None)."""
        missing = [n for n in names if getattr(self, n, None) is None]
        if missing:
            raise SystemExit("Missing values in config.py: " + ", ".join(missing))

    @property
    def out_dir(self):
        return self.RESULTS
