# Designing Wasatch Peaks Ranch: modeling paper draft

> Draft of 2026-12-12: cover page, AI Use Statement and Sections 1 to 5. Copy of the working Claude Doc (https://claude.ai/artifact/H8zP5MSxiTHqX8wjzwVP3A); the paper is submitted as a Google Doc. If the two differ, the doc is newer. Sections 6 to 8 and the Executive Summary wait for the model run.

## Cover page

**Designing Wasatch Peaks Ranch: An Optimized Ski Resort Layout and Its Ranking Among North American Resorts**

- **Course:** MAT690 Mathematical Modeling, Winter 2026–2027 (Dr. Schofer)
- **Problem:** HiMCM 2017 Problem B, "Ski Slope" (COMAP, 2017), with a teacher-added question on the skier mix (Problem Part 4)
- **Team:** Evan, Maxwell, Alex, Eli *(add surnames)*
- **Submitted:** *(submission date)*

**How this paper refers to things.** The contest's questions are called Problem Part 1 to Problem Part 4. Everything else is named by its section number (Section 1 to Section 8) or its topic. Assumptions are numbered A1 to A14 in Section 2, and the rules for a valid map are numbered R1 to R12 in Section 4.

## AI Use Statement

**AI tools used**

- **Claude (Anthropic), through Claude Code and claude.ai Projects.** Used in several working sessions, each on one task, inside the team's shared GitHub repository. *(Teammates: add any other tool you used, for example ChatGPT or Copilot, and what for.)*

**Nature and purpose of AI assistance**

- **Modeling:** Claude reviewed the team's first list of model variables and pointed out problems, for example that the standard deviation of trail lengths grows whenever trails get longer, so it does not measure variety. It suggested replacements, such as an evenness measure, which the team then discussed and chose from.
- **Research:** Claude found and read public sources (ski area master plans, the FIS competition rules, USGS elevation data) and recorded each page used.
- **Coding and data analysis:** Claude wrote the scripts that prepare the elevation grid and the property boundary, and the analysis of trail widths at seven real resorts. It also wrote two earlier trial models whose results shaped the final plan.
- **Writing:** Claude drafted the planning documents and parts of this report from the team's decisions. The team edited them.

**Evaluation and verification**

- **Humans made every decision.** The repository keeps a decisions file where only team members' choices are recorded, with who decided and when. AI suggestions went into the model only after a team member approved them.
- **Suggestions were changed or rejected.** Examples: the team rejected letting the optimizer choose trail widths after a trial pushed them to extremes; the team chose its own rule for beginner access over Claude's suggested pass/fail check; and the team decided not to use the Problem Part 4 survey mix inside the design.
- **Checks on data and sources:** every data file was checked against the problem's own numbers (the boundary gives 12,939 acres against "almost 13,000"; the elevation data gives a 4,724 ft drop against "4750"). Source quotes and page numbers were recorded so a team member could check them. *(Note what was checked by hand.)*
- **Rule on past solutions:** the class does not allow seeking published solutions to this problem. Early on, one AI web search named the contest; its result list showed links to past papers. None were opened, and this was logged in the repository on 2026-12-07.
- **Understanding:** each team member read every section and can explain the model without AI.

## Executive Summary

*To be written last, once the results are in (one page at most). It answers three questions: what problem we investigated, what mathematical approach we took, and what our most important findings and conclusions are.*

## 1. Problem restatement and overview

### 1.1 The problem

A group of investors wants to turn Wasatch Peaks Ranch, an almost 13,000-acre property in Peterson, Utah, into a top North American ski resort that could one day host the Winter Olympics (COMAP, 2017). We are asked four questions:

- **Problem Part 1:** design the ski area. It must have main slopes of varying lengths, plenty of trails, at least 160 km of slopes in total, and about 20 % beginner, 40 % intermediate and 40 % difficult terrain.
- **Problem Part 2:** rank the design against existing North American resorts.
- **Problem Part 3:** a memo to the investors. Our course does not require it, so this paper leaves it out.
- **Problem Part 4 (added by our teacher):** a survey says 50 % of customers will be beginners, 35 % intermediate and 15 % advanced. Without changing the design's mix of trails, can the resort serve these customers?

### 1.2 Key terms

This paper assumes no knowledge of skiing. These terms are used throughout.

- **Grade:** how steep the ground is, written as a percent: vertical rise divided by horizontal distance, times 100. A grade of 100 % rises 1 m for every 1 m across, which is a 45° angle. A grade of 25 % rises 1 m every 4 m.
- **Trail colors:** North American resorts rate trails by difficulty. The problem's rule of thumb (COMAP, 2017):

| Color | Meaning | Grade |
| --- | --- | --- |
| Green (circle) | Beginner | 6 % to 25 % |
| Blue (square) | Intermediate | 25 % to 40 % |
| Black (diamond) | Difficult | 40 % and over |

- **Trail:** a marked route skied downhill. The problem uses "slopes" and "trails" for the same thing; this paper says trail.
- **Lift:** a chairlift that carries skiers uphill in a straight line. It needs no skiing ability.
- **Platform:** the top of a lift, where skiers get off. **Lift bottom:** where skiers get on.
- **Base:** the main area at the bottom of the resort, where skiers arrive.
- **Main slope:** a trail that starts at a platform and ends at the base or a lift bottom.
- **Branch trail:** a trail that splits off another trail partway down and ends lower down.
- **Map:** one complete design: every trail and lift, drawn on the property.

### 1.3 Our approach

There are millions of possible maps, so we cannot compare them all by hand. Instead, we turn "a good ski resort" into a score and let a computer search for the map with the best score. The model has three stages, kept separate:

1. **The objective (Section 4).** We write down the rules every acceptable map must follow (for example, at least 160 km and the 20/40/40 mix), and a score that rates how good an acceptable map is. The score adds up five measures of variety, each multiplied by a weight that says how much it matters.
2. **The search (Section 5).** People reasonably disagree on how much each measure matters. So we pick many different sets of weights. For each set, a search method called simulated annealing finds a high-scoring map. Of all the maps found, we keep the most typical one.
3. **The analysis (Sections 6 and 7).** We rank the final map against real resorts (Problem Part 2) and test whether it can serve the survey's skier mix (Problem Part 4).

The inputs are public elevation data for the property and its official boundary (Section 3). Every choice we made along the way is listed with its reason in Section 2.

## 2. Assumptions and justifications

Every model simplifies reality. This section lists the simplifications we chose and why each is reasonable. Each reason is a source, data, a calculation or a check. One assumption (A12) is a value judgement that no data can confirm, and we label it **unverified**. The numeric settings of the rules and the score are justified where they are used, in Sections 4 and 5.

### 2.1 Data and the property

**A1. The ground is described by one public elevation dataset.** We use the U.S. Geological Survey's 1/3 arc-second elevation model, a grid of ground heights about 10 m apart, and no other elevation data (U.S. Geological Survey, 2024, 2026).

- It is the standard public elevation data for the United States, and the two files we use are dated versions that never change, so anyone can rebuild our inputs exactly.
- Check: on this data the ranch drops 4,724 ft from its highest to lowest point. The problem says "a 4750 foot drop" (COMAP, 2017).

**A2. The property is the boundary drawn on the provided topographic map.** We take the outline straight from the map file's own drawing layer, not traced by hand. It has three main pieces, minus one parcel the map marks as not part of the ranch. Three small detached parcels are left out.

- Check: the outline encloses 12,939 acres. The problem says "almost 13,000 acre\[s\]" (COMAP, 2017).
- The detached parcels total 110 acres (under 1 %). Trails or lifts there could not connect to the resort without leaving the property.

**A3. The map is placed correctly on the ground.** The map file stores its own position on the Earth, and we use it as given.

- Check: the map's printed contour lines (lines of equal height) match the elevation data best with no shift at all, out of every shift up to 300 m in any direction. The three clearly readable spot heights agree within 2.1 m.
- The map and the elevation data use slightly different models of the Earth's shape. The difference is a few meters (National Geodetic Survey, n.d.), less than half the spacing of the elevation grid, so we ignore it.

### 2.2 How trails are rated

**A4. A trail's color is set by its steepest sustained section.** We apply the color bands in Section 1.2 to the steepest 100 m stretch of the trail (the exact rule is R5 in Section 4).

- The problem says grade is "the primary consideration" and that "a trail will be rated by its most difficult part" (COMAP, 2017).
- Real resorts rate a run by its sustained steepness. Short steeper pitches do not change the rating (Arapahoe Basin Ski Area, 2025, p. 14).

**A5. Grade is the only thing that changes a rating.** The problem also lists width, sharp turns, grooming and roughness. We hold each of these fixed so it cannot change a rating:

- **Width:** not modeled (A6).
- **Sharp turns:** not allowed (rule R10, Section 4).
- **Grooming** (machine-smoothing the snow): every trail is groomed.
- **Roughness:** the elevation grid cannot see moguls or rocks.

**A6. Trail width is not modeled.** Each trail is drawn as a center line with a strip of fixed width around it, called a **corridor**: 70 m for main slopes and 45 m for branch trails (R9 in Section 4). The corridor is room reserved for the builders, who choose the actual width inside it.

- Real resorts do not rate narrow trails as harder. Across 385 runs at seven resorts, the correlation between width and difficulty rating is about +0.25: where there is any link, harder runs are wider, such as open expert bowls (data from seven master plans, for example Loveland Ski Area, 2013, and Aspen Skiing Company, 2018).
- Width is a free choice, not set by the land. When an earlier trial version of our model was allowed to choose widths, it pushed them to extremes to fit in more trails.

**A7. The 20/40/40 mix is measured by length.** Each color's share is its share of total trail length, not of the number of trails.

- The mix requirement sits next to "at least 160 km of slopes", a length (COMAP, 2017), and the problem's comparison spreadsheet reports each resort's mix in km.
- Counting trails instead would let many short trails of one color meet the mix while most of the length is another color.

**A8. A trail only counts as easy if beginners can reach it.** A branch trail can be green but split off a black trail. Only a skier able to ski black can get there. So for the mix and for Problem Part 4, each trail counts at its **effective color**: the harder of its own color and the hardest color a skier must ski on the easiest way to reach it from the base. Section 4.3 gives the exact rule.

- The mix exists so each ability group gets its share of terrain. A green trail that only expert skiers can reach serves no beginner.
- In one of our trial designs, only 6 of 41 km of green trails could be reached by a beginner.
- This departs from how resorts sign their trails (by the trail's own steepness, A4). The map still shows each trail's own color; the effective color is only used for counting.

### 2.3 Lifts, platforms and the Olympics

**A9. Lifts are straight lines placed by hand.** Each runs from a lift bottom (or the base) to a platform. Lifts do not cross each other. Trails may pass under lift cables but not through the area around a lift bottom.

- Placing lifts by hand keeps the computer search small.
- A chairlift's cable runs straight between its two end stations. Master plans list every lift as one straight span (Loveland Ski Area, 2013, p. IV-3; Wolf Creek Ski Area, 2012, pp. 23, 49–50).
- Trails under lifts are normal: four of seven master plans we read list runs named "Liftline" (for example Eldora Mountain Resort, 2011; Mount Sunapee Resort, 2020).

**A10. Platforms, the base and lift bottoms are placed by hand by a stated rule.** At least one platform is high enough for an Olympic downhill race. Every main slope starts at a platform.

- Fixed start and end points make the maps from different searches comparable, which the final step of the search needs (Section 5.8).
- *(The placement rule is still being chosen by the team.)*

**A11. "Could host the Olympics" means the alpine ski races.** The map must contain one course for each alpine race (downhill, super-G, giant slalom, slalom) whose vertical drop fits that race's official range (R7, Section 4).

- The problem asks for slopes and trails; the alpine races are the Olympic events held on such slopes (International Ski and Snowboard Federation \[FIS\], 2026). Jumping, cross-country and park events use purpose-built venues.
- The problem only says the resort "could perhaps" host the Olympics, so turning this into a yes/no rule is our interpretation.

### 2.4 What makes a map good

**A12. A better resort has more variety (unverified).** Among maps that follow all the rules, the better one offers more variety in difficulty, trail length, number of trails and location on the mountain, and its trails ski like their color.

- The problem defines "top resort" only through its listed requirements. Our view is that a varied resort appeals to more kinds of skiers.
- No data can confirm this, so it is unverified. We test its effect by searching under many different weightings (A14) and reporting how much the final map changes.

**A13. Each trail should have a consistent grade that matches its color.** This is a stated ski-area design principle: "each run must have a relatively consistent grade corresponding with the identified ability level" (SE Group, 2024, p. 7). It is the basis of the fifth score term, Q₅ (Section 4.4).

**A14. Every acceptable weighting is equally likely.** The weights in the score are drawn at random, with every allowed combination equally likely.

- Nothing in the problem or the data says one reasonable weighting is better than another. Any other choice would need a reason we do not have.

## 3. Data: terrain and boundary

The model uses two data files for the land: an elevation grid (A1) and the property boundary (A2). Two smaller datasets about real resorts set some of the rule values and are used for the ranking.

### 3.1 The elevation grid

- **What it is:** a table of ground heights, in meters, at points on a regular grid of latitude and longitude, from the U.S. Geological Survey (2024, 2026).
- **Size:** 1,786 rows by 1,303 columns, about 2.3 million heights, covering the whole property plus 1 km around it.
- **Spacing:** points are 1/3 of an arc-second apart in each direction. On the ground that is 10.3 m north–south but only 7.8 m east–west, because lines of longitude get closer together away from the equator.
- **Limit:** it is bare-earth data. It shows the ground, not trees, rocks or buildings.

**Distances on the ground.** To measure grades we need distances in meters between two points given by latitude φ and longitude λ (in radians). We treat the Earth as a sphere of radius R = 6,371,000 m. With φ̄ the average latitude of the two points, the east–west distance Δx, the north–south distance Δy and the straight-line distance d are

$$
\Delta x = R\cos\bar\varphi\,\Delta\lambda, \qquad \Delta y = R\,\Delta\varphi, \qquad d = \sqrt{\Delta x^2 + \Delta y^2}
$$

- The cos φ̄ factor shrinks east–west distances away from the equator, which is why the grid cells are not square.
- **Check:** one grid step north is 6,371,000 × (1/3 × π/648,000) = 10.3 m, and one step east is 10.3 × cos 41.06° = 7.8 m, matching the spacing above.
- Using a sphere instead of the Earth's true, slightly flattened shape changes distances by under 0.3 %. A 40 % grade would read at most 40.1 %.

**Heights between grid points.** Trail points rarely fall exactly on a grid point. We estimate the height there by **bilinear interpolation**: a weighted average of the four surrounding grid points, where closer points count more. If the point sits a fraction u of the way across the cell (east–west) and a fraction v of the way up (north–south), and the four corner heights are z₀₀, z₁₀, z₀₁ and z₁₁, then

$$
z(u,v) = (1-u)(1-v)\,z_{00} + u(1-v)\,z_{10} + (1-u)\,v\,z_{01} + u\,v\,z_{11}, \qquad 0 \le u, v \le 1
$$

- At a corner the formula gives that corner's height exactly. At the center of the cell (u = v = 1/2) it gives the average of the four corners.
- **Why not just take the nearest grid point:** on the steepest allowed ground (80 %), being up to 5 m from the nearest point could shift the height by about 4 m. Over a 100 m stretch that is a 4-point error in grade, enough to move a trail from one color to the next.

**Worked example.** Two points 0.0009° apart in latitude and 0.0005° in longitude, at 41.06° N, are Δy = 100.1 m and Δx = 41.9 m apart, so d = 108.5 m. If their heights differ by 43.4 m, the grade between them is 43.4 / 108.5 = 40 %: the edge between blue and black.

### 3.2 The property boundary

- **Source:** the outline as drawn in the topographic map provided with the problem (COMAP, 2017). The map file is a GeoPDF, which stores the map's position on the Earth, so each corner of the outline converts directly to latitude and longitude.
- **Shapes used:** three main pieces, which sit within 70 m of each other and together form the ranch, minus one small parcel inside them that the map marks as not part of the ranch (A2).
- **Rule:** a point is on the property if it lies inside one of the three main pieces and not inside the excluded parcel.

### 3.3 Checks against the problem statement

| Quantity | Our data | Problem statement |
| --- | --- | --- |
| Property area | 12,939 acres | "almost 13,000 acre\[s\]" |
| Highest to lowest point | 4,724 ft | "a 4750 foot drop" |
| Map position (contour test) | best fit at 0 m shift | not stated; checked against the elevation data (A3) |

### 3.4 What the terrain allows

Inside the boundary, the share of ground in each color's grade band is:

- **Green band (6 % to 25 %):** 33 %
- **Blue band (25 % to 40 %):** 26 %
- **Black band (over 40 %):** 40 %
- Shares are rounded, so they do not add to exactly 100 %.

The blue band is the scarcest, while the target asks for 40 % blue. A trail can still hold a blue grade across steeper ground by crossing the slope at an angle instead of pointing straight down it. If the ground's steepness is S and the trail runs at angle θ to the straight-down direction (the **fall line**), the trail's grade is g = S cos θ. For example, a trail crossing 50 % ground at 45° has a grade of 50 % × 0.71 = 35 %, which is blue. So the 20/40/40 mix is achievable.

### 3.5 Data on real resorts

- **The problem's comparison spreadsheet** (COMAP, 2017): 16 North American resorts and 3 Olympic venues, with top and bottom elevation, skiable area, km of each color and number of lifts. Used for the ranking (Section 6).
- **Wikipedia's comparison table** of North American resorts (Wikipedia contributors, n.d.): number of runs and skiable area for 35 resorts. Used to set what counts as a typical number of trails (Q₃, Section 4.4).
- **Seven ski area master plans** (for example Loveland Ski Area, 2013; Wolf Creek Ski Area, 2012): official planning documents that list every run's length, width and steepness, 385 runs in all. Used for the corridor widths, the minimum trail length and the grade limits (Section 4).

## 4. The objective: what makes a map acceptable and how it is scored

This section answers Problem Part 1's question "what is a good design?" in two layers:

- **Rules (Section 4.2):** yes/no conditions. A map that breaks any rule is not a valid ski area and is thrown out.
- **Score (Section 4.4):** a number from 0 to 1 that ranks the valid maps. Higher is better.

Keeping these apart matters. A rule like "at least 160 km" is a requirement, not something to trade off: a map with a great score but 150 km is still unacceptable.

### 4.1 How a map is described

- Each trail is a chain of **guide points** joined by straight segments, like a connect-the-dots drawing. Moving the points changes the trail's path.
- Each trail has a **corridor** of fixed width w around its center line: 70 m for main slopes, 45 m for branch trails (A6).
- Colors are never chosen. The model computes each trail's color from the ground under it (R5).

We use this notation:

- Trails are numbered i = 1, 2, …, N. Trail i has length Lᵢ in meters, measured along the ground. The total length is L = L₁ + L₂ + … + Lₙ.
- Each trail has an **own color** cᵢ (from its steepness, R5) and an **effective color** cᵢ\* (from its steepness and how it is reached, Section 4.3).

### 4.2 The rules for a valid map

| No. | Rule | Value | Main reason |
| --- | --- | --- | --- |
| R1 | Inside the property | boundary of Section 3.2 | Problem statement |
| R2 | Total trail length | at least 160 km | Problem statement |
| R3 | Connected | every trail starts at a platform or on a trail, and ends at the base, a lift bottom or a trail | A resort must be skiable from top to bottom |
| R4 | Minimum trail length | 100 m | Stops tiny connectors counting as trails |
| R5 | Rated by steepest 100 m | see below | A4 |
| R6 | Skiable grade | 6 % to 80 % everywhere | Problem's green floor; industry maximum |
| R7 | Olympic courses | one per alpine race, drop in the official range | A11 |
| R8 | Mix near 20/40/40 | each color within 5 points of its target | Problem says "approximately" |
| R9 | Corridor widths | 70 m main, 45 m branch | Real resorts' run widths |
| R10 | No sharp turns | turning radius at least w/2 | Corridors cannot fold over themselves |
| R11 | No overlap | corridors do not overlap | Trails must be separate |
| R12 | Lift keep-out zone | no corridor within 50 m of a lift bottom (**unverified**) | Room for lift lines |

The rules that need more than one line of explanation follow.

**R5: grade and color.** Ground is never perfectly even, so a trail's grade is averaged over a 100 m window. With s the distance along the trail (m) and z(s) the height there (m), the grade at point s is

$$
\bar g(s) = \frac{\lvert z(s - 50) - z(s + 50) \rvert}{100}
$$

The trail's own color is the color band (Section 1.2) of its largest window grade.

- **Why a window:** resorts rate a run by its "maximum sustained gradient"; short steeper sections do not change the rating (Arapahoe Basin Ski Area, 2025, p. 14).
- **Why 100 m:** each height in the data has an error of about 2.5 m. The window grade uses two heights, so its error is about √2 × 2.5 / ℓ for a window of length ℓ. That is 7 points of grade at ℓ = 50 m but 3.5 points at ℓ = 100 m, well inside the 15-point-wide blue band.
- **Example:** a 400 m trail at 30 % with one 40 m pitch at 50 %. Its steepest 100 m window holds the whole pitch plus 60 m of 30 % ground: (40 × 0.50 + 60 × 0.30) / 100 = 38 %. The trail is blue: the short pitch does not make it black.

**R6: skiable grade.** Below 6 % skiers stop moving (the problem's lower edge of green, COMAP, 2017). Above 80 % is beyond expert terrain (SE Group, 2024, p. 16). At the seven resorts in our data, 99 % of runs have a maximum grade under 79 %.

**R7: Olympic courses.** Each race has an official range of vertical drop, set by the international ski federation (FIS, 2026, arts. 701.1, 801.1, 901.1, 1001.1). We use the men's ranges, because the women's minimum is never higher, so a men's course can also host a women's race by starting lower.

| Race | Vertical drop (m) |
| --- | --- |
| Downhill | 800 to 1,100 |
| Super-G | 400 to 650 |
| Giant slalom | 300 to 450 |
| Slalom | 180 to 220 |

The ranch's drop of 4,724 ft (1,440 m) is well above the downhill's maximum, so this rule restricts where courses go, not whether they fit.

**R8: the mix.** Let m\_green, m\_blue and m\_black be each effective color's share of total length, and t = (0.2, 0.4, 0.4) the targets. The rule requires each share to be within 0.05 of its target: green 15 % to 25 %, blue and black 35 % to 45 %.

- **Why 5 points:** the problem asks for "approximately" 20/40/40, stated to the nearest 10 %. A share within 5 points still rounds to its target, so any passing map can fairly be called 20/40/40.
- **Example:** 22/38/40 passes; 28/35/37 fails, because 28 % green would round to 30 %.

**R9: corridor widths.** Across the 385 runs in our seven-resort data, the middle half of widths lie between 31 m and 71 m, with a median of 45 m. Main slopes, which carry everyone coming off a lift, get 70 m (rounded upper quartile). Branch trails, which carry only the skiers who turn off, get the median, 45 m.

**R10: no sharp turns.** If a trail's center line bends around a circle of radius r, the inner edge of its corridor bends with radius r − w/2. If r < w/2 that is negative, meaning the corridor folds over itself. So the sharpest allowed turn has r = w/2.

- An arc of length s around radius r turns through s/r radians, so within any 50 m stretch a trail may turn by at most 2 × 50 / w radians.
- For a branch trail (w = 45 m), that is 2.2 radians, about 130°. A full U-turn (switchback) needs at least about 70 m of trail. Switchbacks, which green trails need on steep ground, stay possible; tight zigzags that only add length do not.

For comparison, cross-country ski trail guidance allows an inside turning radius of only 20 to 30 ft, about 6 to 9 m (New York State Department of Environmental Conservation & Adirondack Park Agency, 2018, p. 7), so our limit is not stricter than practice.

**R12: keep-out zone (unverified).** Skiers line up around a lift bottom, so trails must keep clear. A planning document gives the footprint of a small lift's stations as about 34 m by 23 m (U.S. Department of Agriculture, Forest Service, 2018, p. 23), which fits inside a 50 m circle with room to spare. We found no source for the size of the waiting area, so 50 m is a round number we chose, and it is labeled unverified.

### 4.3 Effective color: can beginners reach a trail?

Number the colors 1 = green, 2 = blue, 3 = black. A **route** to trail t is any sequence of lift rides and trails from the base to the point where t starts. Lifts need no skill, so they count as 0. The difficulty of a route is the hardest color on it. The **access color** a(t) is the difficulty of the easiest route, and the effective color is the harder of own and access color:

$$
a(t) = \min_{\text{routes } \pi \text{ to } t} \Big( \max_{u \in \pi} c(u) \Big), \qquad c^*(t) = \max\big(c(t),\ a(t)\big)
$$

- "min of max" reads: for every way to get there, find its hardest part; then pick the way whose hardest part is easiest. A computer finds this with a standard shortest-path method (Dijkstra's algorithm), with "length" replaced by "hardest color so far".
- **Example:** a lift goes from the base to platform P. From P, a green main slope G₁ and a black main slope K₁ run down. A green branch G₂ splits off K₁, and a blue branch U splits off G₁.
  - G₁ and K₁ are reached by lift only: a = 0, so they keep their own colors.
  - U is reached via G₁: a(U) = 1, so c\*(U) = max(2, 1) = blue.
  - G₂ is reached only via K₁: a(G₂) = 3, so c\*(G₂) = max(1, 3) = **black**. It is green ground, but only black-level skiers can get there.
- The effective color is used for the mix (R8), the mix score (Q₁) and Problem Part 4. The own color is used for grade rules (R6), consistency (Q₅) and the Olympic courses, because those describe the ground itself.

## 5. The search: finding a high-scoring map

Section 4 says how to score a map. This section explains how we find a map with a high score, and how we combine the results from many weightings into one final design.

### 5.1 The steps

1. **Place platforms, the base and lifts** by hand (Section 5.2).
2. **Choose the Olympic courses** automatically and lock them (Section 5.4).
3. **For each sampled weighting,** search for a high-scoring map with simulated annealing (Section 5.6), then tidy it up and check every rule strictly (Section 5.7). Each weighting gives one final map.
4. **Combine** the valid maps by choosing the most typical one, the **medoid** (Section 5.8).

### 5.2 Fixed points and lifts

- Platforms, the base and lift bottoms are placed by hand by a stated rule (A10). At least one platform is high enough for an Olympic downhill. *(The rule and layout are still to be chosen.)*
- Lifts are straight lines from a lift bottom or the base up to a platform, and do not cross (A9).
- **Main slopes** run from a platform to the base or a lift bottom. **Branch trails** start partway down an existing trail and end lower down. This keeps every trail connected (R3) without a separate check.

### 5.3 How the search changes a map

The search improves a map by making many small random changes, called **moves**. Each step makes one of five moves:

| Move | What it does |
| --- | --- |
| Nudge | Moves one guide point a short distance. The distance shrinks as the search goes on. |
| Insert point | Adds a guide point between two others, so a trail can bend. |
| Delete point | Removes a guide point (not a trail's first or last), so a trail can straighten. |
| Add trail | Draws a new main slope from a platform, or a branch from an existing trail, heading downhill at the grade of a randomly chosen color. |
| Remove trail | Deletes a trail that has no branches leaving it. Olympic courses are never removed. |

- Grades are measured at points about every 15 m along each segment, so a straight segment cannot hide a gully between its guide points. *(15 m is a working value, still to be justified.)*
- A move that would create a sharp turn (R10) is never made.

**How often to change whole trails.** Each step, with probability p\_trail the search adds or removes a trail; otherwise it picks one guide point at random from the whole map and nudges, inserts or deletes there. Suppose there are n trails with k guide points each on average, so about nk points in all.

- A given guide point is picked with probability about (1 − p\_trail) / (nk).
- A given trail gets a trail move with probability about p\_trail / n.
- Setting these equal, so each trail is about as likely to be added or removed as any one of its points is to be moved, gives

$$
\frac{p_{\text{trail}}}{n} = \frac{1 - p_{\text{trail}}}{nk} \quad\Longrightarrow\quad p_{\text{trail}} = \frac{1}{k+1}
$$

- **Example:** trails averaging 10 guide points give p\_trail = 1/11 ≈ 0.09.

### 5.4 Olympic courses come first

1. From each platform, follow the **fall line** (the steepest way down) to the base or a lift bottom.
2. Measure each route's vertical drop.
3. For each race, pick the route whose drop best fits its official range (R7).
4. Lock those routes. The search builds around them and never changes them.

**Why first:** if the Olympic rule were enforced inside the search, the search would often get stuck, because better layouts can only be reached by temporarily breaking a course. Splitting the problem into stages avoids this.

### 5.5 How each rule is enforced during the search

There are three ways to make the search respect a rule:

- **Build it in:** describe maps so the rule cannot be broken.
- **Penalty:** allow the rule to be broken, but subtract an amount proportional to how badly it is broken.
- **Repair:** fix small leftover problems at the end.

| Rule | Enforced by |
| --- | --- |
| Inside the property (R1), connected (R3), no sharp turns (R10) | Built in |
| Skiable grade (R6) | Built in where possible, otherwise penalty |
| No overlap, keep-out zones (R11, R12) | Penalty |
| At least 160 km (R2), mix (R8) | Penalty on the amount, e.g. km below 160 |
| Olympic courses (R7) | Chosen first and locked |

The penalty weight grows during the search. Early on, the search may cut corners to explore; by the end, breaking a rule costs more than it could ever gain. So the search maximizes J − λ V, where V is the total amount of rule-breaking and λ is the growing penalty weight.

### 5.6 Simulated annealing

A simple search would accept only moves that improve the score. That gets stuck on the first "hill" it climbs, even if a much higher one is nearby. **Simulated annealing** (Kirkpatrick et al., 1983) sometimes accepts a worse map, so it can walk down off a small hill and find a bigger one. The name comes from annealing metal: heating it, then cooling it slowly so its atoms settle into a strong arrangement.

Each step:

1. Make one random move (Section 5.3), and compute the change in score, Δ = new score − old score.
2. If Δ > 0 (better), accept the move.
3. If Δ ≤ 0 (worse), accept it anyway with probability

$$
P(\text{accept}) = e^{\Delta / T}
$$

4. Lower the **temperature** T slightly, for example T ← 0.999 T.

- **What T does:** when T is large, Δ/T is close to 0, so the probability is close to 1 and most worse moves are accepted: the search explores. As T approaches 0, worse moves are almost never accepted: the search only climbs.
- **Small drops are accepted often, big drops rarely.** **Example:** at T = 0.01, a move that lowers the score by 0.005 is accepted with probability e^(−0.5) = 0.61, but one that lowers it by 0.05 only with probability e^(−5) = 0.007.
- **Why it settles on good maps:** leaving a low hill needs only a short walk downhill, which is likely. Leaving a high hill needs a long walk down, which is very unlikely. Run long enough at a fixed temperature, the share of time spent at each map is proportional to e^(score/T), so as T falls, the best maps become far more likely than the rest.
- We keep the best map seen during the whole run, not the last one.
- **Limits:** annealing is not guaranteed to find the very best map; that would need impossibly slow cooling. If cooling is too fast, it freezes on a poor map. We check this by running each weighting from several starting maps and comparing the final scores (Section 6).
- **Why not an exact method:** exact methods such as linear programming need smooth, straight-line relationships. Here the choices are yes/no (is a trail there or not?) and full of jumps (a trail's color changes suddenly at 25 % and 40 %), which is exactly where search methods like annealing are the usual tool.

**Starting maps.** Each starting map is the locked Olympic courses plus trails added one at a time until the map reaches 160 km. Every weighting uses the same set of starting maps, so differences between weightings come from the weights, not from luck.

### 5.7 Finishing each run

1. **Repair** small leftover problems, such as trimming a trail end that overlaps another by a few meters.
2. **Hill-climb:** try nudging each guide point a set distance in each direction, and keep any change that improves the score and breaks no rule. When nothing helps, halve the distance and try again. Stop when the smallest distance helps nowhere. Annealing is slow at this final fine-tuning, because near the top almost every random move is rejected.
3. **Strict check** of every rule. A map that fails is thrown out and counted. If more than a few fail, the penalties are too weak or the search too short.

### 5.8 Combining the runs: the medoid

Each weighting gives one valid map. We need one final design.

- **Why not average the maps:** an average of maps contains fractions of trails, which is not a map.
- **Why not keep the trails most maps share:** the result could be disconnected, overlapping or below 160 km.
- **The medoid:** the one map that is most similar to all the others, the way a median is a typical value. It is a real map that already passed every rule.

**Measuring similarity.** Lay a grid over the property, and mark the cells each map's corridors cover. For two maps A and B, the **Jaccard index** S(A, B) is

$$
S(A, B) = \frac{\lvert A \cap B \rvert}{\lvert A \cup B \rvert} = \frac{\text{cells covered by both maps}}{\text{cells covered by either map}}
$$

- It is 1 for identical maps and 0 for maps that share no ground.
- The medoid is the map with the largest total similarity to all the others.
- **Example:** if map A covers 1,000 cells, map B covers 1,200, and 800 cells are covered by both, then S = 800 / (1,000 + 1,200 − 800) = 800 / 1,400 = 0.57.
- The same grid also measures overlap between trails for R11, so one piece of code serves both purposes.

### 5.9 Settings still to choose

These values are set from a short test run of the program and will be filled in once it exists: the 15 m sampling distance, the starting temperature and cooling rate, the number of steps, the penalty schedule, the nudge distance, the number of starting maps per weighting, and the hill-climb step sizes.

## 6. Results and ranking against other resorts

*Waits on the model run. Will cover Problem Part 2 and the results of Problem Part 1:*

- *The final design: map, total km, the mix by own and effective color, number of trails and lifts, the Olympic courses.*
- *The checks from Sections 4.6 and 5.6: term correlations, drop-one test, agreement between starting maps, how many maps failed the strict check, and a heat map of where the runs agree.*
- *Comparison with conventional ski-area design advice.*
- *The ranking against the comparison resorts. The ranking criteria are still to be chosen by the team.*

## 7. Serving the survey's skier mix (Problem Part 4)

*Waits on the model run. Will test whether the final design, with its trail mix unchanged, can serve customers who are 50 % beginner, 35 % intermediate and 15 % advanced, by comparing each group's skier capacity with its share of customers. Uses effective colors (Section 4.3).*

## 8. Strengths, weaknesses and possible improvements

*Written after Sections 6 and 7. Candidates so far:*

- *Strengths: every rule and constant has a stated source or calculation; the result does not depend on one arbitrary weighting; beginner access is built into the mix.*
- *Weaknesses: quality as variety is unverified (A12); lifts and platforms are placed by hand; width, snow, aspect, cost and trees are not modeled; the keep-out radius is unverified (R12); annealing does not guarantee the best possible map.*
- *Improvements: sensitivity checks on the main constants, if time allows; tree cover and snow data; optimizing lift positions.*

## References

Anchorage Ski Club. (2023). *Arctic Valley master plan 2023* \[Prepared by Huddle AK, SE Group, Interior Trails, & McKinley Research Group\]. https://arcticvalley.org/wp/wp-content/uploads/2024/11/231009-Arctic-Valley-Master-Plan-Final.pdf

Arapahoe Basin Ski Area. (2025). *Arapahoe Basin Ski Area master development plan* \[Prepared by SE Group\]. USDA Forest Service, White River National Forest. https://www.fs.usda.gov/media/255839

Aspen Skiing Company. (2018). *Aspen Mountain master development plan 2018*. USDA Forest Service. https://www.fs.usda.gov/media/233276

Brent Harley and Associates. (n.d.). *Big White Ski Resort master plan (draft), Section 4: Ski resort master plan*. Province of British Columbia, Mountain Resorts Branch. https://www2.gov.bc.ca/assets/gov/farming-natural-resources-and-industry/natural-resource-use/all-seasons-resorts/big-white-project-review/big\_white\_ski\_resort\_master\_plan\_draft\_section\_4.pdf

Cochran, W. G. (1954). Some methods for strengthening the common χ² tests. *Biometrics, 10*(4), 417–451. https://doi.org/10.2307/3001616

COMAP. (2017). *HiMCM 2017 problems: Problem B, Ski slope*. https://www.contest.comap.com/highschool/contests/himcm/2017problems.html

Dormann, C. F., Elith, J., Bacher, S., Buchmann, C., Carl, G., Carré, G., García Marquéz, J. R., Gruber, B., Lafourcade, B., Leitão, P. J., Münkemüller, T., McClean, C., Osborne, P. E., Reineking, B., Schröder, B., Skidmore, A. K., Zurell, D., & Lautenbach, S. (2013). Collinearity: A review of methods to deal with it and a simulation study evaluating their performance. *Ecography, 36*(1), 27–46. https://doi.org/10.1111/j.1600-0587.2012.07348.x

Ecosign Resort Planners. (2018). *Tahoe Donner phase 1–4 technical assessment and resort concept*. https://www.tahoedonner.com/wp-content/uploads/2018/05/Ecosign-Report-for-Tahoe-Donner-2018-04-24.pdf

Eldora Mountain Resort. (2011). *2011 master plan* \[Prepared by SE Group\]. https://files.skimap.org/k32v057cdjnm54pq97a24gzr15a4.pdf

Föhn, P. M. B., & Meister, R. (1983). Distribution of snow drifts on ridge slopes: Measurements and theoretical approximations. *Annals of Glaciology, 4*, 52–57. https://doi.org/10.3189/S0260305500005231

International Ski and Snowboard Federation. (2026). *The international ski and snowboard competition rules (ICR), Book IV: Joint regulations for alpine skiing* (November 2026 ed.). https://assets.fis-ski.com/f/252177/x/aaa441df78/icr-17-11-2026.pdf

Kirkpatrick, S., Gelatt, C. D., & Vecchi, M. P. (1983). Optimization by simulated annealing. *Science, 220*(4598), 671–680. https://doi.org/10.1126/science.220.4598.671

Loveland Ski Area. (2013). *Loveland Ski Area 2013 master plan*. https://skiloveland.com/wp-content/uploads/2015/07/Loveland-Ski-Area-2013-Master-Plan.pdf

Mount Sunapee Resort. (2020). *Five-year master development plan (2020–2025)*. https://www.nhstateparks.org/getmedia/329167c7-9ae7-444e-80ae-922a997b2a74/Mount-Sunapee\_2020-2025-Master-Development-Plan\_FINALpg1-55\_1.pdf

National Geodetic Survey. (n.d.). *New datums*. National Oceanic and Atmospheric Administration. Retrieved December 11, 2026, from https://geodesy.noaa.gov/datums/newdatums/index.shtml

New York State Department of Environmental Conservation & Adirondack Park Agency. (2018). *Management guidance: Cross country ski trail design, construction and maintenance on Forest Preserve lands in the Adirondack Park* \[Draft\]. https://apa.ny.gov/meeting/2018/12/StateLand/SkiTrailDraftGuidance.pdf

SE Group. (2024). *Giants Ridge mountain operations assessment*. Minnesota Iron Range Resources and Rehabilitation. https://mn.gov/irrrb/assets/2024%20Giants%20Ridge%20Mountain%20Operations%20Assessment%20FINAL\_tcm1047-767841.pdf

U.S. Department of Agriculture, Forest Service. (2018). *Environmental assessment: Alta master development plan improvement projects*. Uinta-Wasatch-Cache National Forest, Salt Lake Ranger District. https://files.skimap.org/ak1tmtvddn0la5juasuq2cm9vlyi.pdf

U.S. Geological Survey. (2024). *USGS 1/3 arc second n42w112 20240130* \[Data set\]. https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/13/TIFF/historical/n42w112/USGS\_13\_n42w112\_20240130.tif

U.S. Geological Survey. (2026). *USGS 1/3 arc second n41w112 20260519* \[Data set\]. https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/13/TIFF/historical/n41w112/USGS\_13\_n41w112\_20260519.tif

Wikipedia contributors. (n.d.). Comparison of North American ski resorts. In *Wikipedia*. Retrieved November 30, 2026, from https://en.wikipedia.org/wiki/Comparison\_of\_North\_American\_ski\_resorts

Wolf Creek Ski Area. (2012). *Wolf Creek Ski Area master development plan: Appendices*. USDA Forest Service, Rio Grande National Forest. https://www.fs.usda.gov/sites/nfs/files/legacy-media/riogrande/WCSA%20MDP%20Appendices.pdf

*Brent Harley and Associates (n.d.) and Föhn and Meister (1983) support the conventional-wisdom checks and will be cited in Section 6. Two author lines are still to confirm by hand: Aspen Skiing Company (2018) and Mount Sunapee Resort (2020).*

## Appendices

**Appendix A. Where each item lives in the team repository.** The repository numbers assumptions differently. This table lets a reader find the full entry, with every source and check.

| Paper | Repository |
| --- | --- |
| A1, A2, A3 | A37, A38, A68 and A69 |
| A4, A5 | A29 and plan Part 1, Section 2.2 |
| A6, A7, A8 | A64, A30, A60 |
| A9, A10, A11 | A32, A33, A34 |
| A12, A13, A14 | A35, A48, A36 |
| R4, R5, R6, R7 | A44, A40, A41, A55 |
| R8, R9, R10, R12 | A42, A65 and A66, A43, A53 |
| Q₂, Q₃, Q₅ constants | A46, A47, A45 |

*Appendix B (code) and Appendix C (data checks) to be added after the model run.*

### 4.4 The five score terms

Each term measures one kind of variety (A12) and runs from 0 (worst) to 1 (best). Every term is a share or peaks at a typical value, so none rewards making the resort bigger without limit; otherwise the search would simply pack the mountain with trails.

| Term | Measures | Comes from |
| --- | --- | --- |
| Q₁ | How close the mix is to 20/40/40 | Problem Part 1's mix |
| Q₂ | Variety of main-slope lengths | "Main slopes of varying lengths" |
| Q₃ | Number of trails near typical | "Plenty of trails" |
| Q₄ | Spread of trails across lifts | Less crowding, more variety of setting |
| Q₅ | Each trail skis like its color | A13 |

**Q₁: closeness to the mix.** The rule R8 only says pass or fail. Q₁ rewards getting closer. With D the distance from the target mix,

$$
D = \tfrac12 \sum_{k \in \{\text{green, blue, black}\}} \lvert m_k - t_k \rvert, \qquad Q_1 = 1 - \frac{D}{0.05}
$$

- D is the share of trail length that would have to change color to hit the target exactly. The ½ is there because every km too much in one color is a km too little in another, so each error would otherwise be counted twice.
- Any map passing R8 has D ≤ 0.05, so Q₁ runs from 0 at the edge to 1 for an exact match.
- **Example:** 22/38/40 gives D = ½(0.02 + 0.02 + 0) = 0.02, so Q₁ = 1 − 0.02/0.05 = 0.60.

**Q₂: variety of main-slope lengths.** Sort the main slopes into B = 5 length groups (bins) of equal width, from 100 m up to the longest run the terrain allows. With p\_b the share of main slopes in bin b,

$$
Q_2 = \frac{-\sum_{b=1}^{B} p_b \ln p_b}{\ln B}
$$

- The top of the fraction is the **Shannon entropy**, a standard measure of how evenly things are spread. It is largest, equal to ln B, when every bin holds the same share, and 0 when all main slopes are in one bin. Dividing by ln B scales it to 0 to 1. (If a bin is empty, its term counts as 0.)
- **Why not the standard deviation of lengths:** it is largest when trails split between very short and very long, and it grows whenever all trails get longer. Neither is "variety".
- **Why 5 bins:** a common rule for grouped counts asks for at least 5 expected in each bin (Cochran, 1954, p. 420). With a few dozen main slopes, 5 bins is the most we can fill.
- **Examples with 30 main slopes:** (6, 6, 6, 6, 6) gives Q₂ = 1.00; (12, 8, 5, 3, 2) gives 0.89; (10, 10, 10, 0, 0) gives 0.68.

**Q₃: number of trails near typical.** "Plenty of trails" is good, but too many crowds the mountain. So Q₃ is a flat-topped "trapezoid" in the number of trails N:

$$
Q_3(N) =
\begin{cases}
0 & N < 100 \text{ or } N > 350 \\[2pt]
\dfrac{N - 100}{175 - 100} & 100 \le N < 175 \\[6pt]
1 & 175 \le N \le 250 \\[2pt]
\dfrac{350 - N}{350 - 250} & 250 < N \le 350
\end{cases}
$$

- **Where the four numbers come from:** for the 25 resorts of at least 2,500 acres in Wikipedia's table, we computed runs per 1,000 acres and scaled to the ranch's 5,500 acres of potential ski slopes (COMAP, 2017; Wikipedia contributors, n.d.). The smallest, lower quartile, upper quartile and largest, rounded, are 100, 175, 250 and 350.
- **Why by area:** a resort's trail count grows with its size. Small resorts pack trails densely, and their density would not carry over to a large property, which is why they are left out.
- **Why a flat top, not a cap:** full credit across the middle half of real resorts. A hard cap would make the design sit right at an arbitrary number.
- **Example:** N = 140 gives Q₃ = 40/75 = 0.53.

**Q₄: spread across the mountain.** Each platform serves an area: the trails starting there plus their branches. With ℓⱼ the share of total length in platform j's area and P platforms,

$$
Q_4 = \frac{-\sum_{j=1}^{P} \ell_j \ln \ell_j}{\ln P}
$$

- This is the same evenness measure as Q₂. It is 1 when every lift serves the same length of trail.
- **Why it is needed:** in an earlier trial model with no such term, nearly all trails packed onto one face of the mountain.
- **Why by platform, not by compass direction:** an even spread over directions would push trails onto south-facing slopes, which lose their snow fastest.

**Q₅: trails ski like their color.** A blue trail that is mostly 10 % with one 35 % pitch is rated blue but skis like a green. For trail i, let Cᵢ be the share of its length whose window grade lies inside its own color's band. The last 50 m are left out, because trails normally flatten as they reach the bottom. Then

$$
C_i = \frac{\text{length of trail } i \text{ in its color's band (excluding the last 50 m)}}{L_i - 50}, \qquad Q_5 = \frac{\sum_i L_i\, C_i}{L}
$$

- Q₅ is the length-weighted average of the Cᵢ, so long trails count more.
- **Example:** a 600 m blue trail inside the blue band for 520 m, then at 15 % for its last 80 m, has C = 520 / 550 = 0.95. Without the 50 m exception it would be 520 / 600 = 0.87, a penalty for a normal finish.

### 4.5 The full score and the weights

The score of a map combines the five terms with weights w₁ to w₅:

$$
J = w_1 Q_1 + w_2 Q_2 + w_3 Q_3 + w_4 Q_4 + w_5 Q_5, \qquad w_j \ge 0, \quad w_1 + w_2 + w_3 + w_4 + w_5 = 1
$$

- A weight is how much one term matters. Because the weights add to 1, J is a weighted average and also runs from 0 to 1.
- **Scaling:** each term is stretched so that 0 and 1 are the worst and best values a valid map can actually reach. Otherwise a term that barely changes between maps would have no effect, whatever its weight. *(The stretching constants come from test runs that have not been done yet.)*
- **Choosing weights:** there is no correct weighting, so we sample many at random, every allowed one equally likely (A14), and run the search once for each (Section 5). *(The allowed range of each weight and the number of weightings are still to be chosen by the team. Current suggestion: each weight between 0.05 and 0.40, about 50 weightings.)*
- During the search, a penalty is subtracted from J for rules that are temporarily broken (Section 5.5).

### 4.6 What the score leaves out, and why

- **Total length, vertical drop and snow** have no term. R2 sets the minimum length, and Q₃ keeps the trail count near typical. Leaving them out keeps the model simple.
- **Width variety** was dropped: width is not modeled (A6).
- **Twistiness** (how far trails wander from straight down) was dropped. A trail's grade is g = S cos θ (Section 3.4), so cos θ = g / S. Within one color, g is held inside a narrow band, so θ is set almost entirely by the ground's steepness S. A twistiness term would only repeat what the terrain already decides.
- **Checks on the five terms** (results in Section 6): we will compute the correlation between every pair of terms across the maps found. A pair with correlation of 0.7 or more in size measures nearly the same thing (Dormann et al., 2013), and one of the pair would be merged or dropped. We will also rerun the search with each term removed in turn: if the final map barely changes, that term does nothing.
