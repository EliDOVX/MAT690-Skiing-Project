# Part 2: optimizing the objective

Part of the [modeling plan](README.md). This part builds maps, searches for the best one under each sampled weighting from [Part 1](1_objective.md), and combines the results into one final map. Status: decided (team, 2026-12-09).

> **Simplified search, approved 2026-12-12** by a team member (in a Claude session, 2026-12-12: "You may implement final decisions for development values and approvals are all made"): the changes listed in [models/resort/IMPLEMENTATION_PLAN.md, Section 8](../../models/resort/IMPLEMENTATION_PLAN.md) replace this document's text where they differ: one 30 m grid; trails are grid paths drawn by a route search, not guide points; moves are add, remove and reroute; no overlap and keep-out are hard rules checked while routing; the hill-climb reroutes trails; the layout is placed by hand (A52). Sections 2.1, 3, 3.1, 3.2, 5.1, 7 and 8.3 below still describe the original design and are to be rewritten to match (docs/TASKS.md).

---

## 1. Overall pipeline (decided)

1. Place **platforms, base and lifts** by hand, using a stated rule (Section 2).
2. Choose the **Olympic courses** automatically and lock them (Section 4).
3. For each sampled weighting, run **simulated annealing**, then **repair**, a **hill-climb** and a **strict pass/fail check** (Sections 5 to 7). Each weighting gives one final map.
4. Combine the valid final maps by taking the **medoid** (Section 8).

---

## 2. Fixed start and end points, lifts, and trails (decided)

### 2.1 Platforms and base

Layout still to choose (A52, deferred).

- **Platforms** (lift tops), the **base** and **lift bottoms** are placed by hand with a stated rule. Every main slope starts at a platform.
- At least one platform must be high enough for an Olympic downhill (Section 4). This is the one place where the Olympic requirement depends on a manual choice.
- Fixed points make the maps from different runs more alike, so the medoid comparison is more meaningful (Section 8).
- **Sensitivity check (if time allows):** rerun with a second platform layout.

#### A33. Platforms, base and lift bottoms
**Rule:** Platforms (lift tops), the base and lift bottoms are placed by hand using a stated rule (A52), and at least one platform is high enough for an Olympic downhill course. Every main slope starts at a platform.

**Why:**
- Fixed start and end points make the maps from different runs comparable, which the medoid step needs (docs/plan/2_optimization.md, Sections 2.1 and 8).
- The placement is a choice, so the plan requires a stated rule and a **sensitivity check (if time allows):** rerun with a second platform layout and report how much the results change.

**Source:** docs/plan/2_optimization.md, Section 2.1. No outside source (an argument from the model's own rules).
**Used by:** docs/plan; models/resort/optimization (planned).
**Added:** Claude, 2026-12-10, recording the team's plan.

#### A52. Platform and lift layout
**Rule:** The layout is `models/resort/layout.csv`, placed by hand: 8 platforms, 7 terminals (the base and 6 lift bottoms) and 14 lifts, in a chain of valleys from the base south. Transfer lifts (a lift with no way back down to its own bottom) are allowed. The ski area is the main block of the property north of $y = -4650$ m (local metres; its largest connected piece).

**Why:**
- **Placement:** each platform sits on a high point with fall-line routes to a terminal, and each lift runs up a valley with no lift crossing another; checked by `models/resort/results/dev/layout_check.md` (easiest route colors and each lift's way back down).
- **Green access (A60):** P2 and P8 are lifted from the base so beginners reach green ground without skiing harder runs (models/resort/IMPLEMENTATION_PLAN.md, Section 8, items 17 and finding 14).
- **Tested alternatives:** dropping the southern platforms P6 and P7, an extra beginner terminal, and moving P2 all did worse (models/resort/IMPLEMENTATION_PLAN.md, Section 8, finding 16).
- **Ski area cut:** south of $y = -4650$ m the property narrows and holds no route the layout can serve.
- **Sensitivity check (if time allows):** a second layout, as A32 and A33 plan.

**What it controls:** where every main slope starts and ends, and where lifts run.
**Used by:** models/resort (config.py `LAYOUT_FILE`, `SKI_AREA_MIN_Y`).
**Added:** Claude, 2026-12-10, at Evan's request. **Set** 2026-12-12 by a team member (in a Claude session, 2026-12-12: "You may implement final decisions for development values and approvals are all made"), from the development layout.

### 2.2 Lifts


- Each lift is a **straight line** from a lift bottom (or the base) to a platform, placed by hand and **not optimized**.
- Lifts **don't cross each other** (checked once, by hand).
- Trails **may pass under lift lines**, but stay out of a **keep-out zone** around each bottom station (radius 50 m, A53), except trails meant to end there. The no-overlap penalty covers this (Section 5).

#### A32. Lifts
**Rule:** Lifts are straight lines placed by hand from a lift bottom (or the base) to a platform. They are not optimized and don't cross each other. Trails may pass under lift lines but stay out of a keep-out zone around each bottom station (A53), except trails meant to end there.

**Why:**
- **By hand:** takes lift design out of the optimization, which keeps the search small (docs/plan/2_optimization.md, Section 2.2). Crossing is checked once, by hand.
- **Straight:** a chairlift's haul rope runs straight between its terminals; a bend needs an extra angle station, which is uncommon. Two master plans list every lift as one span with one slope length and one rise (Loveland Ski Area, 2013, Table 4-1, p. IV-3; Wolf Creek Ski Area, 2012, Table D-1, p. 23, and Table E-1, pp. 49–50).
- **No crossing:** crossing lift lines would each need clearance for the other's chairs, cable and towers; forbidding it keeps that out of the model.
- **Trails under lifts:** the cable is high above the ground, and only stations and towers occupy ground. Four of seven master plans list official runs named for the lift line they follow: Aspen Mountain ("Lift 1A Liftline"), Wolf Creek ("D Boyce Lift Line"), Eldora ("Liftline", "Challenge Liftline") and Mount Sunapee ("Liftline") (Aspen Skiing Company, 2018; Eldora Mountain Resort, 2011; Mount Sunapee Resort, 2020; Wolf Creek Ski Area, 2012).

**Source:** docs/plan/2_optimization.md, Section 2.2; data/trail_widths_7_resorts.csv (run names). APA entries listed above.
**Used by:** docs/plan; models/resort/optimization (planned). Layout: A52.
**Added:** Claude, 2026-12-10, recording the team's plan; trails-under-lifts source 2026-12-11 (approved by Evan); straight and no-crossing reasons 2026-12-12.

### 2.3 Trails

- **Main slopes** start at a platform and end at the base or a lift bottom (team, 2026-12-09). Q2 uses only these ([Part 1](1_objective.md), Section 4).
- **Branch trails** start on an existing trail and end lower down, on another trail or at the base.
  - This keeps the network connected automatically, matches real resorts, and gives "plenty of trails" without crowding the platforms.
  - Branches may be easier than the trail they leave. Beginner access is handled by effective colors ([A60](1_objective.md#a60-beginner-access-effective-color), Evan, 2026-12-12).

---

## 3. How a trail is represented (decided)

- A trail is a chain of **guide points** joined by straight segments (Evan's proposal, `docs/LOG.md`, 2026-12-08).
- Each segment is **sampled along its length** (about every 15 m; value A54, still open), and grades are measured on those samples. Endpoint grades alone could miss a gully.
- **Turn sharpness** (A43) is built into the moves: a move that breaks it isn't allowed. The rule is local, so no penalty is needed.
- **Corridor:** each trail is a strip of width $w$ (m) centred on its center line, with $w = w_{\text{main}} = 70$ m for main slopes and $w = w_{\text{sec}} = 45$ m for branches ([A64](1_objective.md#a64-width-not-modeled-corridors), A65, A66). It is a margin for the builders, not a trail width.
- **Colors are computed, never assigned.** A trail's own color comes from its steepest section (A29); its effective color adds access (A60). No move sets a color.

#### A37. Elevation data
**Rule:** The model's only elevation data is `data/elevation_10m_grid.csv` (USGS 3DEP 1/3 arc-second), used on its native grid without resampling. Elevation between cell centres comes from bilinear interpolation. Horizontal distances come from latitude and longitude by the formula below.

**Why:**
- **What it controls:** every grade, rating, length and footprint in the model.
- **Why this file:** it is the standard public US elevation model (U.S. Geological Survey, 2024, 2026), taken straight from USGS as two dated tiles that never change, so it can be rebuilt exactly (data/README.md). Its fit to the provided topo map is A68. The ranch's drop on it is 4,724 ft, against the problem's "4750 foot drop" (docs/notes/elevation_data.md, check 3).
- **Contents:** 1,786 rows by 1,303 columns; elevation in metres (NAVD88) at cell centres; about 40.98° to 41.15° N and 111.876° to 111.755° W (all parcels plus 1 km).
- **Why no resampling:** a resampled copy would differ slightly from the source. The native grid keeps one source and loses nothing.
- **Distances:** cells are $1/3$ arc-second apart, which is not square on the ground. With latitude $\varphi$ and longitude $\lambda$ in radians, mean latitude $\bar\varphi$ and $R = 6{,}371{,}000$ m, the east, north and straight-line distances (m) between two points are
  $$\Delta x = R\cos\bar\varphi\,\Delta\lambda, \qquad \Delta y = R\,\Delta\varphi, \qquad d = \sqrt{\Delta x^2 + \Delta y^2}.$$
- **Check of the formula:** one cell is $\Delta y = 6{,}371{,}000 \times (1/3 \times \pi/648{,}000) = 10.3$ m north-south and $\Delta x = 10.3 \times \cos 41.06^\circ = 7.8$ m east-west, the spacing in data/README.md. Using a sphere instead of the WGS 84 ellipsoid changes distances by under 0.3 %, so a 40 % grade reads at most about 40.1 %.
- **Why bilinear interpolation:** trail points don't fall on cell centres. Taking the nearest cell could shift a point's elevation by up to half a cell times the grade, about $0.8 \times 5 = 4$ m on the steepest allowed ground (A41), a 4-point error over the 100 m grade window (A40). Interpolating between the four surrounding cell centres removes that jump and adds no data of its own.
- **Worked example:** two points $0.0009^\circ$ apart in latitude and $0.0005^\circ$ in longitude at $41.06^\circ$ N are $\Delta y = 100.1$ m and $\Delta x = 41.9$ m apart, so $d = 108.5$ m. If their elevations differ by 43.4 m, the mean grade is $43.4/108.5 = 40\,\%$ (black, A29).
- **Limits:** bare-earth data, with no trees, rocks or buildings (docs/notes/elevation_data.md). Older grids in `data/` (`wasatch_elevation_30m.csv` and the earlier models' tiles) are not used.

**Source:** data/elevation_10m_grid.csv and data/README.md (made by data/scripts/elevation_10m.py); docs/notes/elevation_data.md, checks 1 to 3. U.S. Geological Survey (2024, 2026); COMAP (2017).
**Used by:** models/resort (planned): every grade, length and rating.
**Added:** Claude, 2026-12-10, as [INCOMPLETE]; completed 2026-12-12 after Evan chose the file as the single source of truth ("can we treat those two documents as our single two sources of truth"). The file was made 2026-12-11 by Claude (setup session).

#### A68. Topo map georeference
**Rule:** The topo map's embedded georeference (it is a GeoPDF) places it correctly on the ground. A page position converts to latitude/longitude by linear interpolation in Web Mercator between the page corners the PDF lists.

**Why:**
- The georeference is written into `WasatchPeaksTopoMap.pdf` itself (page `/VP` → `/Measure`, by Esri ArcMap), so it isn't fitted by us.
- **Contour test:** against the independent USGS 10 m data (U.S. Geological Survey, 2024, 2026), the map's 50 m contours fit best at a shift of 0 m east and 0 m north, out of every shift up to ±300 m in 10 m steps. Each quarter of the map agrees within 10 m.
- **Spot heights:** the three clearly legible ones agree within 2.1 m.

**Source:** [docs/notes/elevation_data.md](../notes/elevation_data.md), checks 1 and 2; data/elevation_10m_checks.csv. U.S. Geological Survey (2024, 2026).
**Used by:** data/scripts/elevation_10m.py (makes the A38 boundary file); models/resort (planned), through A37 and A38.
**Added:** Claude (setup session), 2026-12-11, at the human's request.

#### A69. One datum
**Rule:** The map's coordinates (WGS 84) and the elevation data's (NAD83) are treated as the same datum.

**Why:**
- **Main reason, the contour test (A68):** if the datum difference mattered, the map would fit the elevation data best at some shift. It fits best at 0 m east, 0 m north, within the 5 to 10 m steps searched.
- **Supporting context:** NOAA's National Geodetic Survey states that "NAD 83 is misaligned to the earth's center by about 2.2 meters", and by "two to four meters (depending on the frame)" (National Geodetic Survey, n.d.), while WGS 84 is Earth-centred. That is less than half of one elevation cell (7.8 × 10.3 m) and under a third of one pixel of the scanned map (about 13 m).
- **Limit:** the NGS statement bounds NAD 83's offset from the Earth's centre, not the NAD 83 to WGS 84 difference directly; no NGS page read on 2026-12-11 gives that number.

**Source:** [docs/notes/elevation_data.md](../notes/elevation_data.md), check 1; data/elevation_10m_contour_shift_search.csv. National Geodetic Survey (n.d.).
**Used by:** data/scripts/elevation_10m.py; models/resort (planned), through A37 and A38.
**Added:** Claude (setup session), 2026-12-11; main reason restated 2026-12-12.

#### A54. Sampling distance along trail segments (not needed)
- **Controls:** how finely grades are measured between guide points, so a segment can't hide a gully.
- **Not needed** since the simplified search (2026-12-12): a trail is a path of 30 m grid cells and grades are read at its own points.
- **Refs:** Sections 3 and 10. **Added:** Claude, 2026-12-10, at Evan's request.

### 3.1 The moves (team, 2026-12-09)

Each annealing step makes one of five moves.

| Move | What it does |
|---|---|
| **Nudge** | Move one guide point a short distance. The distance shrinks as the temperature falls. |
| **Insert point** | Add a guide point between two others, so a trail can bend. |
| **Delete point** | Remove a guide point (not a trail's first or last), so a trail can straighten. |
| **Add trail** | Draw a main slope from a platform or a branch from an existing trail, by a downhill walk aiming at the grade of a randomly chosen color. |
| **Remove trail** | Delete a trail with no branches leaving it, so nothing is disconnected. Olympic courses are never removed. |

### 3.2 How a move is chosen: fixed probabilities (team, 2026-12-09)

The probabilities are **set before the run and never change.** At each step:

1. With probability $p_{\text{trail}}$, make a trail move (add or remove, equally likely). Otherwise make a point move.
2. For a point move, pick one guide point **uniformly from the whole map**, then nudge, insert or delete (equally likely). Longer trails get attention in proportion to their points.

**The trail-move share.** Let $n$ be the number of trails and $k$ the average number of guide points per trail (about $nk$ points in all).

- Per step, a given guide point is picked with probability about $(1 - p_{\text{trail}})/(nk)$.
- A given trail gets a trail move with probability about $p_{\text{trail}}/n$.
- Setting these equal gives
  $$p_{\text{trail}} = \frac{1}{k+1} \approx \frac1k .$$
- So each trail is about as likely to be added or removed as any one of its points is to be moved. $k$ is computed once from the starting maps (A58).
- **Example:** trails averaging 10 guide points give $p_{\text{trail}} \approx 0.09$.

**Why fixed, not changed during the run:**
- It is simpler, and keeps the method standard annealing (Section 6.2).
- The search still shifts from changing which trails exist to refining shapes as it cools, because late in the run adding or removing a trail is a big score change and is almost always rejected, while small nudges are still accepted.
- The equal splits are stated choices. If the test run (Section 6.6) shows a problem, such as trails steadily gaining points, change them and record why.

#### A58. Move settings
- **Covers:** nudge distance and how it shrinks with temperature; $k$ and so $p_{\text{trail}}$. Under the simplified search: how a trail's route is drawn and when the starting map stops.
- **Controls:** how the search changes a map at each step.
- **Value** (models/resort/config.py, `MOVES`): one target per color (green, blue, black); route cost per edge length $\times (1 + K d)$, with $d$ the edge grade's distance outside the color's band narrowed by 0.02 on each side, and $K = 100$; the starting map stops after 1,000 failed additions in a row. No nudge distance or $k$ (no guide points).
- **Why:** $K = 100$ against 10: weighted quality 0.83 against 0.66 on two development seeds, with the 20/40/40 mix met exactly (models/resort/IMPLEMENTATION_PLAN.md, Section 8, finding 18). Stall 1,000 against 300: the starting map reached 160 km on every seed (models/resort/IMPLEMENTATION_PLAN.md, Section 8, item 16). The margin 0.02 is **unverified** (no test of other values).
- **Set** 2026-12-12 by a team member (in a Claude session, 2026-12-12: "You may implement final decisions for development values and approvals are all made").
- **Refs:** Section 3.2. **Added:** Claude, 2026-12-10, at Evan's request.

---

## 4. Olympic courses: chosen first, then locked (decided)

Full entries: A34 (alpine events only) and A55 (drop ranges), [Part 1](1_objective.md), Section 2.7.

- **Why a separate first stage:** keeping the Olympic courses as a hard requirement inside the search would make it get stuck, since good layouts often can only be reached by temporarily breaking a course. Splitting a problem into stages is normal practice.

**Steps:**
1. From each platform, trace the fall line (steepest route) to the base or a lift bottom.
2. Measure each route's vertical drop and grade.
3. For each alpine event, pick the route that best fits the event's FIS drop range (A55).
4. Lock those routes. The optimization builds around them and never changes them.

**Rejected alternative:** an Olympic penalty during annealing. Less code, but the search could bend a course to make room for other trails.

#### A83. Which part of a route is the course
**Rule:** An event's course is the top part of one platform's fall-line route, down to where its drop reaches the middle of the event's FIS range (A55). For each event, the route used is the one with the smallest total drop that is at least that middle. The whole route is locked; the course is its top part.

**Why:**
- **The middle of the range** leaves a margin on both sides, so small changes in the measured drop can't push a course out of range.
- **The smallest qualifying route** uses the least of the mountain, leaving the bigger routes for other events and trails.
- **Check:** on the final map every event has a course within its range: downhill 950 m and super-G 525 m (P1 summit), giant slalom 375 m (P7), slalom 200 m (P3) (models/resort/results/run_w1_s0/olympic.csv).

**Used by:** models/resort/optimization/search.py (`choose_olympic`). **Added:** Claude (setup session), 2026-12-12, documenting a choice the model code already made (it had cited a number with no entry); part of the approved simplified search.

---

## 5. Handling the constraints (decided)

### 5.1 General approach

Each constraint is handled according to its type.

| Constraint | Handled by | How |
|---|---|---|
| Inside the boundary (A38) | Building | Guide points can only be placed inside. |
| Connectivity | Building | Section 2. |
| Turn sharpness (A43) | Building | Moves that break it aren't allowed. |
| Skiable grade (A41) | Building or penalty | Local, so one move rarely breaks it. |
| No overlap, keep-out zones | Penalty | Proportional to the overlap; the search removes it later. |
| 160 km; mix near 20/40/40 | Penalty | On the *amount* of violation (e.g. km below 160), so 158 km is nearly as good as 160. |
| Olympic courses | Chosen first, locked | Section 4. |

**The four ways to handle a constraint:**
1. **Rejection:** discard any move that breaks it. Simple, but the search gets stuck.
2. **Building it in:** represent maps so the violation can't happen.
3. **Penalty:** subtract (weight × amount of violation) from the score.
4. **Repair:** run a quick fix-up step after a move or at the end.

**Principle:** anything that can be built in needs neither a penalty nor a repair. The fewer penalties, the smoother the search. The strict check happens only on the final map (Section 7).

### 5.2 Penalties grow during the run

- Penalty weights **increase as the temperature falls.** Early on the search can cut corners to explore; by the end, breaking a rule costs more than it gains.
- The schedule needn't track temperature exactly; doubling the penalty every so many steps also works (A56).
- Every quality term is **scaled to 0–1** (A49), so it is clear how large the final penalty must be.

### 5.3 Why not repair only at the end

- The search would build maps that rely on breaking rules, such as overlapping trails that add km.
- A final repair would then cut or delete trails, which can lose a lot of score or break another requirement (deleting a trail could drop the total below 160 km).
- The result would never have been optimized as a valid map.

### 5.4 Why not penalties only

Even with a large final penalty, small violations often remain (a few cells of overlap). Hence the repair step (Section 7).

---

## 6. Simulated annealing (decided)

### 6.1 The method

To maximize a score:

```
start from an initial map; T = T_start
repeat for a fixed number of steps:
    make a small random move (Section 3)
    Δ = new score − old score
    if Δ > 0: accept the move
    else:     accept it with probability e^(Δ / T)
    T = T × (cooling factor, e.g. 0.999)
    raise the penalty weights on schedule (Section 5.2)
keep the best map seen during the run
```

- **Temperature $T$:** when high, worse moves are often accepted and the search explores. Near zero it is plain hill-climbing.
- **Starting temperature:** about half of worse moves accepted at the start (A56).
- **Keep the best map seen,** not the last one.
- **Several starting maps** per weighting (Section 6.6).

#### A56. Annealing settings
- **Covers:** starting temperature, cooling factor, number of steps, penalty schedule.
- **Controls:** how long and how widely each run searches.
- **Value** (models/resort/config.py, `ANNEAL`): 30,000 steps; starting temperature set so about half of worse moves are accepted (Section 6.1); geometric cooling to $10^{-3}$ of it; penalty weight rising geometrically from 1 to 100; up to 5,000 repair steps.
- **Why:** 30,000 steps against 10,000 raised quality on every development seed (models/resort/IMPLEMENTATION_PLAN.md, Section 8, finding 10). The other values were not varied (**unverified**); the trace of each run (trace.csv) shows whether quality had stopped rising.
- **Set** 2026-12-12 by a team member (in a Claude session, 2026-12-12: "You may implement final decisions for development values and approvals are all made").
- **Refs:** Sections 5.2 and 6. **Added:** Claude, 2026-12-10, at Evan's request.

### 6.2 Why it escapes poor optima and stays at good ones

- A worse move is accepted with probability $e^{\Delta/T}$: small drops often, large drops rarely.
- Leaving a low peak needs only a short way downhill, which is likely. Leaving a high peak needs a long way down, which is unlikely.
- **More precisely:** at a fixed temperature, run long enough, the share of time spent at each map is proportional to $e^{\text{score}/T}$. As $T$ falls, the best maps become exponentially more likely. Slow cooling finds the good region while hot, then settles into it.

### 6.3 Limits

- It finds the global best only with impractically slow cooling. It is a heuristic, not a guarantee.
- **It fails when** cooling is too fast (the search freezes), or the best peak is narrow and surrounded by poor maps (the search rarely finds it).
- **The move set matters as much as the temperature:** moves must change the score gradually yet reach any map from any other. Moving, adding and removing guide points covers this.

### 6.4 Speed

There is one run per weighting, each with thousands of steps. **When a move changes one trail, recompute only that trail's contributions.**

### 6.5 Why annealing and not an exact method

- Exact methods (linear or integer programming, Lagrange multipliers) need linear or smooth structure.
- This problem is full of yes/no choices and kinks, so search heuristics are the usual tool.
- Genetic algorithms and tabu search are similar; annealing is the simplest.

### 6.6 Starting maps and the test run (team, 2026-12-09)

- **Building a starting map:** start from the locked Olympic courses, then apply add-trail moves until the map passes 160 km.
- **One fixed pool of seeded starts, shared by every weighting** (common random numbers): start 1 is the same map for every weighting, and so on. Differences between weightings then come from the weights, not luck. Each start has a recorded seed.
- **Starts per weighting** (for example 3) are set by runtime (A57).
- **Small test run first:** a few weightings with a few starts each, to measure runtime and check the annealing settings and move probabilities.

#### A57. Starting maps per weighting
- **Controls:** how many independent runs each weighting gets.
- **Value:** 1, shared by every weighting (built once per batch).
- **Why:** set from runtime, as planned: with about 10 minutes for a batch, more weightings (A51) were preferred to more starts per weighting. **Limit:** a single start can't show whether a weighting's result is a lucky peak (Section 9); the development seeds 0 to 5 give some idea of that spread (models/resort/IMPLEMENTATION_PLAN.md, Section 8, finding 17).
- **Set** 2026-12-12 by a team member (in a Claude session, 2026-12-12: "You may implement final decisions for development values and approvals are all made").
- **Refs:** Section 6.6. **Added:** Claude, 2026-12-10, at Evan's request.

---

## 7. Ending each run: repair, hill-climb, strict check (decided)

1. **Repair** small leftover violations, such as trimming a trail end that overlaps another by a few metres.
2. **Hill-climb** with **strict rejection**: accept only moves that improve the score *and* keep every requirement met. Safe now, because the map is already valid.
   - Moves are tried **systematically**: nudge each guide point a set distance in each direction, and keep any improvement.
   - When no move helps, **shrink the step** and try again (step sizes A59). **Stop** when the smallest step doesn't help. The map is then a local optimum for these moves.
   - **Why add it:** late-stage annealing is an inefficient hill-climber, since almost every random move near a peak is rejected and there is no clear stopping point. It can't reach a higher peak; that is the annealing's job.
3. **Strict pass/fail check** on every requirement. A failing map is **discarded** and left out of the medoid. Record how many fail; more than a few means the penalties are too weak or the annealing too short.

#### A59. Hill-climb step sizes (not needed)
- **Controls:** the fine-tuning after annealing.
- **Not needed** since the simplified search (2026-12-12): the hill-climb reroutes trails, which has no step size.
- **Refs:** Section 7. **Added:** Claude, 2026-12-10, at Evan's request.

---

## 8. Combining the runs: the medoid (decided)

### 8.1 Why not the mean or the mode

- **Mean:** averaging maps gives fractions of trails, which isn't a map.
- **Mode (majority vote):** keeping trails that appear in over half the maps can give a disconnected, overlapping or too-short map, or one off the mix.
- **Ill-defined anyway:** with freely moving guide points, two runs never produce exactly the same trail.

### 8.2 The medoid

- The final map most similar to all the others: the typical map, as a median is a typical value.
- It is a real map, chosen only among valid maps (Section 7), so it meets every requirement.
- It keeps the team's preference for combining maps rather than scores.

### 8.3 Measuring similarity

- **Footprints on a grid:** a trail covers every grid cell within $w/2$ of its center line (its corridor, Section 3).
- **Similarity of two maps (Jaccard index):** (cells covered in both) ÷ (cells covered in either). 1 for identical maps, 0 for maps that don't touch.
- **Medoid:** the map with the highest total similarity to all others.
- **The same grid gives the overlap penalty** (cells covered by more than one trail), so one piece of code serves both.

### 8.4 For the paper

A heat map of how often each grid cell is covered across all valid runs, showing where the runs agree.

---

## 9. Checks to report in the paper (decided)

- **Several starts per weighting:** close final scores suggest the search finds the best region, not a lucky peak.
- **Score against step** for a typical run.
- **Comparison with plain hill-climbing,** to show annealing helps.
- **Gain from the final hill-climb:** small means annealing already ends near a peak; large means it cools too fast or stops too early.
- **Number of runs discarded** by the strict check.
- **A second platform layout** (Section 2.1).

---

## 10. Open values

- None. A52, A56, A57 and A58 were set on 2026-12-12; A54 and A59 are not needed under the simplified search.
- The number of weightings is part of A51 ([Part 1](1_objective.md), Section 5).

## References (APA 7th edition)

Outside sources cited in this document, alphabetical, with the entries that use each in brackets. 

Aspen Skiing Company. (2018). *Aspen Mountain master development plan 2018*. USDA Forest Service. https://www.fs.usda.gov/media/233276 (Tables II-3 and IV-4 are in the parts at https://www.fs.usda.gov/media/233284 and https://www.fs.usda.gov/media/233288) (The cover names no author, checked 2026-12-12; Aspen Skiing Company, which holds the Aspen Mountain permit, is used as the group author.) [A32]

COMAP. (2017). *HiMCM 2017 problems: Problem B, Ski slope*. https://www.contest.comap.com/highschool/contests/himcm/2017problems.html (copied verbatim in docs/PROBLEM.md; provided data in data/ski_slope_comparison.csv) [A37]

Eldora Mountain Resort. (2011). *2011 master plan* [Prepared by SE Group]. https://files.skimap.org/k32v057cdjnm54pq97a24gzr15a4.pdf [A32]

Loveland Ski Area. (2013). *Loveland Ski Area 2013 master plan*. https://skiloveland.com/wp-content/uploads/2015/07/Loveland-Ski-Area-2013-Master-Plan.pdf [A32]

Mount Sunapee Resort. (2020). *Five-year master development plan (2020–2025)*. https://www.nhstateparks.org/getmedia/329167c7-9ae7-444e-80ae-922a997b2a74/Mount-Sunapee_2020-2025-Master-Development-Plan_FINALpg1-55_1.pdf (The cover's "Prepared by" line is blank, checked 2026-12-12; the resort is used as the group author.) [A32]

National Geodetic Survey. (n.d.). *New datums*. National Oceanic and Atmospheric Administration. Retrieved December 11, 2026, from https://geodesy.noaa.gov/datums/newdatums/index.shtml [A69]

U.S. Geological Survey. (2024). *USGS 1/3 arc second n42w112 20240130* [Data set]. https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/13/TIFF/historical/n42w112/USGS_13_n42w112_20240130.tif [A37, A68]

U.S. Geological Survey. (2026). *USGS 1/3 arc second n41w112 20260519* [Data set]. https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/13/TIFF/historical/n41w112/USGS_13_n41w112_20260519.tif [A37, A68]

Wolf Creek Ski Area. (2012). *Wolf Creek Ski Area master development plan: Appendices*. USDA Forest Service, Rio Grande National Forest. https://www.fs.usda.gov/sites/nfs/files/legacy-media/riogrande/WCSA%20MDP%20Appendices.pdf [A32]
