# Optimization plan

Agreed by the team on 2026-12-09, in a discussion with the setup session. This file records the plan for **how a ski map is built and optimized**. It is the reference for any agent implementing or changing the Part I model.

**Status:**
- **Decided:** Sections 2 to 10, the structure of the optimization and the checks.
- **Provisionally decided:** the objective in Section 1.2 (team, 2026-12-09). Build it so terms are easy to add, remove or redefine, because the correlation and drop-one checks (Section 10.2) may change the list.
- **Still open:** the items marked "open" in Section 1.2.
- **History:** Sections 1.3 and 1.4 record the team's first list and the review of it. Where they differ from Section 1.2, Section 1.2 wins.

The recorded decision is in [`docs/DECISIONS.md`](DECISIONS.md). Assumptions this plan needs are listed in Section 11. They aren't in `docs/ASSUMPTIONS.md` yet, because the numbers haven't been chosen.

---

## 1. Objective function (provisionally decided)

### 1.1 Structure (decided)

The objective separates two kinds of conditions:

- **Pass/fail conditions** that a map must meet to be a valid ski area.
- **Quality terms** that rank valid maps.

**Quality is measured as variety.** Quality is subjective and hard to define, so the team's position is that more variety is better, because a more varied resort appeals to more kinds of skiers.

### 1.2 Provisional objective (team, 2026-12-09)

#### Pass/fail conditions

How each is handled during the search is in Section 6.1. All are checked strictly on the final map (Section 8).

| Condition | Notes |
|---|---|
| Inside the property | The boundary traced from the provided topo map (`data/bounded_area_outline.csv`), once the boundary disagreement in `docs/TASKS.md` is settled. |
| At least 160 km of trail | Stated requirement. |
| Connected | Every trail starts at a platform or on another trail, and ends at the base, a lift bottom or another trail (Section 3). |
| No overlap | Includes the keep-out zones around lift bottom stations (Section 3.2). |
| Skiable grade | No section flatter than the minimum or steeper than the maximum grade (values in Section 11). |
| Rated by steepest section | Each trail's rating comes from its steepest section, using the problem's grade bands. |
| Mix near 20/40/40 | Each color's share of length within a tolerance of its target (value in Section 11). |
| Olympic courses | Chosen first and locked (Section 5). |
| **Minimum trail length** | Every trail at least a set length (the trail-design model used 400 m). Without it, a 50 m connector counts as a full trail and inflates Q3; no-overlap doesn't prevent that. It's also the lower end of Q2's length bins. |
| **Turn sharpness** | No more than a set change of direction within any stretch of set length (for example, at most X° within any 50 m). This is a minimum turning radius. It stops unrealistic zigzags, which would otherwise add length toward the 160 km and lower trail grades for free, while still allowing switchbacks, which greens need to cross steep ground. **Don't** limit only the angle between consecutive guide points: a switchback is a turn of nearly 180°, so that rule would ban switchbacks outright. |
| Beginner access | **Open:** whether every trail must be reachable from the base without skiing anything harder (Section 3.3). |

#### Quality terms

Five terms. Each is scaled to 0–1 over the range valid maps can reach, with higher better (see "Precise definitions" below). Quality is measured as variety (Section 1.1), plus one term (Q5) for the quality of individual trails.

| # | Term | What it captures | Goal it serves |
|---|---|---|---|
| Q1 | Closeness to 20/40/40: $1 - \tfrac12 \sum_k \lvert m_k - t_k \rvert$, with $m_k$ each color's share of length and $t_k$ its target | Variety across ability levels | Problem |
| Q2 | Length variety **within each color**: how evenly trails (counted, not by length) spread across length bins, for each color, then averaged. Not standard deviation (Section 1.4). | "Main slopes of varying lengths." Measured within each color so that, for example, beginners get both short and long greens. | Problem |
| Q3 | Number of trails, scaled to 0–1 | "Plenty of trails." The no-overlap condition stops near-duplicate trails from inflating it. | Problem |
| Q4 | Spread across the mountain: how evenly trail length is spread across the platforms' areas | Variety of terrain and setting (sun and shade, snow, views); less crowding. Without it, nothing stops all trails packing onto one face, as happened in the objective-weights model. | Team's variety principle |
| Q5 | **Trail consistency** (decided 2026-12-09): the share of each trail's length whose grade falls within its own color's band, averaged over trails and weighted by length. A short run-out at the bottom of each trail may be excluded (length to be set). | The quality of individual trails: a skier who picks a blue expects blue terrain. A blue that's mostly 10 % with one 35 % pitch is rated blue but doesn't ski like one. This term makes the ratings meaningful, which in turn makes the variety terms meaningful; that's why it's the one term that isn't about variety. Mostly affects blues and blacks, since the minimum-grade condition already keeps greens in their band. | Problem's grade bands; needs a trail-design source or the unverified label |

**Notes on the quality terms:**
- **Why not steepness variety within each color** (the other Q5 option): it should appear on its own, because trails take the grade the terrain gives them and Q4 spreads trails across different parts of the mountain. **Check it instead of optimizing it:** report the range of steepness within each color for the final map (Section 10.2). If it's narrow, revisit this choice.
- **Why the share-in-band measure, not average ÷ steepest grade:** most trails flatten as they reach the base or a lift bottom. That run-out is normal, but a ratio would penalize it.
- **Twistiness was dropped (team, 2026-12-09).** It was briefly Q6, measured as variety in how closely trails follow the fall line. The trail's grade $g$, the terrain's steepness $S$ (the grade straight down the fall line) and the angle $\theta$ between the trail and the fall line are related by $g = S\cos\theta$. So a trail's fall-line alignment is $\cos\theta = g/S$. Within one color the trail's grade is held inside a band, so alignment is decided almost entirely by how steep the terrain under the trail is. The term would measure the same thing as terrain steepness and location. **The paper should state this argument.** The turn-sharpness condition stays: it's about realistic trail shape, not quality.
- **Justification still needed** (repo standard): a source on trail design for Q5, or the **unverified** label with a sensitivity check. A small amount of targeted research is allowed.
- **Each term must pass four tests:**
  1. It measures something the others don't (Section 10.2).
  2. Something limits it, so the optimizer can't push it to an extreme for free. Trail width failed this test (Section 1.4).
  3. There's a stated reason it makes a better resort, from the problem or a cited source.
  4. Dropping it changes the final map (drop-one test, Section 10.2). If it doesn't, remove it and say so in the paper.
- **Before adding a term, check whether a pass/fail condition already covers it.** Minimum grade, connectivity and no overlap already rule out many bad maps.
- **Part II ranking:** Q4 and Q5 (and Q2, which needs per-trail lengths) can't be computed for real resorts from the comparison spreadsheet. If ranking uses the same kind of score, it can only use the terms that can be computed for real resorts: the mix, and roughly the trail count. So the design score and the ranking score differ, and the paper must say so.
- **State in the paper:** the objective doesn't reward vertical drop, snow, or km beyond 160. This is a deliberate choice under the simplicity rule.

#### Precise definitions (team, 2026-12-09)

**Notation.**
- Trails $i = 1, \dots, N$, each with length $L_i$ measured along the ground and color $c_i \in \{g, b, k\}$ (green, blue, black). Total length $L = \sum_i L_i$.
- Grade bands $[a_c, b_c]$ from the problem: green 6 to 25 %, blue 25 to 40 %, black 40 % up to the maximum skiable grade.
- $\bar g_i(s)$: trail $i$'s grade averaged over a window around point $s$ along it, the same window used for ratings (for example 50 m), so single noisy grid cells don't decide anything.

**Scaling to the reachable range.** A weight only does what's intended if its term actually varies across valid maps. For example, with a 10-point mix tolerance, the raw mix distance $\tfrac12 \sum_k |m_k - t_k|$ can be at most 0.1 for a valid map. A raw score of 1 minus that distance would always be between 0.9 and 1, and would barely affect which map wins whatever its weight. So every term is scaled so that 0 and 1 are the worst and best values a valid map can actually reach:
- Q1 is scaled by hand (below).
- For the others, use **calibration runs**. Before the main runs, run the optimization once per term, maximizing that term alone, to find its reachable range. Fix the scaling constants from these runs and keep them fixed for every main run.

**Q1, closeness to the mix.** With $m_k = \frac{1}{L}\sum_{i:\,c_i = k} L_i$ and targets $t = (t_g, t_b, t_k) = (0.2, 0.4, 0.4)$:
$$D = \tfrac12 \sum_k |m_k - t_k|, \qquad Q_1 = 1 - \frac{D}{\delta}$$
where $\delta$ is the mix tolerance (for example 0.10). $Q_1$ is 0 at the edge of the tolerance and 1 for an exact match.

**Q2, length variety within each color.** Divide trail lengths into $B$ equal-width bins between the minimum trail length and the longest run the terrain allows (the highest platform down to the base). Both ends come from the map's geometry, not a guess. For color $k$, let $p_{k,b}$ be the share of that color's trails (counted) in bin $b$:
$$E_k = \frac{-\sum_b p_{k,b} \ln p_{k,b}}{\ln B}, \qquad Q_2 = \tfrac13 (E_g + E_b + E_k)$$
$E_k$ is Shannon evenness: 1 when trails are spread equally across the bins, 0 when they're all in one. A possible $B$ is 5.
- Trails are counted, not weighted by length, because variety is about the choice of runs on offer.
- Each color counts equally, so beginners' variety matters as much as experts'.

**Q3, number of trails.** Diminishing returns, because the 100th trail adds less choice than the 10th:
$$Q_3 = 1 - e^{-N/N_0}$$
$N_0$ sets the scale. **Team decision:** set it from real resorts' run counts, which needs targeted research (task in `docs/TASKS.md`). The Wikipedia table already in the repo (`data/resorts_wikipedia_comparison.csv`) has run counts and may be enough. Keep within the data rules: one dataset, not mass collection.

**Q4, spread across the mountain.** Let $\ell_j$ be the share of total length in platform $j$'s area: trails that start at platform $j$, plus branches off them. With $P$ platforms:
$$Q_4 = \frac{-\sum_j \ell_j \ln \ell_j}{\ln P}$$
**Why by platform and not by the direction slopes face:** an even spread across directions would push trails onto south-facing slopes, which lose snow fastest. That contradicts one of the conventional-wisdom checks (Section 10.3), and the model ignores snow. Spread by platform measures how evenly skiers are spread across the lifts, which is the crowding goal. Variety of terrain comes from where the platforms are placed.

**Q5, trail consistency.** Let $R$ be the bottom run-out length excluded from the measure (for example 150 m):
$$C_i = \frac{\text{length of trail } i \text{ with } \bar g_i(s) \in [a_{c_i}, b_{c_i}], \text{ excluding its last } R \text{ m}}{L_i - R}, \qquad Q_5 = \frac{\sum_i L_i\, C_i}{L}$$

**Full objective.**
$$J = \sum_{j=1}^{5} w_j Q_j - \lambda(t)\, V, \qquad w_j \ge 0, \quad \sum_j w_j = 1$$
$V$ is the total amount of violation of the penalized conditions (Section 6.1), and $\lambda(t)$ the penalty weight, which grows during the run (Section 6.2). The penalty isn't part of the sampled weights.

#### Weights

- **The ranges can't come from real-resort data.** The team's original plan was to bound the weights using real mountains. The objective-weights model did this by checking whether each weighting's design had realistic proportions, such as km per lift. With hand-placed lifts, and terms that can't be computed for real resorts (Q2, Q4, Q5), that no longer works. **The ranges will be chosen qualitatively, from a stated principle** (team, 2026-12-09). The paper should show how much they matter.
- **Critical task, not yet done:** choose the ranges (task in `docs/TASKS.md`). The setup session's suggestion, for the team to consider:
  - Each weight between $w_{\min} = 0.05$ and $w_{\max} = 0.40$, sampled uniformly among weightings that sum to 1. In practice, draw from the uniform distribution on the simplex (Dirichlet(1, …, 1)) and discard draws outside the bounds.
  - Justification: each term is in the objective because it matters, so none gets zero weight; no single aspect defines quality, so none gets more than 0.40.
- **Open suggestion:** require the three problem terms (Q1 to Q3) to have a combined weight of at least 0.5, so the problem's stated criteria always count for at least half.
- **Number of weightings:** about 50 to 100, depending on how long one run takes (the calibration runs will show this).
- **Sensitivity check:** recompute the medoid with wider ranges (0 to 1) and narrower ones (for example 0.10 to 0.25). If the medoid barely changes, the exact ranges don't matter much. That's the strongest justification available for them.

### 1.3 The team's first variable list (history)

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

### 1.4 Review of the first list (history)

These comments led to Section 1.2. One correction since: steepness variety is redundant with the 20/40/40 term only **across** colors. Variety **within** a color isn't covered by Q1, which is why it's an option for Q5.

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
- **Turn sharpness:** moves that would make a trail turn more sharply than the limit (Section 1.2) are not allowed. The rule is local, so it's built into the moves rather than penalized. The trail-design model's grading already uses the same 50 m window: turns sharper than 90° within 50 m add difficulty.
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
| Turn sharpness | How maps are built | Moves that break the limit aren't allowed (Section 4). |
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

## 10. Checks to report in the paper (decided)

### 10.1 Checks on the optimization

- **Several random starts per weighting:** if the final scores come out close, the search is probably finding the best region and not a lucky peak.
- **A plot of score against step** for a typical annealing run.
- **Comparison with plain hill-climbing** (no annealing), to show annealing helps.
- **How much the final hill-climb improves each map:**
  - small gains mean the annealing was already finishing near a peak;
  - large gains mean it cools too fast or stops too early, and should be lengthened.
- **Number of runs discarded** by the strict check.
- **A second platform layout** (Section 3.1).

### 10.2 Checks on the quality terms

**Correlation between terms.**
- Use correlation, not covariance. Covariance depends on each term's units and scale, so its size can't be compared across pairs. Correlation runs from −1 to 1.
- Compute every quality term for two sets of maps:
  - **the final maps from the optimization** across all weightings. This set matters most, because two terms can be unrelated across random maps but tied together among good maps;
  - **random valid maps**, as a baseline.
- Report the table of correlations between every pair of terms.
- A strongly correlated pair (for example, above 0.8 in absolute value; the threshold is in Section 11) measures nearly the same thing: merge the terms or drop one.
- **Limits:** correlation only catches straight-line relationships, so two terms can be strongly linked in a curved way and still show a correlation near 0. Independence isn't strictly required: the actual problem with a correlated pair is that the shared idea gets double weight without anyone choosing that. If a correlated pair is kept, the paper must say so and explain why.
- Twistiness was dropped on the strength of the identity $g = S\cos\theta$ (Section 1.2). If cheap, report its correlation with terrain steepness anyway, as evidence for that argument.

**Steepness range within each color.** Report it for the final map. It isn't optimized (Section 1.2, Q5); this check confirms it arises on its own.

**Drop-one test.** Rerun the optimization with each quality term removed in turn. If the final map barely changes, the term isn't doing anything: remove it and say so in the paper. Correlation shows whether terms overlap; the drop-one test shows whether a term matters. Report both.

### 10.3 Analysis of the final map against conventional wisdom

The team agreed that the paper analyzes the final map alongside the ranking, to see whether it matches conventional wisdom about ski areas. This tests the model against things it was never told, which is strong evidence that it works.

**Rules:**
- **Fix the list of checks before looking at the results,** and make each one a measured number where possible. Otherwise it's easy to pick the checks the map happens to pass.
- **Don't quietly tune the model to pass a check.** If a check shows something clearly unrealistic and the model is changed because of it, say in the paper which check prompted the change. Keep at least some checks that were never used to change the model.
- Comparing with real resort trail maps is allowed. Rule 1 only rules out material about solving this contest problem.
- Each "conventional expectation" below needs a source before it's used in the paper.

**Candidate checks:**

| Check | How to measure | Conventional expectation (to confirm with a source) |
|---|---|---|
| Ridge lines | Find ridge cells from the elevation data; share of trail length on them | Ridges are windy and often have thin snow, so trails tend to sit on the faces below them. Lifts and access routes often use ridges. |
| Which way slopes face | Share of trail length on north- and east-facing slopes | These hold snow better in the northern hemisphere. A good test, since the model ignores snow. |
| Clustering versus cohesion | Trail coverage on the grid: separate groups of trails, gaps, distances between them | Resorts are usually grouped around each lift. Clusters around platforms are expected; clusters elsewhere, or big gaps, are suspect. |
| Beginner terrain | Average distance and elevation from the base, by color | Greens are usually near the base. |
| Difficulty versus terrain | Steepness of the ground under each color | Blacks on the steepest faces. |
| Shape by color | Fall-line alignment by color | Blacks near the fall line; greens traversing. |
| Ranking | The rank and what drives it | Does the reason it ranks well or badly match what the map shows? |

## 11. Assumptions this plan needs (to be numbered in docs/ASSUMPTIONS.md once values are chosen)

Each needs a justification that meets the standard in `CLAUDE.md`, or an **unverified** label and a sensitivity check.

- The rule for placing platforms, the base and lift bottoms, and the platforms chosen.
- Lifts are straight lines; trails can cross under them; size of the keep-out zone around bottom stations.
- Trail width used for footprints and overlap.
- Grid resolution, and the sampling distance along segments (about 15 m).
- Minimum and maximum skiable grade.
- Tolerance for the 20/40/40 mix.
- Turn-sharpness limit: the maximum change of direction and the distance it's measured over (for example, X° within 50 m).
- Minimum trail length.
- Number of length bins $B$ for Q2.
- $N_0$ for Q3, from real resorts' run counts (research task).
- Grade window for ratings and for Q5.
- Source (or the **unverified** label with a sensitivity check) for Q5.
- Scaling constants for each quality term, from the calibration runs.
- Weight ranges $w_{\min}$, $w_{\max}$ (critical task), and whether the problem terms get a combined minimum.
- Length of the bottom run-out excluded from the consistency measure (Q5).
- Correlation threshold for calling two quality terms redundant (Section 10.2).
- How ridge cells and slope faces are defined for the analysis in Section 10.3.
- FIS vertical-drop range for each Olympic event, with the source.
- Annealing settings: starting temperature, cooling factor, number of steps, number of restarts; penalty schedule.
- Hill-climb step sizes.
- How weightings are sampled (uniform on the simplex within the bounds), and how many.
- The branch-trail difficulty rule (Section 3.3).

## 12. Relation to the existing models

Neither existing model follows this plan yet:
- `models/objective_weights/` places lifts by optimization and combines runs by minimax regret.
- `models/trail_design/` uses annealing, but it adds, removes and swaps trails from a fixed set of pre-drawn candidates instead of moving guide points. It has no lifts, and its trails aren't connected.

Parts that may be reusable:
- The traced boundary and elevation pipeline from `models/trail_design/`.
- The trail-rating code from either model.
- The annealing loop in `models/trail_design/src/search.py`.
