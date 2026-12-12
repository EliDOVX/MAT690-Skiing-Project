# Objective-weights model (Problem Part 1 design + Problem Part 2 ranking)

Requested by Evan. This model is an alternative to `models/trail_design/` (on branch
`claude/vigilant-mccarthy-ub5xk2`). Both pick a design by sampling objective weights. This one
differs in four ways:

- it builds a connected lift and trail **network** from a base area;
- it uses **real-resort data to bound the weights**;
- it chooses the final design by **minimax regret**;
- it **ranks** the result against the comparison resorts.

**Results:** [results/RESULTS.md](results/RESULTS.md), written by the code. Every number there comes from the run described below.

```
python -m pip install -r models/objective_weights/requirements.txt
python models/objective_weights/run.py               # 200 weightings, about 75 s on 4 cores
python models/objective_weights/skier_mix.py         # Problem Part 4 skier-mix check, about 10 s
cd models/objective_weights && python -m pytest -q    # sanity tests, under 1 s
```

## 1. Purpose

Turn the team's plan into a working, checkable model. The plan had four steps:

1. Choose the parameters to weigh in an objective function.
2. Use data from other mountains to set reasonable limits on each weight.
3. Run an algorithm over many weightings and take the "average" configuration of trails.
4. Use the objective function to rank the result against other mountains.

Section 4 below says how the model handles each step and where the original plan needed changing.

## 2. Assumptions

A11 to A21 in [`docs/ASSUMPTIONS.md`](../../docs/ASSUMPTIONS.md):

- **A11:** terrain data and ranch outline
- **A12:** difficulty rating
- **A13:** mix measured by length, ±10 points
- **A14:** trail widths
- **A15:** lifts and their cost
- **A16:** snow index
- **A17:** base sites
- **A18:** site snowfall
- **A19:** admissible weights
- **A20:** uniform weights
- **A21:** ranking features

## 3. Variables and units

| Symbol | Meaning | Units |
|---|---|---|
| $c$ | a 30 m grid cell | |
| $z_c$ | elevation of cell $c$ | m |
| $a_c$ | aspect of cell $c$ (direction the slope faces) | degrees from north |
| $g$ | grade, $100 \times$ rise / run | % |
| $D = (b, L, T)$ | a design: base station $b$, set of lifts $L$, set of trails $T$ | |
| $\mathrm{km}(D)$ | total length of the union of trail centre-lines | km |
| $\mathrm{km}_k(D)$ | the same, for difficulty class $k \in \{\text{green}, \text{blue}, \text{black}\}$ | km |
| $m_k = \mathrm{km}_k / \sum_j \mathrm{km}_j$ | difficulty share by length | fraction |
| $t_k$ | target share: $(0.2, 0.4, 0.4)$ | fraction |
| $s_i(D)$ | score of objective term $i$ | 0 to 1 |
| $w$ | weight vector, $w_i \ge 0$, $\sum_i w_i = 1$ | |
| $J(D; w)$ | objective value | 0 to 1 |

## 4. Method

### 4.1 Candidate menu (`skimodel/candidates.py`)

The optimiser picks from a fixed menu instead of drawing trails freely.

- **Stations** (226 points):
  - summits: local maxima in a 450 m window;
  - junctions: a 450 m lattice of gentle points, grade ≤ 35 %;
  - 3 candidate base sites (A17).
- **Lifts** (705 options): straight lines between stations that meet the limits of A15. From each bottom station the model keeps the biggest-rise option in each of 8 compass directions, then the best 5.
- **Trails** (6,791 options): for each lift top and each class $k$, a least-cost downhill path on the grid to several lower stations.
  - Each step from $p$ to $q$ has horizontal length $d$ (m) and downhill grade $g = 100 (z_p - z_q)/d$. Steps more than 2 % uphill are not allowed.
  - Step cost:

$$\text{cost}(p \to q) = d \left(1 + 40 \frac{\max(0,\, g - g^{\text{hi}}_k)}{100} + 2 \frac{\max(0,\, g^{\text{lo}}_k - g)}{100}\right)$$

  - Here $[g^{\text{lo}}_k, g^{\text{hi}}_k]$ is the class's grade band (A12). Being steeper than the class allows costs a lot; being too gentle costs a little. So green searches find switchbacks and black searches follow the fall line.
  - Three extra rounds repeat the search on a randomly perturbed cost surface to find other lines down the same face.
  - Each path is then **rated** by its steepest section (A12). The rating can differ from the class it was searched for.

### 4.2 Objective function (`skimodel/objective.py`)

$$J(D; w) = \sum_{i=1}^{7} w_i \, s_i(D)$$

| $i$ | Term | $s_i(D)$ |
|---|---|---|
| 1 | skiable km | $1 - e^{-\mathrm{km}/120}$, so each extra km is worth less than the last |
| 2 | vertical | $\min\!\left(1, \dfrac{\max_{\ell \in L} z_{\text{top}(\ell)} - z_b}{1400\ \text{m}}\right)$ |
| 3 | snow quality | length-weighted mean of the snow index (A16) over the trail cells |
| 4 | run variety | $H(p)/\ln 5$, where $p$ is the share of runs in the length bins 0–1, 1–2, 2–3, 3–4.5 and over 4.5 km, and $H$ is Shannon entropy ("main slopes of varying lengths") |
| 5 | Olympic | $\min(1, \text{largest single-run drop} / 800\ \text{m})$; 800 m is the minimum vertical for a men's downhill |
| 6 | mix match | $1 - \tfrac12 \sum_k \lvert m_k - t_k \rvert$ |
| 7 | lift economy | $e^{-C/200}$, where $C$ is total lift cost in \$M (A15) |

**Hard constraints** (not weighted): $\mathrm{km} \ge 160$; $\lvert m_k - t_k \rvert \le 0.10$ for every $k$ (A13); the network is connected.

### 4.3 Optimiser (`skimodel/optimize.py`)

The optimiser is greedy. It starts from a base and repeats one of two moves:

- **(a)** add a trail from a chosen lift's top down to a point already in the network;
- **(b)** add a lift whose bottom is in the network, together with one trail from its top back down.

These moves keep every lift reachable from the base and every lift top able to ski back to it. A trail must add at least 50 % new length, so near-duplicates are not counted as extra runs.

At each step the optimiser applies the move with the largest $J(D; w) - 2\,\mathrm{viol}(D)$, where

$$\mathrm{viol}(D) = \frac{\max(0,\, 160 - \mathrm{km})}{160} + \sum_k \max(0,\, \lvert m_k - t_k \rvert - 0.10)$$

It stops when the design meets the constraints and no move improves the score. All three base sites are tried and the best result is kept.

### 4.4 Step 2: weight limits from real resorts (`skimodel/weights.py`)

Real resorts publish what they built, not their priorities, so their data can't give the weights directly. It can say which weights are **realistic** (A19).

The model samples 200 weight vectors uniformly (A20) and optimises a design for each. It keeps a weighting only if that design's acres per lift, km per lift and acres per vertical foot all fall within the 5th to 95th percentile of the 16 North American resorts in `data/ski_slope_comparison.csv`. The weight limits are the range each weight takes across the weightings that pass.

### 4.5 Step 3: why not the "average" configuration (`skimodel/consensus.py`)

A design is a set of yes/no choices, so averaging designs gives fractions ("0.37 of a lift"). Rounding those back to yes/no does not, in general, give a connected network, 160 km or the right mix. What can be averaged is the score, because $J$ is linear in $w$:

$$\mathbb{E}_w\big[J(D; w)\big] = J\big(D; \bar w\big), \qquad \bar w = \text{mean of the admissible weightings}$$

So the design with the best average score is the optimal design for $\bar w$. The model computes it, adds it to the pool of all admissible optimal designs $\mathcal P$, and chooses the design with the smallest worst-case relative regret:

$$R(D, w) = \frac{\max_{D' \in \mathcal P} J(D'; w) - J(D; w)}{\max_{D' \in \mathcal P} J(D'; w)}, \qquad D^\ast = \arg\min_{D \in \mathcal P} \ \max_{w \in \mathcal A} R(D, w)$$

where $\mathcal A$ is the set of admissible weightings. The model also reports **trail frequency**, the share of admissible designs that contain each trail. It shows which parts of the mountain get developed whatever the weights.

### 4.6 Step 4: ranking (`skimodel/ranking.py`)

Several design terms (snow index, run variety, lift cost) need trail-level data that real resorts don't publish. So the ranking uses a score with the same form, built from features every resort in the spreadsheet has:

- vertical (m)
- skiable acres
- slope km
- lifts
- peak elevation (m)
- mix deviation $\tfrac12 \sum_k \lvert m_k - t_k \rvert$ (lower is better)

Each feature is scaled to 0–1 over the comparison set (A21). For 5,000 uniform weightings $v$, each resort's score is $v \cdot \tilde x_r$, where $\tilde x_r$ is its row of scaled features. The model reports each resort's median rank and 90 % rank interval, and whether any real resort is at least as good as ours on every feature.

## 5. Results

See [results/RESULTS.md](results/RESULTS.md), which also shows the figures. At the time of writing:

- **Design:** 232 km in 102 runs, split 21 / 40 / 39, 15 lifts, 4,139 ft of lift-served vertical. Its worst-case regret is 7.3 %.
- **Weight limits:** 177 of 200 weightings were admissible. 19 rejected weightings leaned on lift economy or skiable km, which produced more km of trail per lift than any real resort. 4 put almost no weight on lift economy, which produced too many lifts for the acreage.
- **Ranking:** median rank 5 of 17 against the spreadsheet resorts (90 % interval 1 to 8). No real resort is at least as good on every feature.

[results/README.md](results/README.md) describes every output file and its columns.

## 6. Sensitivity checks

- **Design weights:** the worst-case regret of the chosen design over all admissible weightings (7.3 %).
- **Ranking weights:** the 90 % rank interval.
- **Comparison set:** ranked against a different and larger set (35 resorts from Wikipedia, adding run count and snowfall), the design's median rank falls to 17 of 36. The difference comes mostly from the larger set's bigger resorts and from our trail-only acreage (A14). The rank depends a lot on which resorts are compared and how acreage is counted.

## 7. Sanity checks

- **Grid:** 30 m spacing, 594 × 490 cells, 64,595 inside the outline.
- **Elevation:** 4,800 to 9,697 ft inside the outline. This matches the problem's 4,750 ft drop to within 1 %.
- **Trail ratings:** median hardest-section grades of rated trails are 24 % (green), 35 % (blue) and 51 % (black). Each sits inside its band.
- **Lift lengths and costs:** lifts are 0.6 to 3.6 km long, at $7 M to $19 M each. That is the right order for detachable chairs.
- **Tests** (`tests/test_model.py`): the mix score is 1 at 20/40/40; the variety score is 0 for identical runs and 1 for an even spread; $\mathbb E_w[J] = J(\bar w)$ numerically; the best design has zero regret.

## 8. Limitations

- **Greedy optimiser:** not guaranteed optimal. Minimax regret over the pool partly compensates. An integer program would need the mix and variety terms linearised.
- **Trails** are 30 m-grid centre-lines with no width, turn or grooming model (A12).
- **Lifts** are straight lines with no capacity model (A15).
- **Ranch outline** is approximate, so area totals are good to about ±15 % (A11).
- **Base sites** are chosen from terrain alone: no roads or water (A17).
- **Skiable acres** count cut trails only (A14), which understates acreage next to real resorts.

## 9. Problem Part 4: skier-mix check (added by the team, see docs/PROBLEM.md)

**Question.** A survey says customers will be 50 % beginner, 35 % intermediate and 15 % advanced. Without changing the trail mix, can the recommended design accommodate them?

**Method** (`skier_mix.py`; assumptions A14, A22–A25). Each part serves the problem Part 4 question.

1. **Who can ski what (A22).** Beginners ski only green trails, intermediates green and blue, advanced skiers everything.
2. **Who can reach what.** For each group, a graph search over the design's lifts (up) and the trails that group can ski (down). It finds the lifts and trails the group can reach from the base and get back from.
3. **Terrain capacity (A23).** For group $g$,

   $$\mathrm{cap}_g = \sum_k A_{g,k}\, d_k$$

   where $A_{g,k}$ is the acreage of class $k$ that group $g$ can reach (acres, A14) and $d_k$ is the planning density (skiers per acre at one time).
4. **Maximum skiers at once.** With customer shares $p_B, p_I, p_A$, beginner-reachable terrain is part of intermediate-reachable terrain, which is part of all terrain. So $N$ skiers fit exactly when

   $$p_B N \le \mathrm{cap}_B, \qquad (p_B + p_I) N \le \mathrm{cap}_I, \qquad N \le \mathrm{cap}_A$$

   This is Hall's condition for nested sets, so $N_{\max} = \min\!\left(\dfrac{\mathrm{cap}_B}{p_B}, \dfrac{\mathrm{cap}_I}{p_B + p_I}, \mathrm{cap}_A\right)$.
5. **Comparison.** $N_{\max}$ for the survey mix is compared with $N_{\max}$ for a typical market mix of 20 / 60 / 20 (A24).
6. **Lift check (A25, unverified).** Each group's share of riders is compared with its share of usable lifts.

**Result** ([results/SKIER_MIX.md](results/SKIER_MIX.md)): **no.**

- Beginners can reach only about 6 of the 41 km of green trail, on 2 of the 15 lifts.
- Under the survey mix the mountain holds at most about 1,700 skiers at once, against about 4,200 for a typical market. That is 60 % less, and beginner terrain is the limit.
- If all the green were within beginners' reach, the loss would be only 13 %. So the shortfall comes mainly from where the green trails sit, not from the 20 % share.

## 10. Code map

| File | Role |
|---|---|
| `run.py` | Runs steps 1–8 and writes `results/` and `figures/objective_weights/` |
| `skimodel/config.py` | **Every tunable number**, with the reason for its value |
| `skimodel/terrain.py` | Load the elevation CSV; slope, aspect, snow index |
| `skimodel/candidates.py` | Stations, lift options, trail paths (least-cost path-finding) |
| `skimodel/objective.py` | $s_i(D)$, $J(D; w)$, constraint check (reference implementation) |
| `skimodel/optimize.py` | Greedy builder (vectorised copy of the objective formulas) |
| `skimodel/weights.py` | Weight sampling, real-resort envelope, admissibility |
| `skimodel/consensus.py` | Trail frequency, regret, minimax choice |
| `skimodel/ranking.py` | Rank distribution vs the spreadsheet resorts |
| `skimodel/report.py`, `skimodel/plots.py` | `RESULTS.md` and figures |
| `skier_mix.py` | Problem Part 4 skier-mix check (run after `run.py`); writes `results/SKIER_MIX.md` |

**Notes for people and AI agents editing this code:**

- `objective.evaluate()` and `optimize.GreedyBuilder.build()` compute the same formulas, so change both together.
- Grid rows grow northward and columns grow eastward. A cell's flat id is `row * ncols + col`.
- Seeds are in `config.py`, so runs are deterministic.
