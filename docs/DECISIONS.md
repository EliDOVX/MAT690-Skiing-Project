# Team decisions

Decisions made by the humans on the team. Agents may record a decision only if a human stated it, and should say who stated it and when.
- 2026-12-08, Evan: Add a Part IV to the problem. A market survey says customers are 50% beginner, 35% intermediate and 15% advanced. Without changing the design's trail-difficulty distribution, evaluate quantitatively whether the resort can accommodate this population. Recorded in docs/PROBLEM.md.
- 2026-12-09, the team (in the setup session): Adopt the optimization plan in [docs/optimization_plan.md](optimization_plan.md) for the Part I model. In short:
  - Separate pass/fail conditions from quality terms, and measure quality as variety.
  - Platforms, base and lifts are placed by hand by a stated rule; trails can cross under lifts.
  - Main slopes run from platforms to the base or lift bottoms, and branch trails run from existing trails.
  - Trails are guide-point lines.
  - Olympic courses are chosen automatically first and locked.
  - Simulated annealing with penalties that grow during the run, then repair, a strict hill-climb, and a strict pass/fail check.
  - Runs are combined by the medoid (the most typical valid map), using footprint overlap on a grid.
  - The objective variables themselves are **not yet decided** (Section 1 of the plan).
