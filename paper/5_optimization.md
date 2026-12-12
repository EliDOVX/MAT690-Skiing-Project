## 5. Optimization

This section explains how the model finds a map with a high quality score $J$ that passes every rule in Section 4.

### 5.1 Overview

1. **Place the platforms and lifts** by hand, using a stated rule (Section 5.2).
2. **Choose the Olympic courses** and lock them (Section 5.3).
3. **For each weighting** (Section 4.5), find the highest-scoring map with simulated annealing (Sections 5.4 to 5.6), then finish and check it (Section 5.7). Each weighting gives one final map.
4. **Combine** the final maps into one by taking the medoid (Section 5.8).

### 5.2 Platforms and lifts

- Platforms, the base and lift bottoms are placed by hand with a stated rule, and are the same in every run. At least one platform is high enough for an Olympic downhill. *[Layout to be added.]*
- Each lift is a straight line from a lift bottom to a platform. A chairlift's cable runs straight between its two stations, and master plans list each lift as one straight span (Loveland Ski Area, 2013; Wolf Creek Ski Area, 2012).
- Lifts don't cross each other. Trails may pass under a lift, because only the stations and towers take up ground; four of the seven master plans have runs named for the lift line they follow (Appendix A).
- **Why by hand:** it reduces the number of variables the algorithm changes, and fixed start and end points make the maps from different runs comparable, which the medoid step needs (Section 5.8).

### 5.3 Olympic courses first

1. From each platform, trace the steepest route down to the base or a lift bottom.
2. Measure each route's vertical drop.
3. For each alpine event, pick the route that best fits its range in Table 4.2.
4. Lock those routes. The algorithm never changes them.

**Why first:** if the courses were only a penalty, the algorithm could change a course's route to make room for other trails.

### 5.4 Moves

At each step the algorithm makes one small random change to the map, called a move.

**Table 5.1: Moves**

| Move | What it does |
|---|---|
| Nudge | Moves one guide point a short distance. The distance decreases over the run. |
| Insert point | Adds a guide point between two others, so a trail can bend. |
| Delete point | Removes a guide point, so a trail can straighten. |
| Add trail | Draws a new main slope from a platform, or a branch from an existing trail, aiming at the grade of a randomly chosen color. |
| Remove trail | Deletes a trail that has no branches leaving it, so nothing is disconnected. Olympic courses are never removed. |

The chance of each move is fixed before the run. Adding or removing a trail is picked about as often as moving any one of its guide points. *[Move settings to be added.]*

### 5.5 Handling the rules

**Table 5.2: How each rule is enforced during optimization**

| Rules (Table 4.1) | How | Why |
|---|---|---|
| 1 inside the property, 3 connected, 10 turn sharpness | **Built in:** a move that would break them is never made | Simplest: no rule break is possible |
| 5 skiable grade | Built in, or a penalty | A move rarely breaks it, because it is local |
| 4 no overlap, 2 at least 160 km, 7 mix | **Penalty:** the score is lowered in proportion to *how much* the rule is broken (for example, km below 160) | Building these in would block too many moves |
| 8 Olympic courses | **Locked** (Section 5.3) | — |
| 6 color, 9 minimum length | Computed for every trail | — |

During optimization the model maximizes

$$J - \mu V$$

where $V$ is the total amount by which the penalized rules are broken and $\mu$ is the penalty weight. $\mu$ **grows during the run:** early in the run, maps that break a rule slightly are allowed, so more maps are tried; by the end, breaking a rule always lowers the score more than it raises $J$.

**Why not other ways:**
- **Reject every move that breaks a rule:** simple, but the algorithm often cannot reach a better map, because the moves leading to it briefly break a rule.
- **Ignore the rules and fix the map at the end:** the algorithm would produce maps that depend on breaking rules, such as overlapping trails that add km. Fixing them at the end would cut trails and lose much of the score, or break another rule.
- **Penalties only:** even a large penalty often leaves tiny breaks, such as a few meters of overlap. So each run ends with a repair step (Section 5.7).

### 5.6 Simulated annealing

Simulated annealing (Kirkpatrick et al., 1983) is an optimization method that always accepts a move that raises the score and sometimes accepts one that lowers it. This lets it leave a local maximum, a map that no single move improves but that is not the best overall.

1. Start from a map that passes 160 km, built from the Olympic courses by adding trails.
2. Make a random move (Table 5.1), and let $\Delta J$ be the change in score.
3. If $\Delta J > 0$, keep the move. If not, keep it with probability
   $$P = e^{\Delta J / T}$$
4. Lower the "temperature" $T$ a little, raise the penalty weight $\mu$, and repeat for a fixed number of steps.
5. Keep the best valid map seen during the run.

- When $T$ is high, moves that lower the score are often accepted. As $T$ decreases, they are accepted less often, and the map changes less.
- Small decreases in score are accepted often and large decreases rarely. Leaving a low local maximum takes only small decreases, while leaving a high one takes large decreases, so the algorithm tends to leave poor maps and stay at good ones.
- Each weighting runs from several starting maps, the same ones for every weighting, so differences between weightings come from the weights and not from luck. *[Annealing settings and number of starts to be added.]*

**Why not other methods:**
- **Exact methods** such as linear programming need a smooth problem. Ours is full of yes/no choices (a trail exists or not, a rule passes or not), so heuristic methods such as simulated annealing are standard.
- **Hill-climbing** (accepting only moves that raise the score) stops at the first local maximum.
- **Genetic algorithms and tabu search** work in a similar way, but simulated annealing is the simplest.
- **Limit:** simulated annealing does not guarantee the best possible map. We check this by comparing the final scores of different starts (Section 6).

### 5.7 Finishing each run

1. **Repair** small leftover breaks, such as trimming a trail end that overlaps another by a few meters.
2. **Hill-climb:** try nudging each guide point in each direction, and keep a move only if it raises the score *and* the map still passes every rule. When nothing helps, use smaller steps, and stop when the smallest step doesn't help. Late in simulated annealing almost every random move is rejected, so this step reaches the nearby maximum faster. *[Step sizes to be added.]*
3. **Strict check:** test every rule in Table 4.1. A map that fails any rule is thrown out.

### 5.8 One final map: the medoid

Each weighting gives its own best map, and no weighting is more correct than another (Section 4.5). So we need one map that represents all of them.

**Why not other ways to combine them:**
- **Best score:** the "best" map depends on which weighting we score it with, which is exactly what we don't know.
- **Average map:** averaging maps gives fractions of trails, which is not a map.
- **Majority vote** (keep trails that appear in most maps): two runs never draw exactly the same trail, and the trails that remain could be disconnected, overlapping, under 160 km or off the mix.

**The medoid** is the map with the largest total similarity to all the other maps (Kaufman & Rousseeuw, 1990). It plays the role that the median plays for numbers.

- It is one of the actual final maps, and only maps that passed the strict check are candidates, so it passes every rule.
- It does not depend on one particular weighting, because it is chosen using the maps from all of them.

**Measuring similarity.** Each map covers a set of grid cells: those inside its trail corridors. The similarity of maps $A$ and $B$ is the share of covered cells they have in common (the Jaccard index; Jaccard, 1912):

$$\text{sim}(A, B) = \frac{\text{cells covered by both } A \text{ and } B}{\text{cells covered by } A \text{ or } B}$$

It is $1$ for identical maps and $0$ for maps that don't touch. The medoid is the map $A$ with the largest total similarity to the other maps:

$$\text{medoid} = \text{the map } A \text{ with the largest } \sum_{B \ne A} \text{sim}(A, B)$$

The same grid of covered cells also measures overlap for rule 4, so one calculation serves both.

**Table 5.3: Variables in Section 5**

| Variable | Meaning | Unit |
|---|---|---|
| $J$ | Total quality score (Section 4.5) | none |
| $V$ | Total amount by which the penalized rules are broken | none |
| $\mu$ | Penalty weight, which grows during the run | none |
| $\Delta J$ | Change in score from one move | none |
| $T$ | Temperature: controls how often moves that lower the score are accepted | none |
| $P$ | Probability of accepting a move that lowers the score | none |
| $A$, $B$ | Two final maps | — |
| $\text{sim}(A, B)$ | Similarity of maps $A$ and $B$ (0 to 1) | none |
