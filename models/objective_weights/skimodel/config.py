"""
Every tunable number in the model lives here, with the reason it has the value it has.

Nothing else in the package hard-codes a modelling choice. If you want to change an
assumption (trail widths, lift costs, the 160 km requirement, ...) change it here and
re-run `python run_pipeline.py`.

Units: metres and kilometres inside the model; feet only where the problem statement or
the resort data use feet (converted on load).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

MODEL_DIR = Path(__file__).resolve().parent.parent      # models/objective_weights/
REPO_ROOT = MODEL_DIR.parent.parent                      # repository root
FT_PER_M = 3.280839895


# --------------------------------------------------------------------------------------
# Problem statement (HiMCM 2017 Problem B)
# --------------------------------------------------------------------------------------
@dataclass(frozen=True)
class ProblemSpec:
    # Difficulty bands as percent grade (rise/run * 100). Problem statement guideline.
    # A trail is rated by its HARDEST section.
    flat_max_grade: float = 6.0          # below this you can't really ski
    beginner_max_grade: float = 25.0     # 6-25 %  -> green circle
    intermediate_max_grade: float = 40.0 # 25-40 % -> blue square, >40 % -> black diamond
    # Target difficulty mix by trail length: "roughly 20% / 40% / 40%".
    target_mix: tuple[float, float, float] = (0.20, 0.40, 0.40)
    # How far from the target mix (each class, in fraction points) still counts as "roughly".
    mix_tolerance: float = 0.10
    # "At least 160 km of total slopes".
    min_total_km: float = 160.0


# --------------------------------------------------------------------------------------
# Terrain and candidate generation
# --------------------------------------------------------------------------------------
@dataclass(frozen=True)
class TerrainSpec:
    dem_csv: Path = REPO_ROOT / "data" / "wasatch_elevation_30m.csv"
    cell_m: float = 30.0                 # grid spacing of the CSV
    # Trails and lifts may use cells up to this many cells outside the approximate
    # ranch outline (the outline is hand-drawn, see data notes in README).
    outline_buffer_cells: int = 2
    # Length of the "section" used to judge a trail's hardest pitch. 3 edges ~ 90-130 m.
    section_edges: int = 3


@dataclass(frozen=True)
class CandidateSpec:
    # --- stations (points where lifts can start/end and trails can finish) ----------
    summit_window_m: float = 450.0       # local-max window used to find summit nodes
    junction_spacing_m: float = 450.0    # lattice spacing for mid-mountain nodes
    junction_max_grade: float = 35.0     # lift terminals need reasonably gentle ground
    base_max_grade: float = 12.0         # base area must be gentle
    n_base_candidates: int = 3           # model tries each and keeps the best
    min_base_elev_m: float = 1600.0      # ~5,250 ft; lower than this is poor for snow
    # --- lifts -----------------------------------------------------------------------
    lift_min_rise_m: float = 200.0
    lift_max_rise_m: float = 900.0       # long detachable chairs / gondola sections
    lift_min_len_m: float = 500.0
    lift_max_len_m: float = 3500.0       # horizontal length
    lift_max_mean_grade: float = 80.0    # % ; steeper than this is unbuildable for a chair
    lifts_per_bottom: int = 5            # keep the best few lift options from each bottom
    # --- trails ----------------------------------------------------------------------
    trail_min_drop_m: float = 120.0
    trail_max_horiz_m: float = 5000.0    # straight-line distance top -> finish
    trail_targets_per_class: int = 6     # finishes kept per (top, difficulty class)
    # Extra path-finding rounds with a smooth random perturbation of the cost surface.
    # Each round finds slightly different lines down the same face, like the several
    # parallel runs a real lift serves. 0 = only the single least-cost path per finish.
    path_variant_rounds: int = 3
    path_variant_amplitude: float = 0.6  # +/- 60 % cost noise
    path_variant_smoothing_cells: float = 5.0
    seed: int = 11
    # Path-finding cost: penalty per unit of grade outside the class band (see candidates.py)
    over_grade_penalty: float = 40.0
    under_grade_penalty: float = 2.0
    uphill_tolerance: float = 0.02       # allow 2 % uphill run-outs, forbid more


# --------------------------------------------------------------------------------------
# Objective function: costs and reference scales
# --------------------------------------------------------------------------------------
@dataclass(frozen=True)
class ObjectiveSpec:
    # Feature names, in the order the weight vector uses. See objective.py for formulas.
    features: tuple[str, ...] = (
        "skiable_km",      # more trail is better, with diminishing returns
        "vertical",        # lift-served vertical drop
        "snow_quality",    # high and north/north-east facing terrain holds snow
        "run_variety",     # "main slopes of varying lengths"
        "olympic",         # has a run with Olympic downhill vertical (>= 800 m)
        "mix_match",       # closeness to the 20/40/40 difficulty mix
        "lift_economy",    # cheaper lift system is better
    )
    km_scale: float = 120.0              # s = 1 - exp(-km / km_scale)
    vertical_ref_m: float = 1400.0       # ~4,600 ft, the ranch's full vertical
    olympic_downhill_m: float = 800.0    # FIS men's downhill minimum vertical
    snow_aspect_best_deg: float = 22.5   # NNE is the best snow-holding aspect in Utah
    snow_elev_weight: float = 0.6        # snow index = 0.6*elevation + 0.4*aspect
    run_length_bins_km: tuple[float, ...] = (0.0, 1.0, 2.0, 3.0, 4.5, 99.0)
    # Lift capital cost: rough 2020s numbers for detachable chairlifts (USD millions).
    lift_fixed_cost_musd: float = 5.0
    lift_cost_per_km_musd: float = 4.0
    lift_cost_scale_musd: float = 200.0  # s = exp(-cost / scale)
    # Trail widths (m) used only to convert km of trail into skiable acres.
    trail_width_m: tuple[float, float, float] = (50.0, 45.0, 35.0)
    # Annual snowfall assumed for the ranch (Snowbasin is the adjacent resort).
    site_snowfall_in: float = 300.0


# --------------------------------------------------------------------------------------
# Optimiser (greedy network builder, see optimize.py)
# --------------------------------------------------------------------------------------
@dataclass(frozen=True)
class OptimizerSpec:
    # Constraint penalty: the greedy maximises  J - penalty * violation.  Large enough that
    # an infeasible design never beats a feasible one by much.
    penalty: float = 2.0
    max_steps: int = 600
    # A trail must add at least this share of NEW (not already cut) trail length. Stops the
    # optimiser from padding the run count with near-duplicate paths.
    min_new_fraction: float = 0.5
    n_workers: int = 4                   # parallel processes for the weight sweep


# --------------------------------------------------------------------------------------
# Weight sampling, admissibility and aggregation
# --------------------------------------------------------------------------------------
@dataclass(frozen=True)
class WeightSpec:
    n_samples: int = 200                 # weight vectors tried
    dirichlet_alpha: float = 1.0         # 1.0 = uniform over the simplex
    seed: int = 2017
    # A weighting is admissible only if its optimal design looks like a real resort:
    # these ratios must fall inside the [lo, hi] percentile band of the comparison resorts
    # (data/ski_slope_comparison.csv, North American rows). See weights.py.
    envelope_ratios: tuple[str, ...] = ("acres_per_lift", "km_per_lift", "acres_per_vertical_ft")
    envelope_percentiles: tuple[float, float] = (5.0, 95.0)


@dataclass(frozen=True)
class RankingSpec:
    # Primary comparison set: the spreadsheet provided with the problem.
    official_csv: Path = REPO_ROOT / "data" / "ski_slope_comparison.csv"
    # Sensitivity check: a larger set (35 resorts) from Wikipedia; its difficulty
    # percentages are estimates, see data/README.md.
    wikipedia_csv: Path = REPO_ROOT / "data" / "resorts_wikipedia_comparison.csv"
    # Features compared across resorts, in the canonical column names of ranking.py.
    # +1 = higher is better, -1 = lower is better.
    official_features: dict = field(default_factory=lambda: {
        "vertical_m": +1, "skiable_acres": +1, "slopes_km": +1, "lifts": +1,
        "peak_elev_m": +1, "mix_deviation": -1,
    })
    wikipedia_features: dict = field(default_factory=lambda: {
        "vertical_m": +1, "skiable_acres": +1, "n_runs": +1, "lifts": +1,
        "peak_elev_m": +1, "snowfall_in": +1, "mix_deviation": -1,
    })
    n_samples: int = 5000
    seed: int = 7


@dataclass(frozen=True)
class Config:
    problem: ProblemSpec = field(default_factory=ProblemSpec)
    terrain: TerrainSpec = field(default_factory=TerrainSpec)
    candidates: CandidateSpec = field(default_factory=CandidateSpec)
    objective: ObjectiveSpec = field(default_factory=ObjectiveSpec)
    optimizer: OptimizerSpec = field(default_factory=OptimizerSpec)
    weights: WeightSpec = field(default_factory=WeightSpec)
    ranking: RankingSpec = field(default_factory=RankingSpec)
    results_dir: Path = MODEL_DIR / "results"                  # CSV / Markdown / GeoJSON
    figures_dir: Path = REPO_ROOT / "figures" / "objective_weights"


DEFAULT = Config()
