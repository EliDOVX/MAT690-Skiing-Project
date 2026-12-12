## 5. Optimization

This section explains how the model finds a map with a high quality score $J$ that passes every rule. Variables are listed in Table 5.3.

### 5.1 Overview

1. **Place the platforms, terminals and lifts** by hand (Section 5.2).
2. **Draw the fixed trails:** the Olympic courses and one return trail for each lift (Section 5.4).
3. **Build one starting map** that has at least 160 km of trails (Section 5.5).
4. **For each of 20 weightings** (Section 4.5), improve the starting map with simulated annealing (Sections 5.6 and 5.7), then finish and check it (Section 5.8). Each weighting gives one final map.
5. **Combine** the final maps into one by taking the medoid (Section 5.9).

Every trail in every step is drawn the same way (Section 5.3).

### 5.2 Platforms, terminals and lifts

- The layout is placed by hand and is the same in every run: 8 platforms, 7 terminals (the base and 6 lift bottoms) and 14 lifts, in a chain of valleys running south from the base (Appendix E). The highest platform is high enough for an Olympic downhill. Trails are drawn only on the main part of the property, north of a fixed east–west line; south of it the property narrows and holds no route the lifts can serve.
- Each lift is a straight line from a terminal to a platform, as a chairlift's cable is (Loveland Ski Area, 2013; Wolf Creek Ski Area, 2012). Lifts don't cross each other, but trails may pass under them: four of the seven master plans name runs after the lift line they follow (Aspen Skiing Company, 2018; Eldora Mountain Resort, 2011; Mount Sunapee Resort, 2020; Wolf Creek Ski Area, 2012).
- A **transfer lift** has no trail from its platform back down to its own bottom; it carries skiers from one valley to the next, so every valley can be reached on green or blue ground. In the final map, 4 of the 14 lifts are transfer lifts.
- **Why by hand:** it reduces the number of variables the algorithm changes, and fixed start and end points make the maps from different runs comparable, which the medoid step needs (Section 5.9).

### 5.3 How a trail is drawn

- **Grid:** the ground is the 30 m grid of Section 3, using only grid points at least 35 m (half the widest corridor) inside the property, so every corridor stays inside it. Each grid point is connected to its 16 nearest grid points that lie downhill at a grade between $6\%$ and $80\%$ (rule 5). A trail is a chain of these connections (Section 1.1).
- **Cost of a connection:** a trail is drawn for one target color. Each connection costs
  $$\text{cost} = d\,(1 + K\,\Delta g)$$
    - $d$ is the connection's horizontal length (Section 1.2) and $K = 100$.
    - $\Delta g$ is how far the connection's grade lies outside the target color's band, after narrowing the band by $0.02$ on each side. Inside the narrowed band, $\Delta g = 0$.
- **Cheapest route:** the trail is the chain of connections with the smallest total cost. To find it, Dijkstra's algorithm (Dijkstra, 1959) works outward from the start. It keeps, for every grid point, the cheapest cost found so far to reach it. At each step it takes the not-yet-settled point with the lowest cost, which no other route can now beat because every connection costs more than zero, marks it settled, and checks whether going through it is cheaper for each point it connects to. When every reachable point is settled, the cheapest route to any of them is traced back from the end, one remembered step at a time.
- So a trail follows its color's grade where it can, and on ground that is too steep it crosses the slope or makes switchbacks, using $g = S\cos\theta$ (Section 3.1).
- **Why these values:** $K = 100$ gave a higher quality score than $K = 10$ on two test runs (0.83 against 0.66). The narrowing keeps grades away from the edge of a band, where a small change would change the trail's color; its size is **unverified**.

The model's code, written by Claude (Anthropic, 2026), draws one trail in these steps:

1. **Pick a start and a color.** The start is a platform (a main slope, 70 m corridor) or a point on an existing trail (a branch, 45 m corridor), with longer trails more likely to be picked. The target color is chosen at random.
2. **Block ground.** Grid points too close to another trail's corridor (rule 4) and the 50 m zones around lift bottoms are removed, except in the zones where trails meet.
3. **Find the cheapest route** from the start to every reachable grid point, as above.
4. **Pick the end:** the terminal (base or lift bottom) that is cheapest to reach, or a point on a nearby trail chosen at random, joined by a short straight piece that still falls at $6\%$ or more.
5. **Test the trail:** measure its length, its 100 m grades, its color and its turns, and reject it if it breaks rule 1, 5, 8 or 9 or has less than 100 m outside the meeting zones.

### 5.4 Fixed trails

**Olympic courses** are drawn first and locked:

1. From each platform, draw the steepest route to a terminal (target color black, or blue if no black route passes the built-in rules).
2. For each event, take the middle of its drop range in Table 4.2 (for example, 950 m for the downhill). Of the routes whose total drop is at least that middle, use the one with the smallest drop. The course is the top part of that route, down to where its drop reaches the middle of the range.
3. Lock the whole route. The algorithm never changes it.

The middle of the range leaves a margin on both sides; the smallest route that reaches it leaves the larger routes for other events and trails; and locking the courses first stops the algorithm from moving them to make room for other trails.

**Lift returns:** each lift then gets one trail from its platform back down to its own bottom, where the terrain allows one, drawn as easy as possible (green first, then blue, then black). It may end at the lift bottom or join a trail that leads there. The algorithm can redraw these trails but not remove them, so skiers can always ride the same lift again. A lift with no such route is a transfer lift (Section 5.2).

### 5.5 The starting map

Green trails are added first, until green has its share of 160 km, then blue, then black, until the map has at least 160 km. Each trail starts only where a skier of its color can get to from the base, so it counts at its own color (Section 4.3). Adding stops after 1,000 failed attempts in a row, which reached 160 km on every test run. The same starting map is used for every weighting, so differences between weightings come from the weights and not from the start.

### 5.6 Moves and rules

At each step the algorithm makes one random change to the map, called a move. Each move is chosen with probability $\tfrac{1}{3}$.

**Table 5.1: Moves**

| Move | What it does |
|--|--------|
| Add trail | Draws a new trail for a random color: a main slope from a platform, or a branch from a point on an existing trail. It ends at a terminal or joins another trail. |
| Remove trail | Deletes a trail that has no branches leaving it, so nothing is disconnected. Olympic courses and lift returns are never removed. |
| Redraw trail | Draws a trail again between the same start and end, for a different color. |

**How the rules are enforced.** Rules 1, 3, 4, 5, 8 and 9 are built into how a trail is drawn (Section 5.3), so a map can never break them, and the Olympic courses (rule 7) are locked (Section 5.4). Rules 2 (at least 160 km) and 6 (the mix) are different: they depend on the whole map, so one trail cannot be judged alone, and removing or redrawing one trail often breaks them briefly. They are enforced with a **penalty**, which lowers the score in proportion to *how much* a rule is broken, for example the km below 160.

During optimization the model maximizes

$$F = J - \mu V$$

where $V$ is the total amount by which rules 2 and 6 are broken and $\mu$ is the penalty weight. $\mu$ **grows during the run,** from 1 to 100: early in the run, maps that break these rules slightly are allowed, so more maps are tried; by the end, breaking a rule always lowers $F$ more than it raises $J$.

**Repair moves:** while the map breaks rule 2 or 6, half of the moves aim at the broken rule. For example, if green is short, a green trail is added or redrawn where a beginner can get to; if black is over its share, a black trail is removed.

**Why a penalty:** rejecting every move that breaks rule 2 or 6 would often block the way to a better map, because the moves leading to it briefly break a rule; ignoring these rules until the end would give maps far off the mix.

### 5.7 Simulated annealing

Simulated annealing (Kirkpatrick et al., 1983), one of the methods proposed by Claude (Anthropic, 2026), is an optimization method that always accepts a move that raises the score and sometimes accepts one that lowers it. This lets it leave a local maximum, a map that no single move improves but that is not the best overall.

1. Start from the starting map (Section 5.5).
2. Make a random move (Table 5.1), and let $\Delta F$ be the change in $F$.
3. If $\Delta F \ge 0$, keep the move. If not, keep it with probability
   $$\Pr(\text{accept}) = e^{\Delta F / T}$$
4. Lower the temperature $T$ a little, raise the penalty weight $\mu$, and repeat.
5. Keep the best map seen during the run that breaks no rule.

When $T$ is high, moves that lower the score are often accepted; as $T$ falls, less often. Small decreases are accepted more often than large ones, so the algorithm tends to leave poor maps and stay at good ones.

**Table 5.2: Annealing settings** ($f$ is the fraction of the steps done so far, from 0 to 1)

| Setting | Value | Why |
|---|----|----|
| Number of steps | 30,000 | Raised the score on every test run compared with 10,000 |
| Starting temperature $T_0$ | Set so that half of the moves that lower the score are accepted at first | Starts by trying many maps, whatever the weighting |
| Temperature | $T = T_0 \times 0.001^{\,f}$ | Falls by the same factor every step, to $\tfrac{1}{1000}$ of $T_0$ at the end |
| Penalty weight | $\mu = 100^{\,f}$ | Rises by the same factor every step, from 1 to 100 |

$T_0$ is found by trying 50 moves that lower the score and taking the middle (median) decrease, $\Delta F_{\text{med}}$. Setting $e^{-\Delta F_{\text{med}}/T_0} = \tfrac{1}{2}$ gives $T_0 = \Delta F_{\text{med}} / \ln 2$. Only the number of steps was tested; the other settings are **unverified**.

**Why simulated annealing:** exact methods such as linear programming need a smooth problem, and ours is full of yes/no choices (a trail exists or not, a rule passes or not). Hill-climbing alone stops at the first local maximum, and genetic algorithms and tabu search work similarly but are less simple. **Limit:** it does not guarantee the best possible map; on six test runs with different random choices, the scores were within about 0.1 of each other.

### 5.8 Finishing each run

Annealing alone is not enough to finish a run. Because rules 2 and 6 are a penalty rather than forbidden, a run can end without its map meeting them; late in the run almost every random move is rejected, so the map stops improving slowly instead of reaching the nearest peak; and during the run each rule is tested only for the trail a move changes. So each run ends with three steps:

1. **Repair:** if the best map still breaks rule 2 or 6, make up to 5,000 repair moves, keeping each one that does not make the break larger.
2. **Hill-climb:** redraw every trail that can be redrawn, at each other color, and keep a change only if it raises $J$ *and* the map still passes every rule. This reaches the nearby maximum directly.
3. **Strict check:** rebuild the map from its trails and test every rule in Table 4.1 from scratch, on the whole map at once. A map that fails any rule is thrown out, so no error in the step-by-step testing can reach the final result.

All 20 weightings passed the strict check (Appendix B, Table B.1). One weighting takes about 100 seconds, and all 20 take about 8.5 minutes on a 4-core computer.

### 5.9 One final map: the medoid

Each weighting gives its own best map, and no weighting is more correct than another (Section 4.5). So we need one map that represents all of them.

Picking the best-scoring map would depend on which weighting scores it; averaging maps gives fractions of trails; and keeping the trails most maps share could leave them disconnected, overlapping, under 160 km or off the mix. Instead we take **the medoid**, the map with the largest total similarity to all the others (Kaufman & Rousseeuw, 1990), as the median is for numbers. It is one of the actual final maps, so it passes every rule, and it is chosen using the maps from all weightings. Figure B.1 (Appendix B) shows where the 20 maps agree. The medoid was proposed by Claude (Anthropic, 2026) and chosen by the team.

**Measuring similarity.** Each map covers a set of grid points: those inside its trail corridors. The similarity of maps $A$ and $B$ is the share of covered points they have in common (the Jaccard index; Jaccard, 1912):

$$\text{sim}(A, B) = \frac{\text{points covered by both } A \text{ and } B}{\text{points covered by } A \text{ or } B}$$

It is $1$ for identical maps and $0$ for maps that don't touch. The medoid is the map $A$ with the largest $\sum_{B \ne A} \text{sim}(A, B)$.

**Table 5.3: Variables in Section 5**

| Variable | Meaning | Unit |
|---|--------|--|
| $d$ | Horizontal length of one connection between grid points | m |
| $K$ | How strongly the cost punishes grades outside the band, 100 | none |
| $\Delta g$ | How far a connection's grade lies outside the narrowed band | none |
| $g$, $S$, $\theta$ | Trail grade, ground steepness, angle from straight downhill | %, %, degrees |
| $J$ | Total quality score (Section 4.5) | none |
| $V$ | Total amount by which rules 2 and 6 are broken | none |
| $\mu$ | Penalty weight, which grows from 1 to 100 during the run | none |
| $F$ | Score used during optimization, $J - \mu V$ | none |
| $\Delta F$ | Change in $F$ from one move | none |
| $T$, $T_0$ | Temperature, and its starting value: controls how often moves that lower the score are accepted | none |
| $\Pr(\text{accept})$ | Probability of accepting a move that lowers the score | none |
| $f$ | Fraction of the annealing steps done so far (0 to 1) | none |
| $\Delta F_{\text{med}}$ | Middle decrease in $F$ among 50 trial moves | none |
| $A$, $B$ | Two final maps | — |
| $\text{sim}(A, B)$ | Similarity of maps $A$ and $B$ (0 to 1) | none |
