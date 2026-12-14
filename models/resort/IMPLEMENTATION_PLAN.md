# How the model will be coded: implementation plan

> **Historical document (note added 2026-12-14).** This is the coding plan written before the code existed. The code was then written and run; what was actually built is described in [`PROCEDURE.md`](PROCEDURE.md) and [`README.md`](README.md), and the final paper is in [`paper/`](../../paper/README.md). Section 8 below still records the plan changes the team approved on 2026-12-12.

Prepared 2026-12-12 by Claude (setup session), at the human's request: "create a plan for yourself for how to most effectively code the model." It is a plan for **writing the code** of the team's modeling plan ([`docs/plan/`](../../docs/plan/README.md)). It doesn't change any modeling decision. Where it has to pick something the modeling plan leaves to the implementer, it says so. Where it finds a gap the team has to fill, it lists it under "Questions for the team". **If this file and `docs/plan/` disagree, `docs/plan/` wins.**

Status: proposal. No code has been written yet.

---

## 1. Goals for the code

In order of priority:

1. **Correct and checkable.** Every quantity the paper reports (grade, color, length, Q1 to Q5, overlap, Jaccard) has a unit test on terrain where the right answer is known by hand.
2. **Fast enough to run many times.** One annealing run per weighting per start, 50 to 100 weightings (A51), a few starts each (A57), plus calibration runs (A49) and the drop-one test. The team wants many quick runs. Target: one move evaluated in about 1 ms, so 100,000 steps take a few minutes and a full set of runs fits in one long work session on 4 cores.
3. **Easy to change.** The objective is provisional (Part 1, Section 1). Adding, removing or redefining a quality term should mean editing one function and one line of the config.
4. **Human-readable output** (CLAUDE.md, Rule 2). Every run writes CSV and Markdown; nobody has to run code to see a result.
5. **No incomplete values in model results.** ASSUMPTIONS.md forbids model code from using an [INCOMPLETE] value. The config holds every value with its assumption number. Incomplete ones are `None`, and the code refuses to produce results while any value it needs is `None` (Section 4).

## 2. What can be built now, and what is blocked

| Piece | Plan section | Needs | Status of what it needs |
|---|---|---|---|
| Terrain grid and boundary mask | plan README; A37, A38 | elevation data, grid, boundary | A37, A38 incomplete (teammates). The code takes any grid and outline; the 10 m data and the GeoPDF outline are the leading candidates and already in `data/`. |
| Trail geometry: sampling, grade windows, color, length, turn check, corridor footprint | Part 2 §3; Part 1 §2, §4 | A29, A40, A41, A43, A44, A54, A64 to A66 | All done except A54 (sampling distance, about 15 m). |
| Pass/fail checks and Q1 to Q5 | Part 1 §2 to §4 | A42, A44 to A48 | Done. |
| Scaling of Q2 to Q5 | Part 1 §4 | calibration runs | A49 incomplete: comes out of the code itself. |
| Weight sampler | Part 1 §5 | A36, A51 | A51 incomplete (humans; critical). The sampler can be written and tested; the bounds are passed in. |
| Platforms, base, lift bottoms, lifts | Part 2 §2 | A52 | Incomplete (humans). Blocks everything from the Olympic stage on. |
| Olympic stage | Part 2 §4 | A34, A55, platforms | Waits for A52. |
| Add-trail walk, starting maps, moves | Part 2 §3, §6.6 | A58 | Comes from the starting maps. |
| Beginner access: effective colors | Part 1 §2.6; A60 | lifts, colors | Done 2026-12-12: each trail counts in the mix at the hardest of its own color and the colors on the easiest way to it and back down, route trails counted over the stretch skied (`objective/access.py`). Replaces the earlier reach check ($\rho_{\min} = 0.5$), dropped by the team. |
| Annealing, penalties, repair, hill-climb, strict check | Part 2 §5 to §7 | A56, A57, A59 | Come out of the test run. |
| Medoid and coverage heat map | Part 2 §8 | footprints | Can be built now. |
| Conventional-wisdom checks | Part 3 §2 | A62 | Done; needs a final map. |
| Ranking | Part 3 §3 | A61 | Blocked: criteria not decided. |
| Part IV skier mix | Part 3 §4 | A63, A60 | Last, after everything else (team decision). |

So almost all of Part 1 and the core of Part 2 can be coded and tested now. The first real run needs **A37, A38 and A52**; the main runs also need **A51**.

## 3. Code layout

The layout follows plan README, "Code layout for the model". Shared pieces used by all three parts go in `common/`.

```
models/resort/
  README.md                 write-up of the whole model (purpose, assumptions by number, method, results, limits)
  IMPLEMENTATION_PLAN.md    this file
  config.py                 every constant, with its assumption number; None = incomplete
  run.py                    command-line entry: calibrate | test-run | main | analyze
  common/
    terrain.py              grid, bilinear elevation, boundary mask, keep-out zones
    trail.py                Trail: guide points, anchors, sampled profile, grades, color, length, turn check
    footprint.py            corridor cells of a trail; shared coverage-count grid (overlap and Jaccard)
    layout.py               platforms, base, lift bottoms, lifts, read from a CSV the humans fill in
    io.py                   write maps, trails and summaries to CSV / Markdown
  objective/                Part 1
    conditions.py           pass/fail checks, each returning an amount of violation (0 = passes)
    access.py               beginner reach (A60): network of lifts (up) and green trails (down)
    terms.py                Q1 to Q5 as a registry {name: function}; scaling
    weights.py              Dirichlet sampling within bounds
  optimization/             Part 2
    olympic.py              fall-line routes from each platform; pick and lock one per event
    generate.py             add-trail downhill walk; starting maps
    state.py                MapState: trails plus running totals, updated per move
    moves.py                nudge, insert, delete, add trail, remove trail
    anneal.py               annealing loop with growing penalties
    polish.py               repair, systematic hill-climb, strict check
    medoid.py               Jaccard matrix, medoid, coverage heat map
  analysis/                 Part 3
    wisdom.py               the six A62 checks
    ranking.py              (after A61)
    skier_mix.py            (last, A63)
  tests/                    pytest, synthetic terrain
  results/                  CSV and Markdown outputs
figures/resort/             figures
```

## 4. Key design choices

### 4.1 Config and the incomplete values

`config.py` holds each value next to its assumption number, for example `MIX_TOLERANCE = 0.05  # A42`. Incomplete values are `None`. Every function that needs a value reads it from the config, never as a literal.

The model needs values for testing before the team has chosen them: platforms (A52), weight bounds (A51), annealing settings (A56). For this, `run.py test-run` accepts a separate file of **development values** (`dev_values.py`). It writes its output only to `results/dev/`, which is never cited, and stamps every file "development values, not results". `run.py main` refuses to start while any needed value is `None`. This keeps faith with the [INCOMPLETE] rule while letting the code be finished and timed early. (This is Question 1 for the team.)

### 4.2 Terrain and grid

- One `Terrain` object: a square metric grid (local east/north metres around the ranch, like the trail-design model) with elevation, the boundary mask and the keep-out mask.
- It's built from whatever A37 and A38 choose. The loader for the 10 m data and the GeoPDF outline exists (`data/scripts/elevation_10m.py`), and the 15 m grid and its traced boundary also exist. Changing the input means changing one line of `config.py`.
- Elevation along a trail is read by bilinear interpolation, so results don't depend on the grid's cell edges.
- The keep-out zones (A53) are a mask, so testing a point is one array lookup.

### 4.3 A trail

- **Guide points:** an array of (x, y) in metres.
- **Anchors** (connectivity, built in, Part 2 §5.1):
  - start: a platform id, or a parent trail id plus a distance along it;
  - end: the base, a lift bottom id, or a trail id plus a distance along it.
- **Type:** main or branch (sets the corridor width, A65/A66); the Olympic flag (locked).
- **Derived values**, recomputed only when this trail changes:
  - samples every A54 metres along the segments;
  - elevation at each sample;
  - grade over a 100 m window (A40);
  - color from the steepest window (A29);
  - 3-D length;
  - share of length in its color's band, excluding the last 50 m (A45, Q5);
  - the turn check (A43);
  - corridor cells.
- Moves that break the grade range (A41), the turn limit (A43), the boundary or the anchors are **rejected**: built in, not penalized. The plan allows either for grade; rejection is simpler, and these checks are local to the trail being moved. If the test run shows the search getting stuck, grade switches to a penalty and the change is recorded.

### 4.4 Overlap and footprints: one grid for two jobs

As the plan says (Part 2 §8.3), one coverage-count grid serves both the overlap penalty and the medoid's Jaccard index:
- A trail's footprint is every cell whose centre is within $w/2$ of its centre line.
- The map keeps a count of trails per cell. Overlap is the number of cells with count above 1 (in m², times the cell area).
- When a trail changes, only its old and new cells are touched.
- **Junctions:** a branch necessarily overlaps its parent where it leaves it, and so does a trail where it ends on another. The plan doesn't say how much overlap at a junction is allowed. The proposal: leave out of the overlap count the cells within one corridor width of a trail's anchor points. Question 3.
- Footprints are stored as sorted arrays of cell indices, so Jaccard between two maps is a fast set comparison.

### 4.5 Running totals: speed

`MapState` keeps the totals every quality term and penalty needs:
- length by color;
- trail count;
- main-slope lengths, for Q2's bins;
- length per platform, for Q4;
- the in-band length sum, for Q5;
- the overlap cell count;
- the keep-out cell count.

A move changes one trail (or adds or removes one). The state subtracts that trail's old contributions and adds its new ones, then the objective is computed from the totals in microseconds. Cost per move is set by resampling one trail: a few hundred samples, vectorized with NumPy.

Dependents: a branch's start lies on its parent. If the parent's shape changes, the branch's start point moves with it, so that branch is recomputed too. Usually there are few such branches.

### 4.6 Objective as a registry

`terms.py` defines `TERMS = {"Q1": q1, ..., "Q5": q5}`. Each function takes the `MapState` totals and returns a raw value. Scaling (A49) is a separate table `(lo, hi)` per term, so that $Q_j = (\text{raw} - lo)/(hi - lo)$, with Q1 scaled by hand (Part 1 §4). The weight vector is a dict keyed by term name.
- **The drop-one test** is a run with one name removed and the remaining weights renormalized.
- **Adding a term** means one function and one entry.

The penalty $V$ is a sum of violations, each divided by a natural scale so they add up:
- km below 160, divided by 160;
- mix share beyond the tolerance;
- overlap area divided by the area of one main corridor 100 m long;
- keep-out cells divided by the zone's area;
- (beginner access is not a penalty: A60 relabels trails by effective color, so it acts through the mix.)

$\lambda(t)$ grows on the schedule of A56.

### 4.7 Beginner access (A60)

This is the one check that isn't local to the trail being moved, because whether a green is reachable depends on the trails above it.
- The map is a small network. Nodes are the base, the lift bottoms, the platforms and the junction points. Lifts run up, trails run down.
- A beginner's reach is a graph search from the base that uses only lifts and green trails. A green trail counts if it is reached and has a green-only way on to the base or a lift bottom.
- With a few hundred trails this takes well under a millisecond, so it is recomputed after every move that changes a color or adds, removes or re-anchors a trail. It is not recomputed after a nudge that leaves every color unchanged.
- During annealing it is a penalty on the shortfall (Section 4.6); on the final map it is a strict check.

### 4.8 Generating trails

The add-trail walk follows the trail-design model's tracer (`models/trail_design/src/trails.py`, `trace`; removed from main 2026-12-12; in git history at commit eda133c), adapted:
1. step about 15 m;
2. test a fan of headings within the turn limit;
3. pick the one whose grade is nearest the target grade of a randomly chosen color;
4. stop on reaching the base, a lift bottom's zone, or another trail's centre line;
5. abandon the walk if it leaves the boundary, can't stay within 6 to 80 %, or is shorter than 100 m.

The guide points are the walk's points thinned to a set spacing; that spacing gives $k$ and $p_{\text{trail}}$ (A58).

### 4.9 Olympic stage

From each platform, follow steepest descent on the grid (the same tracer with "fall line" as the target) to the base or a lift bottom. Measure the drop of each route. For each event, pick the route whose drop fits A55's range best (centre of the range). Then lock the routes.
- If no route fits an event, the stage reports which, and why: that is information for placing platforms (A52).
- The tool runs before the platform layout is final, as a check on candidate layouts.

### 4.10 Parallelism and reproducibility

- Each (weighting, start) run is independent, so runs go to a process pool on the machine's 4 cores.
- Every run has a seed derived from (weighting number, start number). Start number $s$ is the same map for every weighting (common random numbers, Part 2 §6.6).
- Each finished map is saved as CSV: guide points with lon/lat, and the per-trail table. The medoid and the analysis read those files, so they never need a rerun.

## 5. Order of work

Each step ends with tests passing and a short entry in `docs/LOG.md`. Per CLAUDE.md, each step that matches a task on the board is claimed on `main` first and merged when done.

1. **Skeleton and config** (½ h): folders, `config.py` filled from ASSUMPTIONS.md with numbers, the incomplete-value guard.
2. **Terrain and trail geometry** (2 to 3 h): `terrain.py`, `trail.py`, `footprint.py`. Tests:
   - on a plane of known slope: grade, color, length;
   - on a cone: the turn check (a switchback passes; a sharp kink fails);
   - footprint area within a few % of $L \times w$.
3. **Part 1** (2 h): conditions, beginner access (A60), Q1 to Q5 (raw), weight sampler. Tests:
   - hand-built maps with known mix, counts, bins and green reach;
   - the sampler stays in bounds with mean weight $1/5$.
4. **Generation and Olympic stage** (2 h): the walk, the fall-line routes, starting maps. Test on the real terrain with candidate platform layouts from the development values. Output: a figure of the fall-line routes and their drops, useful to the humans for A52.
5. **MapState, moves, annealing** (3 to 4 h): the incremental totals, with a test that they always match a from-scratch recomputation after random moves (the most important test in the project). Then the five moves and the loop.
6. **Polish and medoid** (2 h): repair, hill-climb, strict check, Jaccard matrix, medoid, heat map.
7. **Test run** (Part 2 §6.6): a few weightings, a few starts. Measure time per step and acceptance rates. Propose A54, A56 to A59 from it, for the team to approve.
8. **Calibration runs** → propose A49. Then **main runs** once A51 is set → final map.
9. **Part 1 §6 checks:** correlations and drop-one. **Part 2 §9 checks:** starts agree, score-vs-step plot, comparison with plain hill-climbing, gain from polishing, discards.
10. **Part 3:** the conventional-wisdom checks (A62), then the ranking (once A61 is set), then Part IV (A63) last.
11. **Write-up:** `models/resort/README.md`, results Markdown, figure captions, the `README.md` table.

Steps 1 to 6 need no human decisions: about 12 to 15 hours of agent work. Step 7 needs A37, A38 and at least a provisional A52.

## 6. Risks and how they're handled

| Risk | Sign | Response |
|---|---|---|
| Too slow | test run above ~5 ms per step | profile; cache per-trail samples; reduce resampling to the changed segment; only then consider a compiled helper (numba), recorded as a change |
| Search can't reach 160 km with valid trails | starting maps fail to pass 160 km | report it: the terrain, boundary and platforms may not allow it; that is a finding for the humans, not something to hide by relaxing checks |
| Overlap never reaches 0 | strict check discards most runs | stronger final penalty or longer runs (A56); repair step trims ends |
| Q2 has too few main slopes to mean anything | few platforms → few main slopes | A46's rule already drops $B$ to 4 or 3, fixed after calibration |
| Incremental totals drift from the truth | the consistency test fails | the test from step 5 runs after every change to state or moves |

## 7. Questions for the team

Each of these would otherwise be a guess in the code (CLAUDE.md: "Ask when unsure"). They go to `docs/TASKS.md` under "Open questions" if the team wants them there.

1. **Development values.** May test runs use clearly labelled provisional values (platform layout, weight bounds, annealing settings) that never appear in results, so the code can be finished and timed before A51 and A52 are decided? (Section 4.1.)
2. **Q2's longest run.** Part 1 §4 sets the top of the length bins at "the longest run the terrain allows (the highest platform down to the base)". Proposal: the length of the fall-line route from the highest platform to the base, from the Olympic stage. Is that the meaning?
3. **Junction overlap.** How much may a branch overlap its parent where it leaves it, and a trail the one it ends on? Proposal: cells within one corridor width of the junction point don't count as overlap.
4. **What counts as a trail for Q3 and the mix.** Do the Olympic courses count in the trail count (Q3) and the 20/40/40 mix? Proposal: yes, they're trails skiers use. Does a trail that ends on another trail count separately from it? Proposal: yes, each guide-point line is one trail.
5. **Q4 areas.** A branch belongs to the platform of the main slope it comes from, following its chain of parents. Is that right?
6. **The 1_objective.md boundary line** still names `data/bounded_area_outline.csv` (the traced outline). The code will use whatever A38 chooses. The plan text may need updating once A38 is decided.

## 8. Simplified search (2026-12-12; approved by the team the same day)

The first version of the search (guide points, point moves, a 10 m grid with a
separate 30 m route grid, overlap counted cell by cell) was slow to build and did
not reach a complete run. On a team member's instruction it was replaced by a
simpler design, now in the code. It changes these plan items, which the team
needs to approve:

1. **2_optimization.md §3, representation.** A trail is a path through the cells of
   one 30 m grid, not a chain of free guide points sampled every ~15 m. A branch
   is anchored to a cell of its parent, not to a point id. A54 (the sampling
   distance) is no longer needed. Grades are read between the path's own cells,
   so ground detail smaller than a cell isn't seen.
2. **§3.1 and §3.2, moves.**
   - Nudge, insert point and delete point are dropped.
   - The moves are add trail, remove trail, and reroute trail (redraw it between
     the same start and end for a different target grade), each with probability
     1/3.
   - The $p_{\text{trail}}$ formula is dropped.
   - Only trails that are not Olympic courses and have no trail anchored on them
     can be removed or rerouted.
3. **§5.1 and 1_objective.md §2, overlap and keep-out.** No overlap and the
   keep-out zones are hard rules checked while routing, not penalties. Two trails'
   paths must be at least $(w_a + w_b)/2$ apart, except within A79's 115 m of
   either trail's ends or of any platform or terminal. The penalty now covers only
   160 km, the mix and beginner access.
4. **§7, hill-climb.** "Nudge each guide point in 8 directions" becomes "reroute
   each free trail at each target grade and keep any improvement". A59 (nudge
   steps) is no longer needed.
5. **§8.3 and A37.** Footprints use the same 30 m grid. The 10 m grid is not used
   by the search.
6. **§2.1 and A52, layout and ski area.** Platforms, terminals and lifts are placed by
   hand in `layout_dev.csv` (now `layout.csv`), and the automatic layout tool is dropped. A terminal may
   serve several lifts (`lift_to` lists them, separated by ";"). Layouts are tested
   with `optimization/check_layout.py` (see the findings below).
7. **Ends of a trail.** A trail's short straight connector into a terminal, or onto
   another trail, must itself fall at least 6 % (A41). The router only aims for end
   points where that holds.
8. **Lift returns where the terrain allows (transfer lifts allowed).**
   - Before the starting map, each lift gets one trail from its top platform to its
     own bottom terminal, directly or by joining a trail that leads there, wherever
     a route exists. It can be rerouted but not removed.
   - A lift with no such route is a transfer lift. That is allowed and reported, not
     required. A stricter version (every lift must have its own way back down) was
     tried and dropped: on this terrain it left the southern valleys reachable only
     over black, so no map could meet A60 and 160 km together.
9. **Targeted repair.** Repair picks moves aimed at the broken condition:
   - a color below its band: add a trail drawn for that color's grades, or reroute
     a free trail to them;
   - a color above its band, with length to spare: remove a trail of that color;
   - otherwise: a random move.
   A move is kept only if the violation doesn't rise.
10. **Starting map aimed at the mix (§6.1).** Each trail added to the starting map
    is drawn at a grade of the color furthest below its target share (effective
    colors, A60), not at a uniform random grade.
11. **Repair moves during annealing (§6.2).** While the map breaks a rule (V > 0),
    half of the annealing moves are the targeted repair moves of item 9; the other
    half, and every move once the map is valid, are the plain add, remove and
    reroute moves.
12. **Starts that match the color aimed at (A60).** An addition or reroute aimed at a
    color (starting map, repair) starts only where a skier of that color can get to
    from the base: a platform whose access level is at most that color, or a trail
    whose effective color is at most that color. Plain random moves are unchanged.
13. **Routes drawn for a color, not a grade (A58).** An edge's cost is
    length × (1 + K d), where d is how far its grade lies outside the color's band
    (A29), narrowed by 0.02 on each side (unverified development value), and 0 inside
    it. Before, d was |g − g*| for a target grade g*. So there is one target per
    color, and the fall-line routes (Olympic stage) are drawn for black, or blue if
    no black route passes. The annealing length is 30,000 steps (A56, development
    value; 10,000 before).
14. **Change to A60, approved 2026-12-12 (docs/DECISIONS.md): count the way back down too.** A60 checks
    only the way *to* a trail ("Only the way to a trail is checked, not the way back
    down; A63 still requires a way back"). So a green that ends on a black, with no
    green way out, counted as green in the mix, and only Part 4 (A63) would remove
    it. Proposal: $c^*(t) = \max\big(c(t), a(t), x(t)\big)$, where $x(t)$ is the
    hardest color on the easiest way from $t$'s start back down to a terminal, with
    trails counted at their whole-trail color as in $a(t)$ (counted over the stretch
    skied since item 18). Same reasoning as A60
    (the mix gives each ability group terrain it can use), no new constant. Computed
    in `objective/access.py` (`exit_levels`). The search's color-aimed additions also
    join only trails of effective color at most the color aimed at.
15. **Fix to item 3 (no overlap): every trail needs 100 m of checked path.** Item 3
    leaves the junction zones (within JUNCTION_R of the trail's ends and of every
    platform and terminal) out of the overlap test. A trail shorter than about
    230 m could lie entirely inside them, and such trails were stacked on top of each
    other (finding 13). Now at least A44's minimum length (100 m) of every trail must
    lie outside the junction zones; the strict check tests it too.
16. **Starting map by color, scarcest first.** Greens are added until green has its
    target share of 160 km, then blues, then blacks for the rest (replaces item 10's
    order). Lift returns (item 8) are drawn green first, then blue, then black, so a
    lift's guaranteed way down is its easiest. The starting map stops after 1,000
    failed additions in a row (development value; 300 before).
17. **Layout: P8 green ridge** at (−690, 1410), with a lift from the base. The scan
    for green ground (finding 14) found the longest green routes start there.
18. **Change to A60, approved 2026-12-12 (docs/DECISIONS.md): route trails count only
    over the stretch skied.** In $a(t)$ and $x(t)$, a trail on the route counted at its
    whole-trail color, so a skier who joins a black trail below its steep part, or
    leaves it above, was counted as skiing black. Now a route trail counts over the
    stretch from where the skier gets on (its top, or the point where the trail they
    came down joins it) to where they leave (a branch, or its end). The stretch's color
    is the hardest A40 grade window that overlaps it. The trail's own color $c(t)$ is
    unchanged. Trail profiles keep their grade windows (`common/trail.py`,
    `window_spans`); `objective/access.py` does the searches. Check on a starting map
    (seed 0, 149 trails): no level got harder, 11 access and 16 exit levels got
    easier, and 4.1 km moved from effective black to blue. Each search takes about
    5 ms.
19. **Change to A43, approved 2026-12-12 (docs/DECISIONS.md): turn radius at least
    w/4 instead of w/2**, after the experiment in finding 18. `config.py`
    (`TURN_R_FRAC = 0.25`), checked in `common/trail.py`, `measure`. With the 50 m
    check stretch, the limit is 4.44 rad for a branch (w = 45 m), more than a full
    hairpin (π), so branches have no turn limit beyond the grid's 16 step directions;
    main slopes (w = 70 m) need a radius of at least 17.5 m. The route cost K
    (`dev_values.py`, now `config.py`, `grade_cost`) is 100 instead of 10, as in the experiment.
20. **Speed.** Results that depend on the whole map (effective colors, platform
    levels, the totals of `summarize`) are kept until the map changes
    (`Network.version`, `objective/access.py`, `memo`), so failed additions in the
    starting map no longer recompute them. Each trail's steep windows per level are
    kept on its profile. The stop point is found by binary search (window starts and
    ends both increase along a trail). The exit search works back from the terminals
    in one pass instead of repeated sweeps. Checked on 200 maps (a starting map and
    199 random moves from it): the same access, exit and platform levels and effective
    colors as before. Time per color-aimed addition on a full map: 30 ms → 3.4 ms;
    per 1,000 annealing steps: 7.4 s → 3.0 s; access and exit searches: 17 ms → 2 ms
    per map.

Code: `optimization/network.py` (grid, routing, map state) and
`optimization/search.py` (moves, Olympic courses, starting map, annealing, repair,
hill-climb, strict check). `run.py` runs one complete run. Section 4's notes on
guide points, footprints and running totals describe the first version.

### Findings from the development runs (2026-12-12)

All of these use development values (`results/dev/`, removed from main 2026-12-12; in git history at commit eda133c).

1. **A valid map exists under the current rules, A60 included** (A60 with the way
   back down and route trails counted over the stretch skied, items 14 and 18;
   overlap fixed, item 15). Run `results/dev/run_w0_s1/`, the best of seeds 0 to 5
   for weighting 0:
   - 177.5 km, effective mix 16/43/41, weighted quality 0.76;
   - no overlap, every trail at least 100 m outside junction zones, all four Olympic
     events, every trail reachable from the base and with a way back down at its
     effective color;
   - 169 trails, 10 of them main slopes;
   - strict check passed.
   Five of six seeds pass (finding 17).
2. **The layout** (`layout_dev.csv`, checked in `results/dev/layout_check.md`):
   - a valley chain of 7 terminals, 7 platforms and 13 lifts on the main block north
     of y = −4,650 m;
   - every platform and terminal can be reached from the base on green or blue;
   - four lifts are transfer lifts: T1 to P4, T2 to P4, T3 to P5 and T5 to P6.
3. **What made it valid.**
   - Transfer lifts let every valley be reached on easier ground (A60).
   - Targeted repair closes the last few points of the mix.
   - Before items 10 and 11, annealing alone never produced a valid map and repair
     always finished it; after them, annealing finds it (finding 7).
4. **Things tried and dropped:**
   - every lift needing its own way back down: it leaves the south reachable only
     over black;
   - a compact north-only layout: about 122 to 136 km;
   - every trail ending at a terminal: 463 trails, mostly green stubs.
5. **The terrain.** The flat eastern lowland can't hold trails under A41, and the
   turn limit (A43) rejects many green routes on steep ground. That is why greens
   cluster near the base, P2 and P3.
6. **The map figure** draws own colors. It can hide trails that share a valley: P5's
   runs to T5 lie under the P5-to-T4 trails for their first kilometre.
7. **Speed and pass rate after items 10 and 11 and three speed-ups** (runs
   `results/dev/run_w0_s0` to `run_w0_s5`, weighting 0):
   - The speed-ups change no result: on a fixed seed the map, score and trail count
     are identical. They are:
     - the overlap test keeps, for each trail width, a count of nearby trail cores per
       cell, updated when a trail is added or removed, instead of recomputing two
       full-grid distance transforms after every move (the strict check still uses
       the distance transforms, as an independent test);
     - the weighted route graph is built once per target grade and reused, with
       edges into blocked cells set to infinite cost;
     - the access search (A60) builds its lookup tables once per evaluation for all
       four levels, and each trail keeps a cell-to-position table.
   - 1,500 annealing steps: 18.6 s before, 4.1 s after. A full run: 237 s before
     (alone); 64 to 97 s after, with six runs sharing four processors.
   - 3 of 6 seeds pass the strict check (seeds 1, 3, 5), against 1 of 3 before. In
     all three, annealing itself found the valid map; repair was not needed.
   - The three failures all end short on green (effective green 8 % to 14 %, floor
     15 %). Green is the binding color: a green trail counts as green only if the
     base reaches it on green (A60), and the green-reachable ground is near the
     base, P2 and P3.
8. **Green was short because of where trails started, not the terrain**
   (2026-12-12, after item 12):
   - Before item 12, seed 1 had about 74 km of trail green by its own grade, but only
     about 24 km counted as green: the rest started below a blue or black run, so
     A60 counted it at that color.
   - The terrain has green ground to spare: on the empty map, the base, T1 and T2
     each drain 7 to 9 km² of ground reachable along green-grade grid edges,
     reaching up to the summit. So no extra platform was added.
   - After item 12 the starting map itself has the 20/40/40 mix (three seeds), and
     all six seeds (0 to 5) pass the strict check, with weighted quality 0.55 to
     0.85 (before: three of six passed, at 0.65 to 0.70).
9. **Q5 (grade consistency) is about 0.5 on every seed, and this is the color rule
   and the weights, not the search.**
   - Length-weighted in-band share by own color: green 1.00, blue about 0.40, black
     about 0.19. A trail takes the color of its steepest 100 m (A29), so one steep
     pitch makes a long trail black although most of it is gentler.
   - Weighting 0 gives Q5 a weight of 0.068.
   - A stronger pull toward the target grade (grade cost K = 20 and 40 instead of
     10, A58) left Q5 at 0.53 to 0.55 on seeds 0 to 2. K stays at 10.
10. **Band routing and a longer anneal** (item 13; seeds 0 to 5, weighting 0):
    - 30,000 steps with grade-target routing: all six pass, quality 0.79 to 0.89
      (10,000 steps: 0.55 to 0.85; the longer run removes a 338-trail outlier).
    - Band routing on top: all six pass, quality 0.80 to 0.89; five of six hit
      20/40/40 exactly (Q1 about 1). On seeds 0 to 3 the same comparison gave 0.79
      to 0.86 before and 0.86 to 0.89 after. Routes drawn for a band land on their
      color more reliably, which makes the mix easier to steer.
    - Q5 did not change (0.48 to 0.53). Even weightings 1 and 3, which give Q5 0.27
      and 0.22, reach only 0.56 to 0.59. The limit is the black trails (in band 16 to
      20 %, about 1.5 km long): there is steep ground (30 % of the ski area is 40 %
      or steeper), but a black run must reach a valley terminal, and its lower half
      is gentler. A29 (the problem's "rated by its most difficult part") makes such
      a run black. Raising Q5 further would mean changing Q5 or the layout, which
      are team decisions; A49's scaling may also map these values high.
    - Run time: about 2.5 minutes per run with six runs sharing four processors.
11. **Green trails cluster in the north.** Every effective-green trail is near the
    base, P2, P3 and P4. P5 to P7 are reachable only over blue. Grid edges under 25 %
    do connect P4 to T3 and T4, but every green route between them zig-zags and
    fails the turn limit (A43), with either route cost. This meets the problem's
    mix, but matters for Part IV (50 % beginners): they would all ski in one part
    of the resort. Opening the south to green skiers would need a layout change (for
    example a lift from a green-reachable terminal into the south); that is part of
    the layout decision (A52).
12. **With the way back down counted (item 14; seeds 0 to 5, weighting 0):**
    - On the six maps made before item 14, 2.5 to 5.9 km of effective green (12 to
      32 trails) and, on seed 2, 16 km of effective blue had no way down at that
      color; counting it, every one of those maps failed the mix (blue 20 to 38 %).
    - After item 14: all six pass the strict check, quality 0.81 to 0.85, effective
      green 18 to 20 %. In every saved `trails.csv`, each trail's access level and
      exit level are at most its effective color.
    - Quality is a little lower than under the weaker rule (0.80 to 0.89), mostly
      Q1 (mix closeness 0.65 to 1.00) and Q4: fewer places can hold a green or blue
      that counts.
13. **Stacked short trails (bug, fixed by item 15).** Before item 15, about 160 of
    each map's 250 trails had under 100 m of path outside the junction zones, 36 to
    38 km of the 160 km, and 11 to 20 per map were exact copies of another trail. So
    findings 7 to 12 overstate what the maps hold: their trail counts, Q3 and the
    total length all counted these stacked trails. After the fix:
    - the old starting map stalled at 79 to 100 km; random additions can still reach
      about 178 km, but most attempts fail, so the starting map now tries longer;
    - filling one color at a time (item 16), all six seeds pass: 160.1 to 164.7 km,
      green 15 to 20 %, blue 40 to 42 %, 145 to 161 trails, quality 0.62 to 0.67;
    - quality is lower than before the fix mainly because of Q3 (fewer trails) and
      Q1 (green near its 15 % floor on four seeds). These values are the honest ones.
14. **What limits green.** On the empty map, adding only green trails fits about
    21 to 23 km of effective green with lift returns drawn blue first, and 27.7 km
    with them drawn green first (item 16); the mix needs at least 24 km. The turn
    limit (A43) is not the limit: green capacity is 27.7 km with A43 as written, with
    a radius of w/4, with no limit, and with A43 checked over 100 m instead of 50 m.
    The green ground is the band between P2, P3, P8 and T1, T2 and the base; the
    eastern lowland is under A41's 6 % minimum grade.
15. **P6 and P7 hold few trails (2 to 17 km).** On the empty map, P6 and P7 alone
    fit about 22 km (24 trails): both drain through narrow valleys into T5 and T6.
    Their trails are black because the ground is steep and the south is reachable
    only over blue (finding 11). More length there would need more terminals and
    lifts in the south (A52).
16. **Layout experiments for green slack (none kept).** Measured as green capacity
    (effective green from green-only additions on the empty map, one seed) or by full
    runs on seeds 0 to 5:
    - **Without P6, P7 and T6** (ski area cut at y = −2,400 m): green capacity is
      unchanged (27.7 km), but only 1 of 6 seeds passes; seed 3 reaches only 141 km,
      and the others end short on blue (25 to 38 %) and long on black. P6 and P7
      hold 10 to 25 km that the north cannot take without crowding out blue.
    - **An extra beginner terminal at (650, 4200) with a lift to P2:** green capacity
      falls to 18.5 km (its keep-out zone and lift sit on the green band).
    - **P2 moved up to (−90, 2610):** 19.2 km.
    - **Junction radius 70 m instead of 115 m:** 3.2 km; the ring a trail must end in
      (50 m keep-out to JUNCTION_R) becomes too thin to route into.
    The layout stays as in finding 13 (P6 and P7 kept, P8 added).
17. **With route trails counted over the stretch skied (item 18; seeds 0 to 5,
    weighting 0).** Weighted quality, before item 18 → after:

    | seed | 0 | 1 | 2 | 3 | 4 | 5 |
    |---|---|---|---|---|---|---|
    | before | 0.66 | 0.65 | 0.62 | 0.66 | 0.65 | 0.67 |
    | after | 0.68 | 0.76 | 0.71 | fails | 0.65 | 0.68 |

    Effective green is 15 to 18 % on the five valid maps (15 to 20 % before); the
    change mostly moves black route stretches to blue. Seed 3 fails: early in the
    annealing, while the penalty weight is small, the map shrinks to 95 km, and it
    grows back only to 151 km by the end (`results/dev/run_w0_s3/trace.csv`). That
    is the search, not the rule: item 18 only makes levels easier (checked on a
    starting map), and seed 3 passed before by a different path. Seeds 1, 2 and 4
    end above 160 km (168 to 178 km); no quality term counts total length (docs/DECISIONS.md, 2026-12-09).
18. **Switchbacks: a harder grade cost and a looser turn limit** (seeds 0 and 1,
    weighting 0, before item 18; output not kept). K = 100 makes edges outside the
    color's band nearly forbidden, so routes zigzag to hold the grade, and the turn
    limit then decides whether those routes pass:

    | | quality (s0 / s1) | effective green | total length |
    |---|---|---|---|
    | K = 10, radius w/2 (as run then) | 0.66 / 0.65 | 0.18 / 0.20 | 160 to 161 km |
    | K = 100, radius w/2 | 0.68 / 0.77 | 0.20 / 0.22 | 165 to 170 km |
    | K = 100, radius w/4 | 0.83 / 0.83 | 0.20 / 0.20 | 194 to 195 km |

    With both, the mix is exactly 20/40/40 (Q1 0.95 and 1.00) and Q5 rises to 0.55 to
    0.60. On the empty map, green-only routes from platform to terminal: 1 with
    K = 10 at either radius, 14 with K = 100 and radius w/4. Adopted as items 19 and
    the new K. The maps are longer because switchbacks add length; no quality term
    counts total length.
19. **The final batch (2026-12-12; `results/summary.md`).** With every value set
    (items 19 and 20, `config.py`), 20 weightings annealed from one shared starting
    map, 4 at a time: **all 20 valid**, 8.5 minutes in all (starting map 16 s; 83 to
    105 s per weighting). Effective green 20 to 25 %, blue 40 %, black 35 to 40 %;
    160 to 195 km; 107 to 163 trails. The medoid is weighting 1 (160.3 km, 122
    trails, mix 25/40/35). Notes:
    - The medoid is a typical map, not the best. Weighting 1 has Q1 = 0 (green at the
      edge of the ±5-point tolerance) and is the shortest map; maps whose trails lie
      in the corridors most maps use score highest on the Jaccard index, and a short
      map has fewer trails outside them.
    - Q2 is 0.60 on 17 of 20 maps and Q3 is low on most (107 to 131 trails against
      the 175 to 250 that score fully). With terms unscaled (A49), Q2 hardly moves
      the score.
    - Green now tends to exceed its share (up to 25 %), where it fell short before
      items 18 and 19.
