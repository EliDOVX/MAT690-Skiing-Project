# The resort model (code)

The model in [`docs/plan/`](../../docs/plan/README.md), in three parts: `objective/`
(Part 1), `optimization/` (Part 2) and `analysis/` (Part 3, not started). The design
is in [`IMPLEMENTATION_PLAN.md`](IMPLEMENTATION_PLAN.md). Section 8 there lists the
plan changes the simplified search makes; the team approved them on 2026-12-12
(docs/DECISIONS.md).

**Status (2026-12-12):** every value is set (`config.py`); the open ones took the
values the development runs tested, by team decision. The results are in
[`results/summary.md`](results/summary.md): every weighting (A51) annealed from one
shared starting map, and the final map, the medoid of the valid maps. The
development runs that led here are in `results/dev/` (made with earlier code and
values; kept as the record behind IMPLEMENTATION_PLAN.md, Section 8).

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
map and describes `weightings.csv` and `coverage.png`. The development runs are in
`results/dev/`; `layout_check.md` there checks the layout.
