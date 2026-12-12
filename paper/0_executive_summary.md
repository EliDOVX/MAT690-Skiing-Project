## Executive Summary

*Draft, 2026-12-12: to be reviewed by the team.*

A group of investors wants to turn the Wasatch Peaks Ranch in Utah, about 13,000 acres, into one of the top ski resorts in North America and a possible future Winter Olympics site. We were asked to design its ski trails (Problem Part 1), to rank the design against existing North American resorts (Problem Part 2), and to check whether it can serve a market of $50\%$ beginners, $35\%$ intermediates and $15\%$ advanced skiers without changing its trail mix (Problem Part 4).

**Our approach.** We built a computer model that draws trails directly on the ranch's elevation data from the U.S. Geological Survey.
- A trail is a path down a 30 m grid. Its color comes from its steepest 100 m stretch, using the problem's grade bands: green $6\%$ to $25\%$, blue $25\%$ to $40\%$, black over $40\%$.
- A map must pass 10 rules. For example, it needs at least 160 km of trail, a mix within 5 percentage points of $20\%$ green, $40\%$ blue and $40\%$ black, no overlapping trails, and a course for each Olympic alpine event.
- Maps that pass are scored on five quality terms: closeness to the mix, variety of main-slope lengths, number of trails, spread across the lifts, and how much of each trail stays inside its color's grade band.
- The weights of the five terms are uncertain, so we optimized the map with simulated annealing under 20 different weightings. As the final map we took the medoid of the 20 results: the map most similar to all the others.

**Problem Part 1: the design.** The final map has 160.3 km of trail in 122 trails, including 9 main slopes of different lengths, served by 14 lifts. It is $25\%$ green, $40\%$ blue and $35\%$ black. A trail counts as harder if a skier must ski a harder trail to reach it or get back down from it. All four Olympic alpine events have a course within the official vertical-drop range; the downhill drops 950 m. All 20 weightings produced a valid map, and the maps largely agree.

**Problem Part 2: the ranking.** We compared the design with the 16 North American resorts in the problem's data, one category at a time:
- **5th of 17 in vertical drop** (1,212 m);
- **4th in terrain per lift** (11.5 km of trail per lift);
- **12th in skiable area** (about 2,580 acres).

These ranks hardly change across the 20 maps. The design would be a resort with long descents and efficient lifts, packed onto less land than most of the large resorts it is compared with. Its vertical drop is also larger than that of both 2018 Olympic alpine venues.

**Problem Part 4: the skier mix.** Using published skier densities per acre and the time skiers spend on easier trails getting to and from their runs, the trails hold about as many skiers at once with the survey's customers (10,703) as with a typical market (10,401). So the resort can serve this market. But green trails fill first while most black terrain stays empty. A learning area beside the base would add beginner terrain without changing the trail mix.

**Limits.** The model leaves out snow differences, trees, construction costs and lift capacity. Its green trails are not concentrated near the base, and the lifts were placed by hand.
