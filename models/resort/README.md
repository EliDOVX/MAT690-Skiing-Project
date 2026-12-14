# The resort model (code)

The model in [`docs/plan/`](../../docs/plan/README.md), in three parts: `objective/`
(Part 1), `optimization/` (Part 2) and `analysis/` (Part 3, see
[`analysis/README.md`](analysis/README.md)). The model is described step by step, for a
reader, in [`PROCEDURE.md`](PROCEDURE.md). The design
is in [`IMPLEMENTATION_PLAN.md`](IMPLEMENTATION_PLAN.md). Section 8 there lists the
plan changes the simplified search makes; the team approved them on 2026-12-12
(docs/DECISIONS.md).

**Status (2026-12-12):** every value is set (`config.py`); the open ones took the
values the development runs tested, by team decision. The results are in
[`results/summary.md`](results/summary.md): 20 weightings (A51) annealed from one
shared starting map, all 20 valid, 8.5 minutes in all. The final map, the medoid of
the valid maps, is weighting 1: 160.3 km, 122 trails, effective mix 25/40/35
([`results/run_w1_s0/summary.md`](results/run_w1_s0/summary.md)). The development
runs that led here (the record behind IMPLEMENTATION_PLAN.md, Section 8) were
removed from main 2026-12-12; in git history at commit eda133c (`models/resort/results/dev/`).

## How to run

From the repository root, every weighting and the final map (about 10 minutes with
4 processor cores):

```bash
python3 -m models.resort.run --all
```

One weighting only:

```bash
python3 -m models.resort.run --weighting 0
```

To test a layout first (about a minute):

```bash
python3 -m models.resort.optimization.check_layout
```

## What each file does

| File | What it does |
|---|---|
| `config.py` | Every constant, with its assumption number |
| `layout.csv` | The layout, placed by hand (A52) |
| `common/terrain.py` | Elevation and property boundary on a square metric grid (A37, A38); the ski area (A52) |
| `common/layout.py` | Platforms, terminals and lifts; checks that lifts don't cross |
| `common/trail.py` | A trail (a path of grid cells) and its measurement: length, grades, color (A29, A40), built-in checks (A41, A43, A44) |
| `objective/terms.py` | Map summary, quality terms Q1 to Q5, violations, score $J$ |
| `objective/access.py` | Effective colors (A60) |
| `objective/weights.py` | Samples weightings (A51) |
| `optimization/network.py` | Grid graph, downhill routing, the no-overlap and keep-out test, the map state |
| `optimization/search.py` | Moves, Olympic courses, lift returns, starting map, annealing, repair, hill-climb, strict check |
| `optimization/check_layout.py` | Tests a layout: easiest route colors, each lift's way back down, access from the base |
| `run.py` | Runs: one weighting, or every weighting and the medoid (`--all`) |

## Outputs

`results/run_w<K>_s<S>/` holds one weighting's run: `summary.md`, which describes
every other file in it, plus `trails.csv`, `trail_points.csv`, `olympic.csv`,
`trace.csv` and `map.png`. `results/summary.md` lists every weighting, names the final
map and describes `weightings.csv` and `coverage.png`. `layout_check.md` checks the layout
(`python3 -m models.resort.optimization.check_layout`).
