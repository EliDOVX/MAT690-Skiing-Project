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
- 2026-12-09, the team (in the setup session): Provisional objective for the Part I model, recorded in Section 1.2 of [docs/optimization_plan.md](optimization_plan.md).
  - Pass/fail conditions: inside the property, at least 160 km, connected, no overlap, skiable grade, rated by steepest section, mix near 20/40/40, Olympic courses, and a turn-sharpness limit (a maximum change of direction per distance, so switchbacks are still allowed).
  - Quality terms:
    - Closeness to 20/40/40.
    - Length variety within each color.
    - Number of trails.
    - Spread across the mountain.
    - Either trail consistency or steepness variety within each color (open).
    - Twistiness, measured as variety in how closely trails follow the fall line. Kept provisionally, to be tested for correlation with difficulty and steepness.
  - The paper will analyze the final map against conventional wisdom (Section 10.3 of the plan).
- 2026-12-09, the team (in the setup session): Quality term Q5 is trail consistency: the share of each trail's length whose grade falls within its own color's band, averaged over trails by length. Steepness variety within each color isn't optimized; it's reported as a check. Details in docs/optimization_plan.md, Section 1.2.
