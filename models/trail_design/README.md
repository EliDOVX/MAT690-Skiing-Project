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
(A1 to A10). Every tunable number is in [src/config.py](src/config.py).

## Pipeline

| Step | File | What it does |
|---|---|---|
| 1a. Elevation | `src/dem.py` | Downloads public elevation tiles and resamples them to a 15 m metric grid |
| 1b. Bounded area | `src/boundary.py` | Traces the ranch outline from `WasatchPeaksTopoMap.pdf` and georeferences it |
| 2. Grading | `src/grading.py` | Rates a trail green / blue / black |
| 3a. Trails | `src/trails.py` | Traces candidate trails; measures length by numerical integration |
| 3b. Objective | `src/objective.py` | Scores a design (a set of trails) |
| 4. Optimisation | `src/optimize.py` | Builds candidate designs; samples weights; counts wins |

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

A trail is "rated by its most difficult part" (problem statement), and slope
is the main factor, with turns and roughness also mattering. Sampling the
trail every $\Delta s = 5$ m:

$$D = G_{\max} + 0.5\,K_{\max} + 0.5\,R$$

- $G_{\max}$, steepest sustained grade: the largest mean of $g$ over any 50 m
  stretch. The 50 m window stops one noisy elevation cell from deciding the
  rating (A4).
- $K_{\max}$, the hardest turn: the largest value, over 50 m windows, of
  (mean grade) × max(0, heading change − 90°), in radians. A hairpin on a
  gentle traverse adds almost nothing; the same hairpin on a steep pitch adds
  a lot (A5).
- $R$, roughness: the standard deviation of $g$ about its 50 m mean.

Ratings use the thresholds from the problem statement: green if $D < 0.25$,
blue if $0.25 \le D < 0.40$, black if $D \ge 0.40$. Width and grooming are
the same for every trail (40 m, groomed; A6), so they don't separate trails
and are left out.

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
  side of the fall line) per target grade. This gives about 1,600 candidates.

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

Before weighting, each term is min-max scaled to [0, 1] across all candidate
designs, so a weight means a share of importance regardless of units.

## Step 4: optimisation by weight sampling

1. **Candidate designs.** 400 designs are built greedily, each with random
   knobs: a target trail count (30 to 200), a green/blue/black draw mix
   (Dirichlet(2,2,2)), and an overlap tolerance (5 to 35 %). The builder draws
   a rating from the mix, then a random unused trail of that rating, and keeps
   it if no more than the tolerance of its 40 m-wide footprint is already
   covered by kept trails.
2. **Weights.** 20,000 weight vectors $w$ are drawn uniformly from the simplex
   (Dirichlet(1,1,1,1,1)). For each $w$, design $d$ scores
   $S_d = \sum_i w_i\, \hat{t}_i(d)$, with $\hat{t}_i$ the scaled terms, and
   the lowest score wins.
3. **Choice.** The design that wins most often is the most robust: best over
   the widest range of priorities. This is a simple form of Stochastic
   Multicriteria Acceptability Analysis (SMAA). A second run treats the two
   binaries as hard constraints (designs failing either are removed first);
   see `win_share_hard` in `results/designs.csv`.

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
