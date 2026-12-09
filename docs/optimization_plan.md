# Optimization plan

Agreed by the team on 2026-12-09, in a discussion with the setup session. This file records the plan for **how a ski map is built and optimized**. It is the reference for any agent implementing or changing the Part I model.

**Status:**
- **Decided:** Sections 2 to 9, the structure of the optimization.
- **Not decided:** Section 1, the exact objective variables, which the team is still discussing. Nothing in Section 1 should be implemented as final until it's recorded as decided in `docs/DECISIONS.md`.

The recorded decision is in [`docs/DECISIONS.md`](DECISIONS.md). Assumptions this plan needs are listed in Section 11. They aren't in `docs/ASSUMPTIONS.md` yet, because the numbers haven't been chosen.

---

## 1. Objective function (under discussion, not decided)

### 1.1 Structure (decided)

The objective separates two kinds of conditions:

- **Pass/fail conditions** that a map must meet to be a valid ski area.
- **Quality terms** that rank valid maps.

**Quality is measured as variety.** Quality is subjective and hard to define, so the team's position is that more variety is better, because a more varied resort appeals to more kinds of skiers.

### 1.2 The team's preliminary variable list

Pass/fail:
- Meets the Olympic standard
- Total trail length over 160 km
- Within the bounds of the property

Quality terms from the problem:
- Standard deviation from the 20 % green, 40 % blue, 40 % black distribution
- Standard deviation of trail lengths

Additional quality terms:
- Standard deviation of trail widths
- Standard deviation of trail tortuosity (how winding a trail is)
- Standard deviation of steepness
- Standard deviation of elevation drop

### 1.3 Review comments (from the setup session; to be discussed, not decided)

**Pass/fail conditions:**
- **Property bounds:** use the boundary traced from the provided topo map (`data/bounded_area_outline.csv`). The two existing models use different outlines that overlap by only about 70 % (see `docs/TASKS.md`). Settle this first.
- **160 km:** a stated requirement.
- **Olympic standard:** the problem says the resort could *potentially* host the Olympics, so making it pass/fail is the team's interpretation, and the paper should say so. If kept, define it narrowly so it can be checked: separate black trails whose vertical drops fall in each alpine event's required range from the International Ski Federation (FIS) competition rules. The property's 4,750 ft drop should make this easy to meet.
- **Missing pass/fail conditions:**
  - **Connectivity:** every trail starts where skiers can get to it and ends at a lift bottom, the base, or another trail. Otherwise disconnected lines count as a resort. This is now handled by how maps are built (Section 3).
  - **No overlap**, or a minimum distance between trails. Otherwise 160 km can be met with near-duplicate trails side by side.
  - **Every trail is skiable and correctly rated:** grade at least about 6 % (or skiers must pole), no cliff-steep ground, and the rating comes from the trail's steepest section, as the problem says.
  - **Beginner access** (optional): every trail can be reached from the base without skiing anything harder than it. Part IV found beginners can reach only 6 of 41 km of green in the existing design.
- **20/40/40 tolerance:** "approximately" suggests a pass/fail tolerance as well (for example, each share within 10 percentage points), with the quality term preferring closer matches.

**Quality terms from the problem:**
- **20/40/40 term:** this is a distance from the target, not a standard deviation. For example, half the sum of the absolute differences in share. Lower is better, while the variety terms are higher-is-better, so the signs need care.
- **Trail-length term:** standard deviation is the wrong measure.
  - It's largest when trails are split between very short and very long, with nothing in between. That's an odd reading of "main slopes of varying lengths."
  - It grows whenever trails get longer, even if lengths aren't more varied.
  - Dividing by the mean (coefficient of variation) fixes the second problem. A measure of how evenly lengths spread across length bins fixes both.
- **Missing: "plenty of trails."** The problem lists it, and nothing in the list covers it. Either a minimum trail count justified from the comparison resorts, or trail count as a quality term. With the no-overlap rule, it can't be gamed with duplicate trails.

**The four additional terms:** the recommendation is to drop all four.
- **Width:** width is chosen, not set by terrain, so nothing in the model limits it. An optimizer would pick extreme widths to maximize spread. The trail-design model's optimizer already showed a version of this: it made most trails 20 m wide to fit more trails in. Width also changes a trail's difficulty rating, according to the problem's note.
- **Tortuosity:** winding mostly comes from switchbacking to keep easy trails easy on steep ground. Rewarding variety in it rewards pointlessly winding trails. It's also awkward to define.
- **Steepness:** ratings come from steepness, so this mostly repeats the 20/40/40 term. Maximizing it pushes greens flatter and blacks steeper, which works against the target mix.
- **Elevation drop:** roughly length times grade, so it adds little beyond the length and mix terms.
- **Part II ranking:** none of the four can be computed for real resorts. The comparison spreadsheet gives only km by difficulty, acreage, lifts and elevations. If the objective is also used to rank the design against existing resorts, every term has to be computable for them.

**Number of terms:**
- Seven quality terms is too many. With that many, most of the result depends on how they're weighted, and the terms overlap and can't all be justified from the problem.
- Two or three quality terms keeps the weighting explainable and testable.
- Too few pass/fail conditions.

Suggested list:

| Type | Item |
|---|---|
| Pass/fail | Inside the traced boundary |
| Pass/fail | At least 160 km |
| Pass/fail | Connected to lifts and base |
| Pass/fail | No overlapping trails |
| Pass/fail | Every trail skiable and rated by its steepest section |
| Pass/fail | Mix within a tolerance of 20/40/40 |
| Pass/fail (team's call) | Olympic drop windows; beginner access |
| Quality | Closeness to 20/40/40 |
| Quality | Evenness of trail lengths |
| Quality | Number of trails |

**State this in the paper:** this objective doesn't reward vertical drop, snow, or km beyond 160. That fits the simplicity rule, but the paper should say it's a deliberate choice.

---

## 2. Overall pipeline (decided)

1. Choose **platforms, base and lifts** by hand, using a stated rule (Section 3).
2. Choose the **Olympic courses** automatically from the platforms and lock them in (Section 5).
3. For each sampled weighting of the quality terms, run **simulated annealing**, then **repair**, then a **hill-climb**, then a **strict pass/fail check** (Sections 6 to 8). Each weighting gives one final map.
4. Combine the valid final maps by taking the **medoid** (Section 9).

---

## 3. Fixed start and end points, lifts, and trail structure (decided)

### 3.1 Platforms and base

- A small number of **platforms** (lift tops) are placed **by hand**. All main slopes start at a platform.
- **End points** (the base area and lift bottoms) are also fixed by hand.
- The choice is a judgement call, so it's an assumption:
  - State the rule used to place platforms, for example summits or ridge points reachable by a lift of reasonable length.
  - At least one platform must be high enough for an Olympic downhill course (Section 5). This is the one place where the Olympic requirement depends on a manual choice.
  - **Sensitivity check:** run the whole optimization with a second platform layout and show how much the results change.
- Fixed platforms also make the maps from different runs more alike, which makes the medoid comparison more meaningful (Section 9).

### 3.2 Lifts

- Each lift is a **straight line** from a lift bottom (or the base) to a platform. Lifts are placed by hand and **not optimized**. This takes lift design out of the optimization entirely.
- There must be room for lifts to carry skiers from the end points back up to the start points.
- **Trails may cross under lift lines.** Real resorts routinely have runs under chairlifts, because the cable is high above the ground. What occupies ground is the stations and the towers. The assumption needs justifying; any real resort trail map showing runs under lifts is enough.
- **Keep-out zone:** trails stay out of a small zone around each lift's bottom station, except for the trails meant to end there. This is the only lift rule the optimization has to handle, and the no-overlap penalty can cover it (Section 6.2).
- **Lifts don't cross each other.** Checked once, by hand, when the lifts are placed.

### 3.3 Trails

- **Main slopes** start at a platform and end at the base or a lift bottom.
- **Branch trails** start at a point on an existing trail and end lower down, on another trail or at the base. This keeps the network connected automatically, matches how real resorts work, and is the easiest way to get "plenty of trails" without crowding the platforms.
- **Open question (beginner access):** a green branch off a black main slope can't be reached by beginners. Either require a branch to be no easier than the trail it leaves, or accept it and say so in the paper. Related: Evan's open question in `docs/TASKS.md` about rating trails by the hardest section on the easiest route from the base.

---

## 4. How a trail is represented (decided)

- A trail is a chain of **guide points** joined by straight segments.
- Each segment is **sampled on the elevation grid every 15 m or so**, and grades are measured along those samples. A straight segment can cross a gully, so the grade between its endpoints isn't enough.
- **Search moves:** move one guide point slightly, add a guide point, or remove one.
- This matches Evan's proposal in `docs/LOG.md` (2026-12-08): trails as guide-point lines, with trail width as a buffered corridor.

---

## 5. Olympic courses: chosen automatically, then locked (decided)

Keeping the Olympic standard as a hard requirement throughout a local search would make the search get stuck: good layouts can often only be reached by temporarily breaking a course. Instead, the Olympic courses are chosen in a separate first stage. Splitting a problem into stages like this is normal practice.

1. From each platform, trace the steepest route down the mountain (the fall line) to the base or a lift bottom.
2. Measure each route's vertical drop and grade.
3. For each alpine event, pick the route that best fits the event's required drop range from the FIS rules.
4. Lock those routes. The optimization adds the other trails around them and never changes them.

This stage is automatic, reproducible, and can be explained in one sentence. The alternative, an Olympic penalty during the annealing, needs less code but was rejected: the search could bend the Olympic course to make room for other trails.

---

## 6. Handling the constraints (decided)

### 6.1 General approach

Each constraint is handled according to its type, not all the same way:

| Constraint | Handled by | How |
|---|---|---|
| Inside the boundary | How maps are built | Guide points can only be placed inside the boundary. |
| Trails start and end at allowed points (connectivity) | How maps are built | Section 3. |
| Skiable grade | How maps are built, or a penalty | Segments that are too steep or too flat are not allowed or are penalized. These rules are local, so one small move rarely breaks them. |
| No overlap (including lift keep-out zones) | Penalty | A penalty proportional to the amount of overlap. A move can create a little overlap temporarily, and the search removes it later. |
| At least 160 km; mix near 20/40/40 | Penalty | A penalty on the *amount* of violation (for example, km below 160), not a flat fail. Then 158 km is nearly as good as 160 and the search can move between them. The strict pass/fail check happens only on the final map (Section 8). |
| Olympic | Chosen first, then locked | Section 5. |

The four general ways to handle a constraint, for reference:
1. **Rejection:** discard any move that breaks a constraint. Simple, but the search gets stuck. This was the original concern.
2. **Building it in:** represent maps so the violation can't happen.
3. **Penalty:** subtract (weight × amount of violation) from the score.
4. **Repair:** after a move, or at the end, run a quick fix-up step.

**Principle:** anything that can be built into how maps are represented needs neither a penalty nor a repair. The fewer constraints left to penalties, the smoother the search.

### 6.2 Penalties grow during the run

- During annealing, the penalty weights **increase as the temperature falls**. Early on the search can cut corners to explore. By the end, breaking a rule costs more than it gains, so the run ends at or near a valid map.
- The schedule doesn't have to be tied exactly to temperature; doubling the penalty every so many steps also works.
- **Scale every quality term to 0–1**, so it's clear how large the final penalty must be to outweigh them.

### 6.3 Why not repair only at the end

The search would build maps that depend on breaking the rules, for example overlapping trails that add km. A final repair would then have to delete or cut trails, which can lose a lot of score or break another requirement: deleting a trail could drop the total below 160 km. The result would be a map that was never optimized as a valid map.

### 6.4 Why not penalties only

Even with a large final penalty, small violations often remain, such as a few grid cells of overlap. Hence the repair step (Section 8).

---

## 7. Simulated annealing (decided)

### 7.1 The method

To maximize a score:

```
start from an initial map; T = T_start
repeat for a fixed number of steps:
    make a small random move (Section 4)
    Δ = new score − old score
    if Δ > 0: accept the move
    else:     accept it with probability e^(Δ / T)
    T = T × (cooling factor, e.g. 0.999)
    raise the penalty weights on schedule (Section 6.2)
keep the best map seen during the run
```

- **T (temperature):** when high, worse moves are often accepted and the search explores. As it falls, fewer are accepted, and near zero it becomes plain hill-climbing.
- **Starting temperature:** set it so that roughly half of worse moves are accepted at the start.
- **Keep the best map seen**, not the last one, so wandering away from a good map late in the run costs nothing.
- **Restarts:** running from several random starting maps is common.

### 7.2 Why it escapes poor optima and stays at good ones

- Accepting a worse move with probability $e^{\Delta/T}$ means small drops are often accepted and large drops rarely.
- To leave a low peak, the search only needs to go a little downhill before finding a way up elsewhere. That's likely.
- To leave a high peak, it must go far downhill, because everything near it scores lower. That's unlikely.
- So at any temperature, the search leaves poor peaks more easily than good ones.
- More precisely: run at a fixed temperature for long enough, the share of time the search spends at each map is proportional to $e^{\text{score}/T}$. As T falls, the highest-scoring maps become exponentially more likely. Cooling slowly lets the search find the good region while hot, then settle into it.

### 7.3 Limits

- Annealing finds the global best only with extremely slow cooling, which isn't practical. It's a heuristic, not a guarantee.
- **Two ways it fails:**
  - Cooling too fast, so the search freezes wherever it is.
  - A best peak that is narrow and surrounded by poor maps, so the search rarely wanders onto it.
- **The move set matters as much as the temperature.** Moves must be small enough that the score changes gradually, yet able to reach any map from any other. Moving, adding and removing guide points covers this.

### 7.4 Speed

There is one run per sampled weighting, each with thousands of steps, so the score must be fast to compute. **When a move changes one trail, recompute only that trail's contributions**, not the whole map.

### 7.5 Why annealing and not an exact method

Exact methods, such as linear or integer programming, or calculus with Lagrange multipliers, need tidy problem structure: linear, or smooth. This problem is full of yes/no choices and kinks, so methods like annealing are the usual tool. Genetic algorithms and tabu search are similar alternatives; annealing is the simplest.

---

## 8. Ending each run: repair, hill-climb, strict check (decided)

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

## 9. Combining the runs: the medoid (decided)

### 9.1 Why not the mean or the mode

- **Mean:** averaging maps gives fractions of trails, which isn't a map.
- **Mode (majority vote):** including each trail that appears in more than half of the maps doesn't give a valid map in general. The result can be disconnected, overlapping, under 160 km, or off the target mix.
- **Ill-defined:** with freely moving guide points, two runs never produce exactly the same trail, so "how often a trail appears" isn't defined.

### 9.2 The medoid

- The medoid is the actual final map that is most similar to all the others: the typical map, the way a median is a typical value.
- It is a real map, so it meets every requirement automatically.
- It is chosen only among the valid maps (Section 8).
- This keeps the team's preference for combining maps rather than scores, without producing an invalid map.

### 9.3 Measuring similarity

- **Footprints on a grid:** give each trail a width. Every grid cell within half that width of the trail's center line counts as covered. In code, sample points every few meters along each segment and mark the cells within the half-width. A geometry library such as `shapely` can do the same with buffered lines.
- **Similarity of two maps (Jaccard index):** (cells covered in both) ÷ (cells covered in either). It's 1 for identical maps and 0 for maps that don't touch.
- **Medoid:** the map with the highest total similarity to all the others.
- **The same grid gives the overlap penalty** (Section 6): count cells covered by more than one trail. One piece of code serves both purposes.

### 9.4 For the paper

A heat map of how often each grid cell is covered across all valid runs. It shows where the runs agree, which is the intuition behind averaging maps.

---

## 10. Checks to report in the paper

- **Several random starts per weighting:** if the final scores come out close, the search is probably finding the best region and not a lucky peak.
- **A plot of score against step** for a typical annealing run.
- **Comparison with plain hill-climbing** (no annealing), to show annealing helps.
- **How much the final hill-climb improves each map:**
  - small gains mean the annealing was already finishing near a peak;
  - large gains mean it cools too fast or stops too early, and should be lengthened.
- **Number of runs discarded** by the strict check.
- **A second platform layout** (Section 3.1).

## 11. Assumptions this plan needs (to be numbered in docs/ASSUMPTIONS.md once values are chosen)

Each needs a justification that meets the standard in `CLAUDE.md`, or an **unverified** label and a sensitivity check.

- The rule for placing platforms, the base and lift bottoms, and the platforms chosen.
- Lifts are straight lines; trails can cross under them; size of the keep-out zone around bottom stations.
- Trail width used for footprints and overlap.
- Grid resolution, and the sampling distance along segments (about 15 m).
- Minimum and maximum skiable grade.
- Tolerance for the 20/40/40 mix.
- FIS vertical-drop range for each Olympic event, with the source.
- Annealing settings: starting temperature, cooling factor, number of steps, number of restarts; penalty schedule.
- Hill-climb step sizes.
- How weightings are sampled.
- The branch-trail difficulty rule (Section 3.3).

## 12. Relation to the existing models

Neither existing model follows this plan yet:
- `models/objective_weights/` places lifts by optimization and combines runs by minimax regret.
- `models/trail_design/` uses annealing, but it adds, removes and swaps trails from a fixed set of pre-drawn candidates instead of moving guide points. It has no lifts, and its trails aren't connected.

Parts that may be reusable:
- The traced boundary and elevation pipeline from `models/trail_design/`.
- The trail-rating code from either model.
- The annealing loop in `models/trail_design/src/search.py`.
