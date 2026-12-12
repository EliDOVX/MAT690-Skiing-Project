"""Every constant of the resort model, each with its entry in docs/ASSUMPTIONS.md.

A value that docs/ASSUMPTIONS.md marks [INCOMPLETE] is None here. No result may be
produced while a value the run needs is None (see require() below). For testing the
code before the team has chosen those values, dev_values.py supplies labelled
development values; a run that uses them writes only to results/dev/ and stamps every
file "development values, not results" (models/resort/IMPLEMENTATION_PLAN.md, 4.1).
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
ELEVATION_SOURCE = None    # A37 [INCOMPLETE]: candidate "usgs_10m" (data/elevation_10m_grid.csv)
GRID_M = None              # A37 [INCOMPLETE]: cell size of the square metric grid (m)
BOUNDARY_SOURCE = None     # A38 [INCOMPLETE]: candidate "geopdf" (data/ranch_boundary_geopdf.csv)
LAYOUT_FILE = None         # A52 [INCOMPLETE]: CSV of platforms, terminals and lifts

# ---------------------------------------------------------------------------------
# Trails (Part 1, Section 2; Part 2, Section 3)
# ---------------------------------------------------------------------------------
GREEN_MAX = 0.25           # A29: green below 25 %, blue 25 to 40 %, black 40 % and over
BLUE_MAX = 0.40            # A29
GRADE_WINDOW_M = 100.0     # A40: grade = mean grade over a 100 m window
GRADE_MIN = 0.06           # A41
GRADE_MAX = 0.80           # A41
TURN_STRETCH_M = 50.0      # A43: at most 2 s / w radians of turn within s = 50 m
MIN_TRAIL_M = 100.0        # A44
W_MAIN = 70.0              # A65: corridor of a trail that starts at a platform (m)
W_SEC = 45.0               # A66: corridor of a trail that starts on another trail (m)
KEEPOUT_R = 50.0           # A53 (unverified): keep-out radius around lift bottoms (m)
SAMPLE_M = None            # A54 [INCOMPLETE]: sampling distance along a trail (m)
JUNCTION_R = W_MAIN + W_SEC  # A71: cells within 115 m of a trail's end points don't
                             #      count as overlap (where trails necessarily meet)

# ---------------------------------------------------------------------------------
# Objective (Part 1)
# ---------------------------------------------------------------------------------
MIN_TOTAL_KM = 160.0       # problem statement
MIX_TARGET = {"green": 0.20, "blue": 0.40, "black": 0.40}   # problem statement, A30
MIX_TOL = 0.05             # A42
Q2_BINS = 5                # A46
Q2_REVERT_PER_COLOR = 25   # A46
Q3_TRAPEZOID = (100, 175, 250, 350)   # A47
BEGINNER_MIN_SHARE = 0.5   # A60
OLYMPIC_DROP_M = {         # A55: FIS men's Olympic vertical-drop ranges (m)
    "downhill": (800, 1100),
    "super_g": (400, 650),
    "giant_slalom": (300, 450),
    "slalom": (180, 220),
}
TERM_SCALE = None          # A49 [INCOMPLETE]: {"Q2": (lo, hi), ...} from calibration runs
WEIGHT_BOUNDS = None       # A51 [INCOMPLETE]: (w_min, w_max)
N_WEIGHTINGS = None        # A51 [INCOMPLETE]

# ---------------------------------------------------------------------------------
# Search (Part 2)
# ---------------------------------------------------------------------------------
ANNEAL = None              # A56 [INCOMPLETE]: dict(steps, t_start_accept, t_end_ratio,
                           #                        lambda_start, lambda_end)
N_STARTS = None            # A57 [INCOMPLETE]
MOVES = None               # A58 [INCOMPLETE]: dict(guide_spacing_m, nudge_start_m,
                           #                        nudge_end_m, p_trail)
POLISH = None              # A59 [INCOMPLETE]: dict(step_start_m, step_min_m)


INCOMPLETE = {
    "ELEVATION_SOURCE": "A37", "GRID_M": "A37", "BOUNDARY_SOURCE": "A38",
    "LAYOUT_FILE": "A52", "SAMPLE_M": "A54", "TERM_SCALE": "A49",
    "WEIGHT_BOUNDS": "A51", "N_WEIGHTINGS": "A51", "ANNEAL": "A56",
    "N_STARTS": "A57", "MOVES": "A58", "POLISH": "A59",
}


class Settings:
    """The values one run uses: config.py, optionally overlaid with dev_values.py."""

    def __init__(self, dev=False):
        import importlib
        self.dev = dev
        src = {k: v for k, v in globals().items() if k.isupper()}
        if dev:
            dv = importlib.import_module(__package__ + ".dev_values")
            for k in INCOMPLETE:
                if src.get(k) is None and hasattr(dv, k):
                    src[k] = getattr(dv, k)
        self.__dict__.update(src)

    def require(self, *names):
        """Stop if any named value is still incomplete."""
        missing = [f"{n} ({INCOMPLETE[n]})" for n in names if getattr(self, n) is None]
        if missing:
            raise SystemExit("Incomplete in docs/ASSUMPTIONS.md, so no results can be "
                             "produced: " + ", ".join(missing)
                             + ". Use --dev for a labelled development run.")

    @property
    def out_dir(self):
        return self.RESULTS / "dev" if self.dev else self.RESULTS

    @property
    def stamp(self):
        return ("DEVELOPMENT VALUES, NOT RESULTS: this run used dev_values.py for values "
                "docs/ASSUMPTIONS.md marks [INCOMPLETE].") if self.dev else ""
