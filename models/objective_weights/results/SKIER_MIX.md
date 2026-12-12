# Problem Part 4: can the design accommodate 50 % beginners?

Written by `skier_mix.py`; do not edit by hand. Question: [docs/PROBLEM.md](../../../docs/PROBLEM.md), problem Part 4.
Method: docstring of `skier_mix.py` and section 9 of [../README.md](../README.md). Assumptions A14, A22 to A25.

## Answer

**No.** The trail mix is about 21 / 40 / 39 by length, but half the customers are beginners, who can use only
green trails. With the trail mix left unchanged:

- **Too little beginner terrain within reach.** Beginners can reach only **6 of the design's
  41 km of green trail**. The rest sits higher on the mountain, above lifts and runs that
  beginners can't ski back down.
- **Capacity collapses.** At planning densities the mountain holds at most **1,676 skiers at once** with
  the survey mix, against **4,190** with a typical 20 / 60 / 20 market. That is **60 % less**.
  Beginner terrain is the binding limit in every case below.
- **Crowding.** Hosting 4,190 skiers with half of them beginners would need about **14 km of
  beginner-reachable green trail**. At that load the reachable green trails would hold **30 beginners
  per acre**, against the planning density of 12 per acre (A23).
- **Lifts.** Beginners can use **2 of 15 lifts**. If every skier rides about equally
  often (A25), those lifts carry 3.8 times their fair share of riders.
- **Placement vs amount.** If all 41 km of green were reachable by beginners, the survey mix would cost
  only 13 % of capacity (12,017 vs 13,853 skiers). So the main problem is
  where the green trails are, not the 20 % share itself.

So the resort, as designed, can't adequately serve this population. It would run at well under half its
capacity, with crowded beginner runs and lifts, while the advanced terrain sits mostly empty. Fixing this
without changing the trail mix means moving green trails within beginners' reach of the base, or adding
beginner space that doesn't count as trail (a learning area). Either is a design change, outside this question.

## Who can reach what

| group | usable_lifts | usable_trails | green_km | blue_km | black_km | green_acres | blue_acres | black_acres |
|---|---|---|---|---|---|---|---|---|
| beginner | 2 | 1 | 5.7 | 0.0 | 0.0 | 70 | 0 | 0 |
| intermediate | 15 | 31 | 40.5 | 76.0 | 0.0 | 501 | 846 | 0 |
| advanced | 15 | 63 | 40.5 | 76.0 | 80.6 | 501 | 846 | 697 |

*Usable lifts: the group can reach the bottom from the base and ski from the top back to the base on trails
it can ski. Km are union lengths (shared sections counted once). Acres use the trail widths of A14.*

## Capacity under each customer mix

| densities | customer_mix | cap_beginner_reachable | cap_intermediate_reachable | cap_all | max_skiers_at_once | binding_group | share_of_terrain_capacity_used |
|---|---|---|---|---|---|---|---|
| planning (low-end) densities | survey 50/35/15 | 838 | 11082 | 13869 | 1676 | beginner | 0.121 |
| planning (low-end) densities | typical market 20/60/20 | 838 | 11082 | 13869 | 4190 | beginner | 0.302 |
| high-end densities | survey 50/35/15 | 1746 | 25201 | 32170 | 3492 | beginner | 0.109 |
| high-end densities | typical market 20/60/20 | 1746 | 25201 | 32170 | 8729 | beginner | 0.271 |

*`cap_*` columns: skiers the terrain open to that group (and everyone below it) holds at once. `max_skiers_at_once`
is the largest N for which every group fits (Hall's condition, see `skier_mix.py`). `binding_group` is the group
whose limit is reached first.*

![Skier mix](../../../figures/objective_weights/fig6_skier_mix.png)

*Figure 6. Orange: share of customers in each ability group from the problem Part 4 survey. Grey: the typical market mix
(A24). Blue: share of the design's terrain capacity (planning densities, A23) that opens up at each level.
Green terrain is the only terrain beginners can use, and it is a much smaller share of capacity than beginners
are of customers. Made by `skier_mix.py`.*

## Sensitivity

- **Densities (A23).** With the high end of the density ranges, absolute capacity roughly doubles, but the survey
  mix still loses about the same share of capacity, and beginners are still the binding group (table above).
- **Lift rides (A25).** If beginners ride half as often as other skiers, their share of rides falls from
  50 % to about 33 %. That is still 2.5 times their share of usable lifts.
