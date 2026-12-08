"""Write results/RESULTS.md: the human-readable summary of one run (Rule 2 of CLAUDE.md)."""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from .config import Config
from .ranking import OURS

FIG = "../../../figures/objective_weights"  # relative link from results/ to the figures folder


def _md_table(df: pd.DataFrame, floatfmt: str = "{:.3f}") -> str:
    cols = list(df.columns)
    lines = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for _, r in df.iterrows():
        cells = [floatfmt.format(v) if isinstance(v, float) else str(v) for v in r]
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


def write_results_md(path: Path, cfg: Config, summary: dict, bounds, env, regret, rank, wiki,
                     m: dict, m_mean: dict, final_label: str) -> None:
    mix = m["mix"]
    ours = rank[rank.name == OURS].iloc[0]
    ours_w = wiki[wiki.name == OURS].iloc[0]
    mm = m_mean
    txt = f"""# Objective-weights model: results

Written by `run.py`; do not edit by hand. Method: [../README.md](../README.md).
Run: {summary['n_weightings']} sampled weightings, {summary['n_candidate_lifts']} candidate lifts,
{summary['n_candidate_trails']} candidate trails, {summary['runtime_s']} s.

## 1. Recommended design (Part I)

Chosen by minimax regret from the pool of admissible optimal designs (pool member `{final_label}`).

| Quantity | Value |
|---|---|
| Total trail length | {m['km']:.1f} km (requirement: at least 160 km) |
| Runs | {m['n_runs']} |
| Green / blue / black share of length | {100*mix[0]:.0f}% / {100*mix[1]:.0f}% / {100*mix[2]:.0f}% (target 20 / 40 / 40) |
| Lifts | {m['n_lifts']} (capital cost about ${m['lift_cost_musd']:.0f} M under A15) |
| Base elevation | {m['base_elev_ft']:,.0f} ft ({m['base_elev_ft']/3.28084:,.0f} m) |
| Highest lift top | {m['top_elev_ft']:,.0f} ft ({m['top_elev_ft']/3.28084:,.0f} m) |
| Lift-served vertical | {m['vertical_ft']:,.0f} ft ({m['vertical_m']:,.0f} m) |
| Longest run | {m['longest_run_km']:.1f} km |
| Largest single-run drop | {m['max_run_drop_m']:,.0f} m (men's downhill needs at least 800 m) |
| Skiable area of cut trails | {m['skiable_acres']:,.0f} acres (trails only, under A14) |
| Worst-case regret | {regret.max_regret.iloc[0]:.3f} (at most {100*regret.max_regret.iloc[0]:.1f}% below the best pool design under any admissible weighting) |

Per-trail and per-lift tables: `final_trails.csv`, `final_lifts.csv`. Map: `final_design.geojson`.

![Recommended design]({FIG}/fig1_final_design.png)

*Figure 1. Recommended design on a hillshade of the 30 m elevation grid. Trail colour is the
difficulty rating of the trail's steepest ~100 m section (A12). Orange lines are lifts (A15),
the star is the base area (A17), and the dashed red line is the approximate ranch outline (A11).
Made by `plots.design_map`.*

## 2. Data-implied weight bounds

{summary['n_admissible']} of {summary['n_weightings']} sampled weightings were admissible (A19).
Shape-ratio envelope taken from the 16 North American resorts in `data/ski_slope_comparison.csv`:

{_md_table(env.reset_index().rename(columns={'index': 'ratio'}))}

Range of each weight across the admissible weightings:

{_md_table(bounds)}

`max_if_unconstrained` is the largest value among all sampled weightings. Where it is larger than
`max`, real-resort data rules out weightings that lean that heavily on the feature.

![Weight bounds]({FIG}/fig3_weight_bounds.png)

*Figure 2. Every sampled weight vector, one row per objective term. Blue points are admissible
weightings (their optimal design has resort-like proportions) and grey points were rejected. The
black bar is the 5th to 95th percentile range of the admissible values. Made by `plots.weight_bounds_plot`.*

## 3. Aggregation across weightings

Mean admissible weight vector: {', '.join(f'{k} {v:.3f}' for k, v in summary['mean_weight_vector'].items())}.
Its optimal design maximises the average score over all admissible weightings. It has
{mm['km']:.0f} km, {mm['n_runs']} runs, {mm['n_lifts']} lifts and a {100*mm['mix'][0]:.0f}/{100*mm['mix'][1]:.0f}/{100*mm['mix'][2]:.0f} split.

The five pool designs with the lowest worst-case regret (full table: `regret_table.csv`):

{_md_table(regret.head(5))}

![Trail frequency]({FIG}/fig2_trail_frequency.png)

*Figure 3. How often each candidate trail appears in the optimal design across the admissible
weightings. Darker, thicker lines are chosen under more weightings, and trails chosen under fewer
than 10% are hidden. Made by `plots.frequency_map`.*

![Mean-weight design]({FIG}/fig5_mean_weight_design.png)

*Figure 4. The optimal design for the mean admissible weight vector, the design that is best on
average. Same legend as Figure 1. Made by `plots.design_map`.*

## 4. Ranking (Part II)

Compared with the 16 North American resorts in the problem's spreadsheet, on these features:
{', '.join(cfg.ranking.official_features)}. Ranks come from {cfg.ranking.n_samples:,} random weightings (A20, A21).

**Our design: median rank {ours.median_rank:.0f} of {len(rank)}, 90% interval {ours.rank_p05:.0f} to
{ours.rank_p95:.0f}, rank {ours.equal_weight_rank} under equal weights.** Real resorts that are at least as good on
every feature: {int(rank.dominates_ours.sum())}.

{_md_table(rank, "{:.2f}")}

![Ranking]({FIG}/fig4_ranking.png)

*Figure 5. Rank of each resort under {cfg.ranking.n_samples:,} random weightings of the ranking features. The dot
is the median rank and the bar spans the 5th to 95th percentile. Our design is in orange. Made by
`plots.ranking_plot`.*

## 5. Sensitivity checks

- **Weights (design).** The recommended design is never more than {100*regret.max_regret.iloc[0]:.1f}% below the
  best pool design under any admissible weighting (section 3).
- **Weights (ranking).** Our rank moves between {ours.rank_p05:.0f} and {ours.rank_p95:.0f} out of {len(rank)} over 90% of random ranking weightings (section 4).
- **Comparison set.** Ranked instead against the 35-resort Wikipedia table
  (`data/resorts_wikipedia_comparison.csv`, which adds run count and snowfall but uses estimated
  difficulty mixes), our design's median rank is {ours_w.median_rank:.0f} of {len(wiki)} (90% interval
  {ours_w.rank_p05:.0f} to {ours_w.rank_p95:.0f}). Full table: `ranking_wikipedia_sensitivity.csv`.
"""
    path.write_text(txt)
