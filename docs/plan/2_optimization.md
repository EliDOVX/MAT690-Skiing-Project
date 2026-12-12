# Part 2: optimizing the objective

Part of the [modeling plan](README.md). This part builds maps and searches for the best one under each sampled weighting from [Part 1](1_objective.md), then combines the results into one final map. Status: decided (team, 2026-12-09).

---

## 1. Overall pipeline (decided)

1. Choose **platforms, base and lifts** by hand, using a stated rule (Section 2).
2. Choose the **Olympic courses** automatically from the platforms and lock them in (Section 4).
3. For each sampled weighting of the quality terms, run **simulated annealing**, then **repair**, then a **hill-climb**, then a **strict pass/fail check** (Sections 5 to 7). Each weighting gives one final map.
4. Combine the valid final maps by taking the **medoid** (Section 8).

---

## 2. Fixed start and end points, lifts, and trail structure (decided)

### 2.1 Platforms and base

- A small number of **platforms** (lift tops) are placed **by hand**. All main slopes start at a platform.
- **End points** (the base area and lift bottoms) are also fixed by hand.
- The choice is a judgement call, so it's an assumption:
  - State the rule used to place platforms, for example summits or ridge points reachable by a lift of reasonable length.
  - At least one platform must be high enough for an Olympic downhill course (Section 4). This is the one place where the Olympic requirement depends on a manual choice.
  - **Sensitivity check (if time allows):** run the whole optimization with a second platform layout and show how much the results change.
- Fixed platforms also make the maps from different runs more alike, which makes the medoid comparison more meaningful (Section 8).

### 2.2 Lifts

- Each lift is a **straight line** from a lift bottom (or the base) to a platform. Lifts are placed by hand and **not optimized**. This takes lift design out of the optimization entirely.
- There must be room for lifts to carry skiers from the end points back up to the start points.
- **Trails may cross under lift lines.** Real resorts routinely have runs under chairlifts, because the cable is high above the ground. What occupies ground is the stations and the towers. The assumption needs justifying; any real resort trail map showing runs under lifts is enough.
- **Keep-out zone:** trails stay out of a small zone around each lift's bottom station, except for the trails meant to end there. This is the only lift rule the optimization has to handle, and the no-overlap penalty can cover it (Section 5.2).
- **Lifts don't cross each other.** Checked once, by hand, when the lifts are placed.

### 2.3 Trails

- **Main slopes** start at a platform and end at the base or a lift bottom (team, 2026-12-09). This is the definition Q2 uses ([1_objective.md](1_objective.md), Section 4). Branch trails are not main slopes.
- **Branch trails** start at a point on an existing trail and end lower down, on another trail or at the base. This keeps the network connected automatically, matches how real resorts work, and is the easiest way to get "plenty of trails" without crowding the platforms.
- **Open question (beginner access):** a green branch off a black main slope can't be reached by beginners. Either require a branch to be no easier than the trail it leaves, or accept it and say so in the paper. Related: Evan's open question in `docs/TASKS.md` about rating trails by the hardest section on the easiest route from the base.
  **Chosen 2026-12-12 (A60, Evan):** branches may be easier than the trail they leave. A trail's effective color is the harder of its own rating and the hardest color on the easiest route to it from the base, and the mix counts effective colors.

---

## 3. How a trail is represented (decided)

- A trail is a chain of **guide points** joined by straight segments.
- Each segment is **sampled on the elevation grid every 15 m or so**, and grades are measured along those samples. A straight segment can cross a gully, so the grade between its endpoints isn't enough.
- **Turn sharpness:** moves that would make a trail turn more sharply than the limit ([1_objective.md](1_objective.md), Section 2) are not allowed. The rule is local, so it's built into the moves rather than penalized. The trail-design model's grading already uses the same 50 m window: turns sharper than 90° within 50 m add difficulty.
- This matches Evan's proposal in `docs/LOG.md` (2026-12-08): trails as guide-point lines, with trail width as a buffered corridor.
- **Corridor by trail type (Evan, 2026-12-11):** each trail's corridor is a strip of width $w$ centred on its center line, with $w = w_{\text{main}}$ for a main slope and $w = w_{\text{sec}}$ for a branch trail. $w$ is a margin, not a decided trail width: the center lines and corridors are the model's output for the people who build the trails, who choose the actual width inside the corridor from ground data ([1_objective.md](1_objective.md), Section 2, rating factors).
- **Colors are computed, not assigned.** A trail's color always comes from its steepest section. No move sets a color directly.

### 3.1 The moves (team, 2026-12-09)

Each annealing step makes one of five moves. Three change a trail's shape, two change which trails exist.

| Move | What it does |
|---|---|
| **Nudge** | Move one guide point a short distance. The distance shrinks as the temperature falls: large moves while exploring, fine adjustments near the end. |
| **Insert point** | Add a guide point between two existing ones, so a trail can bend where it needs to. |
| **Delete point** | Remove a guide point (not a trail's first or last), so a trail can straighten. |
| **Add trail** | Draw a new trail: either a main slope from a platform, or a branch from a point on an existing trail. It's drawn by a walk downhill that aims at the grade of a color picked at random, so new trails of every color get proposed. |
| **Remove trail** | Delete a trail. Only trails with no branches leaving them can be removed, so removing a trail never disconnects another. Olympic courses are locked and never removed. |

### 3.2 How a move is chosen: fixed probabilities (team, 2026-12-09)

The probabilities are **set before the run and never change during it.** At each step:

1. With probability $p_{\text{trail}}$, make a trail move (add or remove, equally likely). Otherwise make a point move.
2. For a point move, pick one guide point **uniformly from the whole map**, then pick nudge, insert or delete (equally likely). Picking from the whole map means longer trails, which have more points, get more attention in proportion.

**The trail-move share.** Let $k$ be the average number of guide points per trail and $n$ the number of trails, so the map has about $nk$ points. Per step, a given guide point is picked with probability about $(1 - p_{\text{trail}})/(nk)$, and a given trail gets a trail move with probability about $p_{\text{trail}}/n$. Setting these equal gives
$$p_{\text{trail}} = \frac{1}{k+1} \approx \frac1k .$$
So each trail is about as likely to be added or removed as any one of its guide points is to be moved. Neither kind of change starves the other. $k$ is computed **once, from the starting maps**, before the run, and recorded as an assumption. For example, trails averaging 10 guide points give $p_{\text{trail}} \approx 0.09$.

**Why fixed, not updated during the run:**
- It's simpler, and it keeps the method standard annealing, with the behavior described in Section 6.2.
- The search still shifts from changing which trails exist to refining their shapes as it cools. That shift comes from **which moves get accepted**, not from changing the probabilities. Late in the run, adding or removing a whole trail is a big change to the score and is almost always rejected, while small nudges still get accepted.

The equal splits (add vs remove; nudge vs insert vs delete) are stated choices. If the small test run (Section 6.6) shows a problem, for example trails steadily gaining or losing points, change them and record why.

---

## 4. Olympic courses: chosen automatically, then locked (decided)

Keeping the Olympic standard as a hard requirement throughout a local search would make the search get stuck: good layouts can often only be reached by temporarily breaking a course. Instead, the Olympic courses are chosen in a separate first stage. Splitting a problem into stages like this is normal practice.

**Scope (team, 2026-12-09):** alpine events only. Ski jumping, cross-country and the other Olympic disciplines are out of scope; the paper should say so.

1. From each platform, trace the steepest route down the mountain (the fall line) to the base or a lift bottom.
2. Measure each route's vertical drop and grade.
3. For each alpine event, pick the route that best fits the event's required drop range from the FIS rules.
4. Lock those routes. The optimization adds the other trails around them and never changes them.

This stage is automatic, reproducible, and can be explained in one sentence. The alternative, an Olympic penalty during the annealing, needs less code but was rejected: the search could bend the Olympic course to make room for other trails.

---

## 5. Handling the constraints (decided)

### 5.1 General approach

Each constraint is handled according to its type, not all the same way:

| Constraint | Handled by | How |
|---|---|---|
| Inside the boundary | How maps are built | Guide points can only be placed inside the boundary. |
| Trails start and end at allowed points (connectivity) | How maps are built | Section 2. |
| Turn sharpness | How maps are built | Moves that break the limit aren't allowed (Section 3). |
| Skiable grade | How maps are built, or a penalty | Segments that are too steep or too flat are not allowed or are penalized. These rules are local, so one small move rarely breaks them. |
| No overlap (including lift keep-out zones) | Penalty | A penalty proportional to the amount of overlap. A move can create a little overlap temporarily, and the search removes it later. |
| At least 160 km; mix near 20/40/40 | Penalty | A penalty on the *amount* of violation (for example, km below 160), not a flat fail. Then 158 km is nearly as good as 160 and the search can move between them. The strict pass/fail check happens only on the final map (Section 7). |
| Olympic | Chosen first, then locked | Section 4. |

The four general ways to handle a constraint, for reference:
1. **Rejection:** discard any move that breaks a constraint. Simple, but the search gets stuck. This was the original concern.
2. **Building it in:** represent maps so the violation can't happen.
3. **Penalty:** subtract (weight × amount of violation) from the score.
4. **Repair:** after a move, or at the end, run a quick fix-up step.

**Principle:** anything that can be built into how maps are represented needs neither a penalty nor a repair. The fewer constraints left to penalties, the smoother the search.

### 5.2 Penalties grow during the run

- During annealing, the penalty weights **increase as the temperature falls**. Early on the search can cut corners to explore. By the end, breaking a rule costs more than it gains, so the run ends at or near a valid map.
- The schedule doesn't have to be tied exactly to temperature; doubling the penalty every so many steps also works.
- **Scale every quality term to 0–1**, so it's clear how large the final penalty must be to outweigh them.

### 5.3 Why not repair only at the end

The search would build maps that depend on breaking the rules, for example overlapping trails that add km. A final repair would then have to delete or cut trails, which can lose a lot of score or break another requirement: deleting a trail could drop the total below 160 km. The result would be a map that was never optimized as a valid map.

### 5.4 Why not penalties only

Even with a large final penalty, small violations often remain, such as a few grid cells of overlap. Hence the repair step (Section 7).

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

- **T (temperature):** when high, worse moves are often accepted and the search explores. As it falls, fewer are accepted, and near zero it becomes plain hill-climbing.
- **Starting temperature:** set it so that roughly half of worse moves are accepted at the start.
- **Keep the best map seen**, not the last one, so wandering away from a good map late in the run costs nothing.
- **Restarts:** running from several random starting maps is common. How the starting maps are made is in Section 6.6.

### 6.2 Why it escapes poor optima and stays at good ones

- Accepting a worse move with probability $e^{\Delta/T}$ means small drops are often accepted and large drops rarely.
- To leave a low peak, the search only needs to go a little downhill before finding a way up elsewhere. That's likely.
- To leave a high peak, it must go far downhill, because everything near it scores lower. That's unlikely.
- So at any temperature, the search leaves poor peaks more easily than good ones.
- More precisely: run at a fixed temperature for long enough, the share of time the search spends at each map is proportional to $e^{\text{score}/T}$. As T falls, the highest-scoring maps become exponentially more likely. Cooling slowly lets the search find the good region while hot, then settle into it.

### 6.3 Limits

- Annealing finds the global best only with extremely slow cooling, which isn't practical. It's a heuristic, not a guarantee.
- **Two ways it fails:**
  - Cooling too fast, so the search freezes wherever it is.
  - A best peak that is narrow and surrounded by poor maps, so the search rarely wanders onto it.
- **The move set matters as much as the temperature.** Moves must be small enough that the score changes gradually, yet able to reach any map from any other. Moving, adding and removing guide points covers this.

### 6.4 Speed

There is one run per sampled weighting, each with thousands of steps, so the score must be fast to compute. **When a move changes one trail, recompute only that trail's contributions**, not the whole map.

### 6.5 Why annealing and not an exact method

Exact methods, such as linear or integer programming, or calculus with Lagrange multipliers, need tidy problem structure: linear, or smooth. This problem is full of yes/no choices and kinks, so methods like annealing are the usual tool. Genetic algorithms and tabu search are similar alternatives; annealing is the simplest.

---

### 6.6 Starting maps and the test run (team, 2026-12-09)

- **How a starting map is built:** start from the locked Olympic courses (Section 4), then apply add-trail moves (Section 3.1) repeatedly until the map passes 160 km.
- **A fixed pool of seeded starts, shared by every weighting** (common random numbers). Starting map number 1 is the same map for every weighting, and so on. Then differences between weightings' results come from the weights, not from different luck in the starting maps. Each start is made from a recorded random seed, so it can be rebuilt.
- **How many starts per weighting** (for example 3) is set by runtime. It isn't fixed yet.
- **Small test run first:** before the full runs, run a few weightings with a few starts each. Use it to measure the runtime, which sets the number of starts and weightings, and to check the annealing settings and the move probabilities.

## 7. Ending each run: repair, hill-climb, strict check (decided)

After annealing, each run finishes with three steps:

1. **Repair** small leftover violations, for example trimming a trail end that overlaps another by a few meters.
2. **Hill-climb ("polishing")** with **strict rejection**: accept only moves that improve the score *and* keep every requirement met. This is now safe, because the map is already valid and the step doesn't need to explore.
   - Moves are tried **systematically**, not at random. For example, nudge each guide point a set distance in each direction, and keep any improvement.
   - When no move helps, **shrink the step size** and try again.
   - **Stop** when no move of the smallest size helps. Each final map is then a local optimum for this set of moves.
   - The late stage of annealing is an inefficient hill-climber: random moves near a peak are almost all rejected, and there is no clear stopping point. That's why this step is added.
   - It can't move a map to a different, higher peak. That's the annealing's job.
3. **Strict pass/fail check** on every requirement. A map that still fails is **discarded** and left out of the medoid. Record how many runs fail. If more than a few do, the penalties are too weak or the annealing too short.

---

## 8. Combining the runs: the medoid (decided)

### 8.1 Why not the mean or the mode

- **Mean:** averaging maps gives fractions of trails, which isn't a map.
- **Mode (majority vote):** including each trail that appears in more than half of the maps doesn't give a valid map in general. The result can be disconnected, overlapping, under 160 km, or off the target mix.
- **Ill-defined:** with freely moving guide points, two runs never produce exactly the same trail, so "how often a trail appears" isn't defined.

### 8.2 The medoid

- The medoid is the actual final map that is most similar to all the others: the typical map, the way a median is a typical value.
- It is a real map, so it meets every requirement automatically.
- It is chosen only among the valid maps (Section 7).
- This keeps the team's preference for combining maps rather than scores, without producing an invalid map.

### 8.3 Measuring similarity

- **Footprints on a grid:** each trail's footprint is its corridor (Section 3): every grid cell within $w/2$ of the trail's center line counts as covered, with $w$ set by the trail's type. Because the footprint is the whole corridor, a trail built at any width inside it can't run into a neighboring trail.
- **Similarity of two maps (Jaccard index):** (cells covered in both) ÷ (cells covered in either). It's 1 for identical maps and 0 for maps that don't touch.
- **Medoid:** the map with the highest total similarity to all the others.
- **The same grid gives the overlap penalty** (Section 5): count cells covered by more than one trail. One piece of code serves both purposes.

### 8.4 For the paper

A heat map of how often each grid cell is covered across all valid runs. It shows where the runs agree, which is the intuition behind averaging maps.

---

## 9. Checks to report in the paper (decided)

- **Several random starts per weighting:** if the final scores come out close, the search is probably finding the best region and not a lucky peak.
- **A plot of score against step** for a typical annealing run.
- **Comparison with plain hill-climbing** (no annealing), to show annealing helps.
- **How much the final hill-climb improves each map:**
  - small gains mean the annealing was already finishing near a peak;
  - large gains mean it cools too fast or stops too early, and should be lengthened.
- **Number of runs discarded** by the strict check.
- **A second platform layout** (Section 2.1).

## 10. Values still to choose

Each needs a justification that meets the standard in `CLAUDE.md`, or an **unverified** label and a sensitivity check. Once a value is chosen, number it in [`docs/ASSUMPTIONS.md`](../ASSUMPTIONS.md).

- The rule for placing platforms, the base and lift bottoms, and the platforms chosen.
- Lifts are straight lines; trails can cross under them (source added 2026-12-11, A32); size of the keep-out zone around bottom stations. **Chosen 2026-12-12 (A53, unverified):** radius $r_k = 50$ m.
- Corridor widths, for footprints and overlap ([1_objective.md](1_objective.md), Section 2, rating factors; Evan, 2026-12-11). Neither is optimized, and each is a margin for the trail builders, not a decided trail width:
  - $w_{\text{main}}$ (m), the corridor width of every main slope;
  - $w_{\text{sec}}$ (m), the corridor width of every branch trail, with $w_{\text{sec}} < w_{\text{main}}$.
  
  **Chosen 2026-12-11:** $w_{\text{main}} = 70$ m (A65), $w_{\text{sec}} = 45$ m (A66). These are A65 and A66 under A64. The single 45 m width chosen 2026-12-10 (A39, now retired) is replaced; its 7-resort width data ([`docs/notes/trail_width.md`](../notes/trail_width.md)) is a candidate source for these values.
- Grid resolution, and the sampling distance along segments (about 15 m). **Grid chosen 2026-12-12 (A37):** the native grid of `data/elevation_10m_grid.csv` (10.3 m × 7.8 m), bilinear interpolation, no resampling; the sampling distance is still open (A54).
- FIS vertical-drop range for each Olympic event, with the source. **Chosen 2026-12-11 (A55):** FIS men's Olympic ranges, downhill $800$–$1100$ m, super-G $400$–$650$ m, giant slalom $300$–$450$ m, slalom $180$–$220$ m.
- Annealing settings: starting temperature, cooling factor, number of steps; penalty schedule. **[INCOMPLETE] (A56, Section 10.1).**
- Number of starting maps per weighting and number of weightings, set from the test run's runtime (Section 6.6). **[INCOMPLETE] (A57, and A51 in Part 1, Section 5.1).**
- Move settings: nudge distance and how it shrinks with temperature; $k$ and so $p_{\text{trail}}$, from the starting maps (Section 3.2). **[INCOMPLETE] (A58, Section 10.1).**
- Hill-climb step sizes. **[INCOMPLETE] (A59, Section 10.1).**
- The branch-trail difficulty rule (Section 2.3). **Chosen 2026-12-12 (A60, Evan):** effective colors by relabeling.

### 10.1 Algorithm settings (moved from docs/ASSUMPTIONS.md, 2026-12-12)

The settings of the search procedure. Moved here from [`docs/ASSUMPTIONS.md`](../ASSUMPTIONS.md) at Evan's request (2026-12-12), like the constants moved into [Part 1](1_objective.md) (Sections 2.1 and 5.1). Each keeps its number and full text; ASSUMPTIONS.md keeps a stub. **All five are [INCOMPLETE]: no value is chosen yet, and no model code may use them until they are completed here** (each has a task in [`docs/TASKS.md`](../TASKS.md)). When a value is chosen, complete the entry in place under the same number, with its justification, and log it in `docs/LOG.md`.

| No. | Setting | Value | Status |
|---|---|---|---|
| A54 | Sampling distance along trail segments | none yet (plan suggests about 15 m) | **[INCOMPLETE]** |
| A56 | Annealing: starting temperature, cooling factor, steps, penalty schedule | none yet (from the test run) | **[INCOMPLETE]** |
| A57 | Starting maps per weighting | none yet (from the test run's runtime) | **[INCOMPLETE]** |
| A58 | Move settings: nudge distance and its shrinking; $k$ and $p_{\text{trail}}$ | none yet | **[INCOMPLETE]** |
| A59 | Hill-climb step sizes | none yet | **[INCOMPLETE]** |

#### A54. [INCOMPLETE] The sampling distance along trail segments.
- Justification: **Incomplete: no value chosen yet.** Controls: how finely grades are measured between guide points, so a segment can't hide a gully. Still open because: the plan suggests about 15 m but hasn't justified it. Archived candidate: none. The justification is written when the value is chosen.
- Source (if any): docs/plan/2_optimization.md §3, §10; task in docs/TASKS.md: Part 2 sub-task: sampling distance
- Used by: none until completed (no model code may use it); planned for models/resort
- Added by / date: Claude (Evan's objective-model session) 2026-12-10, at Evan's request
- Moved: from docs/ASSUMPTIONS.md to this document on 2026-12-12 at Evan's request (text unchanged). The number stays A54; ASSUMPTIONS.md keeps a stub.

#### A56. [INCOMPLETE] The annealing settings: starting temperature, cooling factor, number of steps, and penalty schedule.
- Justification: **Incomplete: no value chosen yet.** Controls: how long and how widely each optimization run searches. Still open because: set from the test run. Archived candidate: none. The justification is written when the value is chosen.
- Source (if any): docs/plan/2_optimization.md §5.2, §6, §10; task in docs/TASKS.md: Part 2 sub-task: annealing settings
- Used by: none until completed (no model code may use it); planned for models/resort
- Added by / date: Claude (Evan's objective-model session) 2026-12-10, at Evan's request
- Moved: from docs/ASSUMPTIONS.md to this document on 2026-12-12 at Evan's request (text unchanged). The number stays A56; ASSUMPTIONS.md keeps a stub.

#### A57. [INCOMPLETE] The number of starting maps per weighting.
- Justification: **Incomplete: no value chosen yet.** Controls: how many independent runs each weighting gets. Still open because: set from the test run's runtime. Archived candidate: none. The justification is written when the value is chosen.
- Source (if any): docs/plan/2_optimization.md §6.6, §10; task in docs/TASKS.md: Part 2 sub-task: starting maps
- Used by: none until completed (no model code may use it); planned for models/resort
- Added by / date: Claude (Evan's objective-model session) 2026-12-10, at Evan's request
- Moved: from docs/ASSUMPTIONS.md to this document on 2026-12-12 at Evan's request (text unchanged). The number stays A57; ASSUMPTIONS.md keeps a stub.

#### A58. [INCOMPLETE] The move settings: nudge distance and how it shrinks with temperature; $k$ and so $p_{\text{trail}}$.
- Justification: **Incomplete: no value chosen yet.** Controls: how the search changes a map at each step. Still open because: $k$ is computed from the starting maps; the nudge distance is left open. Archived candidate: none. The justification is written when the value is chosen.
- Source (if any): docs/plan/2_optimization.md §3.2, §10; task in docs/TASKS.md: Part 2 sub-task: move settings
- Used by: none until completed (no model code may use it); planned for models/resort
- Added by / date: Claude (Evan's objective-model session) 2026-12-10, at Evan's request
- Moved: from docs/ASSUMPTIONS.md to this document on 2026-12-12 at Evan's request (text unchanged). The number stays A58; ASSUMPTIONS.md keeps a stub.

#### A59. [INCOMPLETE] The hill-climb step sizes.
- Justification: **Incomplete: no value chosen yet.** Controls: the fine-tuning after annealing. Still open because: the plan leaves it open. Archived candidate: none. The justification is written when the value is chosen.
- Source (if any): docs/plan/2_optimization.md §7, §10; task in docs/TASKS.md: Part 2 sub-task: hill-climb
- Used by: none until completed (no model code may use it); planned for models/resort
- Added by / date: Claude (Evan's objective-model session) 2026-12-10, at Evan's request
- Moved: from docs/ASSUMPTIONS.md to this document on 2026-12-12 at Evan's request (text unchanged). The number stays A59; ASSUMPTIONS.md keeps a stub.

## References (APA 7th edition)

Outside sources used by the settings in Section 10.1, in APA 7th edition. **None yet:** all five settings are incomplete and cite no outside source. Add an APA entry here, with the setting's number in brackets, when a value is justified from a source.
