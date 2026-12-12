## Executive Summary

**The problem.** A group of investors wants to turn Wasatch Peaks Ranch in Utah, an almost 13,000-acre property, into one of the top ski resorts in North America and a possible future Winter Olympics venue (COMAP, 2017). We were asked to:

- **Problem Part 1:** design the resort's trails: main slopes of varying lengths, plenty of trails, at least 160 km in total, and about 20% beginner (green), 40% intermediate (blue) and 40% difficult (black) terrain.
- **Problem Part 2:** rank the design against existing North American resorts.
- **Problem Part 4** (added by our teacher): judge whether the resort can serve a survey's skier mix of 50% beginner, 35% intermediate and 15% advanced without changing the design.

**Our approach.**

- We assume a better resort offers more variety, and that only steepness sets a trail's difficulty (Section 2).
- We use public elevation data for the ranch (Section 3). Each trail is a center line with a fixed-width corridor, and its color comes from its steepest 100 m stretch.
- A map is valid only if it passes 10 rules, including at least 160 km, the 20/40/40 mix within 5 percentage points, and one Olympic course per alpine event (Section 4). Valid maps are ranked by a score that combines five measures of variety with weights.
- Because no single weighting is correct, we use simulated annealing to find the best map for many random weightings. We then choose the medoid, the map most similar to all the others, as our final design (Section 5).

**Results.**

- **Problem Part 1:** *[final map: total km, number of trails and lifts, mix, Olympic courses, quality score.]*
- **Problem Part 2:** *[rank among the comparison resorts, and on which criteria.]*
- **Problem Part 4:** *[whether the resort can serve the 50/35/15 skier mix, and by how much it falls short or exceeds it.]*

**Strengths and weaknesses.** *[Two or three of each, from Section 8.]*
