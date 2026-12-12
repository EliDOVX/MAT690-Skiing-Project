# The resort model (code)

The model in [`docs/plan/`](../../docs/plan/README.md), in three parts: `objective/`
(Part 1), `optimization/` (Part 2) and `analysis/` (Part 3, not started). The design
is in [`IMPLEMENTATION_PLAN.md`](IMPLEMENTATION_PLAN.md). Section 8 there lists the
plan changes the simplified search makes; they need team approval.

**Status (2026-12-12):** one complete development run works end to end and passes
the strict check: 160 km, the mix, beginner access, no overlap, all Olympic events.
These aren't results yet, because several values are still [INCOMPLETE] in
`docs/ASSUMPTIONS.md` and were filled with development values. See the findings in
IMPLEMENTATION_PLAN.md, Section 8.

## How to run

From the repository root:

```bash
python3 -m models.resort.run --dev --weighting 0 --seed 0
```

`--dev` fills the [INCOMPLETE] values from `dev_values.py`. Its outputs go to
`models/resort/results/dev/` and are stamped "development values, not results".
Without `--dev`, the run stops and names the values still missing.

## What each file does

| File | What it does |
|---|---|
| `config.py` | Every constant, with its assumption number; [INCOMPLETE] values are `None` |
| `dev_values.py` | Development stand-ins for the [INCOMPLETE] values; never results |
| `layout_dev.csv` | Development layout, placed by hand: 7 platforms, the base and 6 lift bottoms, 12 lifts (A52) |
| `common/terrain.py` | Elevation and property boundary on a square metric grid (A37, A38); the ski area (A52) |
| `common/layout.py` | Platforms, terminals and lifts; checks that lifts don't cross |
| `common/trail.py` | A trail (a path of grid cells) and its measurement: length, grades, color (A29, A40), built-in checks (A41, A43, A44) |
| `objective/terms.py` | Map summary, quality terms Q1 to Q5, violations, score $J$ |
| `objective/access.py` | Beginner access (A60) |
| `objective/weights.py` | Samples weightings (A51) |
| `optimization/network.py` | Grid graph, downhill routing, the no-overlap and keep-out test, the map state |
| `optimization/search.py` | Moves, Olympic courses, starting map, annealing, repair, hill-climb, strict check |
| `run.py` | One complete run and its outputs |

## Outputs of a run

`results[/dev]/run_w<K>_s<S>/` holds `summary.md`, which describes every other file
in it, plus `trails.csv`, `trail_points.csv`, `olympic.csv`, `trace.csv` and `map.png`.
The first development run is
[`results/dev/run_w0_s0/summary.md`](results/dev/run_w0_s0/summary.md).
