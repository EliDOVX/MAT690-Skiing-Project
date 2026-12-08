"""
Part IV: can the recommended design accommodate a customer mix of 50 % beginner,
35 % intermediate and 15 % advanced, without changing its trail mix?

    python models/objective_weights/skier_mix.py      (after run.py; about 10 s)

Writes results/SKIER_MIX.md, results/skier_mix_groups.csv, results/skier_mix_capacity.csv
and figures/objective_weights/fig6_skier_mix.png.

Method (all assumptions are numbered in docs/ASSUMPTIONS.md):

1. Who can ski what (A22). A beginner skis only green trails, an intermediate green and
   blue, an advanced skier everything.
2. Who can REACH what. A skier of group g can use a lift only if they can reach its bottom
   from the base and get from its top back to the base on trails they can ski. A trail
   counts for group g if they can ski it and reach its start. This is a graph search on the
   design's network (lifts go up, trails go down), done once per group.
3. Terrain capacity (A23). Skiers that terrain of class k holds at one time, at the planning
   density d_k (skiers per acre):  cap = acres * d_k.
4. Maximum skiers on the mountain at once, N, for a customer mix p = (p_B, p_I, p_A).
   Access is nested (beginner terrain is part of intermediate terrain, which is part of all
   terrain), so N is feasible exactly when every "lower" group fits on the terrain open to it:
        p_B * N <= cap(beginner-reachable)
        (p_B + p_I) * N <= cap(intermediate-reachable)
        N <= cap(all)
   giving N_max = min of the three ratios. (This is Hall's condition for nested sets.)
5. Compare N_max for the survey mix with N_max for a typical market mix (A24). The drop
   is the capacity lost because the trail mix doesn't match the customers.
6. Lift check (A25). Compare each group's share of riders with the share of lifts it can use.
"""
from __future__ import annotations

import json
from collections import deque

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from skimodel.candidates import generate_candidates
from skimodel.config import DEFAULT as cfg
from skimodel.objective import M2_PER_ACRE
from skimodel.terrain import load_terrain

GROUPS = ("beginner", "intermediate", "advanced")
CLASSES = ("green", "blue", "black")
ALLOWED = {"beginner": {0}, "intermediate": {0, 1}, "advanced": {0, 1, 2}}  # A22
SURVEY_MIX = np.array([0.50, 0.35, 0.15])            # Part IV (docs/PROBLEM.md)
MARKET_MIX = np.array([0.20, 0.60, 0.20])            # A24: Aspen Mountain MDP 2018, Table IV-4
# A23: skiers per acre, Aspen Mountain MDP 2018 Table II-3, mapped to our three classes.
DENSITY_PLANNING = np.array([12.0, 6.0, 4.0])        # low end of the ranges (planning values)
DENSITY_HIGH = np.array([25.0, 15.0, 10.0])          # high end (sensitivity)


def reachable(start, edges, n):
    seen = np.zeros(n, bool)
    seen[start] = True
    q = deque([start])
    while q:
        u = q.popleft()
        for v in edges.get(u, ()):
            if not seen[v]:
                seen[v] = True
                q.append(v)
    return seen


def group_network(group, trails, lifts, C, base, n):
    """Return (usable lift ids, usable trail ids) for one ability group."""
    ok_trails = trails[trails.rated_class.isin(ALLOWED[group])]
    fwd, back = {}, {}
    def add(u, v):
        fwd.setdefault(u, []).append(v)
        back.setdefault(v, []).append(u)
    for l in lifts.itertuples():
        add(l.bottom, l.top)
    for t in ok_trails.itertuples():
        for s in set(C.trail_stations[t.id]) | {t.end}:   # a trail reaches every station it passes
            if s != t.top:
                add(t.top, s)
    from_base = reachable(base, fwd, n)
    to_base = reachable(base, back, n)                    # stations that can get back to base
    use_lifts = [l.id for l in lifts.itertuples() if from_base[l.bottom] and to_base[l.top]]
    use_trails = [t.id for t in ok_trails.itertuples()
                  if from_base[t.top] and to_base[t.end]]
    return use_lifts, use_trails


def union_km_by_class(trail_ids, C):
    """Union length (km) of the given trails, per class, so shared sections count once."""
    used = np.zeros((3, C.incidence.shape[1]), bool)
    km = np.zeros(3)
    for t in trail_ids:
        row, k = C.incidence[t], C.trails.at[t, "rated_class"]
        new = ~used[k, row.indices]
        km[k] += row.data[new].sum() / 1000
        used[k, row.indices] = True
    return km


def n_max(mix, cap_nested):
    """cap_nested = capacity reachable by beginners, by intermediates, by everyone."""
    cum = np.cumsum(mix)
    ratios = cap_nested / cum
    return ratios.min(), GROUPS[int(np.argmin(ratios))]


def main():
    res = cfg.results_dir
    T = load_terrain(cfg)
    C = generate_candidates(T, cfg, verbose=False)
    trails = C.trails.loc[pd.read_csv(res / "final_trails.csv").id]
    lifts = C.lifts.loc[pd.read_csv(res / "final_lifts.csv").id]
    st = C.stations
    bases = set(st.id[st.kind == "base"]) & (set(lifts.bottom) | set(trails.end))
    assert len(bases) == 1, bases
    base = bases.pop()
    width = np.array(cfg.objective.trail_width_m)           # A14

    rows, km_by_group = [], {}
    for g in GROUPS:
        L, Tr = group_network(g, trails, lifts, C, base, len(st))
        km = union_km_by_class(Tr, C)
        km_by_group[g] = km
        rows.append({"group": g, "usable_lifts": len(L), "usable_trails": len(Tr),
                     **{f"{c}_km": round(k, 1) for c, k in zip(CLASSES, km)},
                     **{f"{c}_acres": round(k * 1000 * w / M2_PER_ACRE) for c, k, w in zip(CLASSES, km, width)}})
    groups = pd.DataFrame(rows)
    acres = {g: km_by_group[g] * 1000 * width / M2_PER_ACRE for g in GROUPS}

    cap_rows, out = [], {}
    for label, dens in (("planning (low-end) densities", DENSITY_PLANNING),
                        ("high-end densities", DENSITY_HIGH)):
        cap_nested = np.array([(acres[g] * dens).sum() for g in GROUPS])
        for mix_label, mix in (("survey 50/35/15", SURVEY_MIX), ("typical market 20/60/20", MARKET_MIX)):
            N, binding = n_max(mix, cap_nested)
            cap_rows.append({"densities": label, "customer_mix": mix_label,
                             "cap_beginner_reachable": round(cap_nested[0]),
                             "cap_intermediate_reachable": round(cap_nested[1]),
                             "cap_all": round(cap_nested[2]),
                             "max_skiers_at_once": round(N), "binding_group": binding,
                             "share_of_terrain_capacity_used": round(N / cap_nested[2], 3)})
        out[label] = cap_nested
    cap = pd.DataFrame(cap_rows)

    # Headline numbers (planning densities).
    cp = out["planning (low-end) densities"]
    N_s, _ = n_max(SURVEY_MIX, cp)
    N_m, _ = n_max(MARKET_MIX, cp)
    # Green km beginners would need to reach to host N_m skiers at the survey mix.
    need_cap_B = SURVEY_MIX[0] * N_m
    need_green_km = need_cap_B / DENSITY_PLANNING[0] * M2_PER_ACRE / width[0] / 1000
    have_green_km = km_by_group["beginner"][0]
    total_green_km = km_by_group["advanced"][0]
    n_lifts = len(lifts)
    lift_share = groups.usable_lifts.to_numpy() / n_lifts
    beginner_density = SURVEY_MIX[0] * N_m / acres["beginner"][0]
    # Counterfactual: same trails, but every green trail reachable by beginners
    # (shows how much of the shortfall is placement rather than amount of green).
    cp_all_green = cp.copy()
    cp_all_green[0] = acres["advanced"][0] * DENSITY_PLANNING[0]
    N_s_all, _ = n_max(SURVEY_MIX, cp_all_green)
    N_m_all, _ = n_max(MARKET_MIX, cp_all_green)

    groups.to_csv(res / "skier_mix_groups.csv", index=False)
    cap.to_csv(res / "skier_mix_capacity.csv", index=False)
    fig = cfg.figures_dir / "fig6_skier_mix.png"
    _figure(cp, fig)
    headline = {"N_survey": N_s, "N_market": N_m, "loss": 1 - N_s / N_m,
                "need_green_km": need_green_km, "have_green_km": have_green_km,
                "total_green_km": total_green_km, "beginner_density": beginner_density,
                "N_survey_all_green": N_s_all, "N_market_all_green": N_m_all,
                "loss_all_green": 1 - N_s_all / N_m_all}
    _write_md(res / "SKIER_MIX.md", groups, cap, headline, lift_share, n_lifts)
    print(json.dumps({k: round(float(v), 3) for k, v in headline.items()}, indent=1))


def _figure(cap_nested, path):
    """Share of skiers each group brings vs share of terrain capacity only that group's
    'level and below' can use."""
    own = np.diff(np.r_[0, cap_nested]) / cap_nested[-1]   # capacity first opened up at each level
    x = np.arange(3)
    fig, ax = plt.subplots(figsize=(7, 3.8))
    ax.bar(x - 0.27, SURVEY_MIX * 100, 0.26, color="#e66101", label="Survey customers (Part IV)")
    ax.bar(x, MARKET_MIX * 100, 0.26, color="#9aa5b1", label="Typical market (A24)")
    ax.bar(x + 0.27, own * 100, 0.26, color="#1f5fbf", label="Terrain capacity added at this level")
    ax.set_xticks(x, ["Beginner\n(green only)", "Intermediate\n(adds blue)", "Advanced\n(adds black)"])
    ax.set_ylabel("Percent")
    ax.legend(frameon=False, fontsize=8)
    ax.grid(axis="y", alpha=0.3)
    ax.set_title("Customers by ability vs terrain capacity by level (planning densities)", fontsize=10)
    fig.savefig(path, dpi=180, bbox_inches="tight")
    plt.close(fig)


def _table(df):
    lines = ["| " + " | ".join(df.columns) + " |", "|" + "---|" * len(df.columns)]
    lines += ["| " + " | ".join(str(v) for v in r) + " |" for r in df.itertuples(index=False)]
    return "\n".join(lines)


def _write_md(path, groups, cap, h, lift_share, n_lifts):
    txt = f"""# Part IV: can the design accommodate 50 % beginners?

Written by `skier_mix.py`; do not edit by hand. Question: [docs/PROBLEM.md](../../../docs/PROBLEM.md), Part IV.
Method: docstring of `skier_mix.py` and section 9 of [../README.md](../README.md). Assumptions A14, A22 to A25.

## Answer

**No.** The trail mix is about 21 / 40 / 39 by length, but half the customers are beginners, who can use only
green trails. With the trail mix left unchanged:

- **Too little beginner terrain within reach.** Beginners can reach only **{h['have_green_km']:.0f} of the design's
  {h['total_green_km']:.0f} km of green trail**. The rest sits higher on the mountain, above lifts and runs that
  beginners can't ski back down.
- **Capacity collapses.** At planning densities the mountain holds at most **{h['N_survey']:,.0f} skiers at once** with
  the survey mix, against **{h['N_market']:,.0f}** with a typical 20 / 60 / 20 market. That is **{100*h['loss']:.0f} % less**.
  Beginner terrain is the binding limit in every case below.
- **Crowding.** Hosting {h['N_market']:,.0f} skiers with half of them beginners would need about **{h['need_green_km']:.0f} km of
  beginner-reachable green trail**. At that load the reachable green trails would hold **{h['beginner_density']:.0f} beginners
  per acre**, against the planning density of 12 per acre (A23).
- **Lifts.** Beginners can use **{int(round(lift_share[0]*n_lifts))} of {n_lifts} lifts**. If every skier rides about equally
  often (A25), those lifts carry {SURVEY_MIX[0]/lift_share[0]:.1f} times their fair share of riders.
- **Placement vs amount.** If all {h['total_green_km']:.0f} km of green were reachable by beginners, the survey mix would cost
  only {100*h['loss_all_green']:.0f} % of capacity ({h['N_survey_all_green']:,.0f} vs {h['N_market_all_green']:,.0f} skiers). So the main problem is
  where the green trails are, not the 20 % share itself.

So the resort, as designed, can't adequately serve this population. It would run at well under half its
capacity, with crowded beginner runs and lifts, while the advanced terrain sits mostly empty. Fixing this
without changing the trail mix means moving green trails within beginners' reach of the base, or adding
beginner space that doesn't count as trail (a learning area). Either is a design change, outside this question.

## Who can reach what

{_table(groups)}

*Usable lifts: the group can reach the bottom from the base and ski from the top back to the base on trails
it can ski. Km are union lengths (shared sections counted once). Acres use the trail widths of A14.*

## Capacity under each customer mix

{_table(cap)}

*`cap_*` columns: skiers the terrain open to that group (and everyone below it) holds at once. `max_skiers_at_once`
is the largest N for which every group fits (Hall's condition, see `skier_mix.py`). `binding_group` is the group
whose limit is reached first.*

![Skier mix]({ '../../../figures/objective_weights/fig6_skier_mix.png' })

*Figure 6. Orange: share of customers in each ability group from the Part IV survey. Grey: the typical market mix
(A24). Blue: share of the design's terrain capacity (planning densities, A23) that opens up at each level.
Green terrain is the only terrain beginners can use, and it is a much smaller share of capacity than beginners
are of customers. Made by `skier_mix.py`.*

## Sensitivity

- **Densities (A23).** With the high end of the density ranges, absolute capacity roughly doubles, but the survey
  mix still loses about the same share of capacity, and beginners are still the binding group (table above).
- **Lift rides (A25).** If beginners ride half as often as other skiers, their share of rides falls from
  50 % to about 33 %. That is still {0.333/lift_share[0]:.1f} times their share of usable lifts.
"""
    path.write_text(txt)


if __name__ == "__main__":
    main()
