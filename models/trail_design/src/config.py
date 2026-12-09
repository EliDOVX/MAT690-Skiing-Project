"""Central configuration for the Wasatch Peaks Ranch ski-area model.

Every tunable number lives here so the report can cite one place.
"""
from pathlib import Path

MODEL = Path(__file__).resolve().parents[1]      # models/trail_design
REPO = MODEL.parents[1]
DATA = REPO / "data"                    # derived data (CSV) + download cache
CACHE = DATA / "cache"                  # binary downloads, not committed
OUT = MODEL / "results"                 # CSV / Markdown results
FIG = REPO / "figures" / "trail_design"
TOPO_PDF = REPO / "WasatchPeaksTopoMap.pdf"   # provided by COMAP, unchanged

# ---------------------------------------------------------------------------
# Study area (Step 1: data)
# ---------------------------------------------------------------------------
# The DEM box covers the whole provided topographic map. The bounded area
# itself is traced from the ranch outline on that map (see boundary.py).
BBOX = dict(lat_min=40.95, lat_max=41.17, lon_min=-111.93, lon_max=-111.70)
# Georeferencing of WasatchPeaksTopoMap.pdf rendered at MAP_DPI (boundary.py)
MAP_DPI = 220
FRANCIS_PEAK = (-111.8383, 41.0325)     # (lon, lat) anchor, end of radar road
FRANCIS_PEAK_PX = (692, 1705)           # (col, row) of that point on the map
OUTPARCEL_PX = (1012, 972, 1106, 1062)  # (col0, row0, col1, row1), not ranch land
LEGEND_PX = (1300, 2180)                # ignore red at col>=, row>= (legend box)

TILE_ZOOM = 13          # AWS Terrain Tiles zoom; ~14 m / px at this latitude
GRID_RES_M = 15.0       # resample DEM onto a square metric grid of this size

# ---------------------------------------------------------------------------
# Trail geometry (Step 3: how trails are traced and measured)
# ---------------------------------------------------------------------------
STEP_M = 15.0            # plan-view step when tracing a trail
MAX_TURN_DEG = 35.0      # largest heading change allowed per step
N_HEADINGS = 15          # candidate headings tested per step
# Width and grooming are design choices made per trail (see grading.py).
# Every traced trail is offered in each width, groomed or not; the optimiser
# picks at most one option per trail.
WIDTH_OPTIONS_M = (20.0, 40.0, 60.0)
GROOM_OPTIONS = (True, False)
MIN_TRAIL_LEN_M = 400.0  # shorter traces are discarded
MAX_OVERLAP = 0.35       # a new trail may reuse at most this share of used cells
INTEGRATION_DS_M = 5.0   # resampling step for numerical length integration

# Target grades used to generate candidate trails (rise/run). "None" means
# follow the fall line (steepest descent) - those become the steep runs.
TARGET_GRADES = [0.12, 0.18, 0.30, 0.36, 0.50, None]

# ---------------------------------------------------------------------------
# Grading function (Step 2)
# ---------------------------------------------------------------------------
GRADE_WINDOW_M = 50.0    # "most difficult part" = steepest 50 m stretch
GREEN_MAX = 0.25         # percent-slope thresholds from the problem statement
BLUE_MAX = 0.40
MIN_SKIABLE = 0.06       # flatter than this, skiers have to pole/skate
MAX_SKIABLE = 1.00       # 100 % (45 deg) - steeper is treated as a cliff
TURN_WEIGHT = 0.50       # see grading.py: scales grade * excess turn (rad)
ROUGH_WEIGHT = 0.50      # grade added per unit of grade std-dev (roughness)
REF_WIDTH_M = 40.0       # width at which the width term is zero
WIDTH_WEIGHT = 0.10      # grade added per unit of (REF - width) / REF
UNGROOMED_ADD = 0.05     # grade added when a trail is not groomed

# ---------------------------------------------------------------------------
# Objective (Step 3) and weight sampling (Step 4)
# ---------------------------------------------------------------------------
TARGET_SPLIT = (0.20, 0.40, 0.40)   # green / blue / black share of length
MIN_TOTAL_KM = 160.0
N_WEIGHT_SAMPLES = 20000   # weight vectors used to pick the robust design
N_OPT_WEIGHTS = 80         # weight vectors that each get a full optimisation
SA_ITERS = 20000           # simulated-annealing iterations per optimisation
RANDOM_SEED = 690

# Olympic alpine vertical-drop windows (m), FIS / IOC rules.
# A design passes if it has a distinct black-rated trail for each event.
OLYMPIC_EVENTS = {
    "Downhill (men)":    (800, 1100),
    "Downhill (women)":  (450, 800),
    "Super-G":           (400, 650),
    "Giant slalom":      (250, 450),
    "Slalom":            (140, 220),
}
