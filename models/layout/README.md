# Phase 1: the resort layout (base, lifts, valid area)

**Status:** first version, 2026-12-12, by Claude (vigilant-mccarthy session) at a team member's request. The team builds the model in two phases (docs/DECISIONS.md, 2026-12-12): phase 1 fixes the base, the lifts and the valid area; phase 2, the trail optimizer of docs/plan/2_optimization.md (worked on by a teammate), takes them as input. The team member chose a **greedy automatic choice of lifts** on the **reduced area**, with **lifts for each level** placed where the terrain changes from green and blue to black. This fills A52 (platform and lift layout) in the team's plan, if the team adopts it.

**Hand-off to phase 2:** [handoff/](handoff/README.md): `base.csv`, `lifts.csv`, `lift_graph.csv`, `valid_area_outline.csv`.

## Purpose and what each part is for

| Part | Goal it serves |
|---|---|
| Valid area and base (A70, A71) | "Inside the property" and every trail ending at the base or a lift bottom (docs/plan/2_optimization.md, Section 2) |
| Ways down by level (A74) | Lifts must carry skiers back up and trails must connect lift tops to end points (plan, Section 2.2); colors are the problem's bands |
| Lifts per level (A72) and the transition height (A75) | Green terrain served by green lifts low down, black by black lifts high up, so phase 2 can meet the 20 / 40 / 40 mix with trails that beginners can reach (A60) |
| Greedy choice | A reproducible layout instead of a hand-drawn one (team member's choice) |
| Checks | Everything returns to the base; each lift works at its level; the Olympic downhill fits (A55) |

## Inputs and assumptions

- Elevation A37 and boundary A38, through `models/development_area/terrain.py`.
- Valid area and base: the development area for D = 800 m (A70, A71; [models/development_area/](../development_area/README.md)): 8,449 acres. The base area is the gentle base patch inside it (133 acres; the rest of the 201-acre patch lies below the A71 cut).
- A72 (**unverified**): 20 lifts, 4 green, 8 blue, 8 black.
- A73 (**unverified**): straight lifts inside the valid area, at most 2,500 m long on the map, rising at least 100 m.
- A74 (**unverified**): ways down step by step on the 10 m grid; candidate lift ends on a 250 m lattice.
- A75 (**unverified**): green lifts top out at or below the transition height 2,042 m, black lifts above it.
- Also A32 (straight, no crossing), A41 (80 % maximum), A55 (Olympic downhill drop). No outside data.

## Variables

| Symbol | Meaning | Units |
|---|---|---|
| $\ell$ | level: green, blue, black | |
| $g_{\max}(\ell)$ | steepest step on a way down: 0.25, 0.40, 0.80 | m/m |
| $F_\ell(t)$ | cells reachable from lift top $t$ by a level-$\ell$ way down | set of cells |
| $B_\ell(v)$ | cells from which a level-$\ell$ way down reaches end point $v$ (within 50 m of a lift bottom, or anywhere in the base area) | set of cells |
| $C_\ell$ | cells of color $\ell$: grade under 25 %, 25 to 40 %, 40 to 80 % | set of cells |
| $S_\ell$ | cells of color $\ell$ already served by chosen lifts of level $\ell$ | set of cells |
| $z_T$ | transition height, 2,042 m | m |

## Method (`layout.py`)

1. **Ways down.** For each level, a directed graph on the valid area's cells (427,826 cells of 7.8 m × 10.3 m): an edge to each of the 8 neighbours that is lower, with step grade at most $g_{\max}(\ell)$. Graph searches give $F_\ell(t)$ for every candidate top and $B_\ell(v)$ for every candidate bottom.
2. **Candidate lifts.** Every pair (bottom, top) of lattice points (543, 250 m apart) or the base, with the top at least 100 m higher, at most 2,500 m apart, and the straight line inside the valid area. A pair is a candidate for level $\ell$ if a level-$\ell$ way down leads from its top to its bottom ($t \in B_\ell(b)$), and, under A75, if its top is on the right side of $z_T$. This gives 1,350 green, 7,287 blue and 6,436 black candidates.
3. **What a lift serves.** Lift $(b, t)$ of level $\ell$ serves its pod: the cells of its own color on some level-$\ell$ way down from its top to its own bottom, $P = F_\ell(t) \cap B_\ell(b) \cap C_\ell$.
4. **Greedy.** Levels in turn (green, blue, black), up to each level's quota. Each step adds the candidate with the largest new area $|P \setminus S_\ell|$ that passes:
   - it is not already chosen and doesn't cross a chosen lift (sharing an end is allowed);
   - **reached from the base:** its bottom is in the base area's way down, or on a level-$\ell$ way down from the top of a chosen lift that can itself be reached from the base;
   - **leads back:** from its top a level-$\ell$ way down reaches the base area, or the bottom of a chosen lift that leads back.
5. **Checks** on the final layout: everything returns (every lift reached from the base and leading back, at black level); each lift does so at its own level; no crossings; the Olympic downhill fits (some lift top has a black-level way down 800 m or more long in drop, A55).

Commands, from the repo root (after `python models/development_area/run.py`):

```
python models/layout/layout.py         # about 30 s: hand-off files and results
python models/layout/plots.py          # maps and 3D views
python models/layout/sensitivity.py    # about 3 min: results/sensitivity.csv
```

## Results

![Plan view of the layout](../../figures/layout/layout_map.png)

*Figure 1. The phase 1 layout in plan view, by `plots.py`. Cells are colored by grade band (green under 25 %, blue 25 to 40 %, black 40 to 80 %, dark grey steeper than 80 %); pale red is ranch land outside the valid area. Lines are lifts (yellow green-level, orange blue-level, pink black-level), with a dot and name at the top. The dashed magenta line is the transition height, 2,042 m. The star is the base. Brown lines are 100 m contours.*

![3D view from the east](../../figures/layout/layout_3d_from_east.png)

*Figure 2. The valid area in 3D seen from the east, with the same colors and lifts, by `plots.py` (every third cell, hillshaded, vertical exaggeration 1.5×). Land outside the valid area is drawn light grey (outside the ranch) or pale red (inside the ranch).*

![3D view from the north](../../figures/layout/layout_3d_from_north.png)

*Figure 3. The same 3D view seen from the north, looking south up the mountain, with the base in front.*

An interactive version of the 3D view, which can be turned with the mouse, is [figures/layout/layout_3d.html](../../figures/layout/layout_3d.html) (download it and open it in a browser; it loads the plotly library from the web).

### The lifts ([handoff/lifts.csv](handoff/lifts.csv))

| Lift | Level | Bottom (m) | Top (m) | Length (m) | Rise (m) | Bottom to base (m) | New acres served |
|---|---|---|---|---|---|---|---|
| G1 | green | 1,677 | 1,970 | 1,772 | 293 | 849 | 401 |
| G2 | green | 1,689 | 1,970 | 2,117 | 281 | 0 | 131 |
| G3 | green | 1,671 | 1,970 | 2,023 | 299 | 1,033 | 127 |
| G4 | green | 1,718 | 2,010 | 1,764 | 292 | 2,562 | 93 |
| B1 | blue | 1,848 | 2,535 | 2,463 | 687 | 2,477 | 262 |
| B2 | blue | 1,923 | 2,901 | 2,498 | 978 | 2,121 | 125 |
| B3 | blue | 1,681 | 2,026 | 1,905 | 345 | 3,206 | 91 |
| B4 | blue | 1,677 | 1,916 | 1,414 | 239 | 849 | 67 |
| B5 | blue | 1,726 | 2,460 | 2,309 | 734 | 1,132 | 54 |
| B6 | blue | 1,834 | 2,432 | 2,305 | 597 | 3,970 | 36 |
| B7 | blue | 1,839 | 2,453 | 2,373 | 613 | 4,217 | 127 |
| B8 | blue | 1,803 | 2,235 | 2,266 | 432 | 5,591 | 69 |
| K1 | black | 1,961 | 2,901 | 2,357 | 940 | 2,299 | 516 |
| K2 | black | 1,883 | 2,535 | 2,238 | 652 | 2,518 | 347 |
| K3 | black | 1,834 | 2,342 | 1,909 | 508 | 3,970 | 191 |
| K4 | black | 1,880 | 2,452 | 2,238 | 572 | 5,979 | 170 |
| K5 | black | 1,726 | 2,520 | 2,478 | 794 | 1,132 | 163 |
| K6 | black | 1,880 | 2,301 | 1,772 | 421 | 5,979 | 149 |
| K7 | black | 2,044 | 2,530 | 2,307 | 486 | 7,715 | 86 |
| K8 | black | 2,044 | 2,770 | 2,373 | 726 | 7,715 | 203 |

- **Green lifts** run from the base area and the gentle ground just below it (bottoms within 2.6 km of the base) to tops at 1,970 to 2,010 m, just under the transition height. Three of them share one top, a hub on the shoulder west of the base.
- **Black lifts** top out at 2,300 to 2,901 m; their bottoms (median 1,881 m) sit near the foot of the steep ground, just below the transition height. The terrain shift the team member pointed out is where the black lifts start.
- **Blue lifts** spread across the middle of the mountain, tops at 1,916 to 2,901 m.
- 9 of the 20 lifts are longer than 2,300 m, close to A73's 2,500 m limit.

### Coverage ([results/coverage.csv](results/coverage.csv))

Columns: `level`, `lifts`, `acres_of_color_in_valid_area`, `acres_served` (cells of that color in the pods of that level's lifts), `share_served`.

| Level | Lifts | Acres of that color in the valid area | Served by that level's lifts | Share |
|---|---|---|---|---|
| green | 4 | 3,273 | 753 | 23 % |
| blue | 8 | 2,188 | 832 | 38 % |
| black | 8 | 2,884 | 1,825 | 63 % |

Served area is a measure for the greedy choice, not trail area: phase 2's trails occupy only a corridor inside it. Green cells off green ways down (for example gentle benches on steep slopes) can't be served by a green lift, so green coverage stays low. For scale, 160 km of trail at the A65/A66 corridor widths (45 to 70 m) covers about 1,800 to 2,800 acres.

The greedy steps are in [results/greedy_steps.csv](results/greedy_steps.csv) (columns: `step`, `lift`, `level`, `new_acres_served`, `total_acres_served_at_level`).

### Checks ([results/checks.csv](results/checks.csv))

| Check | Result |
|---|---|
| Everything returns (every lift reached from the base and leads back) | passed |
| Each lift reached and leading back at its own level | passed |
| No lift lines cross | passed |
| Olympic downhill fits | passed: a black-level way down from K1's top (2,901 m) drops 1,249 m |

### The lift graph ([handoff/lift_graph.csv](handoff/lift_graph.csv))

20 lift edges and 165 ski links (69 possible at green level, 96 at blue). Every lift top has at least one ski link, by the "leads back" check.

## Sensitivity ([results/sensitivity.csv](results/sensitivity.csv))

One setting changed at a time. Columns of the CSV: `case`, `settings`, `lifts`, then for each level the number of lifts, acres served and median top elevation, then `black_bottom_elev_median_m` and `all_checks_pass`.

| Case | Change | Acres served, green / blue / black | Median top (m), green / blue / black | Median black bottom (m) | All checks pass |
|---|---|---|---|---|---|
| main | defaults | 753 / 832 / 1,825 | 1,970 / 2,442 / 2,525 | 1,881 | yes |
| rule_all | --zone-rule all | 753 / 316 / 1,833 | 1,970 / 2,023 / 2,491 | 1,873 | yes |
| rule_none | --zone-rule none | 777 / 825 / 1,769 | 2,067 / 2,345 / 2,498 | 1,880 | yes |
| lifts_17 | --lifts 17 | 660 / 656 / 1,622 | 1,970 / 2,432 / 2,520 | 1,880 | yes |
| lifts_24 | --lifts 24 | 835 / 960 / 1,902 | 1,970 / 2,452 / 2,452 | 1,883 | yes |
| maxlen_2000 | --max-length 2000 | 753 / 696 / 1,504 | 1,957 / 2,398 / 2,498 | 1,922 | yes |
| maxlen_3000 | --max-length 3000 | 753 / 858 / 1,866 | 1,970 / 2,442 / 2,556 | 1,860 | yes |

- **The transition rule (A75)** keeps green lifts low (median top 1,970 m against 2,067 m with no rule) at a cost of 3 % of green coverage. Also keeping blue lifts below $z_T$ ("all") cuts blue coverage by 62 %, which is why blue lifts may go anywhere.
- **The number of lifts (A72)** changes coverage roughly in proportion; the layout's shape (green low, black starting near 1,880 m) stays.
- **The length limit (A73)** matters most for black: 2,000 m cuts black coverage by 18 %, 3,000 m adds 2 %. It needs a source.
- Every case passes all four checks.

## Sanity checks

- **Lift lengths and rises:** 1.4 to 2.5 km and 239 to 978 m, the size of real chairlifts (not checked against a source in the repo; see A73).
- **Number of lifts:** 20, inside the 17 to 24 that the comparison resorts' km-per-lift ratio suggests for 160 km.
- **Areas:** cell area 7.76 m × 10.30 m = 79.9 m²; 427,826 cells × 79.9 m² / 4,046.86 m² per acre = 8,449 acres, the valid area of models/development_area.

## Limitations

- Lifts are chosen one at a time; a different order or a joint choice might serve more terrain. Greedy doesn't guarantee the best layout.
- A pod counts terrain on *possible* ways down, not trails. Phase 2 decides the trails, and may not use every pod.
- The level quotas and the transition height are modeling devices (A72, A75). Real lifts serve every level from their top.
- Lift ends are on a 250 m lattice, so a better spot within 125 m may be missed (A74).
- Lift-line clearance, towers, wind and avalanche paths are not modeled.
