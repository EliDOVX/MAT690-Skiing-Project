# Conventional-wisdom checks on the final map (A62)

**Purpose.** Section 2 of the analysis plan ([docs/plan/3_analysis.md](../../../docs/plan/3_analysis.md)) compares the final map with six facts about how real ski areas are laid out. The model was never told these facts, so a map that agrees with them is evidence that the model works. A map that disagrees shows where it falls short. The checks and their expected results were fixed in **A62** before any final map existed. How each one is measured is fixed in **A84**, which was written after the map existed but before any check was run. The verdicts below are from the first and only run, and nothing in the model was changed because of them.

**Map:** the final map, weighting 1 (`models/resort/results/run_w1_s0/`, 160.3 km, 122 trails; see [PROCEDURE.md](../PROCEDURE.md)).

**Command** (from the repo root, about 2 s; `--all` also measures the other 19 weightings' maps):
```bash
python -m models.resort.analysis.conventional_checks --all
```
**Outputs:**
- [results/conventional_checks_run_w1_s0.md](results/conventional_checks_run_w1_s0.md): the generated tables, with every measured number;
- [results/conventional_checks_run_w1_s0.csv](results/conventional_checks_run_w1_s0.csv): columns `check` (1–6; 7 is difficulty vs terrain, reported only), `measure`, `value`, `compare` (the reference value, if any), `note`;
- [results/conventional_checks_all_weightings.csv](results/conventional_checks_all_weightings.csv): one row per weighting's map. Columns: `check1`–`check6` (1 = met); `ridge` and `ne` (shares of trail length); `groups`; `dist_<color>` (m from the base); `cos_<color>`; `km_per_1000ac`;
- [figures/resort/conventional_checks.png](../../../figures/resort/conventional_checks.png).

## Variables

| Symbol | Meaning | Units |
|---|---|---|
| $g$ | trail grade: elevation change over horizontal length, per grid step | m/m |
| $S$ | ground grade: magnitude of the elevation gradient (central differences on the 30 m grid, bilinear between cells) | m/m |
| $\theta$ | angle between the trail and the fall line; $\cos\theta = \min(g/S, 1)$ | – |
| ridge cell | a cell higher than both its neighbours along at least one grid axis (A62) | – |
| aspect | direction the ground faces (steepest descent), clockwise from north | degrees |

Shares and means are weighted by horizontal trail length. Colors are effective colors (A60).

## Results

| # | Check | Expected (A62) | Final map | Met? | Maps meeting it (of 20) |
|---|---|---|---|---|---|
| 1 | Ridges | trail share on ridge cells low | 12.4 % of trail length, vs 14.9 % of the ranch's cells | yes | 20 |
| 2 | Aspect | trail share facing N to E above the ranch's | 52.6 %, vs 48.4 % of the ranch | yes | 20 |
| 3 | Pods | trails cluster around lifts | 7.5 km/km² within 250 m of a lift line, 3.6 at 250–500 m, 1.8 at 0.5–1 km, 0 beyond | yes | 20 |
| 4 | Beginner terrain | greens nearest the base | mean distance 3.56 / 3.24 / 3.57 km; height above the base 424 / 421 / 578 m (green / blue / black) | **no** | 6 |
| 5 | Fall line | blacks closest to the fall line | mean cos θ 0.60 / 0.64 / 0.60 | **no** | 0 |
| 6 | Size | 24 to 103 km per 1,000 acres | 29.1 (160.3 km on 5,500 acres) | yes | 20 |

**Three of the five counted checks are met, on every one of the 20 maps: ridges, pods and size. Check 4 fails on the final map (and on 14 of 20 maps), and check 5 fails on all 20.** Check 2 (aspect) passes but is not counted. The team judged it not useful (2026-12-12): the ranch gives the trails essentially one natural direction, so the aspect share mostly reflects the ranch, not a choice the design made.

The same section, with the skier mix and the ranking, is in the final-map analysis report: [report/final_map_analysis.md](report/final_map_analysis.md) (Section 3), also as a [PDF](report/final_map_analysis.pdf).

![Checks 3 to 5 on the final map](../../../figures/resort/conventional_checks.png)

*Figure: checks 3 to 5 on the final map (weighting 1). Left: trail km per km² of ski area, in bands of distance from the nearest lift line (straight line from lift bottom to lift top). Middle: trail km by distance from the base terminal, one line per effective color. Right: share of each color's length by cos θ = g/S, where 1 means straight down the fall line. Made by `conventional_checks.py` from `trail_points.csv` and the 30 m elevation grid.*

### What the passes mean

- **1 Ridges and 2 Aspect** pass by modest margins (2 is not counted, see above): 2.5 percentage points below and 4.2 above the ranch's shares. No part of the model looks at ridges or aspect, so these come from the terrain and the grade rules alone. Trails need a fall line of the right steepness, and narrow crests rarely have one, which may explain check 1. With a 2-cell ridge test, the sensitivity check A62 asks for, the result still passes: 16.1 % of trail length vs 19.9 % of the ranch.
- **3 Pods** passes, but this check is partly built in. Every trail starts at a lift top or on another trail and ends at a lift bottom or on another trail (the map's structure: PROCEDURE.md, Section 3), so trails must start and end near lifts. What the check adds: no trail is more than 1 km from a lift line, and trail density halves with each step outward. Two other numbers are reported:
  - The trails form **2 linked groups, not 8 separate pods**: runs from neighbouring platforms join one another, as on real mountains where runs cross between lifts.
  - **Gaps:** half the ski area is within 234 m of a trail, but 10 % is more than 1.3 km from one. The ski area (9,455 acres after the A52 cut) is larger than the 5,500 acres the problem calls potential ski slopes, so the model leaves some of it unused.
- **6 Size** passes at 29 km per 1,000 acres, near the bottom of the comparison resorts' range (median about 45). It is low because the map sits near the 160 km minimum: on all 20 maps, the length stays within 160–195 km. Per acre of the whole ski area cut (9,455 acres) it would be 17, below the range. That reading is reported only, because the comparison resorts' figures are skiable acres, and 5,500 is the problem's estimate of those.

### What the failures show

**4 Beginner terrain.**
- Greens are as far from the base as the other colors, on average (3.6 km), not nearer.
- The base is at the north end of the ranch. On the final map, almost no green starts from the two lifts the layout gives beginners at the base: 0.6 km starts from "P2 beginner" and none from "P8 green ridge". Most green length starts at P1 summit (14.3 km) and P5 south ridge (13.9 km).
- No term in the objective (Q1–Q5, [1_objective.md](../../../docs/plan/1_objective.md) Section 4) rewards putting greens near the base. Q1 rewards the color mix in total; Q4 rewards spreading length evenly across all 8 platforms, which pulls every color, greens included, toward the far platforms.
- The 6 of 20 maps that pass do so by chance placement, not by design: their greens are 2.5–3.3 km from the base.

**5 Fall line.**
- Blacks are not the most fall-line-aligned color; blues are. All three colors have mean cos θ near 0.6: trails cross the slope at about 50° from the fall line on average.
- Two parts of the model explain this. First, color comes from a trail's steepest 100 m window (A40), so a trail is black if one pitch is black. On the final map, own-color black trails average g = 0.27 on ground with S = 0.46, so most of their length traverses at a blue grade between steep pitches. Second, effective color (A60) makes a trail black if the way to it is black: 17.0 of the 54.1 km of effective black is green or blue by its own grade.
- By own color, the three means are almost equal (0.61, 0.61, 0.62), so the check still fails. Nothing in the routing (A58: an edge costs more only for being outside its color's grade band) prefers the fall line over a traverse at the same grade.

These two failures are results, not bugs. Under the plan's rules (Section 2) they were not used to change the model. **The team chose to report them as limitations (2026-12-12; docs/DECISIONS.md).** A real resort would also add a beginner area next to the base, outside the 160 km of designed trails.

### Reported, not counted: difficulty vs terrain

Mean ground grade under each effective color: 0.32 / 0.35 / 0.44 (green / blue / black). Mean trail grade: 0.16 / 0.21 / 0.24. Both are ordered as expected, which follows from the rating rule (A29), so it is not an independent test.

## Sanity checks

- Horizontal length of all pieces: 156.1 km, against 160.3 km of 3-D length in `trails.csv`. The difference (2.6 %) is about what a mean grade near 0.2 gives ($\sqrt{1+0.2^2} \approx 1.02$).
- All shares are between 0 and 1. The ranch's N-to-E share (48 %) is about twice the 25 % a quarter of the compass would give on random ground, so N-to-E slopes are common on this ranch.
- $\cos\theta \le 1$ by construction: 7.6 % of black length (7.2 % overall) is clipped at 1, where the trail step is at least as steep as the ground at the piece's midpoint (the bilinear $S$ is smoothed). A 16-direction grid can't follow the fall line exactly, so a trail going straight down usually gives cos θ slightly below 1.
- Halving the 5 m sampling step moves no share by more than 0.1 percentage point and changes no verdict (A84).

## Limits

- The A84 measurement details were written after the map existed, though before the checks were run. They follow A62's wording.
- Check 3 is partly built into the model's structure, as explained above.
- Check 5's expectation is supported, not proven (A62, note 5).
- Each check uses one map. The 20-map counts show how much the verdict depends on the weighting: checks 1–3, 5 and 6 don't depend on it; check 4 does.
