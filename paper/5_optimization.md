## 5. Optimization

This section explains how the model finds a map with a high quality score $J$ that passes every rule in Section 4. Variables are listed in Table 5.4 at the end of the section.

### 5.1 Overview

1. **Place the platforms, terminals and lifts** by hand (Section 5.2).
2. **Draw the fixed trails:** the Olympic courses and one return trail for each lift (Section 5.4).
3. **Build one starting map** that has at least 160 km of trails (Section 5.5).
4. **For each of 20 weightings** (Section 4.5), improve the starting map with simulated annealing (Sections 5.6 and 5.7), then finish and check it (Section 5.8). Each weighting gives one final map.
5. **Combine** the final maps into one by taking the medoid (Section 5.9).

Every trail in every step is drawn the same way (Section 5.3).

### 5.2 Platforms, terminals and lifts

- The layout is placed by hand and is the same in every run: 8 platforms, 7 terminals (the base and 6 lift bottoms) and 14 lifts, in a chain of valleys running south from the base (positions and lift sizes in Appendix G). The highest platform is high enough for an Olympic downhill.
- Trails are drawn only on the main part of the property north of a fixed east–west line. South of it, the property narrows and holds no route the lifts can serve.
- Each lift is a straight line from a terminal to a platform. A chairlift's cable runs straight between its two stations, and master plans list each lift as one straight span (Loveland Ski Area, 2013; Wolf Creek Ski Area, 2012).
- Lifts don't cross each other. Trails may pass under a lift, because only the stations and towers take up ground; four of the seven master plans have runs named for the lift line they follow (Appendix A).
- A lift may be a **transfer lift**, with no trail from its platform back down to its own bottom. Transfer lifts carry skiers from one valley to the next, so every valley can be reached on green or blue ground. In the final map, 4 of the 14 lifts are transfer lifts.
- **Why by hand:** it reduces the number of variables the algorithm changes, and fixed start and end points make the maps from different runs comparable, which the medoid step needs (Section 5.9). Before a run, the model checks the layout: which colors of route the terrain allows from each platform to each terminal, and how hard the easiest way from the base to each of them is.

### 5.3 How a trail is drawn

- **Grid:** the ground is the 30 m grid of Section 3. Each grid point is connected to its 16 nearest grid points that lie downhill at a grade between $6\%$ and $80\%$ (rule 5). A trail is a chain of these connections (Section 1.1).
- **Shortest path:** a trail is drawn for one target color, between a given start and end, with Dijkstra's shortest-path algorithm (Dijkstra, 1959). It finds the chain of connections with the smallest total cost, where each connection costs
  $$\text{cost} = d\,(1 + K\,\Delta g)$$
    - $d$ is the connection's horizontal length (Section 1.2) and $K = 100$.
    - $\Delta g$ is how far the connection's grade lies outside the target color's band, after narrowing the band by $0.02$ on each side. Inside the narrowed band, $\Delta g = 0$.
- So a trail follows its color's grade where it can, and on ground that is too steep it crosses the slope or makes switchbacks, using $g = S\cos\theta$ (Section 3.1).
- **Why these values:** $K = 100$ gave a higher quality score than $K = 10$ on two test runs (0.83 against 0.66). The narrowing keeps grades away from the edge of a band, where a small change would change the trail's color; its size, $0.02$, was not tested against other values (**unverified**).
- **Blocked ground:** a trail may not pass grid points used by other trails' corridors (rule 4) or within 50 m of a lift bottom, except in the zones where trails meet.
- **Built-in rules:** each new trail is tested against rules 1, 5, 9 and 10 (inside the property, skiable grade, minimum length, turn sharpness) and rejected if it breaks any of them.

### 5.4 Fixed trails

**Olympic courses** are drawn first and locked:

1. From each platform, draw the steepest route to a terminal (target color black, or blue if no black route passes the built-in rules).
2. For each event, take the middle of its drop range in Table 4.2 (for example, 950 m for the downhill). Of the routes whose total drop is at least that middle, use the one with the smallest drop. The course is the top part of that route, down to where its drop reaches the middle of the range.
3. Lock the whole route. The algorithm never changes it.

- **Why the middle of the range:** it leaves a margin on both sides, so a small change in the measured drop can't push a course out of range.
- **Why the smallest route that reaches it:** it uses the least of the mountain, leaving the larger routes for other events and trails.
- **Why first:** if the courses were only a penalty, the algorithm could change a course's route to make room for other trails.

**Lift returns:** each lift then gets one trail from its platform back down to its own bottom, where the terrain allows one, drawn as easy as possible (green first, then blue, then black). It may end at the lift bottom or join a trail that leads there. The algorithm can redraw these trails but not remove them, so skiers can always ride the same lift again. A lift with no such route is a transfer lift (Section 5.2).

### 5.5 The starting map

- Green trails are added first, until green has its share of 160 km. Then blue, then black, until the map has at least 160 km.
- Each trail starts only where a skier of its color can get to from the base, so it counts at its own color (Section 4.3).
- Adding stops after 1,000 failed attempts in a row. With this value, the starting map reached 160 km on every test run.
- The same starting map is used for every weighting, so differences between weightings come from the weights and not from the start.

### 5.6 Moves and rules

At each step the algorithm makes one random change to the map, called a move. Each move is chosen with probability $\tfrac{1}{3}$.

**Table 5.1: Moves**

| Move | What it does |
|---|---|
| Add trail | Draws a new trail for a random color: a main slope from a platform, or a branch from a point on an existing trail. It ends at a terminal or joins another trail. |
| Remove trail | Deletes a trail that has no branches leaving it, so nothing is disconnected. Olympic courses and lift returns are never removed. |
| Redraw trail | Draws a trail again between the same start and end, for a different color. |

**Table 5.2: How each rule is enforced during optimization**

| Rules (Table 4.1) | How | Why |
|---|---|---|
| 1 inside the property, 3 connected, 4 no overlap, 5 skiable grade, 9 minimum length, 10 turn sharpness | **Built in:** a trail that would break them is never drawn | Simplest: no rule break is possible |
| 2 at least 160 km, 7 mix | **Penalty:** the score is lowered in proportion to *how much* the rule is broken (for example, km below 160) | One trail can't be judged alone: these depend on the whole map, and removing a trail often breaks them briefly |
| 8 Olympic courses | **Locked** (Section 5.4) | — |
| 6 color | Computed for every trail | — |

During optimization the model maximizes

$$F = J - \mu V$$

where $V$ is the total amount by which rules 2 and 7 are broken and $\mu$ is the penalty weight. $\mu$ **grows during the run,** from 1 to 100: early in the run, maps that break these rules slightly are allowed, so more maps are tried; by the end, breaking a rule always lowers $F$ more than it raises $J$.

**Repair moves:** while the map breaks rule 2 or 7, half of the moves aim at the broken rule. For example, if green is short, a green trail is added or redrawn where a beginner can get to; if black is over its share, a black trail is removed.

**Why not other ways:**
- **Reject every move that breaks rule 2 or 7:** the algorithm often cannot reach a better map, because the moves leading to it briefly break a rule.
- **Ignore these rules and fix the map at the end:** the algorithm would produce maps far off the mix, and fixing them at the end would lose much of the score.

### 5.7 Simulated annealing

Simulated annealing (Kirkpatrick et al., 1983) is an optimization method that always accepts a move that raises the score and sometimes accepts one that lowers it. This lets it leave a local maximum, a map that no single move improves but that is not the best overall.

1. Start from the starting map (Section 5.5).
2. Make a random move (Table 5.1), and let $\Delta F$ be the change in $F$.
3. If $\Delta F \ge 0$, keep the move. If not, keep it with probability
   $$\Pr(\text{accept}) = e^{\Delta F / T}$$
4. Lower the temperature $T$ a little, raise the penalty weight $\mu$, and repeat.
5. Keep the best map seen during the run that breaks no rule.

- When $T$ is high, moves that lower the score are often accepted. As $T$ decreases, they are accepted less often, and the map changes less.
- Small decreases in score are accepted often and large decreases rarely. Leaving a low local maximum takes only small decreases, while leaving a high one takes large decreases, so the algorithm tends to leave poor maps and stay at good ones.

**Table 5.3: Annealing settings** ($f$ is the fraction of the steps done so far, from 0 to 1)

| Setting | Value | Why |
|---|---|---|
| Number of steps | 30,000 | Raised the score on every test run compared with 10,000 |
| Starting temperature $T_0$ | Set so that half of the moves that lower the score are accepted at first | Starts by trying many maps, whatever the weighting |
| Temperature | $T = T_0 \times 0.001^{\,f}$ | Falls by the same factor every step, to $\tfrac{1}{1000}$ of $T_0$ at the end |
| Penalty weight | $\mu = 100^{\,f}$ | Rises by the same factor every step, from 1 to 100 |

$T_0$ is found by trying 50 moves that lower the score and taking the middle (median) decrease, $\Delta F_{\text{med}}$. Setting $e^{-\Delta F_{\text{med}}/T_0} = \tfrac{1}{2}$ gives $T_0 = \Delta F_{\text{med}} / \ln 2$. Only the number of steps was tested; the other settings are **unverified**. Appendix F shows how the score and the rule breaking change over the 30,000 steps of the final map's run.

**Why not other methods:**
- **Exact methods** such as linear programming need a smooth problem. Ours is full of yes/no choices (a trail exists or not, a rule passes or not), so heuristic methods such as simulated annealing are standard.
- **Hill-climbing alone** (accepting only moves that raise the score) stops at the first local maximum.
- **Genetic algorithms and tabu search** work in a similar way, but simulated annealing is the simplest.
- **Limit:** simulated annealing does not guarantee the best possible map, and with one starting map we cannot check how much a result depends on chance. On six test runs with different random choices, the scores were within about 0.1 of each other.

### 5.8 Finishing each run

1. **Repair:** if the best map still breaks rule 2 or 7, make up to 5,000 repair moves, keeping each one that does not make the break larger.
2. **Hill-climb:** redraw every trail that can be redrawn, at each other color, and keep a change only if it raises $J$ *and* the map still passes every rule. Late in simulated annealing almost every random move is rejected, so this step reaches the nearby maximum faster.
3. **Strict check:** rebuild the map from its trails and test every rule in Table 4.1 from scratch. A map that fails any rule is thrown out.

All 20 weightings passed the strict check (Appendix C, Table C.1). One weighting takes about 100 seconds, and all 20 take about 8.5 minutes on a 4-core computer.

### 5.9 One final map: the medoid

Each weighting gives its own best map, and no weighting is more correct than another (Section 4.5). So we need one map that represents all of them.

**Why not other ways to combine them:**
- **Best score:** the "best" map depends on which weighting we score it with, which is exactly what we don't know.
- **Average map:** averaging maps gives fractions of trails, which is not a map.
- **Majority vote** (keep trails that appear in most maps): two runs never draw exactly the same trail, and the trails that remain could be disconnected, overlapping, under 160 km or off the mix.

**The medoid** is the map with the largest total similarity to all the other maps (Kaufman & Rousseeuw, 1990). It plays the role that the median plays for numbers. Figure C.1 (Appendix C) shows where the 20 maps agree.

- It is one of the actual final maps, and only maps that passed the strict check are candidates, so it passes every rule.
- It does not depend on one particular weighting, because it is chosen using the maps from all of them.

**Measuring similarity.** Each map covers a set of grid points: those inside its trail corridors. The similarity of maps $A$ and $B$ is the share of covered points they have in common (the Jaccard index; Jaccard, 1912):

$$\text{sim}(A, B) = \frac{\text{points covered by both } A \text{ and } B}{\text{points covered by } A \text{ or } B}$$

It is $1$ for identical maps and $0$ for maps that don't touch. The medoid is the map $A$ with the largest total similarity to the other maps:

$$\text{medoid} = \text{the map } A \text{ with the largest } \sum_{B \ne A} \text{sim}(A, B)$$

The same grid of covered points also tests overlap for rule 4, so one calculation serves both.

**Table 5.4: Variables in Section 5**

| Variable | Meaning | Unit |
|---|---|---|
| $d$ | Horizontal length of one connection between grid points | m |
| $K$ | How strongly the cost punishes grades outside the band, 100 | none |
| $\Delta g$ | How far a connection's grade lies outside the narrowed band | none |
| $g$, $S$, $\theta$ | Trail grade, ground steepness, angle from straight downhill | %, %, degrees |
| $J$ | Total quality score (Section 4.5) | none |
| $V$ | Total amount by which rules 2 and 7 are broken | none |
| $\mu$ | Penalty weight, which grows from 1 to 100 during the run | none |
| $F$ | Score used during optimization, $J - \mu V$ | none |
| $\Delta F$ | Change in $F$ from one move | none |
| $T$, $T_0$ | Temperature, and its starting value: controls how often moves that lower the score are accepted | none |
| $\Pr(\text{accept})$ | Probability of accepting a move that lowers the score | none |
| $f$ | Fraction of the annealing steps done so far (0 to 1) | none |
| $\Delta F_{\text{med}}$ | Middle decrease in $F$ among 50 trial moves | none |
| $A$, $B$ | Two final maps | — |
| $\text{sim}(A, B)$ | Similarity of maps $A$ and $B$ (0 to 1) | none |
