---
title: "Wasatch Peaks Ranch Ski Area: Preliminary Modeling Plan"
subtitle: "HiMCM 2017, Problem B · Draft for the team · 9 December 2026"
---

# How to read this document

This is the team's modeling plan in one place, in the order you'd explain it to someone new: what the problem asks, the idea of the approach, what counts as a valid resort, how resorts are scored, how the search works, how the runs are combined, and how the result is analyzed. The last sections list what is still open and why some earlier ideas were dropped.

The plan is **preliminary**. Everything in it was agreed in the team's discussions on 8 and 9 December 2026, except items marked **Open** or **suggestion**, which still need a team decision. Items under "values still to choose" (Section 12.2) need a number and a justification before the model is run.

The same content is split into three files in the repository (`docs/plan/1_objective.md`, `2_optimization.md`, `3_analysis.md`), which are the reference for anyone building the model. If this document and those files ever disagree, the files win.

**Contents**

1. The problem
2. The approach in brief
3. What counts as a valid resort
4. How valid resorts are scored
5. Weights
6. How maps are built
7. The search: simulated annealing
8. Finishing each run
9. Combining the runs into one final map
10. Checks on the model
11. Analyzing the final map
12. What is still open
13. Appendix A: ideas considered and dropped
14. Appendix B: notation

# 1. The problem

**HiMCM 2017, Problem B.** A group of investors wants to turn Wasatch Peaks Ranch in Utah into a top North American ski resort that could one day host the Winter Olympics. The ranch is almost 13,000 acres, with an estimated 5,500 acres of potential ski slopes, an 11-mile ridgeline, a 4,750 ft drop among 24 peaks, and 15 bowls.

The problem asks for:

- **Part I:** a design for the ski area with
  - main slopes of varying lengths,
  - plenty of trails,
  - at least 160 km of slopes in total,
  - roughly 20 % beginner (green), 40 % intermediate (blue) and 40 % difficult (black) slopes.
- **Part II:** a ranking of the design against existing North American ski areas.
- **Part III:** a two-page memo to the investors' agent with the design and its ranking.
- **Part IV (added by the team):** a market survey says customers will be 50 % beginner, 35 % intermediate and 15 % advanced. Without changing the trail mix, can the resort serve them?

The problem's note on difficulty: trails are rated mainly by **slope in percent** (green 6–25 %, blue 25–40 %, black 40 % and up), **by their most difficult part**, with width, sharpest turns, roughness and grooming also playing a role.

**Our deliverable** is an 8 to 20 page paper, plus appendices, references and a table of contents. It is not the contest's 33-page format.

**Rule for everyone:** we don't look at past solutions to this problem, and nobody should search for them. General sources (ski-area data, trail design, standard methods) are fine.

# 2. The approach in brief

The model has **three separate parts**, kept separate in the documents, the code and the task board.

| Part | What it does |
|---|---|
| **1. Objective and weights** | Defines what makes a map a valid ski area (pass/fail conditions), how valid maps are scored (five quality terms), and the range of weights to try. |
| **2. Optimization** | For many different weightings, searches for the best map, then combines the results into one final map. |
| **3. Analysis** | Checks the final map against conventional wisdom about ski areas, ranks it against real resorts, and does the Part IV skier-mix check. |

**The pipeline, step by step:**

1. Place the **platforms** (lift tops), the **base** and the **lifts** by hand, using a stated rule.
2. Choose the **Olympic courses** automatically from the platforms, then lock them.
3. Draw many **weightings** of the five quality terms.
4. For each weighting, run a **simulated annealing** search, then **repair** small leftover violations, **polish** with a hill-climb, and do a **strict pass/fail check**. Each weighting gives one optimized map.
5. Take the **medoid** of the valid maps (the most typical one) as the final design.
6. **Analyze** it: conventional-wisdom checks, ranking, skier mix.

**Why many weightings instead of one?** Nobody can say exactly how much, say, length variety matters compared with spread across the mountain. Rather than pick one set of weights and defend it, we try a whole range of reasonable weightings and take the map that is most typical across them. If the final map barely depends on the weights, that is evidence the design is robust.

**Two principles run through the whole plan:**

- **Keep it simple.** Every term, variable and rule must serve a stated goal from the problem or a team decision. If it doesn't, it's left out.
- **Quality means variety.** Quality is subjective. The team's position is that a more varied resort appeals to more kinds of skiers, so variety is what the score rewards.

# 3. What counts as a valid resort

## 3.1 Pass/fail conditions

A map must meet all of these to count as a ski area at all. They are not traded off against anything.

| Condition | What it means |
|---|---|
| **Inside the property** | All trails inside the boundary traced from the provided topographic map. (Two traced outlines in the repo disagree; settling this is a task.) |
| **At least 160 km of trail** | Stated in the problem. |
| **Connected** | Every trail starts at a platform or on another trail, and ends at the base, a lift bottom or another trail. Disconnected lines aren't a resort. |
| **No overlap** | Trails don't overlap each other or the small keep-out zones around lift bottom stations. Otherwise 160 km could be met with near-duplicate trails side by side. |
| **Skiable grade** | No section flatter than a minimum (around 6 %, below which skiers have to pole) or steeper than a maximum. |
| **Rated by steepest section** | Each trail's color comes from its steepest section, using the problem's grade bands. |
| **Mix near 20/40/40** | Each color's share of total length within a tolerance (for example 10 percentage points) of its target. |
| **Olympic courses** | Alpine event courses with the right vertical drop, chosen first and locked (Section 6.4). |
| **Minimum trail length** | Every trail at least a set length (an earlier model used 400 m). Without it, a 50 m connector would count as a full trail and inflate the trail count. |
| **Turn sharpness** | No more than a set change of direction within any stretch of set length (for example, at most X° within 50 m), which is a minimum turning radius. It stops unrealistic zigzags, which would add length toward 160 km and lower grades for free, but still allows switchbacks, which green trails need on steep ground. A limit on the angle at each guide point would ban switchbacks, so it's not used. |
| **Beginner access** | **Open:** whether every trail must be reachable from the base without skiing anything harder (Section 12). |

"Approximately 20/40/40" is treated twice: as a pass/fail tolerance, and as a quality term that prefers closer matches (Q1 below).

Making the Olympic courses pass/fail is our interpretation: the problem only says the resort could *potentially* host the Olympics. The paper should say so. **Scope:** alpine events only; ski jumping, cross-country and other disciplines are out of scope.

## 3.2 How the problem's rating factors are handled

The problem lists width, sharpest turns, roughness and grooming only as things that affect a trail's difficulty rating. So the model needs to **control difficulty**, not model every factor. Steepness sets difficulty, and the other factors are held fixed or ruled out:

| Factor | How the model handles it | Why |
|---|---|---|
| Steepness | **Modeled.** Sets the rating, by the steepest section. | The problem's main factor, and it comes straight from the elevation data. |
| Trail width | **Not modeled; an assigned corridor width by trail type (decided 2026-12-11):** $w_{\text{main}}$ for main slopes, a smaller $w_{\text{sec}}$ for branch trails. The width is a margin, not a decided trail width: the model outputs center lines with that corridor, and the builders choose actual widths inside it from ground data (rocks, tree density). | Width would matter only through difficulty, and real data shows no such link: at 7 resorts (380 runs) no resort rates narrower runs harder ($r_s$ from $-0.11$ to $+0.83$, pooled $r_s \approx +0.25$, so harder runs are if anything wider). Width is also a resort choice with nothing to limit it if optimized. So it stays out of the rating (`docs/notes/trail_width.md`). |
| Sharpest turns | **Ruled out** by the turn-sharpness condition. | No trail has sharp turns, so turns never raise a rating. |
| Grooming | **All trails groomed.** | Same reasoning as width. |
| Roughness | **Not modeled.** | The elevation data can't see moguls or rocks at its grid spacing. |

**Sensitivity check:** shift the grade bands by ±5 percentage points and report how much the color mix and the final map change. This stands in for the factors held fixed, which in reality could make a trail rate slightly harder or easier.

# 4. How valid resorts are scored

## 4.1 The five quality terms

| | Term | What it captures | Where it comes from |
|---|---|---|---|
| **Q1** | Closeness to 20/40/40 | Variety across ability levels | Problem |
| **Q2** | Length variety of main slopes | "Main slopes of varying lengths" | Problem |
| **Q3** | Number of trails near what's typical | "Plenty of trails," without oversaturating | Problem |
| **Q4** | Spread across the mountain | Variety of terrain and setting; less crowding | Team's variety principle |
| **Q5** | Trail consistency | Each trail skis like its color | Problem's grade bands |

Every term is scaled to run from 0 (worst) to 1 (best). Q1 to Q4 are about variety. Q5 is the one exception: it's about the quality of individual trails, and it's what makes the color ratings, and so the variety terms, meaningful.

**Rules every term must follow:**

1. It measures something the others don't (checked by correlation, Section 10.1).
2. Something limits it, so the search can't push it to an extreme for free.
3. There's a stated reason it makes a better resort, from the problem or a source.
4. Dropping it changes the final map (drop-one test, Section 10.1). If not, it's removed.
5. **No term rewards size without limit.** Each term is a share or ratio (Q1, Q2, Q4, Q5) or peaks at a typical value (Q3). This is what stops the search from packing the mountain with trails.

Before adding a term, check whether a pass/fail condition already covers it.

## 4.2 Notation

- Trails $i = 1, \dots, N$, each with length $L_i$ (meters along the ground) and color $c_i$: green, blue or black. Total length $L = \sum_i L_i$.
- Grade bands $[a_c, b_c]$ from the problem: green 6–25 %, blue 25–40 %, black 40 % up to the maximum skiable grade.
- $\bar g_i(s)$: trail $i$'s grade, averaged over a short window (for example 50 m) around point $s$ along it, so single noisy grid cells don't decide anything.

## 4.3 Q1: closeness to the 20/40/40 mix

Let $m_k$ be color $k$'s share of total length, and $t = (0.2, 0.4, 0.4)$ the targets. The distance from the target mix is

$$D = \tfrac12 \sum_k |m_k - t_k|,$$

the share of length that would have to change color to hit the target exactly. Then

$$Q_1 = 1 - \frac{D}{\delta},$$

where $\delta$ is the pass/fail tolerance (for example 0.10). $Q_1 = 1$ for an exact match and 0 at the edge of the tolerance.

Mix is measured **by length**, not by trail count.

## 4.4 Q2: length variety of main slopes

**Main slopes only**, matching the problem's wording. A **main slope** starts at a platform and ends at the base or a lift bottom; branch trails don't count. Trails are **counted**, not weighted by length, because variety is about the choice of runs on offer.

Divide main-slope lengths into $B$ equal-width bins, from the minimum trail length up to the longest run the terrain allows (highest platform to the base). Both ends come from the map's geometry. Let $p_b$ be the share of main slopes in bin $b$:

$$Q_2 = \frac{-\sum_b p_b \ln p_b}{\ln B}.$$

This is **Shannon evenness**: 1 when main slopes are spread equally across the bins, 0 when they all fall in one. A possible $B$ is 5.

**Colors are pooled** to keep it simple. There are only a few platforms, so there will be few main slopes, and split by color each color might have only a handful, too few for evenness to mean much.

**Revert rule:** if the runs give enough main slopes of each color, switch to the per-color version, averaging the evenness within each color: $Q_2 = \tfrac13(E_{\text{green}} + E_{\text{blue}} + E_{\text{black}})$. That version guarantees, for example, both short and long greens. "Enough" is fixed **before** the runs (for example, at least $2B$ per color), so the choice isn't made by looking at the results.

**Why not standard deviation of lengths** (the team's first idea): it's largest when lengths split between very short and very long with nothing in between, and it grows whenever trails get longer even if they aren't more varied. Evenness across bins fixes both.

## 4.5 Q3: number of trails near what's typical

A flat-topped (trapezoid) function of the number of trails $N$:

$$
Q_3(N) =
\begin{cases}
\dfrac{N - N_{\min}}{N_{25} - N_{\min}} & N_{\min} \le N < N_{25} \\[4pt]
1 & N_{25} \le N \le N_{75} \\[4pt]
\dfrac{N_{\max} - N}{N_{\max} - N_{75}} & N_{75} < N \le N_{\max}
\end{cases}
$$

and $Q_3 = 0$ outside $[N_{\min}, N_{\max}]$.

$N_{\min}$, $N_{25}$, $N_{75}$, $N_{\max}$ are the lowest, lower-quartile, upper-quartile and highest trail counts of real comparison resorts, **scaled to this property's size**: each resort's run count is converted to runs per 1,000 skiable acres, then multiplied by 5,500 acres.

**Why this shape.** Two goals pull in opposite directions:

- **More trails is better, up to a point.** More trails means more choice for more kinds of skiers, and the problem asks for "plenty of trails." This pushes the count up.
- **Too many trails is worse.** If more trails always scores higher, the search packs the mountain as tightly as the spacing rules allow. An earlier model in the repo did exactly this: its winning design was always one of the largest, at 336 to 395 km. Real resorts leave trees and space between trails for cost, grooming, safety and the skiing experience. This pushes the count down.
- **In balance:** a count near what real resorts this size have. The flat top gives full credit anywhere in the middle half of real resorts, so the design isn't pushed to any particular number, and the other terms decide how the trails are used. The score falls off gently toward the smallest and largest real resorts.

**Why not a hard cap** at, say, the median: if more trails still always scored higher, the design would just sit at the cap, an arbitrary number. A peaked score has no boundary to push against.

**Why scale by area:** in raw terms the median comparison resort has only about 143 km of slopes, below the problem's 160 km. Per 1,000 skiable acres, the comparison resorts range from about 24 to 103 km (median about 45), which gives about 250 km for 5,500 acres. So density is the fair basis for comparison, and 160 km fits a property this large.

**Total length has no term of its own.** It can't fall below 160 km (pass/fail), and it can't grow without limit, because the trail count is held near typical and each trail's length is limited by the terrain. It's checked instead, against the comparison resorts (Section 11.1).

## 4.6 Q4: spread across the mountain

Let $\ell_j$ be the share of total length in platform $j$'s area (trails starting at platform $j$, plus branches off them). With $P$ platforms:

$$Q_4 = \frac{-\sum_j \ell_j \ln \ell_j}{\ln P}.$$

Without this term, nothing stops all trails packing onto one face, which happened in an earlier model.

**Why by platform, not by the direction slopes face:** an even spread across directions would push trails onto south-facing slopes, which lose snow fastest. That contradicts one of the conventional-wisdom checks, and the model ignores snow. Spread by platform measures how evenly skiers are spread across the lifts. Variety of terrain comes from where the platforms are placed.

## 4.7 Q5: trail consistency

A skier who picks a blue expects blue terrain. A blue that is mostly 10 % with one 35 % pitch is rated blue but doesn't ski like one. Q5 measures the share of each trail's length whose grade lies inside its own color's band.

Most trails flatten out at the bottom, which is normal, so the last $R$ meters (for example 150 m) are excluded:

$$C_i = \frac{\text{length of trail } i \text{ with } \bar g_i(s) \in [a_{c_i}, b_{c_i}], \text{ excluding its last } R \text{ m}}{L_i - R}, \qquad Q_5 = \frac{\sum_i L_i\, C_i}{L}.$$

$Q_5$ is the length-weighted average of $C_i$. It mostly affects blues and blacks, since the minimum-grade condition already keeps greens in their band.

**Why this and not steepness variety within each color:** consistency is the more practical concern, and steepness variety should appear on its own, because trails take the grade the terrain gives them and Q4 spreads them over different parts of the mountain. It's checked rather than optimized (Section 10.1).

**Why share-in-band and not average grade ÷ steepest grade:** a ratio would penalize the normal run-out at the bottom.

**Still needed:** a trail-design source for Q5, or an "unverified" label with a sensitivity check.

## 4.8 Scaling the terms

A weight only does what's intended if its term actually varies across valid maps. For example, with a 10-point mix tolerance, the raw distance $D$ is at most 0.1 for any valid map, so $1 - D$ would always sit between 0.9 and 1 and barely matter whatever its weight. So each term is scaled so that 0 and 1 are the **worst and best values a valid map can actually reach**:

- Q1 is scaled by hand, as above (dividing by $\delta$).
- For the others, **calibration runs**: before the main runs, optimize each term alone once to find its reachable range, then fix the scaling constants for every main run.

## 4.9 The full objective

$$J = \sum_{j=1}^{5} w_j Q_j \;-\; \lambda(t)\, V, \qquad w_j \ge 0, \quad \sum_j w_j = 1.$$

- $w_j$: the weights, sampled as in Section 5.
- $V$: the total amount by which the map breaks the penalized conditions (Section 6.5).
- $\lambda(t)$: the penalty weight, which grows during the run (Section 6.5). It isn't one of the sampled weights.

**State in the paper:** the objective deliberately doesn't reward vertical drop, snow, or km beyond 160.

# 5. Weights

- **The ranges can't come from real-resort data.** The original idea was to bound the weights using real mountains, but Q2, Q4 and Q5 can't be computed for real resorts from the data we have, and lifts are placed by hand. So the ranges are **chosen qualitatively, from a stated principle**, and the paper shows how much they matter.
- **Critical task, not yet done:** choose the ranges. A suggestion to consider:
  - each weight between 0.05 and 0.40;
  - sampled uniformly among weightings that sum to 1 (draw from the uniform distribution on the simplex, Dirichlet(1, …, 1), and discard draws outside the bounds);
  - reason: each term is in the objective because it matters, so none gets zero; no single aspect defines quality, so none gets more than 0.40.
- **Open suggestion:** require the three problem terms (Q1 to Q3) to have a combined weight of at least 0.5, so the problem's own criteria always count for at least half.
- **Number of weightings:** about 50 to 100, depending on runtime.
- **Sensitivity check:** recompute the final map with wider ranges (0 to 1) and narrower ones (for example 0.10 to 0.25). If it barely changes, the exact ranges don't matter much. That's the strongest justification available for them.

# 6. How maps are built

## 6.1 Platforms, base and lifts (fixed by hand)

- A small number of **platforms** (lift tops) are placed by hand. All main slopes start at a platform. The **base** and **lift bottoms** are also fixed by hand.
- This is an assumption, so the paper must:
  - state the rule used, for example summits or ridge points reachable by a lift of reasonable length;
  - make sure at least one platform is high enough for an Olympic downhill course (the one place the Olympic requirement depends on a manual choice);
  - **sensitivity check:** rerun everything with a second platform layout.
- **Lifts** are straight lines from a lift bottom (or the base) to a platform, placed by hand and **not optimized**. This takes lift design out of the search entirely.
  - Lifts don't cross each other (checked once, by hand).
  - **Trails may cross under lift lines**, as at real resorts, since the cable is high above the ground. (Any real trail map showing runs under lifts justifies this.)
  - Trails stay out of a small **keep-out zone** around each lift's bottom station, except the trails meant to end there.
- Fixing the platforms also makes maps from different runs more alike, which makes combining them more meaningful (Section 9).

## 6.2 Main slopes and branches

- **Main slopes** start at a platform and end at the base or a lift bottom.
- **Branch trails** start at a point on an existing trail and end lower down, on another trail or at the base. This keeps the network connected automatically, matches real resorts, and is the easiest way to get "plenty of trails" without crowding the platforms.
- **Open (beginner access):** a green branch off a black main slope can't be reached by beginners. Either require a branch to be no easier than the trail it leaves, or accept it and say so in the paper.

## 6.3 How a trail is represented

- A trail is a chain of **guide points** joined by straight segments.
- Each segment is **sampled about every 15 m** on the elevation grid, and grades are measured along those samples. (A straight segment can cross a gully, so the grade between its two endpoints isn't enough.)
- **Colors are computed, not assigned:** a trail's color always comes from its steepest section.

## 6.4 Olympic courses: chosen first, then locked

Keeping the Olympic courses as a hard rule throughout the search would make it get stuck: good layouts can often only be reached by temporarily breaking a course. So the courses are chosen in a separate first stage:

1. From each platform, trace the steepest route (the fall line) down to the base or a lift bottom.
2. Measure each route's vertical drop and grade.
3. For each alpine event, pick the route that best fits the event's required drop range from the International Ski Federation (FIS) rules.
4. Lock those routes. The search adds other trails around them and never changes them.

This is automatic, reproducible and easy to explain. An Olympic penalty during the search was rejected, because the search could bend the course to make room for other trails.

## 6.5 How each constraint is handled

There are four general ways to handle a constraint: **reject** moves that break it (simple, but the search gets stuck); **build it in** so it can't be broken; **penalize** the amount of violation; or **repair** afterwards. Each constraint gets the one that suits it:

| Constraint | Handled by |
|---|---|
| Inside the boundary | Built in: guide points can only be placed inside. |
| Connectivity | Built in: how trails start and end (Section 6.2). |
| Turn sharpness | Built in: moves that break it aren't allowed. |
| Skiable grade | Built in or penalized; it's local, so one move rarely breaks it. |
| No overlap (including lift keep-out zones) | Penalty proportional to the overlap. A move can create a little overlap temporarily; the search removes it later. |
| At least 160 km; mix near 20/40/40 | Penalty on the **amount** of violation (for example km below 160), not a flat fail. Then 158 km is nearly as good as 160 and the search can pass between them. |
| Olympic courses | Chosen first and locked. |

**Principle:** anything that can be built in needs neither a penalty nor a repair. The fewer constraints left to penalties, the smoother the search.

**Penalties grow during the run.** Early on, the search can cut corners to explore; by the end, breaking a rule costs more than it gains, so the run ends at or near a valid map. (Doubling the penalty every so many steps works.) Scaling every quality term to 0–1 makes it clear how large the final penalty must be.

**Why not repair only at the end:** the search would build maps that depend on breaking the rules, for example overlapping trails that add km. Repairing them would delete or cut trails, possibly dropping below 160 km, and the result would be a map that was never optimized as a valid one.

**Why not penalties only:** even with a large final penalty, small violations often remain, such as a few grid cells of overlap. Hence the repair step (Section 8).

# 7. The search: simulated annealing

## 7.1 The method

```
start from an initial map; T = T_start
repeat for a fixed number of steps:
    make a small random move (Section 7.2)
    Δ = new score − old score
    if Δ > 0: accept the move
    else:     accept it with probability e^(Δ / T)
    T = T × (cooling factor, e.g. 0.999)
    raise the penalty weights on schedule
keep the best map seen during the run
```

- **Temperature $T$:** when high, worse moves are often accepted and the search explores. As it falls, fewer are accepted; near zero it's plain hill-climbing.
- **Starting temperature:** set so that about half of worse moves are accepted at the start.
- **Keep the best map seen**, not the last one, so wandering away late in the run costs nothing.

**Why it escapes poor peaks and stays at good ones.** A worse move is accepted with probability $e^{\Delta/T}$, so small drops are often accepted and large drops rarely. To leave a low peak, the search only needs to go a little downhill before finding a way up elsewhere, which is likely. To leave a high peak, it must go far downhill, which is unlikely. More precisely, at a fixed temperature, the share of time the search spends at each map is proportional to $e^{\text{score}/T}$, so as $T$ falls the best maps become exponentially more likely. Cooling slowly lets the search find the good region while hot, then settle into it.

**Limits.** Annealing finds the true best map only with impractically slow cooling, so it's a heuristic, not a guarantee. It fails if cooled too fast (it freezes wherever it is), or if the best peak is narrow and surrounded by poor maps. The move set matters as much as the temperature.

**Why annealing and not an exact method.** Linear or integer programming, or calculus with Lagrange multipliers, need a tidy (linear or smooth) problem. This one is full of yes/no choices and kinks. Genetic algorithms and tabu search are alternatives; annealing is the simplest.

**Speed.** There's one run per weighting and start, each with thousands of steps, so when a move changes one trail, only that trail's contributions are recomputed.

## 7.2 The moves

Each step makes one of five moves. Three change a trail's shape, two change which trails exist.

| Move | What it does |
|---|---|
| **Nudge** | Move one guide point a short distance. The distance shrinks as the temperature falls: large moves while exploring, fine adjustments near the end. |
| **Insert point** | Add a guide point between two existing ones, so a trail can bend where it needs to. |
| **Delete point** | Remove a guide point (not a trail's first or last), so a trail can straighten. |
| **Add trail** | Draw a new trail, either a main slope from a platform or a branch from a point on an existing trail, by a walk downhill aiming at the grade of a randomly picked color, so new trails of every color get proposed. |
| **Remove trail** | Delete a trail with no branches leaving it, so no other trail is disconnected. Olympic courses are never removed. |

Moves that would break the turn-sharpness limit aren't allowed.

## 7.3 How a move is chosen

The probabilities are **set before the run and never change during it.** At each step:

1. With probability $p_{\text{trail}}$, make a trail move (add or remove, equally likely). Otherwise make a point move.
2. For a point move, pick one guide point **uniformly from the whole map**, then nudge, insert or delete it (equally likely). Longer trails have more points, so they get more attention in proportion.

**Setting $p_{\text{trail}}$.** Let $k$ be the average number of guide points per trail and $n$ the number of trails, so the map has about $nk$ points. Per step, a given guide point is picked with probability about $(1 - p_{\text{trail}})/(nk)$, and a given trail gets a trail move with probability about $p_{\text{trail}}/n$. Setting these equal gives

$$p_{\text{trail}} = \frac{1}{k+1} \approx \frac{1}{k}.$$

So each trail is about as likely to be added or removed as any one of its guide points is to be moved, and neither kind of change starves the other. $k$ is computed **once, from the starting maps**, and recorded as an assumption. For example, trails averaging 10 guide points give $p_{\text{trail}} \approx 0.09$.

**Why fixed and not updated during the run.** It's simpler and keeps the method standard annealing. The search still shifts from changing which trails exist to refining their shapes as it cools, but that shift comes from **which moves get accepted**: late in the run, adding or removing a whole trail changes the score a lot and is almost always rejected, while small nudges are still accepted.

The equal splits (add vs remove; nudge vs insert vs delete) are stated choices. If the test run shows a problem, for example trails steadily gaining or losing points, they're changed and the reason recorded.

## 7.4 Starting maps and the test run

- **Building a starting map:** start from the locked Olympic courses, then apply add-trail moves until the map passes 160 km.
- **One shared pool of starts:** starting map 1 is the same for every weighting, and so on (each made from a recorded random seed). Then differences between weightings' results come from the weights, not from luck in the starting maps.
- **Starts per weighting** (for example 3) are set by runtime.
- **Small test run first:** a few weightings with a few starts each, to measure runtime (which sets the number of starts and weightings) and check the annealing settings and move probabilities.

# 8. Finishing each run

After annealing, each run ends with three steps:

1. **Repair** small leftover violations, for example trimming a trail end that overlaps another by a few meters.
2. **Hill-climb ("polishing")** with strict rejection: accept only moves that improve the score **and** keep every requirement met.
   - Moves are tried **systematically**, not at random: for example, nudge each guide point a set distance in each direction and keep any improvement.
   - When nothing helps, shrink the step size and try again; stop when the smallest step doesn't help.
   - Why: the late stage of annealing is an inefficient hill-climber, since random moves near a peak are almost all rejected and there's no clear stopping point. The polish can't move a map to a different, higher peak; that's the annealing's job.
3. **Strict pass/fail check** on every requirement. A map that still fails is **discarded**. If more than a few runs fail, the penalties are too weak or the annealing too short.

# 9. Combining the runs into one final map

**Why not average the maps:**

- The **mean** of maps gives fractions of trails, which isn't a map.
- A **majority vote** (keep each trail that appears in more than half the maps) can be disconnected, overlapping, under 160 km or off the mix.
- With freely moving guide points, two runs never produce exactly the same trail, so "how often a trail appears" isn't even defined.

**The medoid.** The final design is the valid map that is **most similar to all the others**, the typical map in the way a median is a typical value. It's an actual optimized map, so it meets every requirement automatically, and it keeps the team's preference for combining maps rather than scores.

**Measuring similarity.**

- Each trail covers the grid cells within $w/2$ of its center line (its **footprint**, the corridor), with the corridor width $w$ set by its type.
- The similarity of two maps is the **Jaccard index**: cells covered in both ÷ cells covered in either. It's 1 for identical maps and 0 for maps that don't touch.
- The medoid is the map with the highest total similarity to all the others.
- The same grid gives the overlap penalty (cells covered by more than one trail), so one piece of code does both.

**For the paper:** a heat map of how often each grid cell is covered across all valid runs, showing where the runs agree.

# 10. Checks on the model

## 10.1 Checks on the quality terms

- **Correlation between terms.** Compute all five terms for the final maps of every weighting (most important, since terms can be unrelated in general but tied among good maps) and for random valid maps as a baseline, and report the table of correlations. Correlation, not covariance, because covariance depends on each term's scale. A strongly correlated pair (for example above 0.8) measures nearly the same thing: merge them or drop one, or keep both and explain why. Correlation only catches straight-line relationships, so it's one check among several.
- **Drop-one test.** Rerun with each term removed in turn. If the final map barely changes, the term isn't doing anything: remove it and say so. Correlation shows whether terms overlap; the drop-one test shows whether a term matters.
- **Steepness range within each color**, reported for the final map, to confirm it arises without being optimized.

## 10.2 Checks on the search

- Several starts per weighting: if their final scores are close, the search is finding the best region, not a lucky peak.
- A plot of score against step for a typical run.
- A comparison with plain hill-climbing (no annealing), to show annealing helps.
- How much the final polish improves each map: small gains mean the annealing was already near a peak; large gains mean it cools too fast or stops too early.
- The number of runs discarded by the strict check.
- A second platform layout.

## 10.3 Sensitivity checks (collected)

- Weight ranges: wider and narrower (Section 5).
- Grade bands shifted ±5 points (Section 3.2).
- A second platform layout (Section 6.1).
- Every value that can't be justified from a source gets an "unverified" label and its own sensitivity check.

# 11. Analyzing the final map

## 11.1 Against conventional wisdom

The paper checks whether the final map matches what's known about real ski areas. The model was never told these things, so a match is strong evidence it works.

**Rules:**

- Fix the list of checks **before** looking at the results, and make each a measured number where possible.
- Don't quietly tune the model to pass a check. If a check leads to a change, say so, and keep some checks that were never used to change the model.
- Each expectation needs a source before it's used in the paper. Comparing with real resort trail maps is fine.

| Check | How to measure | Expectation (to confirm with a source) |
|---|---|---|
| Ridge lines | Share of trail length on ridge cells | Ridges are windy with thin snow, so trails sit on the faces below; lifts and access routes often use ridges. |
| Which way slopes face | Share of trail length on north- and east-facing slopes | These hold snow better. A good test, since the model ignores snow. |
| Clustering | Separate groups of trails, gaps and distances on the grid | Trails grouped around each lift; clusters elsewhere or big gaps are suspect. |
| Beginner terrain | Distance and elevation from the base, by color | Greens near the base. |
| Difficulty vs terrain | Steepness of ground under each color | Blacks on the steepest faces. |
| Shape by color | Fall-line alignment by color | Blacks near the fall line, greens traversing. |
| Size | km per 1,000 acres against the comparison resorts (about 24 to 103, median about 45) | Within the range of real resorts. |
| Ranking | The rank and what drives it | Does the reason it ranks well or badly match what the map shows? |

## 11.2 Ranking against real resorts (Part II)

The problem says "rank" twice but doesn't ask for a full numbered list or specify a method. So the result must include an actual rank for the design.

**Why not use the design's own objective:** the design was optimized for it, so it would score well by construction. The ranking uses outside criteria: the comparison data the problem provides.

**Method (decided):**

1. **Rank within each category.** For each criterion, sort the comparison resorts together with the design and report the design's position (for example "3rd of 17 in vertical drop"). Show the full table. This profiles where the design is strong and weak.
2. **Overall rank = simple average of the design's category ranks.** Every category counts equally; that's the only weighting assumption, stated plainly. This is the number the memo reports.
3. **Leave-one-out check:** recompute the overall rank with each category left out in turn, and report the range.

Ties share the average of the positions they occupy. Left out to keep it simple: dominance counts, random-weight rank distributions, and weights fitted to expert ratings.

**Criteria: still to be discussed.** Candidates are the comparison spreadsheet's columns: vertical drop, skiable acres, total km, number of lifts, peak elevation, difficulty mix. To settle:

- **Measure the design the same way as the real resorts.** Real resorts' skiable acres include bowls, glades and trees, not just cut trails, so either estimate a comparable figure or leave acres out. Vertical drop is the design's lift-served vertical. Decide whether more lifts is better (capacity) or worse (cost).
- **Km and the 20/40/40 mix** are pass/fail conditions, so the design sits near the minimum and the target by construction. Decide whether they go in the average.
- Q2, Q4 and Q5 can't be measured for real resorts, so they can't be ranking criteria.

**Other points:**

- The comparison set is the problem's list (16 North American resorts). An earlier model ranked 5th of 17 against this set but 17th of 36 against a larger one, so the paper should say the rank depends on the set.
- Limits: the design is a plan and the others exist; snow, lodging, crowds and reputation aren't measured.
- The spreadsheet also lists three Olympic venues: comparing the design's Olympic courses with them on vertical drop is a natural separate check.

## 11.3 Skier mix (Part IV)

**Done last, after everything else.** It analyzes the result rather than being part of the model, so it sits in the analysis part, but it gets its own section in the paper. An earlier model's check exists in the repo and is a starting point, but it has to be redone on the final map and reviewed first. That check found that beginners could reach only 6 of 41 km of green, which is why beginner access is an open question.

# 12. What is still open

## 12.1 Decisions for the team

- **Weight ranges** (critical), and whether Q1 to Q3 get a combined minimum weight of 0.5.
- **Ranking criteria**: which categories, how to measure the design comparably (especially skiable acres), lifts better or worse, whether km and the mix are included.
- **Beginner access**: should branches be no easier than the trail they leave? Related: should a trail's difficulty be the hardest section on the easiest route from the base, rather than its own steepest section?
- **Ratings data**: rate trails on finer (10 m) elevation data while planning on the 30 m grid? Check ratings against a real resort's published ratings?
- **Model inputs** (important): settle the elevation data, its resolution, and the property boundary (two traced outlines overlap only about 70 %).
- **Platform placement**: the rule and the platforms themselves.
- Whether the two earlier models in the repo are superseded or partly reused.

## 12.2 Values still to choose

Each needs a justification from a source, data, a derivation or a sensitivity check, or else an "unverified" label with a sensitivity check.

**Objective (Part 1):**

- Minimum and maximum skiable grade.
- Tolerance $\delta$ for the 20/40/40 mix.
- Turn-sharpness limit (maximum change of direction, and the distance it's measured over).
- Minimum trail length.
- Number of length bins $B$ for Q2, and the per-color count that triggers the revert rule.
- $N_{\min}, N_{25}, N_{75}, N_{\max}$ for Q3, from real resorts' run counts (targeted research; a table already in the repo may be enough).
- Grade-averaging window for ratings and Q5.
- Run-out length $R$ for Q5, and a source for Q5.
- Scaling constants, from the calibration runs.
- Weight ranges and sampling; correlation threshold for redundant terms.

**Optimization (Part 2):**

- Platform, base and lift-bottom placement; keep-out zone size.
- Corridor widths $w_{\text{main}}$ and $w_{\text{sec}}$ (A65, A66; margins, not trail widths; replace the single 45 m width, A39; decided 2026-12-11).
- Grid resolution and sampling distance along segments (about 15 m).
- FIS vertical-drop range for each alpine event, with the source.
- Annealing settings: starting temperature, cooling factor, number of steps, penalty schedule.
- Number of starts per weighting and number of weightings (from the test run).
- Nudge distance and how it shrinks; $k$ and so $p_{\text{trail}}$.
- Hill-climb step sizes.

**Analysis (Part 3):**

- How ridges and slope faces are defined.
- A source for each conventional expectation.
- The ranking criteria and how each is measured for the design.

# Appendix A: ideas considered and dropped

The team's first variable list was:

- Pass/fail: Olympic standard; over 160 km; within the property.
- From the problem: standard deviation from 20/40/40; standard deviation of trail lengths.
- Additional: standard deviation of trail widths, tortuosity (how winding), steepness, and elevation drop.

What happened to each:

| Idea | Outcome | Reason |
|---|---|---|
| Standard deviation from 20/40/40 | Replaced by Q1 (distance from the target mix) | It's a distance from a target, not a spread. |
| Standard deviation of trail lengths | Replaced by Q2 (evenness across length bins) | Largest when lengths split into very short and very long; grows when trails just get longer. |
| Width variety | Dropped; one constant width | Nothing limits it, so the optimizer would pick extreme widths (an earlier model made most trails 20 m wide to fit more in). It also changes ratings. |
| Tortuosity variety | Dropped | Rewards pointlessly winding trails; awkward to define. |
| Steepness variety | Dropped as a term; checked within each color | Across colors it repeats the mix; maximizing it pushes greens flatter and blacks steeper. |
| Elevation-drop variety | Dropped | Roughly length × grade, so it adds little beyond length and mix. |
| Twistiness (fall-line alignment variety) | Dropped | A trail's grade $g$, the terrain's steepness $S$ and the angle $\theta$ between trail and fall line satisfy $g = S\cos\theta$. Within a color, $g$ is held inside a band, so alignment $\cos\theta = g/S$ is decided almost entirely by the terrain's steepness. It would measure the same thing as steepness and location. The paper should state this argument. |
| Spread by slope direction (aspect) | Replaced by spread by platform (Q4) | Would push trails onto sunny south faces that lose snow. |
| Trail count rewarded without limit | Replaced by the peaked Q3 | Packs the mountain with trails. |
| A hard cap on trail count or length | Rejected | The design would sit at the cap. |
| Olympic courses as a penalty during the search | Rejected; chosen first and locked | The search could bend the courses. |
| Optimizing lift positions | Rejected; placed by hand | Takes lift design out of the search entirely. |
| Repair only at the end, or penalties only | Rejected; a mix of building in, growing penalties, repair, and a strict check | See Section 6.5. |
| Mean or majority-vote map | Rejected; medoid | Not a valid map in general. |
| Move probabilities that change during the run | Rejected; fixed | Simpler; acceptance already shifts the search toward fine changes. |
| Seven quality terms | Reduced to five | With that many, the result mostly depends on the weights, and the terms overlap. |

# Appendix B: notation

| Symbol | Meaning | Units |
|---|---|---|
| $N$ | Number of trails | count |
| $L_i$, $L$ | Length of trail $i$; total length | m (km in text) |
| $c_i$ | Color of trail $i$ (green, blue, black) | |
| $m_k$, $t_k$ | Color $k$'s share of total length; its target (0.2, 0.4, 0.4) | fraction |
| $D$ | Distance from the target mix, $\tfrac12\sum_k \lvert m_k - t_k\rvert$ | fraction |
| $\delta$ | Mix tolerance | fraction |
| $B$ | Number of length bins for Q2 | count |
| $p_b$ | Share of main slopes in length bin $b$ | fraction |
| $N_{\min}, N_{25}, N_{75}, N_{\max}$ | Q3's trapezoid corners, from real resorts scaled to 5,500 acres | count |
| $P$, $\ell_j$ | Number of platforms; share of length in platform $j$'s area | count; fraction |
| $[a_c, b_c]$ | Grade band for color $c$ | % |
| $\bar g_i(s)$ | Trail $i$'s grade averaged over a window around point $s$ | % |
| $R$ | Bottom run-out excluded from Q5 | m |
| $C_i$ | Share of trail $i$ within its color's band | fraction |
| $Q_1, \dots, Q_5$ | Quality terms, scaled to 0–1 | |
| $w_j$ | Weight of $Q_j$ | |
| $J$ | Objective | |
| $V$, $\lambda(t)$ | Total violation of penalized conditions; penalty weight at step $t$ | |
| $T$ | Annealing temperature | score units |
| $\Delta$ | Change in score from a move | score units |
| $k$, $p_{\text{trail}}$ | Average guide points per trail; probability of a trail move | count; probability |
| $g$, $S$, $\theta$ | Trail grade; terrain steepness along the fall line; angle between trail and fall line | %; %; degrees |
