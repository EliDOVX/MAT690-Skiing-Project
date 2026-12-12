# Trail width: what was considered and why the model uses one fixed width

Design note, 2026-12-10. Written by Claude (Evan's objective-model session) at Evan's request, from that day's discussion with Evan. The decision itself is in [`docs/DECISIONS.md`](../DECISIONS.md). The assumptions it supports are A29, A31 and A39 in [`docs/ASSUMPTIONS.md`](../ASSUMPTIONS.md).

> **Update 2026-12-11:** the single 45 m width was replaced by an assigned corridor width by trail type (main slopes and branch trails) around each center line. The corridor is a margin for the trail builders, who choose the actual width inside it, not a decided trail width (docs/DECISIONS.md; A64, with A65 and A66 still to choose; A31, A39 and A67 retired). The evidence below is still the reason width isn't a modeled parameter.

## Decision in one paragraph

Every run is $w = 45$ m wide. Width is not optimized, and it does not change a trail's difficulty rating, which comes from slope only (A29). The value is the median width of 380 runs at 7 real resorts. Real-resort data gives no support for "narrower is harder": where width and difficulty are linked at all, harder runs are *wider*. A random-width sensitivity check on the final map will show how much the results depend on width (Section 6).

## 1. Why width matters at all

The problem lists width among the factors that affect a trail's rating (docs/PROBLEM.md). In our model, width affects three things:

- **Footprint:** each trail covers a strip of width $w$ around its centre line, used for the no-overlap check (A31). Wider trails take more ground, so fewer trails fit.
- **Acreage:** skiable area is $A = \sum_i w_i L_i$, where $w_i$ and $L_i$ are trail $i$'s width (m) and length (m).
- **Rating:** only if width is allowed to change the color. In the adopted model it does not (A29).

## 2. Why letting the optimizer choose width failed

If width is a decision variable and nothing in the objective pushes back, the optimizer drives it to a bound. Which bound depends on what the objective rewards:

- An earlier model in this repo (`models/trail_design/`, archived A26; removed from main 2026-12-12; in git history at commit eda133c) let each trail pick 20, 40 or 60 m, and most trails ended up at 20 m, because narrow trails fit more trails on the mountain.
- In the team's own test, with terms rewarding variety, trails became unrealistically wide.

Either way, the width the model reports is set by the bound, not by anything real. This is why the plan already called width "a free variable with nothing to limit it" (docs/plan/1_objective.md, Section 8.2).

## 3. Alternatives considered, and why each was dropped

| Alternative | How it would work | Why it was dropped |
|---|---|---|
| Hard bounds on an optimized width | Optimizer chooses $w \in [31, 71]$ m | The optimizer sits at one end, so this is a constant in disguise. |
| Cost or penalty term | Width costs clearing or grooming money | Needs a weight that converts dollars to "quality". That weight would decide the width, and we would be inventing it. |
| Cleared-area budget | Total trail area capped | The optimizer always uses the whole budget, so the cap decides the width. No source for the cap. |
| Width from expected traffic | Busier trails are wider | Circular (traffic depends on the network being built) and needs a skier-flow model. Too complex. |
| Width classes chosen by the search | Narrow, standard or wide per trail, with narrow-and-steep rated harder | The difficulty trade-off it relies on is not supported by data (Section 4). |
| Width from slope, $w(s)$ | Width as a clamped linear function of local slope $s$, e.g. 32 m to 69 m between $s = 6\,\%$ and $40\,\%$ | Width shows no consistent relation to slope at real resorts (Section 4), so the formula has no basis. |
| Width from terrain shape | Width = how far you can go sideways before the ground tilts too much | Needs the 10 m grid; real width is set mostly by trees and clearing, so it can't be checked; several unsourced thresholds. |
| Effective-steepness bump | Rate on $s_{\text{eff}} = s + \beta \max\!\left(0, \frac{w_{\text{ref}} - w}{w_{\text{ref}}}\right)$, so narrow trails rate harder | No data supports narrower being harder (Section 4); $\beta$ would be unverified. With one constant width, $w = w_{\text{ref}}$ and the bump is zero anyway. |
| Correct the 20/40/40 mix afterwards with width | Widen borderline trails to make them easier, narrow others to make them harder | Same unsupported width–difficulty link; only fixes small gaps; risks looking like a fudge. |
| Width by land cover | Wide on open ground, cut-trail width in forest | Supported in principle (Section 5), but adds data and parameters for an effect the sensitivity check is expected to show is small. Kept as an idea for future work. |
| The 50 / 35 / 15 visitor mix | Size trails for the survey's skier mix | Evan, 2026-12-10: the team is not meant to use that data in the model. |

## 4. Evidence from real resorts

Seven resorts publish per-trail length $L$ and slope area $A$ in their master development plans (data/trail_widths_7_resorts.csv, sources in data/README.md). Width is $w = A/L$. Roads and cat-tracks (under 15 m) are removed. The table gives the Spearman rank correlation $r_s$ of width with the trail's rating and with its maximum grade ($r_s = +1$: harder always wider; $0$: no link; $-1$: harder always narrower). Produced by `data/scripts/trail_widths_7_resorts.py`, written to data/trail_width_correlations.csv.

| Resort | Runs | $r_s$ (rating) | $r_s$ (max grade) | Median run width |
|---|---|---|---|---|
| Tahoe Donner (CA) | 23 | $+0.83$ | $+0.83$ | 27 m |
| Wolf Creek (CO) | 84 | $+0.55$ | $+0.45$ | 46 m |
| Arctic Valley (AK) | 14 | $+0.53$ | $+0.44$ | 85 m |
| Loveland (CO) | 87 | $+0.36$ | $+0.32$ | 61 m |
| Mount Sunapee (NH) | 50 | $+0.01$ | $+0.07$ | 34 m |
| Eldora (CO) | 42 | $-0.01$ | $+0.22$ | 29 m |
| Aspen Mountain (CO) | 80 | $-0.11$ | $-0.04$ | 51 m |
| Pooled (within-resort ranks) | 380 | $+0.25$ | $+0.26$ | 45 m (half between 31 and 71 m) |

![Width vs difficulty at 7 resorts](../../figures/trail_width/width_vs_rating_7_resorts.png)

*Figure: Spearman correlation of run width with difficulty rating at each resort, with a 95 % interval from the Fisher transform $z = \operatorname{artanh} r_s$, standard error $1/\sqrt{n-3}$. The dashed line is the pooled value. Made by `data/scripts/trail_widths_7_resorts.py` from data/trail_widths_7_resorts.csv.*

What it shows:

- **No resort rates narrower runs harder.** The only negative value (Aspen, $-0.11$) is not distinguishable from zero ($p = 0.32$).
- **Four resorts have harder runs wider.** Their expert terrain is open bowls, faces and glades; their easy runs are cut through forest.
- **Three resorts show no link.** They are mostly cut trails.
- **Typical width varies a lot between resorts** (27 m to 85 m), with mountain size and tree cover rather than difficulty.
- **Roads and cat-tracks** are the one consistent narrow class, about 12 m. Our model has no separate road type, so they are left out.

## 5. The ranch's own terrain

To see whether the "harder is wider" pattern could apply here, the ranch outline (data/bounded_area_outline.csv) was overlaid on ESA WorldCover 2021, a 10 m satellite land-cover map (https://esa-worldcover.org). That data is not added to the repo, because the model does not use it.

- Inside the outline, 78 % of the ground is tree cover and 22 % is open, mostly grassland. WorldCover counts Gambel oak and maple scrub as trees.
- Below 8,000 ft, about 82 % is tree cover.
- Above 8,000 ft (about 6.9 km², 13 % of the ranch), 55 to 70 % is open. There, steep ground (grade at least 40 %) is more open (61 %) than gentler ground (46 to 48 %).
- Across the whole ranch, black-grade ground is not more open than green-grade ground (22 % vs 26 %).
- A simple test for steep concave basins above 8,000 ft found three small ones, 12 to 16 ha each.
- The peaks, at about 9,700 ft, are below the usual Wasatch treeline, so the open ridge reflects wind, sun and soil rather than altitude.

So runs off the open upper ridge could be wide, while most runs lower down would be cut through trees. Any width–difficulty link here would come from where the open ground is, not from difficulty itself.

## 6. Sensitivity check (planned, if time allows; Evan, 2026-12-11)

Width is not tied to anything the model optimizes, so the check is whether the results change when widths vary realistically. It runs once the final map exists (task in docs/TASKS.md, Part 3; code to go in `models/resort/analysis/width_sensitivity.py`).

1. **Random widths.** Give each trail $i$ a width $w_i$ drawn at random, with replacement, from the 380 real run widths. Repeat 200 times. For each draw, record total trail area $A = \sum_i w_i L_i$, the overlap between trail footprints, and the problem Part 2 ranking.
2. **Fixed alternatives.** Rerun the full optimization once with every trail at 31 m and once at 71 m (the lower and upper quartiles of real run widths), to see whether the layout itself changes.

If the ranking and the pass/fail checks barely move, width does not drive the results, and one fixed width is justified.

## 7. Suggested wording for the paper

> Real ski areas set trail width mainly by tree cover, clearing cost and design intent. At seven resorts with published trail tables, narrower runs are not rated harder. Our model therefore rates difficulty by slope alone and gives every run the median real width of 45 m. A sensitivity check with widths drawn from the real distribution shows how much the results depend on this choice. Choosing exact widths for individual runs would need on-the-ground data, such as tree cover and lidar surveys, which is beyond this model.

## Limitations

- The resort tables were read from PDFs by an automated reader. Totals match where the plans print them, but single-digit errors are possible.
- "Slope area" can include skiable ground next to the cut trail, so $w = A/L$ is an average, not a measured cut width.
- Seven resorts, mostly in Colorado, is a small sample. It is enough to show there is no consistent "narrower is harder" relation, but not enough to fit a width model.
