# Trail-design model (Part I)

**Purpose.** Lay out ski trails on Wasatch Peaks Ranch that meet the Part I
criteria in [docs/PROBLEM.md](../../docs/PROBLEM.md). The model has two outputs:

1. **A bounded area**: the ranch land trails may use, as cells of a 15 m grid
   ([results/bounded_area_rows.csv](results/bounded_area_rows.csv)) and as a
   lon/lat outline ([data/bounded_area_outline.csv](../../data/bounded_area_outline.csv)).
2. **A set of ski trails**: each trail is an ordered list of grid pixels
   ([results/trail_pixels.csv](results/trail_pixels.csv)), with a per-trail
   table ([results/trails.csv](results/trails.csv)).

Current numbers are in [results/RESULTS.md](results/RESULTS.md), which `run.py`
rewrites on every run.

```bash
pip install numpy scipy matplotlib pillow pypdfium2
cd models/trail_design
python run.py                # ~30 s; first run downloads ~50 elevation tiles
python tests/test_length.py  # checks the length integration
```

Assumptions are numbered as in [docs/ASSUMPTIONS.md](../../docs/ASSUMPTIONS.md)
(A1 to A10, A20, A22 to A24; A6 is retired). Every tunable number is in [src/config.py](src/config.py).

## Pipeline

| Step | File | What it does |
|---|---|---|
| 1a. Elevation | `src/dem.py` | Downloads public elevation tiles and resamples them to a 15 m metric grid |
| 1b. Bounded area | `src/boundary.py` | Traces the ranch outline from `WasatchPeaksTopoMap.pdf` and georeferences it |
| 2. Grading | `src/grading.py` | Rates a trail green / blue / black |
| 3a. Trails | `src/trails.py` | Traces candidate trails; measures length by numerical integration |
| 3b. Objective | `src/objective.py` | Scores a design (a set of trails) |
| 4. Optimisation | `src/optimize.py` | Builds candidate designs; samples weights; counts wins |

## Which goal each part serves

| Part | Goal (docs/PROBLEM.md, or the human's request) |
|---|---|
| Bounded area from the topo map | Design on the ranch that is for sale |
| Grading function (slope, turns, roughness, width, grooming) | Rate trails green / blue / black using the factors the problem lists |
| Numerical length integration | "At least 160 km of slopes"; "varying lengths" |
| Five objective terms | Varying lengths, plenty of trails, 20 / 40 / 40, 160 km, Olympic potential |
| Simulated annealing | The human asked for an explicit optimisation step |
| Weight sampling and robust choice | The human's plan: pick the design that wins most often |
| Width and grooming options | The human asked that trails not all share one width and grooming |

## Variables and units

| Symbol | Meaning | Units |
|---|---|---|
| $z(x,y)$ | ground elevation | m |
| $x, y$ | east, north of the DEM box centre | m |
| $s$ | distance along a trail, measured in plan (map) view | m |
| $g(s) = -dz/ds$ | local grade (rise over run; 0.40 = 40 %) | m/m |
| $L$ | 3-D trail length | m |
| $D$ | difficulty score | m/m (grade-equivalent) |
| $w_i$ | weight on objective term $i$, $\sum_i w_i = 1$ | none |
| $W$ | trail width (design choice: 20, 40 or 60) | m |
| $U$ | 1 if the trail is not groomed, else 0 (design choice) | none |
| $S_w(d)$ | weighted score of design $d$ (lower is better) | none, 0 to 1 |

## Step 1: data

### 1a. Elevation (DEM)

- **Source (fact):** [AWS Terrain Tiles](https://registry.opendata.aws/terrain-tiles/),
  a public mosaic of USGS 3DEP / NED and SRTM elevation. Zoom 13 is about 14 m
  per pixel at this latitude. Each tile is a PNG with
  $z = 256R + G + B/256 - 32768$ metres.
- The tiles covering lat 40.95 to 41.17 N and lon 111.70 to 111.93 W are
  stitched, then resampled bilinearly onto a 15 m grid in local east/north
  metres (A1). Slopes are then plain finite differences.
- Sanity check: the highest cell is 2,957 m, which matches Thurston Peak
  (9,706 ft = 2,958 m), the highest point on the ridge.

### 1b. Bounded area, from the provided topographic map

`WasatchPeaksTopoMap.pdf` outlines the ranch in thick red. `boundary.py`:

1. **Traces** it: renders the PDF at 220 dpi, keeps strong red, removes thin
   lines with a 5×5 morphological opening, fills the closed outline, keeps the
   largest connected piece (three detached squares of about 17 acres each are
   dropped as too small to ski, A2), and cuts out the hatched outparcel.
2. **Scales** it: the thin red lines are the Public Land Survey section grid,
   exactly 1 mile apart (A3). Autocorrelation of the red-pixel counts gives a
   spacing of 186 px in both directions, so 1 map px = 1609.344 / 186 =
   8.65 m (a 1:75,000 map).
3. **Positions** it: the map is taken as north-up (A3). The offset is the
   shift that puts the map's blue streams deepest into DEM valleys, searched
   ±3 km around the Francis Peak summit marked on the map. The best fit is
   85 m from the Francis Peak anchor alone, so the two agree.

**Check against the brochure (facts from the problem statement):**

| | Model | Problem statement |
|---|---|---|
| Area | 13,503 acres | "almost 13,000 acres" |
| Vertical drop | 4,757 ft (1,466 to 2,916 m) | 4,750 ft |

The fitted numbers are in [data/georeference.csv](../../data/georeference.csv).

## Step 2: grading function

A trail is "rated by its most difficult part" (problem statement). Slope is
the main factor, and width, sharpest turns, terrain roughness and grooming
also matter. Sampling the trail every $\Delta s = 5$ m:

$$D = G_{\max} + 0.5\,K_{\max} + 0.5\,R + 0.10\,\frac{40 - W}{40} + 0.05\,U$$

- $G_{\max}$, steepest sustained grade: the largest mean of $g$ over any 50 m
  stretch. The 50 m window stops one noisy elevation cell from deciding the
  rating (A4).
- $K_{\max}$, the hardest turn: the largest value, over 50 m windows, of
  (mean grade) × max(0, heading change − 90°), in radians. A hairpin on a
  gentle traverse adds almost nothing; the same hairpin on a steep pitch adds
  a lot (A5).
- $R$, roughness: the standard deviation of $g$ about its 50 m mean.
- $W$, trail width in m: 20, 40 or 60, chosen per trail (see Step 3). A
  narrower trail leaves less room to turn and control speed, so it rates
  harder: +0.05 at 20 m, 0 at 40 m, −0.05 at 60 m (A22).
- $U$ = 1 if the trail is **not** groomed, else 0, also chosen per trail. An
  ungroomed trail keeps moguls and natural snow and rates 0.05 harder (A23).

Ratings use the thresholds from the problem statement: green if $D < 0.25$,
blue if $0.25 \le D < 0.40$, black if $D \ge 0.40$. Width and grooming can
move a trail across a threshold, so the same centreline can be a groomed
60 m blue or an ungroomed 20 m black. Width and grooming are **not** assumed
equal across trails (A6 is retired).

Sanity check (candidate pool): trails traced at target grade 0.12 to 0.18 rate
mostly green or blue, and fall-line trails (median $G_{\max}$ = 0.54) rate
mostly black.

## Step 3: trails, length and objective

### How a trail is traced

- **Start nodes** (possible lift tops) sit on a 450 m lattice over the upper
  65 % of the bounded area by elevation (A7).
- From each node, a trail grows downhill in 15 m plan steps. At each step, 15
  headings within ±35° of the current heading are tried, and the trail takes
  the one whose grade is closest to a **target grade** (0.12, 0.18, 0.30,
  0.36 or 0.50), or the steepest one for a **fall-line** run. This mirrors how
  trail designers keep an easy run easy on a steep face: they traverse it.
- A step is not allowed if it leaves the bounded area, climbs, is flatter
  than 6 % (skiers would have to pole) or steeper than 100 % (45°, treated as
  a cliff) (A8). If no heading works, one switchback is allowed; otherwise
  the trail ends. Trails shorter than 400 m are dropped.
- Each node gets one fall-line trail and two traverses (starting 60° either
  side of the fall line) per target grade. This gives about 1,400 traced
  centrelines.
- **Width and grooming options.** Each centreline is offered in 6 versions:
  width 20, 40 or 60 m, each groomed or not, about 8,300 trail options in
  all. Each version has its own rating (from $D$) and its own footprint (a
  strip as wide as the trail). The versions of one centreline cover the same
  ground, so the overlap rule (Step 4) lets a design use at most one of them.

### Length by numerical integration

The traced polyline is resampled every $\Delta s = 5$ m of plan distance, $z$
is read off the DEM by bilinear interpolation, and

$$L = \int_0^{S} \sqrt{1 + \left(\frac{dz}{ds}\right)^2}\, ds \;\approx\; \sum_k \sqrt{\Delta x_k^2 + \Delta y_k^2 + \Delta z_k^2}$$

where $S$ is the plan length. `tests/test_length.py` checks this against an
exact answer (a straight line on a tilted plane, error < $10^{-6}$ m) and
checks that the error on a circle falls as $\Delta s$ shrinks (relative error
< 0.1 % at 5 m). The same samples give the vertical drop and the grade
profile $g(s)$ used for grading.

### Objective terms

A **design** is a set of trails. Each term is oriented so lower is better:

| Term | Definition | Problem criterion |
|---|---|---|
| `n_trails` | $-N$, the number of trails | "plenty of trails" |
| `len_std` | $-\sigma_L$, the std-dev of trail length (km) | "main slopes of varying lengths" |
| `split_mse` | $\frac{1}{3}\sum_{c} (p_c - p_c^*)^2$, with $p_c$ the share of total length rated $c$ and $p^* = (0.2, 0.4, 0.4)$ | 20 / 40 / 40 distribution |
| `fail_160` | 1 if $\sum L < 160$ km, else 0 | at least 160 km |
| `fail_oly` | 1 if the five Olympic alpine events can't each get their own black trail with a vertical drop in the event's window, else 0 | Olympic potential |

The Olympic windows (A9) are: downhill men 800 to 1,100 m, downhill women 450
to 800 m, super-G 400 to 650 m, giant slalom 250 to 450 m, slalom 140 to
220 m. Events are matched to trails greedily, narrowest window first.

The split is measured by **length**, not trail count (A10).

**Scaling.** Before weighting, each term is divided by its largest possible
size, so it lies in [0, 1] for any design:

| Term | Scaled term $\hat t_i$ | Scale |
|---|---|---|
| `n_trails` | $1 - N / N_{\text{ref}}$ | $N_{\text{ref}}$ = most trails in any random starting design |
| `len_std` | $1 - \sigma_L / \sigma_{\max}$ | $\sigma_{\max} = (L_{\max} - L_{\min})/2$ over the pool, the largest a std-dev can be |
| `split_mse` | MSE / 0.32 | 0.32 = the MSE if all length is green, the worst case |
| `fail_160`, `fail_oly` | unchanged | already 0 or 1 |

The scale is fixed, so the weighted score

$$S_w(d) = \sum_{i=1}^{5} w_i\, \hat t_i(d), \qquad w_i \ge 0,\ \sum_i w_i = 1$$

is a single function an optimiser can minimise. (An earlier version scaled
each term by its range over a set of designs. The optimiser could game that:
a design outside the range scored far below 0 on one term.)

## Step 4: optimisation

For one weight vector $w$ the optimisation problem is

$$\min_{d \subseteq \text{pool}} S_w(d) \quad \text{subject to the overlap rule:}$$

**no trail in $d$ has more than 35 % of its footprint shared with other trails
in $d$** (A24). The rule doesn't depend on the order trails are added, so every
valid design can be reached. It also stops a design from using two versions
of the same centreline.

1. **Starting designs.** 400 random valid designs are built greedily, each
   with random knobs: a target trail count (30 to 200), a green/blue/black
   draw mix (Dirichlet(2,2,2)) and an overlap tolerance (5 to 35 %). They
   give starting points and $N_{\text{ref}}$.
2. **Optimise per weighting (simulated annealing, `src/search.py`).** 80
   weight vectors are drawn uniformly from the simplex (Dirichlet(1,...,1),
   A20). For each one, the search starts from the starting design with the
   lowest $S_w$ and runs 20,000 iterations. Each iteration proposes one move:
   - **add** a trail option not in $d$ (only if $d$ stays valid);
   - **remove** a trail from $d$;
   - **swap** one trail in $d$ for one outside it (validity checked).

   A move that changes the score by $\Delta S$ is accepted if $\Delta S \le 0$,
   or else with probability $e^{-\Delta S / T}$. The temperature $T$ falls
   geometrically from 0.02 to $10^{-5}$, so early on the search can leave poor
   local optima, and at the end it only accepts improvements. The best design
   seen is kept. All terms update in constant time from running sums (count,
   sum and sum of squares of length, length per rating); the overlap rule
   updates from per-cell coverage counts.
3. **Robust choice.** The 80 optimised designs are then scored under 20,000
   fresh weight vectors, and the one that is best most often is chosen. Each
   optimised design is best for its own weighting; this step picks the one
   that holds up over the widest range of priorities. It is a simple form of
   Stochastic Multicriteria Acceptability Analysis (SMAA). A second count
   treats the two binaries as hard constraints (designs failing either are
   dropped); see `win_share_hard` in `results/designs.csv`.

**Checks on the optimiser** (`tests/test_search.py`):
- On a small problem (12 trails, 1,692 valid designs) the annealer finds the
  exact brute-force minimum for all 5 weightings tested.
- The running overlap bookkeeping equals a full recount after 2,000 random
  adds and removes.

## Results

See [results/RESULTS.md](results/RESULTS.md) for the current tables and
figures. With seed 690, the winning design has 193 trails and 336 km, with a
27 / 48 / 26 % green/blue/black split. It meets 160 km, can host all five
Olympic events, and wins 46 % of weight samples.

## Sensitivity check

The weights are already varied (that is the method). Changing the random seed
that builds the 400 candidate designs gives:

| Seed | Winner's win share | Trails | km | Green/Blue/Black | 160 km | Olympic |
|---|---|---|---|---|---|---|
| 690 (default) | 46 % | 193 | 336 | 27/48/26 | yes | yes |
| 1 | 60 % | 194 | 328 | 12/48/39 | yes | yes |
| 2 | 42 % | 197 | 337 | 22/44/35 | yes | yes |
| 3 | 24 % | 198 | 351 | 11/59/30 | yes | yes |

The trail count and total length are stable. The colour split is not: it
moves by 10 to 15 points between seeds.

**Why:** with only these five terms, nothing pushes back against more trails,
so the winner is nearly always one of the designs with the most trails. Good
designs all have small split MSE, so after min-max scaling the split term
separates them only weakly. The suggestions below would fix this.

## Suggested additional objective terms (not implemented)

- **Overlap / crowding**: share of each trail's footprint shared with other
  trails. This is the natural counterweight to `n_trails`.
- **Excess length**: a penalty on total km far above 160, as a stand-in for
  construction and grooming cost.
- **Split MSE on a log or rank scale**, so small differences between good
  designs still count after scaling.
- **Lift count**: number of distinct start nodes used, a proxy for lifts needed.
- **Connectivity**: share of trails that end at a base area or another trail,
  not mid-slope.

## Limitations

- Trails end wherever the slope flattens or meets the boundary. They aren't
  forced to reach a base area or join another trail.
- Start nodes are a lattice, not a planned lift network.
- The DEM is about 14 m resolution, so features smaller than that (cliff
  bands, gullies) are smoothed.
- The difficulty weights (0.5, 0.5) and the 50 m window are judgement calls
  and haven't been calibrated against real rated trails.
- The boundary comes from a 1:75,000 map, so its position is good to roughly
  ±50 to 100 m.

## Sources

- Problem statement and `WasatchPeaksTopoMap.pdf` (COMAP): ranch outline,
  area and drop used for checking.
- AWS Terrain Tiles (https://registry.opendata.aws/terrain-tiles/): elevation.
- Francis Peak location (41.0325 N, 111.8383 W), a public geographic fact,
  used only as the search starting point for georeferencing.
- Olympic vertical-drop windows: International Ski Federation (FIS)
  International Ski Competition Rules (ICR), alpine course specifications.
