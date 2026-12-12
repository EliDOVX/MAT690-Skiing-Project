# Design note: base and lift placement

**Status:** proposal, for the team's decision on A52 (platform and lift layout, deferred). Nothing here changes the plan. Written 2026-12-12 by Claude (vigilant-mccarthy session) from a discussion with a team member, who asked: should the base be central, low and flat; where should lifts go (for example near the boundaries between green, blue and black terrain); how many lifts; must everything connect back to the main base, or can there be other end points; and should this be modeled as a graph.

Data used: the team's elevation and boundary files (A37, A38), the provided resort comparison (`data/ski_slope_comparison.csv`), and the outputs of [`models/development_area/`](../../models/development_area/README.md). No outside sources.

## 1. The base

"Central, low and flat" is mostly right, but the three pull against each other, and each needs sharpening.

| Criterion | Sharper version | Why |
|---|---|---|
| Low | At the **bottom of the ski terrain**, with nearly all of it above the base and draining to it | Every trail ends at the base or a lift bottom (docs/plan/2_optimization.md, Section 2.3). Terrain below the base can't be skied back to it without an extra lift. |
| Flat | A **large** gentle patch, with green terrain next to it | The base holds the lodge, lift bottoms, parking and a beginner area. Beginners should reach green terrain without harder trails (A60). |
| Central | Short **lift and ski distance** to most terrain, not the middle of the map | A central point on a mountain is usually high up. Bases are usually at the foot of a fan of terrain. |

Other things to consider: road access (the highway and Mountain Green are on the NE side), avalanche runout and flood-prone stream bottoms, and the finish of the Olympic downhill, which usually ends near the base and so needs 800 to 1,100 m of drop above it (A55).

**On this ranch** ([models/development_area/results/base_candidates.csv](../../models/development_area/results/base_candidates.csv)): the largest gentle patch (201 acres under 15 % grade, about 1,682 m, NE side) is the lowest large site, has 92 % of the developable area above it, and has 1,224 m of vertical above it. But it is not central: the median distance to the developable area is 4.0 km and the 90th percentile 7.3 km. The best central site is 88 acres at 1,752 m, 2.7 km median, with 19 % of the area below it. Suggestion: the NE site as the base and the central site as a mid-mountain lift hub, not a second base.

## 2. Where lifts go

"Near the boundary between green, blue and black terrain" is close. More precisely:

- **Lift tops (platforms) on ridges or shoulders,** so trails can leave on more than one side. Each top needs at least one way down at the easiest level the lift is meant for. A top just above where gentle ground turns steep serves two levels, which is the color-boundary idea.
- **Lift bottoms where trails meet:** valley floors, benches, the base.
- **One main level per lift, set by height.** On this ranch the lower 30 % of the vertical (below about 1,900 m) is about one third green, one third blue and one third black by 50 m chunk; above about 2,040 m, 74 % to 99 % of chunks are black ([models/development_area/results/slope_by_height.csv](../../models/development_area/results/slope_by_height.csv)). So beginner lifts are short ones on the gentle NE ground at the base, blue lifts serve the lower-middle band, and expert lifts the upper mountain.
- **Already in the plan:** lifts are straight, hand-placed, don't cross, and have a keep-out zone at the bottom (A32, A53).

## 3. How many lifts

From the 16 North American resorts in the provided comparison ([models/development_area/results/lift_count_benchmarks.csv](../../models/development_area/results/lift_count_benchmarks.csv), made by `models/development_area/lift_counts.py`; "low" and "high" are the 25th and 75th percentiles):

| Basis | Resorts (25th / median / 75th percentile) | Lifts it implies for us |
|---|---|---|
| Lifts per resort | 12 / 18.5 / 24 | |
| km of trail per lift | 6.6 / 9.3 / 9.7 | 160 km: 17 to 24 (median 17). 200 km: 21 to 30 |
| skiable acres per lift | 134 / 200 / 274 | 5,500 acres: 20 to 41 (median 28) |

Our target is trail length (at least 160 km), so trail length per lift is the better basis: about **17 to 24 lifts**. Resort lift counts include beginner surface lifts. One possible split: 2 to 3 beginner lifts at the base, 2 to 3 lifts in a chain from the base up to the main ridge, and about 12 to 15 lifts serving their own groups of trails.

## 4. Must everything connect back to the main base?

**Yes, but not necessarily by skiing straight to it.** A second end point is fine: a low point in a far valley where trails meet, with a lift back up. It has no lodge or parking, so it is not a second base; in the plan's terms it is just another lift bottom. The rule is only that nothing is a dead end: from every point, a skier can get back to the base.

This matters here because the developable area is about 9 km north to south with the base at the north end, so southern trails will mostly end in southern valleys, each needing a lift back up.

## 5. The lift-and-trail network as a graph

**Nodes:** the base $b$, lift bottoms, platforms, and trail junctions (where a branch leaves or joins).
**Directed edges:** a lift goes up and needs no ski ability. A trail goes down and has a color $c \in \{1, 2, 3\}$ (green, blue, black).

For each ability level $\ell$, let $G_\ell$ be the graph with every lift and only the trails of color at most $\ell$. Three checks:

1. **Everything returns.** In $G_3$, every node can be reached from $b$, and $b$ can be reached from every node; that is, $b$'s strongly connected component is the whole graph. This rules out dead-end valleys and lifts nobody can reach. The plan says lifts must carry skiers back up (Section 2.2) but has no check for it.
2. **Effective color.** This is already A60. A trail's effective color is the smallest $\ell$ for which its start can be reached from $b$ in $G_\ell$, raised to its own color if that is harder. A60 computes it as a minimax path.
3. **Way back at each level.** A60 checks only the way to a trail. The matching check for the way back: the end of a trail of effective color $\ell$ can reach $b$ in $G_\ell$. A60 notes that A63 (Part IV) still needs a way back; this check supplies it.

**Cost:** checks 1 and 3 are two breadth-first searches per level (one forward from $b$, one backward to $b$), six in all. That is cheap enough to run after every move of the annealing, or only on the final map.

**Measures for comparing two or three hand-drawn lift layouts (for A52 and its sensitivity check):** km of trail per lift (resorts: 6.6 to 9.7 km), lift-served vertical, the number of lift rides needed from the base to reach each trail, and the share of green length that beginners can reach and return from.

## Suggested tasks (added to docs/TASKS.md)

- Decide whether to add check 1 (everything returns) and check 3 (way back) to the pass/fail conditions, or only report them for the final map.
- Use the lift-count range above (17 to 24) when placing lifts for A52.
