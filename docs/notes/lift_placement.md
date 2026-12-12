# Design note: base and lift placement

**Status:** proposal, for the team's decision on A52 (platform and lift layout, deferred). Sections 5 and 6 follow a team member's direction of 2026-12-12 (two phases; a lift-only graph); everything else is a proposal. Nothing here changes the plan documents. Written 2026-12-12 by Claude (vigilant-mccarthy session) from a discussion with a team member, who asked: should the base be central, low and flat; where should lifts go (for example near the boundaries between green, blue and black terrain); how many lifts; must everything connect back to the main base, or can there be other end points; and should this be modeled as a graph.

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

## 5. Two-phase plan (team member, 2026-12-12)

The model is built in two phases:

1. **Phase 1, the resort layout:** the base, the lifts, and the valid area where trails may go. This note and `models/development_area/` belong here.
2. **Phase 2, the trails:** the trail optimizer (docs/plan/2_optimization.md, Sections 3 to 8, worked on by a teammate) takes the phase 1 layout as fixed input and finds the trails.

This matches step 1 of the plan's pipeline (docs/plan/2_optimization.md, Section 1: place platforms, base and lifts first) and makes it a separate piece of work with a fixed hand-off.

### 5.1 What phase 1 hands to phase 2

| File (proposed) | Contents | Phase 2 uses it as |
|---|---|---|
| `base.csv` | base point: lat, lon, elevation | an end point for main slopes |
| `lifts.csv` | one row per lift: id, bottom and top (lat, lon, elevation), length, vertical, intended level (green, blue or black) | tops are the platforms (start of every main slope); bottoms are end points (docs/plan/2_optimization.md, Section 2) |
| `valid_area.csv` | the area trails may use: the A38 boundary, or the reduced area of A70 and A71 if the team adopts it | the "inside the property" condition |
| `lift_graph.csv` | the ski links of Section 6 (from a lift top to a lift bottom or the base, with the easiest level at which the link is possible) | a check that each platform can be skied down to an end point |

Elevation stays A37 throughout. Phase 2 needs nothing else from phase 1.

## 6. The lift graph

Only lifts are drawn as lines, so the graph has lifts as its only edges.

**Nodes:** the base $b$ and each lift's bottom and top terminals. **Edges:** one directed edge per lift, from its bottom up to its top.

With lifts alone, no skier gets from one lift's top to another lift's bottom; trails do that, and trails are phase 2's job. Phase 1 can't draw trails, but it can check that a trail is **possible** there, from the terrain alone. Call that a **ski link**.

- **Ski link** from a lift top $u$ to a lift bottom or the base $v$, at level $\ell$: there is a path on the elevation grid (A37), inside the valid area, from $u$ to $v$ that goes downhill at every step with every step's grade at most the level's limit. The limits are $g_{\max} = 0.25$ for green, $0.40$ for blue and $0.80$ for black, the problem's color bands with A41's 80 % maximum. The easiest such $\ell$ is the link's level.
- **How it is computed:** one breadth-first search over the grid from each lift top per level, moving only to lower neighbouring cells within the grade limit. With about 20 lifts and 3 levels that is about 60 searches on a 1,786 × 1,303 grid, a few seconds.
- A ski link is a guarantee that phase 2 *can* connect the two points, not a trail. Phase 2 still chooses the trails.

**Checks on a layout** (with $L_\ell$ the graph of all lifts plus the ski links of level $\ell$ or easier):

1. **Everything returns.** In $L_3$, every terminal can be reached from $b$, and $b$ can be reached from every terminal. That is, $b$'s strongly connected component is the whole graph. No dead-end valleys and no unreachable lifts.
2. **Each lift serves its level.** A lift meant for level $\ell$ has its top reachable from $b$ in $L_\ell$, and from its top a level-$\ell$ ski link leads down to the base or to a lift bottom from which $b$ can be reached in $L_\ell$. In particular the beginner lifts form a green loop with the base. This is the phase 1 counterpart of A60's effective color: if it fails, every trail from that lift has a harder effective color than intended.
3. **The Olympic downhill fits.** At least one lift top has a ski link to a point 800 to 1,100 m lower (A55), as the plan's Section 2.1 requires.
4. **Plan rules (A32, A53):** lifts are straight, don't cross, and their terminals lie inside the valid area.

Checks 1 and 2 are two breadth-first searches per level on the small lift graph (about 40 nodes).

**Measures for comparing layouts** (for A52 and its sensitivity check): number of lifts (resorts suggest about 17 to 24, Section 3), lift-served vertical, the share of the valid area within ski reach of some lift top (the cells a downhill path from a top passes through), and the number of lift rides from the base to each top.

## 7. How the lifts could be chosen

**Chosen 2026-12-12 (team member): option (b), on the reduced area, with lifts by level.** Built in [models/layout/](../../models/layout/README.md). The two options were:

- **(a) By hand with a stated rule**, as the plan says now (Section 2.1): tops on ridges and shoulders, bottoms at gentle points where valleys meet, then checked with Section 6. Simple; the rule is a judgement call that needs a sensitivity check (a second layout).
- **(b) A small automatic choice.** Make candidate lifts from candidate bottoms (gentle cells where valleys meet, and the base) to candidate tops (ridge and summit cells), keeping those within length and crossing rules. Then add lifts one at a time, each time taking the one that adds the most new area within ski reach while keeping checks 1 and 2 true, until the area is covered or the count reaches the resort range. This is a greedy cover. It is more work, but it is reproducible and takes the judgement out of A52.

## Suggested tasks (added to docs/TASKS.md)

- Use the lift-count range above (17 to 24) when placing lifts.
