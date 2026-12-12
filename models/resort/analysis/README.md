# models/resort/analysis: Problem Part 4 skier-mix check

`skier_mix.py` answers Problem Part 4 (docs/PROBLEM.md): can the resort, with its trail mix unchanged,
accommodate customers who are 50 % beginners, 35 % intermediates and 15 % advanced? It implements A63
([docs/plan/3_analysis.md](../../../docs/plan/3_analysis.md)) and nothing more.

## Method in one paragraph

Each ability group skis only its colors (beginners green; intermediates green and blue; advanced all).
Each color's trail acres $A_k$ times a planning density $d_k$ (skiers per acre at one time) gives its
capacity $C_k$. The most skiers the trails hold for a mix with beginner share $f_1$ and
beginner-plus-intermediate share $f_2$ is
$$N_{\max} = \min\left(\frac{C_g}{f_1},\ \frac{C_g + C_b}{f_2},\ C_g + C_b + C_k\right).$$
The survey mix is accommodated if its $N_{\max}$ is at least that of a typical 20 / 60 / 20 market.

| Symbol | Meaning | Units | Value / source |
|---|---|---|---|
| $A_k$ | trail area of color $k$ (effective color, A60) | acres | planned: 20 / 40 / 40 of the total; map: length × corridor width |
| $d_k$ | planning density | skiers per acre at one time | green 12, blue 6, black 4 (low end of Aspen Skiing Company, 2018, Table II-3: novice 12–25, intermediate 6–15, advanced 4–10); high-end check 25 / 15 / 10 |
| $f_1$, $f_2$ | beginner share; beginner + intermediate share | – | survey 0.50, 0.85; typical market 0.20, 0.80 (Aspen Table IV-4, grouped) |

## How to run

```bash
python models/resort/analysis/skier_mix.py
```
Planned case, before a map exists: trail area split 20 / 40 / 40. Every capacity scales with total trail
area, so the results are per 100 acres of trail and the answer does not depend on trail length or width.

```bash
python models/resort/analysis/skier_mix.py --trails models/resort/results/<run>/trails.csv --name <run> --w-main <m> --w-branch <m>
```
A finished map: reads the `trails.csv` that models/resort/run.py writes (columns `effective_color`,
`length_m`, `kind`). With the corridor widths (A65, A66) it gives absolute numbers; without them, shares
by length. Tested on the teammate's development run `run_w0_s1` (development values, so not kept): it
read the file and gave 15 / 41 / 44 by length and 32 % fewer skiers for the survey mix.

## Outputs

| File | What it holds |
|---|---|
| `results/skier_mix_<name>.md` | the answer, table, figure and sensitivity in words |
| `results/skier_mix_<name>.csv` | one row per density set × customer mix. Columns: `densities`, `customer_mix`; `green_acres`, `blue_acres`, `black_acres` (trail area, acres or per 100 acres); `cap_green`, `cap_blue`, `cap_black` ($C_k$, skiers); `limit_beginner`, `limit_beginner_intermediate`, `limit_all` (the three terms of $N_{\max}$); `max_skiers_at_once` ($N_{\max}$); `binding` (the group whose limit is smallest); `share_of_capacity_used` ($N_{\max} / \sum C_k$); `beginners_per_green_acre_at_max` |
| `figures/resort/skier_mix_<name>.png` | customer shares vs capacity shares by ability |

## Result for the planned 20 / 40 / 40 mix

See [results/skier_mix_planned.md](results/skier_mix_planned.md). In short: not fully. Per 100 acres of
trail the survey mix fits 480 skiers at once against 600 for a typical market (20 % fewer; 27 % fewer at
high-end densities), and beginners are the binding group. Green holds 37.5 % of the trails' skier
capacity but beginners are 50 % of customers. Holding 600 would take 25 % more green area, or 15
beginners per green acre instead of 12.

## Limits

- One resort's densities are applied to another; skiers at one moment, not per day.
- Terrain only: lifts, lodges and parking are not checked (A63 dropped the lift check).
- A green trail with no green way back down still counts as green until trails.csv carries that (A63 step 1).
