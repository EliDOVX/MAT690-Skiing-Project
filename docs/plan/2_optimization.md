# Part 2: optimizing the objective

Part of the [modeling plan](README.md). This part builds maps, searches for the best one under each sampled weighting from [Part 1](1_objective.md), and combines the results into one final map. Status: decided (team, 2026-12-09).

---

## 1. Overall pipeline (decided)

1. Place **platforms, base and lifts** by hand, using a stated rule (Section 2).
2. Choose the **Olympic courses** automatically and lock them (Section 4).
3. For each sampled weighting, run **simulated annealing**, then **repair**, a **hill-climb** and a **strict pass/fail check** (Sections 5 to 7). Each weighting gives one final map.
4. Combine the valid final maps by taking the **medoid** (Section 8).

---

## 2. Fixed start and end points, lifts, and trails (decided)

### 2.1 Platforms and base

Full assumption: [A33](../ASSUMPTIONS.md#a33-platforms-base-and-lift-bottoms); layout still to choose (A52, deferred).

- **Platforms** (lift tops), the **base** and **lift bottoms** are placed by hand with a stated rule. Every main slope starts at a platform.
- At least one platform must be high enough for an Olympic downhill (Section 4). This is the one place where the Olympic requirement depends on a manual choice.
- Fixed points make the maps from different runs more alike, so the medoid comparison is more meaningful (Section 8).
- **Sensitivity check (if time allows):** rerun with a second platform layout.

### 2.2 Lifts

Full assumption: [A32](../ASSUMPTIONS.md#a32-lifts).

- Each lift is a **straight line** from a lift bottom (or the base) to a platform, placed by hand and **not optimized**.
- Lifts **don't cross each other** (checked once, by hand).
- Trails **may pass under lift lines**, but stay out of a **keep-out zone** around each bottom station (radius 50 m, A53), except trails meant to end there. The no-overlap penalty covers this (Section 5).

### 2.3 Trails

- **Main slopes** start at a platform and end at the base or a lift bottom (team, 2026-12-09). Q2 uses only these ([Part 1](1_objective.md), Section 4).
- **Branch trails** start on an existing trail and end lower down, on another trail or at the base.
  - This keeps the network connected automatically, matches real resorts, and gives "plenty of trails" without crowding the platforms.
  - Branches may be easier than the trail they leave. Beginner access is handled by effective colors ([A60](../ASSUMPTIONS.md#a60-beginner-access-effective-color), Evan, 2026-12-12).

---

## 3. How a trail is represented (decided)

- A trail is a chain of **guide points** joined by straight segments (Evan's proposal, `docs/LOG.md`, 2026-12-08).
- Each segment is **sampled along its length** (about every 15 m; value A54, still open), and grades are measured on those samples. Endpoint grades alone could miss a gully.
- **Turn sharpness** (A43) is built into the moves: a move that breaks it isn't allowed. The rule is local, so no penalty is needed.
- **Corridor:** each trail is a strip of width $w$ (m) centred on its center line, with $w = w_{\text{main}} = 70$ m for main slopes and $w = w_{\text{sec}} = 45$ m for branches ([A64](../ASSUMPTIONS.md#a64-width-not-modeled-corridors), A65, A66). It is a margin for the builders, not a trail width.
- **Colors are computed, never assigned.** A trail's own color comes from its steepest section (A29); its effective color adds access (A60). No move sets a color.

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

---

## 4. Olympic courses: chosen first, then locked (decided)

Full assumption: [A34](../ASSUMPTIONS.md#a34-olympics-means-alpine-courses) (alpine events only; drop ranges A55).

- **Why a separate first stage:** keeping the Olympic courses as a hard requirement inside the search would make it get stuck, since good layouts often can only be reached by temporarily breaking a course. Splitting a problem into stages is normal practice.

**Steps:**
1. From each platform, trace the fall line (steepest route) to the base or a lift bottom.
2. Measure each route's vertical drop and grade.
3. For each alpine event, pick the route that best fits the event's FIS drop range (A55).
4. Lock those routes. The optimization builds around them and never changes them.

**Rejected alternative:** an Olympic penalty during annealing. Less code, but the search could bend a course to make room for other trails.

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

---

## 7. Ending each run: repair, hill-climb, strict check (decided)

1. **Repair** small leftover violations, such as trimming a trail end that overlaps another by a few metres.
2. **Hill-climb** with **strict rejection**: accept only moves that improve the score *and* keep every requirement met. Safe now, because the map is already valid.
   - Moves are tried **systematically**: nudge each guide point a set distance in each direction, and keep any improvement.
   - When no move helps, **shrink the step** and try again (step sizes A59). **Stop** when the smallest step doesn't help. The map is then a local optimum for these moves.
   - **Why add it:** late-stage annealing is an inefficient hill-climber, since almost every random move near a peak is rejected and there is no clear stopping point. It can't reach a higher peak; that is the annealing's job.
3. **Strict pass/fail check** on every requirement. A failing map is **discarded** and left out of the medoid. Record how many fail; more than a few means the penalties are too weak or the annealing too short.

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

## 10. Values

Chosen values used by this part (full entries in the linked documents):

| Value | Chosen | Entry |
|---|---|---|
| Elevation grid | native 10.3 × 7.8 m grid of `data/elevation_10m_grid.csv`, bilinear interpolation | [A37](../ASSUMPTIONS.md#a37-elevation-data) |
| Keep-out radius at lift bottoms | 50 m (**unverified**) | [A53](1_objective.md#21-rules-for-a-valid-map) |
| Corridor widths | $w_{\text{main}} = 70$ m, $w_{\text{sec}} = 45$ m | [A65, A66](1_objective.md#21-rules-for-a-valid-map) |
| Olympic drop ranges (FIS men's) | downhill 800–1100 m, super-G 400–650 m, giant slalom 300–450 m, slalom 180–220 m | [A55](1_objective.md#21-rules-for-a-valid-map) |
| Branch-trail rule | effective colors | [A60](../ASSUMPTIONS.md#a60-beginner-access-effective-color) |

Still open: the platform and lift layout (A52, deferred), the number of weightings (A51, Part 1), and the five settings below.

### 10.1 Algorithm settings

The settings of the search. Moved here from `docs/ASSUMPTIONS.md` on 2026-12-12 (Evan); numbers unchanged. **All five are [INCOMPLETE]: no model code may use them until completed here** (tasks in [`docs/TASKS.md`](../TASKS.md)). When a value is chosen, complete the entry in place, with its justification, and log it in `docs/LOG.md`.

#### A54. [INCOMPLETE] Sampling distance along trail segments
- **Controls:** how finely grades are measured between guide points, so a segment can't hide a gully.
- **Open because:** the plan suggests about 15 m but hasn't justified it.
- **Refs:** Sections 3 and 10. **Added:** Claude, 2026-12-10, at Evan's request.

#### A56. [INCOMPLETE] Annealing settings
- **Covers:** starting temperature, cooling factor, number of steps, penalty schedule.
- **Controls:** how long and how widely each run searches.
- **Open because:** set from the test run (Section 6.6).
- **Refs:** Sections 5.2 and 6. **Added:** Claude, 2026-12-10, at Evan's request.

#### A57. [INCOMPLETE] Starting maps per weighting
- **Controls:** how many independent runs each weighting gets.
- **Open because:** set from the test run's runtime.
- **Refs:** Section 6.6. **Added:** Claude, 2026-12-10, at Evan's request.

#### A58. [INCOMPLETE] Move settings
- **Covers:** nudge distance and how it shrinks with temperature; $k$ and so $p_{\text{trail}}$.
- **Controls:** how the search changes a map at each step.
- **Open because:** $k$ is computed from the starting maps; the nudge distance is open.
- **Refs:** Section 3.2. **Added:** Claude, 2026-12-10, at Evan's request.

#### A59. [INCOMPLETE] Hill-climb step sizes
- **Controls:** the fine-tuning after annealing.
- **Open because:** the plan leaves it open.
- **Refs:** Section 7. **Added:** Claude, 2026-12-10, at Evan's request.

## References (APA 7th edition)

Outside sources for the settings in Section 10.1. **None yet:** all five are incomplete. Add an APA entry here, with the setting's number in brackets, when a value is justified from a source. Sources behind the assumptions this part relies on are listed in [`docs/ASSUMPTIONS.md`](../ASSUMPTIONS.md#references-apa-7th-edition) and [Part 1](1_objective.md#references-apa-7th-edition).
