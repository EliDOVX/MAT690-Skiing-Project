# How the final map was made

This describes, step by step, how `models/resort/` turns the terrain into the final
trail map. It is the procedure behind
[`results/summary.md`](results/summary.md) and the final map
[`results/run_w1_s0/`](results/run_w1_s0/summary.md). The plan it follows is in
[`docs/plan/`](../../docs/plan/README.md); the changes made while building it, and the
development runs behind each, are in [`IMPLEMENTATION_PLAN.md`](IMPLEMENTATION_PLAN.md),
Section 8. Assumption and rule numbers (A29 and so on) refer to the plan documents and
[`docs/ASSUMPTIONS.md`](../../docs/ASSUMPTIONS.md).

## To reproduce

From the repository root (Python 3 with numpy, scipy and matplotlib):

```bash
python3 -m models.resort.run --all
```

This takes about 8.5 minutes on 4 processor cores and rewrites `models/resort/results/`. Every random choice is seeded, so the same code gives the same
maps.

## 1. Ground and property

- **Elevation:** the 10 m USGS grid `data/elevation_10m_grid.csv` (A37), resampled to one
  square **30 m grid** used for everything: routing, measuring trails, overlap and
  similarity (`common/terrain.py`).
- **Property:** `data/ranch_boundary_geopdf.csv` (A38). The **ski area** is the main
  block north of $y = -4650$ m in local metres (A52).

## 2. Layout: platforms, terminals and lifts

Placed by hand in `layout.csv` (A52): 8 platforms (lift tops), 7 terminals (the base
and 6 lift bottoms) and 14 lifts, in a chain of valleys running south from the base.
No lift crosses another. A lift may be a transfer lift, with no trail back down to its
own bottom. `optimization/check_layout.py` checks a layout before a run
(`results/layout_check.md`).

## 3. How a trail is drawn and measured

- **Routing graph:** each grid cell is a node with edges to its 16 nearest neighbours
  that go downhill at a grade between 6 % and 80 % (A41).
- **Drawing a trail:** a shortest-path search (Dijkstra) from its start to its end
  (`optimization/network.py`). An edge costs its length $\times (1 + K d)$, where $d$
  is how far the edge's grade lies outside the target color's band (A29) narrowed by
  0.02 on each side, and $K = 100$ (A58). So routes hold their color's grade, and they
  switchback when the fall line is too steep.
- **Blocked cells:** a route may not pass cells already used by other trails (no
  overlap, Section 2.4 of 1_objective.md) or the keep-out zone around a lift bottom
  (A53). Trails may meet only within 115 m of their own ends and of platforms and
  terminals (A79).
- **A trail starts** at a platform (a main slope) or on another trail (a branch). It
  **ends** at a terminal or joins another trail.
- **Built-in rules,** checked on every new trail and rejected if broken
  (`common/trail.py`):
  - inside the property;
  - grades between 6 % and 80 % (A41);
  - turn radius at least $w/4$, with $w$ the corridor width: 70 m for main slopes, 45 m
    for branches (A43, A65, A66);
  - at least 100 m long (A44), and at least 100 m of it outside the junction zones.
- **Color:** a trail's own color comes from its steepest 100 m window (A29, A40):
  green below 25 %, blue to 40 %, black above.
- **Effective color (A60):** the hardest of three things:
  - the trail's own color;
  - the hardest stretch on the easiest way to it from the base;
  - the hardest stretch on the easiest way from it back down to a terminal.

  Trails on those ways count only over the stretch actually skied
  (`objective/access.py`). The mix uses effective colors.

## 4. What a map must meet, and how it is scored

**Pass/fail (strict check):**
- at least 160 km of trail;
- each effective color within 5 percentage points of 20/40/40 by length (A42);
- no overlap and no trail in a keep-out zone;
- every trail reachable from the base and leading to a terminal;
- one course for each of the four Olympic alpine events (A55).

**Quality:** five terms, each from 0 to 1 (`objective/terms.py`):

| Term | Measures |
|---|---|
| Q1 | closeness of the mix to 20/40/40 |
| Q2 | variety of main-slope lengths (A46) |
| Q3 | number of trails, against real resorts of this size (A47) |
| Q4 | spread of trail length across the platforms' areas (1_objective.md, Section 4.5) |
| Q5 | share of each trail at a grade inside its color's band (A48) |

The terms are used unscaled (A49, unverified). A weighting $w$ (weights summing to 1,
each from 0.05 to 0.40, A51) gives the quality $\sum_j w_j Q_j$.

## 5. The search

1. **Fixed parts, built once.**
   - **Olympic courses:** the steepest route from each platform is drawn. Each event's
     course is the top of the route with the smallest drop that still reaches the
     middle of the event's FIS drop range (A55, A83). The courses are locked.
   - **Lift returns:** each lift without a way back down gets one trail from its top
     to its bottom where the terrain allows, drawn as easy as possible. These can be
     rerouted but not removed.
2. **Starting map, built once and shared by every weighting** (A57; seed 0).
   - Green trails are added first, until green has its share of 160 km, then blue,
     then black until the map passes 160 km.
   - Each trail starts only where a skier of its color can get to, so it counts at its
     own color.
3. **Simulated annealing, once per weighting** (A56; 30,000 steps).
   - **Each step makes one move:** add a trail, remove one, or reroute one at another
     color.
   - **Score:** quality minus $\lambda$ times the violation of the 160 km and mix
     conditions.
   - **Acceptance:** a worse move is accepted with probability $e^{\Delta/T}$. The
     temperature $T$ starts where about half of worse moves are accepted and falls
     geometrically to 1/1000 of that, while $\lambda$ rises from 1 to 100.
   - **Repair moves:** while the map breaks a condition, half of the moves aim at it.
     For example, a trail of a short color is added where a skier of that color can
     get to.
   - The best valid map seen is kept.
4. **Ending each run.**
   - Repair, if anything is still broken.
   - A hill-climb that reroutes every free trail at every other color and keeps
     improvements.
   - The strict check, which rebuilds the map from its trails and tests every
     condition from scratch.
5. **20 weightings** (A51), drawn uniformly within the bounds (A36), run 4 at a time.
   Each one is annealed from the shared starting map with its own seed.
6. **The final map is the medoid** (2_optimization.md, Section 8). Each valid map's
   footprint is the set of grid cells within $w/2$ of its trails. Two maps' similarity
   is the Jaccard index: shared cells divided by all cells covered. The medoid is the
   valid map most similar to all the others.

## 6. Final settings

All are in `config.py`:

| Setting | Value | Entry |
|---|---|---|
| Grid | 30 m | A37 |
| Ski area | north of $y = -4650$ m | A52 |
| Turn radius | at least $w/4$, checked over 50 m | A43 |
| Route cost $K$; band margin | 100; 0.02 | A58 |
| Starting map | stops after 1,000 failed additions in a row | A58 |
| Annealing | 30,000 steps; start accepting half of worse moves; end at 1/1000 of the start temperature; $\lambda$ from 1 to 100; 5,000 repair steps | A56 |
| Weightings | 20, each weight 0.05 to 0.40 | A51 |
| Starting maps | 1, shared | A57 |
| Term scaling | none | A49 |

## 7. Result

**All 20 weightings gave a valid map** (`results/summary.md`):

- effective green 20 to 25 %, blue 40 %, black 35 to 40 %;
- 160 to 195 km;
- 107 to 163 trails.

**The final map is weighting 1** (`results/run_w1_s0/`):
- 160.3 km and 122 trails, 9 of them main slopes;
- effective mix 25/40/35;
- all four Olympic events: downhill and super-G on P1, giant slalom on P7, slalom on P3;
- every trail reachable from the base;
- strict check passed.

**Coverage:** `results/coverage.png` shows how many of the 20 maps put a trail on each
grid cell. The maps agree on the main corridors from each platform and differ on the
in-fill between them.

## 8. Limits

- **The final map is typical, not the best.** Its green share is at the edge of the
  tolerance (Q1 = 0). Short maps leave fewer trails outside the shared corridors, so
  they score high on footprint similarity.
- **Unscaled terms (A49):** Q2 is 0.60 on 17 of 20 maps, so it hardly moves the score.
- **One starting map (A57):** this can't show whether a weighting's result is a lucky
  peak. The development seeds 0 to 5 gave quality within about 0.1 of each other
  (IMPLEMENTATION_PLAN.md, Section 8, finding 17).
- **Branch hairpins:** with radius $w/4$ checked over 50 m, branches can make a hairpin
  of any radius the 30 m grid allows. At the tightest turns the built trail must be
  narrower than its corridor (A43).
- **Grid detail:** the 30 m grid can't represent detail smaller than a cell.

## 9. Analysis of the final map (Part 3)

All of it is in one report, **"Analysis of the final map"**:
[analysis/report/final_map_analysis.md](analysis/report/final_map_analysis.md)
([PDF](analysis/report/final_map_analysis.pdf)). It covers the Problem Part 4 skier mix, the ranking by
category (Problem Part 2) and the conventional-wisdom checks (A62). The methods are in
[analysis/README.md](analysis/README.md). Still not done: the sensitivity checks marked "if time allows".

## 10. Figures

Both are made by `python3 -m models.resort.run --all`, which writes them to
`models/resort/results/` and copies them to `figures/resort/`.

- **[`figures/resort/final_map.png`](../../figures/resort/final_map.png).** The final
  map (weighting 1, the medoid of the 20 valid maps): 122 trails, 160.3 km. The
  background is slope-shaded relief from the 30 m grid with 100 m contours. Trails are
  colored by their own rating (A29), not their effective color. Each Olympic
  course is marked in its event's color over the top of its route, from a start triangle
  to a finish dot labeled with its vertical drop (A83); dashed lines are lifts, triangles are platforms and squares are
  terminals. The black outline is the ski area (A52); grey is the rest of the
  property.
- **[`figures/resort/coverage.png`](../../figures/resort/coverage.png).** For each
  30 m grid cell, the share of the 20 valid maps whose trail corridors (cells within
  $w/2$ of a center line) cover it. Bright cells are where most weightings put a
  trail.
