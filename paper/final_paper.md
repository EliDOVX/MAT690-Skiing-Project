<!-- Assembled by paper/build_paper.py from the section files; edit those, then rebuild. -->

<!-- APA 7 student title page. In the Google Doc: page number 1 at the top right; no running head; everything centered; title in bold, three or four lines down from the top; one blank line between the title and the authors; double-spaced; same font as the paper. -->

**Designing a Ski Resort for the Wasatch Peaks Ranch**

Evan Garcia, Maxwell Lisuwandi, Eli Orbach, and Alex Ren

Phillips Exeter Academy

MAT\*690\*E: Math Modeling

Dr. Jarad Schofer

December 14, 2026

## Table of Contents

- AI Use Statement
- Executive Summary
- 1. Key terms
    - 1.1 How the model represents a resort
    - 1.2 Basic calculations
- 2. Assumptions
- 3. Data
    - 3.1 What the terrain allows
- 4. The objective: rules and score
    - 4.1 Two layers
    - 4.2 Rules for a valid map
    - 4.3 Effective color
    - 4.4 The five quality terms
    - 4.5 Total score
    - 4.6 What the score leaves out on purpose
- 5. Optimization
    - 5.1 Overview
    - 5.2 Platforms, terminals and lifts
    - 5.3 How a trail is drawn
    - 5.4 Fixed trails
    - 5.5 The starting map
    - 5.6 Moves and rules
    - 5.7 Simulated annealing
    - 5.8 Finishing each run
    - 5.9 One final map: the medoid
- 6. Results and ranking (Problem Part 2)
    - 6.1 The final map
    - 6.2 How much the result depends on the weighting
    - 6.3 How we rank the design
    - 6.4 Ranking result
    - 6.5 Comparison with Olympic venues
    - 6.6 The map against conventional wisdom
- 7. Skier mix (Problem Part 4)
    - 7.1 Method
    - 7.2 Result
    - 7.3 What the result means
- 8. Strengths, weaknesses and conclusion
    - 8.1 Strengths
    - 8.2 Weaknesses and possible improvements
    - 8.3 Conclusion
- References
- Appendix A. Seven master plans: trail width and difficulty
- Appendix B. Terrain
- Appendix C. Results of the 20 weightings
- Appendix D. Main slopes and Olympic courses of the final map
- Appendix E. Full ranking table
- Appendix F. Optimization progress
- Appendix G. Layout: platforms, terminals and lifts

## AI Use Statement

### AI tools used

- **Claude** (Anthropic), used through claude.ai and Claude Code. Several Claude sessions worked in the team's shared GitHub repository, each on a task the team assigned.
- No other AI tools were used.

### Nature and purpose of AI assistance

- **Mathematical modeling:** Claude proposed options for the model's structure, such as separating pass/fail rules from quality terms, the five quality terms, simulated annealing and the medoid. It wrote each option out with formulas and justification. The team chose among them.
- **Research:** Claude found public sources for the values the model needs: ski area master plans, the International Ski and Snowboard Federation's competition rules and ski area design guidance. It recorded each source and what was taken from it.
- **Data analysis:** Claude processed the U.S. Geological Survey elevation data and the property boundary into data files, and analyzed trail widths at seven resorts (Appendix A).
- **Coding:** Claude wrote the Python code for the data processing and the model, with comments and documented outputs.
- **Writing:** Claude drafted the paper sections from the team's plan, section by section, and formatted the equations, tables and APA citations.

### Evaluation and verification

- **Team decisions:** every modeling choice was made by a team member and recorded with their name and date. Claude explained each option in plain terms before any shared document was changed.
- **Suggestions modified or rejected:**
    - Claude's first full paper draft was rejected and rewritten one section at a time.
    - The list of assumptions was cut to five, and assumptions that were really modeling decisions were moved to where they are used.
    - Letting the optimization choose trail widths was rejected after a test run pushed widths to extremes. The team chose fixed corridors instead.
    - Claude's proposed check on beginner access was replaced by the effective color rule (Section 4.3).
    - Proposed constants were rounded to round numbers, and wording was simplified at the team's request.
- **Checking accuracy:** every outside fact must have a cited source. Values that could not be sourced are labeled **unverified** (Assumption 1 and the 50 m zone in Section 4.2). The elevation data was checked against the contours of the provided topographic map, and they matched to within 10 m.
- **No past solutions:** the team's repository rules forbid looking at published solutions to this contest problem. AI web searches were written about the underlying subject, never about the contest.
- **Team review:** we reviewed all AI output for this project and sent follow-up prompts about anything we did not understand or that was not well explained or justified. For example, the optimization procedure Claude first described relied only on simulated annealing (Section 5.7). We doubted that annealing alone would reliably produce a valid final map, so we added the repair and hill-climbing steps that follow it (Section 5.8).

## Executive Summary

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

## 1. Key terms

This section defines the words and basic calculations used in the rest of the paper, as our model uses them. Variables are listed in Table 1.1 at the end of the section.

### 1.1 How the model represents a resort

1. **Map:** one complete design: every trail and lift, drawn on the property.
2. **Trail:** a path of points on a square grid with 30 m spacing, where each step goes downhill to one of the 16 nearest grid points, plus a **corridor** of fixed width $w$ centered on the path. A trail that starts at a platform has $w = 70$ m and a trail that starts on another trail has $w = 45$ m. The corridor is a margin, not the trail's width: builders choose the actual width inside it, and the model never uses width to rate difficulty (Assumption 2).
3. **Main slope:** a trail from a platform to the base or a lift bottom. **Branch trail:** a trail that starts on another trail partway down. A trail ends at the base, at a lift bottom, or where it joins another trail.
4. **Lift:** a straight line from the base or a lift bottom up to a platform.
5. **Base:** where skiers arrive. **Platform:** where a lift drops skiers off. **Lift bottom:** where skiers get on a lift. **Terminal:** the base or a lift bottom, where a trail can end.
6. **Color:** a trail's difficulty rating, set by its steepest 100 m stretch (Section 1.2, item 5), using the problem's grade bands (COMAP, 2017):
    - green (beginner): $6\%$ to $25\%$
    - blue (intermediate): $25\%$ to $40\%$
    - black (difficult): $40\%$ and over
7. **Mix:** each color's share of total trail *length*. The target is $20\%$ green, $40\%$ blue and $40\%$ black (COMAP, 2017).
8. **Pass/fail rule:** a condition every map must meet, such as staying inside the property. **Quality score:** a number from 0 to 1 that ranks the maps that pass every rule. **Weight:** how much each part of the quality score counts.

### 1.2 Basic calculations

1. **Elevation at any point.** Heights come from the U.S. Geological Survey's 10 m elevation grid (Section 3), resampled to the model's 30 m grid. A point that falls between grid points gets a weighted average of the four surrounding grid heights, with closer points counting more (bilinear interpolation):
   $$z = (1-u)(1-v)\,z_{00} + u(1-v)\,z_{10} + (1-u)\,v\,z_{01} + u\,v\,z_{11}$$

2. **Horizontal distance** between two points. Every point is placed in meters east ($x$) and north ($y$) of a fixed reference point, from its latitude and longitude:
   $$x = R\cos\varphi_0\,(\lambda - \lambda_0), \qquad y = R\,(\varphi - \varphi_0), \qquad d = \sqrt{\Delta x^2 + \Delta y^2}$$
   - The reference point $(\varphi_0, \lambda_0)$ is the average position of the boundary points, near the middle of the property. The factor $\cos\varphi_0$ is there because lines of longitude get closer together away from the equator.
   - Over a property about 6 km by 17 km, this flat approximation is accurate to well under $0.1\%$.

3. **Elevation drop** between two points: $\Delta z = z_1 - z_2$. The **vertical drop** of a trail or course is its top elevation minus its bottom elevation.

4. **Trail length,** measured along the ground: split the trail into short pieces and add their lengths:
   $$L = \sum_n \sqrt{d_n^2 + \Delta z_n^2}$$

5. **Grade** (steepness), as a percent:
   $$g = \frac{\Delta z}{d} \times 100\%$$
   - A trail's color uses its **steepest 100 m stretch**, so a short steep pitch doesn't change its rating.

**Table 1.1: Variables in Section 1**

| Variable | Meaning | Unit |
|---|---|---|
| $w$ | Corridor width of a trail (70 or 45) | m |
| $z$ | Elevation (height above sea level) | m |
| $z_{00}, z_{10}, z_{01}, z_{11}$ | Heights of the four grid points around a point | m |
| $z_1, z_2$ | Elevations of the two points | m |
| $u, v$ | How far a point sits across its grid cell, east–west and north–south (0 to 1) | none |
| $\varphi, \lambda$ | Latitude and longitude | radians |
| $\varphi_0, \lambda_0$ | Latitude and longitude of the reference point | radians |
| $R$ | Radius of the Earth, $6{,}371{,}000$ | m |
| $x, y$ | Position east and north of the reference point | m |
| $\Delta x, \Delta y$ | East–west and north–south distance between two points | m |
| $d$ | Horizontal distance between two points | m |
| $\Delta z$ | Elevation drop between two points | m |
| $L$ | Trail length along the ground | m |
| $n$ | Number of a short piece of a trail | none |
| $d_n, \Delta z_n$ | Horizontal distance and elevation drop of piece $n$ | m |
| $g$ | Grade | % |

## 2. Assumptions

These are the claims about the world that our results depend on. Modeling decisions, such as rules and constants, are justified where they are introduced.

1. **A better resort offers more variety** in difficulty, trail length, number of trails and location on the mountain.
2. **Only steepness determines a trail's difficulty;** in particular, width does not (COMAP, 2017; see Appendix A).
3. **Snow conditions are good and the same on every trail:** there is enough snow everywhere, and every trail is groomed (COMAP, 2017).
4. **Skiers stay within their ability:** a beginner skis only green trails, an intermediate green and blue, and an advanced skier any trail.
5. **The mountain's shape can't be changed:** trails are cut into the ground as it is (COMAP, 2017).

## 3. Data

Our model uses only the data below. The calculations done with it (distances, elevations, lengths and grades) are in Section 1.2.

**Table 3.1: Data sources**

| # | Source | What it holds | Used for |
|---|---|---|---|
| 1 | Elevation grid (U.S. Geological Survey, 2024, 2026) | Ground heights around the ranch | Every grade, length and color |
| 2 | Ranch boundary, from the provided topographic map (COMAP, 2017) | The outline of the property | rule 1, inside the property (Section 4.2) |
| 3 | The problem's comparison spreadsheet (COMAP, 2017) | Elevations, skiable area, km of each color and number of lifts for 16 North American resorts and 3 Olympic venues | The ranking (Problem Part 2) |
| 4 | Comparison of North American ski resorts (Wikipedia contributors, n.d.) | Number of runs and skiable area for 35 resorts | The trail counts in $Q_3$ |

The seven ski area master plans used for corridor widths, minimum trail length and the width evidence are described in Appendix A.

**Notes on the sources:**

- **Elevation grid:** the U.S. Geological Survey's 10 m elevation data, covering the ranch plus 1 km around it (Appendix B, Figure B.1).
    - 1,786 rows by 1,303 columns, about 2.3 million heights in meters.
    - Points are 10.3 m apart north–south and 7.8 m apart east–west.
    - It is bare-earth data: it shows the ground, not trees, rocks or buildings.
    - The model resamples it to one square grid with 30 m spacing, used for drawing trails, measuring them, testing overlap and comparing maps. Our first version used the 10 m grid and a separate 30 m grid for drawing trails, and it was too slow to finish a run. The cost is that detail smaller than 30 m is lost (Section 8.2).
- **Ranch boundary:** the outline as drawn in the topographic map file, which stores its own position on the Earth, so nothing is traced by hand.
    - The property is the ranch's three main pieces, minus one small parcel inside them that the map marks as not part of the ranch.
    - Three small detached parcels (110 acres in total) are left out, because a trail or lift there could not connect to the resort without leaving the property.
- **Wikipedia table:** only the 25 resorts of at least 2,500 acres are used. Small resorts pack their runs much more densely, which would not carry over to a property of our size.

### 3.1 What the terrain allows

Inside the boundary, the share of ground in each color's grade band is (map in Appendix B, Figure B.2):

- **Green band** ($6\%$ to $25\%$): $32\%$
- **Blue band** ($25\%$ to $40\%$): $25\%$
- **Black band** (over $40\%$): $41\%$

The remaining $2\%$ is flatter than $6\%$, too flat to ski.

Blue ground is the scarcest, while the target asks for $40\%$ blue. A trail can still hold a blue grade on steeper ground by crossing the slope at an angle instead of pointing straight down it:

$$g = S\cos\theta$$

For example, a trail crossing $50\%$ ground at $45^\circ$ has a grade of $50\% \times 0.71 = 35\%$, which is blue. So the 20/40/40 mix is reachable.

**Table 3.2: Variables in Section 3**

| Variable | Meaning | Unit |
|---|---|---|
| $g$ | Grade of the trail | % |
| $S$ | Steepness of the ground straight downhill | % |
| $\theta$ | Angle between the trail and the straight-downhill direction | degrees |

## 4. The objective: rules and score

### 4.1 Two layers

Our model judges a map in two steps:

- **Pass/fail rules (Section 4.2):** conditions a map must meet to be a valid ski area. A map that breaks any rule is rejected, however good it is otherwise.
- **Quality score (Section 4.4):** a number from 0 to 1 that ranks the maps that pass every rule. Higher is better.

The score measures variety, because we assume a better resort offers more variety (Assumption 1).

### 4.2 Rules for a valid map

**Table 4.1: Pass/fail rules**

| # | Rule | Value | Why | Source |
|---|---|---|---|---|
| 1 | Inside the property | Inside the ranch boundary | Required by the problem | COMAP (2017) |
| 2 | Total length | At least 160 km | Required by the problem | COMAP (2017) |
| 3 | Connected | Every trail starts at a platform or on a trail, ends at a terminal or on a trail, and can be reached from the base | Every trail can be reached and left | — |
| 4 | No overlap | Corridors don't overlap: 70 m for a trail that starts at a platform, 45 m for one that starts on a trail. Exception: within $r_J = 115$ m of a trail's own ends, of platforms and of terminals. Nothing within 50 m of a lift bottom | Room for builders and for lift lines; trails must be able to meet | Appendix A; Arapahoe Basin Ski Area (2025) |
| 5 | Skiable grade | $6\%$ to $80\%$ on every 100 m stretch | Flatter is too flat to ski; $80\%$ is the expert maximum | COMAP (2017); SE Group (2024) |
| 6 | Color | From the steepest 100 m stretch (Section 1.2) | Short pitches don't change a rating | Arapahoe Basin Ski Area (2025) |
| 7 | Mix | Each color within 5 percentage points of 20/40/40, by length and effective color (Section 4.3) | "Approximately" 20/40/40 still rounds to the target | COMAP (2017) |
| 8 | Olympic courses | One course per alpine event, drop in the men's range (Table 4.2) | The resort "could perhaps host the Winter Olympics" | COMAP (2017); International Ski and Snowboard Federation (2026) |
| 9 | Minimum length | At least 100 m, and at least 100 m outside the zones where trails meet (rule 4) | Short connectors aren't trails; only $6\%$ of real runs are shorter | Appendix A data |
| 10 | Turn sharpness | Turn radius at least $r_{\min} = w/4$ | Rules out zigzags but allows switchbacks | — |

**Notes on the rules:**

- **rule 4, corridor widths:** half of real runs are under 45 m wide and three quarters are under about 70 m (Appendix A). A trail that starts at a platform gets the wider corridor because it carries everyone coming off a lift.
- **rule 4, where trails meet:** a branch has to touch the trail it leaves, so near a trail's ends and around platforms and terminals the corridors may overlap. Two corridors are clear of each other once their center lines are $(w_a + w_b)/2$ apart, which is at most $(70 + 45)/2 = 57.5$ m. A trail leaving another at an angle $\beta$ gets that far after $57.5 / \sin\beta$ m, so $r_J = 115$ m allows any angle of $30^\circ$ or more. The $30^\circ$ is **unverified**. A smaller zone (70 m) left too little room to draw green trails near the lifts.
- **rule 4, lift bottoms:** the 50 m zone leaves room for skiers to queue and load. Ski area plans call for this space but give no size (Arapahoe Basin Ski Area, 2025), so 50 m is **unverified**.
- **rule 9:** the 100 m outside the meeting zones stops short trails from lying entirely inside those zones, on top of each other.
- **rule 8:** we read "host the Olympics" as the alpine events, the Olympic events raced on ski trails. The women's ranges start no higher than the men's, so a men's course can also host women's races.
- **rule 10:** this rules out zigzags, which would add length for free, but still allows switchbacks. At a turn sharper than $w/2$ the corridor's inner edge folds over itself, so the trail built there must be narrower than its corridor, at most twice the turn radius. Real switchbacks are narrower than the runs they join, so this asks nothing unusual of builders.
- **Which trails count:** every trail counts toward the 160 km (rule 2), the mix (rule 7) and the quality terms $Q_1$, $Q_3$, $Q_4$ and $Q_5$, including the Olympic courses and the trails that return to each lift's bottom (Section 5.4). The problem's total is of "main slopes and trails" (COMAP, 2017), and those trails are open to the public like any other. Only $Q_2$ counts main slopes alone.

**Table 4.2: Olympic vertical drop ranges (International Ski and Snowboard Federation, 2026)**

| Event | Vertical drop $\Delta z$ |
|---|---|
| Downhill | 800 to 1,100 m |
| Super-G | 400 to 650 m |
| Giant slalom | 300 to 450 m |
| Slalom | 180 to 220 m |

### 4.3 Effective color

A green branch that leaves a black trail is green ground that only an advanced skier can reach, so it does not serve beginners. For the mix, each trail therefore counts as hard as the hardest stretch a skier must ski to reach it or to get back down from it:

$$c^* = \max(c,\ a,\ x)$$

- $c$ is the trail's own color, from its steepness (rule 6).
- $a$ is the hardest color skied on the *easiest* route from the base to the trail. Lifts need no skill.
- $x$ is the hardest color skied on the easiest route from the trail back down to the base or a lift bottom.

On these routes, a trail counts only over the stretch the skier actually skis. For example, a green branch that leaves a black trail above the black trail's steep stretch is reached without skiing that stretch, so it does not count as black.

Colors are numbered green = 1, blue = 2, black = 3. The posted color of a trail is still its own color $c$.

### 4.4 The five quality terms

Each term runs from 0 (worst) to 1 (best) and measures one kind of variety.

**Table 4.3: Quality terms**

| Term | What it measures | Formula | Why | Source |
|---|---|---|---|---|
| $Q_1$ | Closeness to the 20/40/40 mix | $Q_1 = 1 - \dfrac{D}{\delta}$, with $D = \tfrac{1}{2}\sum_k \lvert m_k - t_k \rvert$ | The problem's target mix | COMAP (2017) |
| $Q_2$ | Variety of main-slope lengths | $Q_2 = \dfrac{-\sum_b p_b \ln p_b}{\ln M}$ | "Main slopes of varying lengths" | COMAP (2017) |
| $Q_3$ | Number of trails near typical | $Q_3 = \max\left(0,\ \min\left(1,\ \dfrac{N - N_{\min}}{N_{25} - N_{\min}},\ \dfrac{N_{\max} - N}{N_{\max} - N_{75}}\right)\right)$ | "Plenty of trails", without packing the mountain | COMAP (2017); Wikipedia contributors (n.d.) |
| $Q_4$ | Spread of trails across the lifts | $Q_4 = \dfrac{-\sum_h \ell_h \ln \ell_h}{\ln P}$ | Trails shouldn't crowd onto one lift | Assumption 1 |
| $Q_5$ | Each trail stays in its color's grade band | $Q_5 = \dfrac{\sum_i L_i\, C_i}{L}$ | Runs should have a "relatively consistent grade" for their level | SE Group (2024, p. 7) |

**Notes on the terms:**

- **$Q_1$:** $m_k$ is the share of total length of color $k$, $t_k$ its target (0.2, 0.4, 0.4), and $\delta = 0.05$. $Q_1 = 1$ for an exact match and $0$ at the edge of the 5-percentage-point tolerance (rule 7).
- **$Q_2$:** main-slope lengths are sorted into $M = 5$ equal-width bins, from 100 m to the longest run the terrain allows (3,706 m: the steepest route from the highest platform; a longer main slope goes in the top bin), and $p_b$ is the share of main slopes in bin $b$. This Shannon evenness is $1$ when the slopes are spread equally across the bins and $0$ when all are in one bin. We use 5 bins in every run. A share in a bin means little with fewer than about 5 slopes in it (Cochran, 1954), so 5 bins need about 25 main slopes. Our final maps have only about 9, so $Q_2$ can take only a few values: it was $0.60$ on 17 of the 20 final maps and hardly affects which map wins.
- **$Q_3$:** $N$ is the number of trails. $Q_3$ rises from $0$ at $N_{\min} = 100$ to $1$ at $N_{25} = 175$, stays at $1$ up to $N_{75} = 250$, and falls back to $0$ at $N_{\max} = 350$. These are the lowest, middle-half and highest trail counts of 25 large North American resorts, scaled to our 5,500 acres of potential slopes (COMAP, 2017; Wikipedia contributors, n.d.).
- **$Q_4$:** $\ell_h$ is the share of total length starting from platform $h$ (with its branches), and $P$ is the number of platforms. Same evenness as $Q_2$.
- **$Q_5$:** $C_i$ is the share of trail $i$ whose 100 m grade lies in its color's band, leaving out its last $L_{\text{out}} = 50$ m, where trails normally flatten out at the bottom:
  $$C_i = \frac{\text{length of trail } i \text{ in its band, excluding the last } L_{\text{out}}}{L_i - L_{\text{out}}}$$
- **Scaling:** each of $Q_2$ to $Q_5$ already lies between $0$ and $1$ by its definition, so we use them as they are. This is **unverified**: in our final runs $Q_2$ only ranged from $0.60$ to $0.68$ and $Q_5$ from $0.47$ to $0.57$, so these two terms change the total score less than their weights suggest.

### 4.5 Total score

$$J = \sum_{j=1}^{5} \alpha_j Q_j, \qquad \alpha_j \ge 0, \qquad \sum_j \alpha_j = 1$$

- The weight $\alpha_j$ says how much term $Q_j$ counts.
- Nothing in the problem or the data says one weighting is better than another, so every weighting within the bounds is equally likely, and we run the model for many random weightings.
- **Bounds:** each weight is between $\alpha_{\min} = 0.05$ and $\alpha_{\max} = 0.40$, so every term counts and no single term decides quality on its own.
- **Number of weightings:** 20, as many as one batch of runs completes in about 10 minutes on a 4-core computer.

### 4.6 What the score leaves out on purpose

- **Vertical drop and snow:** set by the property, not by the design.
- **Length beyond 160 km:** rule 2 sets the minimum, and Q3 keeps the number of trails typical.
- **Twistiness:** a trail's grade $g$, the ground's steepness $S$ and the angle $\theta$ between the trail and the straight-down direction satisfy $g = S\cos\theta$. Within one color, $g$ is held in a band, so twistiness is set almost entirely by the terrain and would add nothing.

**Table 4.4: Variables in Section 4**

| Variable | Meaning | Unit |
|---|---|---|
| $w$ | Corridor width (70 for a trail that starts at a platform, 45 for one that starts on a trail) | m |
| $w_a$, $w_b$ | Corridor widths of two trails $a$ and $b$ | m |
| $r_J$ | Radius of the zones where trails may meet, 115 | m |
| $\beta$ | Angle at which one trail leaves another | degrees |
| $r_{\min}$ | Sharpest allowed turn radius | m |
| $\Delta z$ | Vertical drop of a course | m |
| $c$, $c^*$ | Own color and effective color of a trail (1 = green, 2 = blue, 3 = black) | none |
| $a$, $x$ | Hardest color on the easiest route to a trail and back down from it | none |
| $k$ | A color (green, blue or black) | none |
| $m_k$, $t_k$ | Share of total length of color $k$, and its target | none |
| $D$ | Distance between the mix and the target | none |
| $\delta$ | Mix tolerance, $0.05$ | none |
| $M$, $b$ | Number of length bins (5), and one bin | none |
| $p_b$ | Share of main slopes in bin $b$ | none |
| $N$ | Number of trails | trails |
| $N_{\min}, N_{25}, N_{75}, N_{\max}$ | Trail counts where $Q_3$ starts, reaches, leaves and ends full credit (100, 175, 250, 350) | trails |
| $P$, $h$ | Number of platforms, and one platform | none |
| $\ell_h$ | Share of total length starting from platform $h$ | none |
| $j$ | Number of a quality term (1 to 5) | none |
| $i$ | A trail | none |
| $L_i$, $L$ | Length of trail $i$, and total length of all trails | m |
| $L_{\text{out}}$ | Bottom stretch left out of $Q_5$, 50 | m |
| $C_i$ | Share of trail $i$ in its color's band | none |
| $Q_1, \dots, Q_5$ | The five quality terms | none |
| $\alpha_j$ | Weight of quality term $Q_j$ | none |
| $\alpha_{\min}, \alpha_{\max}$ | Smallest and largest allowed weight (0.05, 0.40) | none |
| $J$ | Total quality score | none |
| $g$, $S$, $\theta$ | Trail grade, ground steepness, angle from straight downhill | %, %, degrees |

## 5. Optimization

This section explains how the model finds a map with a high quality score $J$ that passes every rule in Section 4. Variables are listed in Table 5.4 at the end of the section.

### 5.1 Overview

1. **Place the platforms, terminals and lifts** by hand (Section 5.2).
2. **Draw the fixed trails:** the Olympic courses and one return trail for each lift (Section 5.4).
3. **Build one starting map** that has at least 160 km of trails (Section 5.5).
4. **For each of 20 weightings** (Section 4.5), improve the starting map with simulated annealing (Sections 5.6 and 5.7), then finish and check it (Section 5.8). Each weighting gives one final map.
5. **Combine** the final maps into one by taking the medoid (Section 5.9).

Every trail in every step is drawn the same way (Section 5.3).

### 5.2 Platforms, terminals and lifts

- The layout is placed by hand and is the same in every run: 8 platforms, 7 terminals (the base and 6 lift bottoms) and 14 lifts, in a chain of valleys running south from the base (positions and lift sizes in Appendix G). The highest platform is high enough for an Olympic downhill.
- Trails are drawn only on the main part of the property north of a fixed east–west line. South of it, the property narrows and holds no route the lifts can serve.
- Each lift is a straight line from a terminal to a platform. A chairlift's cable runs straight between its two stations, and master plans list each lift as one straight span (Loveland Ski Area, 2013; Wolf Creek Ski Area, 2012).
- Lifts don't cross each other. Trails may pass under a lift, because only the stations and towers take up ground; four of the seven master plans have runs named for the lift line they follow (Appendix A).
- A lift may be a **transfer lift**, with no trail from its platform back down to its own bottom. Transfer lifts carry skiers from one valley to the next, so every valley can be reached on green or blue ground. In the final map, 4 of the 14 lifts are transfer lifts.
- **Why by hand:** it reduces the number of variables the algorithm changes, and fixed start and end points make the maps from different runs comparable, which the medoid step needs (Section 5.9). Before a run, the model checks the layout: which colors of route the terrain allows from each platform to each terminal, and how hard the easiest way from the base to each of them is.

### 5.3 How a trail is drawn

- **Grid:** the ground is the 30 m grid of Section 3. Each grid point is connected to its 16 nearest grid points that lie downhill at a grade between $6\%$ and $80\%$ (rule 5). A trail is a chain of these connections (Section 1.1).
- **Shortest path:** a trail is drawn for one target color, between a given start and end, with Dijkstra's shortest-path algorithm (Dijkstra, 1959). It finds the chain of connections with the smallest total cost, where each connection costs
  $$\text{cost} = d\,(1 + K\,\Delta g)$$
    - $d$ is the connection's horizontal length (Section 1.2) and $K = 100$.
    - $\Delta g$ is how far the connection's grade lies outside the target color's band, after narrowing the band by $0.02$ on each side. Inside the narrowed band, $\Delta g = 0$.
- So a trail follows its color's grade where it can, and on ground that is too steep it crosses the slope or makes switchbacks, using $g = S\cos\theta$ (Section 3.1).
- **Why these values:** $K = 100$ gave a higher quality score than $K = 10$ on two test runs (0.83 against 0.66). The narrowing keeps grades away from the edge of a band, where a small change would change the trail's color; its size, $0.02$, was not tested against other values (**unverified**).
- **Blocked ground:** a trail may not pass grid points used by other trails' corridors (rule 4) or within 50 m of a lift bottom, except in the zones where trails meet.
- **Built-in rules:** each new trail is tested against rules 1, 5, 9 and 10 (inside the property, skiable grade, minimum length, turn sharpness) and rejected if it breaks any of them.

### 5.4 Fixed trails

**Olympic courses** are drawn first and locked:

1. From each platform, draw the steepest route to a terminal (target color black, or blue if no black route passes the built-in rules).
2. For each event, take the middle of its drop range in Table 4.2 (for example, 950 m for the downhill). Of the routes whose total drop is at least that middle, use the one with the smallest drop. The course is the top part of that route, down to where its drop reaches the middle of the range.
3. Lock the whole route. The algorithm never changes it.

- **Why the middle of the range:** it leaves a margin on both sides, so a small change in the measured drop can't push a course out of range.
- **Why the smallest route that reaches it:** it uses the least of the mountain, leaving the larger routes for other events and trails.
- **Why first:** if the courses were only a penalty, the algorithm could change a course's route to make room for other trails.

**Lift returns:** each lift then gets one trail from its platform back down to its own bottom, where the terrain allows one, drawn as easy as possible (green first, then blue, then black). It may end at the lift bottom or join a trail that leads there. The algorithm can redraw these trails but not remove them, so skiers can always ride the same lift again. A lift with no such route is a transfer lift (Section 5.2).

### 5.5 The starting map

- Green trails are added first, until green has its share of 160 km. Then blue, then black, until the map has at least 160 km.
- Each trail starts only where a skier of its color can get to from the base, so it counts at its own color (Section 4.3).
- Adding stops after 1,000 failed attempts in a row. With this value, the starting map reached 160 km on every test run.
- The same starting map is used for every weighting, so differences between weightings come from the weights and not from the start.

### 5.6 Moves and rules

At each step the algorithm makes one random change to the map, called a move. Each move is chosen with probability $\tfrac{1}{3}$.

**Table 5.1: Moves**

| Move | What it does |
|---|---|
| Add trail | Draws a new trail for a random color: a main slope from a platform, or a branch from a point on an existing trail. It ends at a terminal or joins another trail. |
| Remove trail | Deletes a trail that has no branches leaving it, so nothing is disconnected. Olympic courses and lift returns are never removed. |
| Redraw trail | Draws a trail again between the same start and end, for a different color. |

**Table 5.2: How each rule is enforced during optimization**

| Rules (Table 4.1) | How | Why |
|---|---|---|
| 1 inside the property, 3 connected, 4 no overlap, 5 skiable grade, 9 minimum length, 10 turn sharpness | **Built in:** a trail that would break them is never drawn | Simplest: no rule break is possible |
| 2 at least 160 km, 7 mix | **Penalty:** the score is lowered in proportion to *how much* the rule is broken (for example, km below 160) | One trail can't be judged alone: these depend on the whole map, and removing a trail often breaks them briefly |
| 8 Olympic courses | **Locked** (Section 5.4) | — |
| 6 color | Computed for every trail | — |

During optimization the model maximizes

$$F = J - \mu V$$

where $V$ is the total amount by which rules 2 and 7 are broken and $\mu$ is the penalty weight. $\mu$ **grows during the run,** from 1 to 100: early in the run, maps that break these rules slightly are allowed, so more maps are tried; by the end, breaking a rule always lowers $F$ more than it raises $J$.

**Repair moves:** while the map breaks rule 2 or 7, half of the moves aim at the broken rule. For example, if green is short, a green trail is added or redrawn where a beginner can get to; if black is over its share, a black trail is removed.

**Why not other ways:**
- **Reject every move that breaks rule 2 or 7:** the algorithm often cannot reach a better map, because the moves leading to it briefly break a rule.
- **Ignore these rules and fix the map at the end:** the algorithm would produce maps far off the mix, and fixing them at the end would lose much of the score.

### 5.7 Simulated annealing

Simulated annealing (Kirkpatrick et al., 1983) is an optimization method that always accepts a move that raises the score and sometimes accepts one that lowers it. This lets it leave a local maximum, a map that no single move improves but that is not the best overall.

1. Start from the starting map (Section 5.5).
2. Make a random move (Table 5.1), and let $\Delta F$ be the change in $F$.
3. If $\Delta F \ge 0$, keep the move. If not, keep it with probability
   $$\Pr(\text{accept}) = e^{\Delta F / T}$$
4. Lower the temperature $T$ a little, raise the penalty weight $\mu$, and repeat.
5. Keep the best map seen during the run that breaks no rule.

- When $T$ is high, moves that lower the score are often accepted. As $T$ decreases, they are accepted less often, and the map changes less.
- Small decreases in score are accepted often and large decreases rarely. Leaving a low local maximum takes only small decreases, while leaving a high one takes large decreases, so the algorithm tends to leave poor maps and stay at good ones.

**Table 5.3: Annealing settings** ($f$ is the fraction of the steps done so far, from 0 to 1)

| Setting | Value | Why |
|---|---|---|
| Number of steps | 30,000 | Raised the score on every test run compared with 10,000 |
| Starting temperature $T_0$ | Set so that half of the moves that lower the score are accepted at first | Starts by trying many maps, whatever the weighting |
| Temperature | $T = T_0 \times 0.001^{\,f}$ | Falls by the same factor every step, to $\tfrac{1}{1000}$ of $T_0$ at the end |
| Penalty weight | $\mu = 100^{\,f}$ | Rises by the same factor every step, from 1 to 100 |

$T_0$ is found by trying 50 moves that lower the score and taking the middle (median) decrease, $\Delta F_{\text{med}}$. Setting $e^{-\Delta F_{\text{med}}/T_0} = \tfrac{1}{2}$ gives $T_0 = \Delta F_{\text{med}} / \ln 2$. Only the number of steps was tested; the other settings are **unverified**. Appendix F shows how the score and the rule breaking change over the 30,000 steps of the final map's run.

**Why not other methods:**
- **Exact methods** such as linear programming need a smooth problem. Ours is full of yes/no choices (a trail exists or not, a rule passes or not), so heuristic methods such as simulated annealing are standard.
- **Hill-climbing alone** (accepting only moves that raise the score) stops at the first local maximum.
- **Genetic algorithms and tabu search** work in a similar way, but simulated annealing is the simplest.
- **Limit:** simulated annealing does not guarantee the best possible map, and with one starting map we cannot check how much a result depends on chance. On six test runs with different random choices, the scores were within about 0.1 of each other.

### 5.8 Finishing each run

1. **Repair:** if the best map still breaks rule 2 or 7, make up to 5,000 repair moves, keeping each one that does not make the break larger.
2. **Hill-climb:** redraw every trail that can be redrawn, at each other color, and keep a change only if it raises $J$ *and* the map still passes every rule. Late in simulated annealing almost every random move is rejected, so this step reaches the nearby maximum faster.
3. **Strict check:** rebuild the map from its trails and test every rule in Table 4.1 from scratch. A map that fails any rule is thrown out.

All 20 weightings passed the strict check (Appendix C, Table C.1). One weighting takes about 100 seconds, and all 20 take about 8.5 minutes on a 4-core computer.

### 5.9 One final map: the medoid

Each weighting gives its own best map, and no weighting is more correct than another (Section 4.5). So we need one map that represents all of them.

**Why not other ways to combine them:**
- **Best score:** the "best" map depends on which weighting we score it with, which is exactly what we don't know.
- **Average map:** averaging maps gives fractions of trails, which is not a map.
- **Majority vote** (keep trails that appear in most maps): two runs never draw exactly the same trail, and the trails that remain could be disconnected, overlapping, under 160 km or off the mix.

**The medoid** is the map with the largest total similarity to all the other maps (Kaufman & Rousseeuw, 1990). It plays the role that the median plays for numbers. Figure C.1 (Appendix C) shows where the 20 maps agree.

- It is one of the actual final maps, and only maps that passed the strict check are candidates, so it passes every rule.
- It does not depend on one particular weighting, because it is chosen using the maps from all of them.

**Measuring similarity.** Each map covers a set of grid points: those inside its trail corridors. The similarity of maps $A$ and $B$ is the share of covered points they have in common (the Jaccard index; Jaccard, 1912):

$$\text{sim}(A, B) = \frac{\text{points covered by both } A \text{ and } B}{\text{points covered by } A \text{ or } B}$$

It is $1$ for identical maps and $0$ for maps that don't touch. The medoid is the map $A$ with the largest total similarity to the other maps:

$$\text{medoid} = \text{the map } A \text{ with the largest } \sum_{B \ne A} \text{sim}(A, B)$$

The same grid of covered points also tests overlap for rule 4, so one calculation serves both.

**Table 5.4: Variables in Section 5**

| Variable | Meaning | Unit |
|---|---|---|
| $d$ | Horizontal length of one connection between grid points | m |
| $K$ | How strongly the cost punishes grades outside the band, 100 | none |
| $\Delta g$ | How far a connection's grade lies outside the narrowed band | none |
| $g$, $S$, $\theta$ | Trail grade, ground steepness, angle from straight downhill | %, %, degrees |
| $J$ | Total quality score (Section 4.5) | none |
| $V$ | Total amount by which rules 2 and 7 are broken | none |
| $\mu$ | Penalty weight, which grows from 1 to 100 during the run | none |
| $F$ | Score used during optimization, $J - \mu V$ | none |
| $\Delta F$ | Change in $F$ from one move | none |
| $T$, $T_0$ | Temperature, and its starting value: controls how often moves that lower the score are accepted | none |
| $\Pr(\text{accept})$ | Probability of accepting a move that lowers the score | none |
| $f$ | Fraction of the annealing steps done so far (0 to 1) | none |
| $\Delta F_{\text{med}}$ | Middle decrease in $F$ among 50 trial moves | none |
| $A$, $B$ | Two final maps | — |
| $\text{sim}(A, B)$ | Similarity of maps $A$ and $B$ (0 to 1) | none |

## 6. Results and ranking (Problem Part 2)

This section describes the final map (Section 5.9), then ranks it against existing North American resorts (Problem Part 2), and finally checks it against how real ski areas are laid out. Variables are listed in Table 6.5 at the end of the section.

### 6.1 The final map

![The final map](../figures/resort/final_map.png)

**Figure 6.1: The final map.** Trails are drawn in their own colors (green, blue, black). Dashed lines are lifts, from terminals (squares) up to platforms (triangles). The four Olympic courses are marked in their own colors (red downhill, pink super-G, purple giant slalom, light blue slalom), each from a start triangle to a finish dot labeled with its vertical drop. The grey areas are parts of the property the model does not use (Section 5.2). Made by our model from the weighting-1 run, the medoid of the 20 final maps.

**Table 6.1: The final map in numbers**

| Measure | Final map | Requirement |
|---|---|---|
| Total trail length | 160.3 km | at least 160 km (rule 2) |
| Trails | 122 | — |
| Lifts | 14 | — |
| Mix by effective color (green / blue / black) | $25\%$ / $40\%$ / $35\%$ | $20\%$ / $40\%$ / $40\%$, within 5 percentage points (rule 7) |
| Main slopes | 9, from 2,205 m to 6,566 m long (Appendix D) | of varying lengths (Problem Part 1) |
| Olympic courses (vertical drop) | downhill 950 m, super-G 525 m, giant slalom 375 m, slalom 200 m | inside each event's range (rule 8, Table 4.2) |
| Trails a skier can reach from the base | all 122 | all (rule 3) |

- **Problem Part 1 is met.** The map has main slopes of different lengths, 122 trails, more than 160 km, and a mix within 5 percentage points of 20/40/40.
- **The green share is at the edge of what is allowed.** At $25\%$ green and $35\%$ black, the map is 5 percentage points away from the target in both colors, so its mix term $Q_1$ is $0$ (Section 4.4). Most of the other 19 maps are closer to the target (Appendix C, Table C.1). The medoid was chosen because it is the most typical map, not because it has the best mix.
- **Where the Olympic courses are** (Figure 6.1). Each course is the top part of a main slope, from its platform down to the vertical drop in the middle of its event's range:
    - **downhill and super-G:** from the summit platform, the highest point of the resort, east along the same black main slope. The super-G finishes about halfway down, the downhill near the lift bottom at its end;
    - **giant slalom:** from the south summit platform, at the south end of the resort, east toward its lift bottom;
    - **slalom:** from the north ridge platform, north toward the base, the shortest course.

### 6.2 How much the result depends on the weighting

- **All 20 weightings gave a valid map** (Appendix C, Table C.1). Across them:
  - total length is 160 to 195 km;
  - the number of trails is 107 to 163;
  - green is $20\%$ to $25\%$, blue $40\%$ and black $35\%$ to $40\%$.
- **The maps are similar.** The similarity of two maps (Section 5.9) ranges from $0.48$ to $0.87$, and the medoid's average similarity to the other 19 is $0.70$. They agree on the main trails down from each platform and differ on the trails between them (Appendix C, Figure C.1).

### 6.3 How we rank the design

The problem's spreadsheet lists 16 North American resorts (COMAP, 2017). We rank the design against them in three categories. Each category had to meet two conditions:
- it can be computed both for the resorts, from the spreadsheet, and for our design, from the map;
- it depends on the design. The 160 km and the color mix are not ranked, because the design is built to meet them.

**The three categories:**

1. **Vertical drop** (m). For a resort, its peak elevation minus its base elevation. For our design, the highest point on any trail minus the lowest. A larger vertical drop gives longer runs from top to bottom.
2. **Skiable area** (acres). For a resort, the spreadsheet's figure. For our design, the land within $\omega/2$ of any trail's center line, with overlaps counted once.
    - The strip width $\omega = 89$ m comes from the resorts themselves. Dividing each resort's skiable area by its trail length gives the width of strip each kilometer of trail stands for:
      $$\omega_{\text{resort}} = \frac{\text{skiable acres} \times 4{,}046.86\ \text{m}^2\text{/acre}}{\text{trail length (km)} \times 1{,}000\ \text{m/km}}$$
      The median over the 16 resorts is 89 m, and the middle half lies between 72 m and 119 m.
    - So our trails are counted the way the resorts' skiable area relates to their trails. Places where our trails overlap or leave gaps still count as they are.
3. **Terrain per lift** (km of trail per lift): how much skiing each lift opens.

Higher is better in every category. **We give a rank in each category and do not combine them into one overall rank.** The three measure different things, and any overall rank would depend on how we weighted them.

### 6.4 Ranking result

![Ranking of the design in three categories](../figures/resort/rank_final_w1.png)

**Figure 6.2: The design against the 16 resorts.** One panel per category; each bar is a resort, and our design is in red. Made from the problem's spreadsheet (COMAP, 2017) and the final map.

**Table 6.2: Rank of the design among 17 (16 resorts and our design; full table in Appendix E)**

| Category | Our design | Rank | Median of the 16 resorts | Range of the 16 resorts |
|---|---|---|---|---|
| Vertical drop | 1,212 m | **5** | 982 m | 760 to 1,631 m |
| Skiable area | 2,579 acres | **12** | 3,135 acres | 1,153 to 8,171 acres |
| Terrain per lift | 11.5 km | **4** | 9.3 km | 4.2 to 19.9 km |

**What the ranks say:**

- **Strong in vertical drop (5th).** The ranch's relief gives long runs from top to bottom. Only Whistler Blackcomb, Big Sky, Jackson Hole and Beaver Creek have more.
- **Efficient in lifts (4th).** Fourteen lifts serve 160 km of trail, because each platform feeds many trails that branch off long main slopes.
- **On the small side in skiable area (12th).** This is not because the design has few trails: at 160.3 km it is 6th of 17 in length. The trails run close together on less land. The model uses only the ranch's main block (Section 5.2), 9,455 of the property's 12,998 acres. So the design has 16.1 skiable acres per km of trail, against a median of 22.1 for the resorts. Close trails let fewer lifts serve them, but leave less room per skier (Section 7).

**How stable the ranks are:**

- **Across the 20 final maps:** vertical drop is 5th and terrain per lift 4th on all 20 maps; skiable area is 9th to 12th.
- **Strip width:** with the 25th or 75th percentile width instead of the median, the final map's skiable area is 2,353 or 2,970 acres, which ranks 14th or 10th. This is the least certain category.

**Limits of the ranking:**

- Resort vertical drops are the advertised peak-to-base figures, which a single run may not use in full.
- More terrain per lift can mean longer lift lines; the spreadsheet does not give lift capacity.
- The ranking leaves out what makes a resort popular but that our model doesn't cover: snow, lodging, access and reputation.
- One spreadsheet row, "Breckenridge, British Columbia", does not match any resort we could find under that name. We kept it as given. It ranks below our design in vertical drop and skiable area, so removing it would not change our place there; it is 2nd in terrain per lift, so removing it would move our design from 4th to 3rd.
- The rank depends on the comparison set. The spreadsheet's 16 resorts include several of the largest in North America, so a rank among them is a demanding test.

### 6.5 Comparison with Olympic venues

The spreadsheet also lists three alpine venues of recent Winter Olympics (COMAP, 2017). Their vertical drop (peak minus base) is compared with ours in Table 6.3.

**Table 6.3: Vertical drop of Olympic alpine venues and our design**

| Venue | Vertical drop |
|---|---|
| Yongpyong (PyeongChang 2018) | 738 m |
| Jeongseon (PyeongChang 2018) | 952 m |
| Rosa Khutor (Sochi 2014) | 1,380 m |
| **Our design** | **1,212 m** |

- Our design has more vertical drop than both PyeongChang venues, and less than Rosa Khutor.
- Our downhill course drops 950 m, inside the men's range of 800 to 1,100 m (Table 4.2). All four alpine events fit on the map (Table 6.1; course details in Appendix D).

### 6.6 The map against conventional wisdom

A model can meet its own rules and still produce a map that no ski area designer would draw. To test this, we compared the final map with six facts about how real ski areas are laid out. We fixed each check and its expected result before the final map existed, and we did not change the model after seeing the results. Each share is measured along the trails, with every trail cut into 5 m pieces and colored by its effective color (Section 4.3).

**Table 6.4: Conventional-wisdom checks on the final map**

| # | Check | Expected | Final map | Met? | Maps meeting it (of 20) |
|---|---|---|---|---|---|
| 1 | Ridges | Few trails on ridge crests, which lose snow to wind (Föhn & Meister, 1983) | $12.4\%$ of trail length on ridge cells, against $14.9\%$ of the property's cells | yes | 20 |
| 2 | Slope direction (not counted) | More trail facing north to east than the property has (SE Group, 2024) | $52.6\%$, against $48.4\%$ | yes | 20 |
| 3 | Pods | Trails clustered around lifts (SE Group, 2024) | Trail density falls away from the lifts; no trail is more than 1 km from a lift | yes | 20 |
| 4 | Beginner terrain | Green trails nearest the base (Brent Harley and Associates, n.d.) | Average distance from the base: green 3.6 km, blue 3.2 km, black 3.6 km | **no** | 6 |
| 5 | Fall line | Black trails closest to straight downhill (SE Group, 2024) | Average $\cos\theta$: green $0.60$, blue $0.64$, black $0.60$ | **no** | 0 |
| 6 | Size | 24 to 103 km of trail per 1,000 skiable acres, the comparison resorts' range (Wikipedia contributors, n.d.) | 29.1, using the problem's 5,500 acres of potential ski slopes | yes | 20 |

- **Definitions.** A ridge cell is a grid point higher than both of its neighbors along at least one grid direction. $\cos\theta = g/S$ is the trail's grade divided by the ground's steepness (Section 3.1); it is $1$ for a trail pointing straight downhill.
- **Check 2 is reported but not counted.** The ranch's terrain gives the trails essentially one natural direction, down its main slopes, so this share mostly describes the property, not a choice the model made.
- **Three of the five counted checks are met,** on all 20 maps. The model was not told any of these facts. Check 3 is partly built in, because every trail starts at a platform or on another trail and ends at a terminal or on another trail.

![Checks 3 to 5 on the final map](../figures/resort/conventional_checks.png)

**Figure 6.3: Checks 3 to 5 on the final map.** Left: km of trail per km² of the ski area, by distance from the nearest lift. Middle: km of trail of each color by distance from the base. Right: how each color's length is spread over $\cos\theta$ ($1$ = straight downhill). Made from the final map's trail points and the 30 m elevation grid.

**The two failures are limitations of the model:**

- **Green trails are not near the base.** No quality term rewards beginner terrain near the base, and the spread term $Q_4$ pulls trails of every color toward the far platforms (Section 4.4). Almost no green trail starts at the two platforms next to the base. A real resort would add a learning area beside the base, outside the 160 km of designed trails.
- **Black trails are not the closest to straight downhill.** A trail's color comes from its steepest 100 m stretch, so a black trail can cross the slope at a blue grade between steep pitches. The effective color also counts some easier trails as black because of how skiers reach them. And the way trails are drawn (Section 5.3) does not prefer pointing downhill over crossing the slope at the same grade.

**Table 6.5: Variables in Section 6**

| Variable | Meaning | Unit |
|---|---|---|
| $\omega$ | Width of the strip of skiable land counted around each trail (89) | m |
| $\omega_{\text{resort}}$ | The same width, computed for one resort from its skiable area and trail length | m |
| $g$ | Grade of a piece of trail | % |
| $S$ | Steepness of the ground at that piece | % |
| $\theta$ | Angle between the trail and the straight-downhill direction | degrees |

## 7. Skier mix (Problem Part 4)

**The question.** A market survey says that $50\%$ of the resort's customers will be beginners, $35\%$ intermediates and $15\%$ advanced skiers. Without changing the trail mix, can the resort accommodate them?

**Short answer: yes, but green trails are the limit.** The final map holds about as many skiers at once with the survey's customers as with a typical market. It does so because green trails hold the most skiers per acre, not because the trail mix matches the survey. At the most skiers the trails can hold, the green trails are full while most of the black terrain is empty. Variables are listed in Table 7.4 at the end of the section.

### 7.1 Method

We measure how many skiers the trails can hold **at one time**, first with the survey's customers and then with a typical market, and compare the two numbers. The trail mix is the final map's, unchanged.

1. **Who skis what** (Assumption 4). Beginners ski green only. Intermediates ski green and blue. Advanced skiers ski any trail.
2. **Trail area of each color.** Each trail's length times its corridor width (70 m or 45 m; Section 1.1), grouped by effective color (Section 4.3). On the final map this gives 599 acres of green, 755 of blue and 661 of black, 2,015 acres in total.
3. **Skiers per acre.** We use the planning densities in the Aspen Mountain master plan (Aspen Skiing Company, 2018), which gives a range for each ability level. We use the low end of each range, and the high end as a check (Table 7.1).
4. **Capacity of each color:** its area times its density,
   $$\text{cap}_k = \text{acres}_k \times \rho_k$$
   On the final map: green 7,191 skiers, blue 4,531 and black 2,644. So green holds $50\%$ of the total capacity, although it is only $30\%$ of the area.
5. **Time on each color.** A skier who comes for a black run also skis from the platform to it and from its end down to a terminal, often on easier trails. For each trail, one run is: the way from the platform + the trail + the way down to a terminal. We take time as proportional to length, and average over all trails of each color (Table 7.2). This gives $\tau_{\gamma k}$, the share of its time that group $\gamma$ spends on color $k$. Beginners spend all their time on green.
6. **Most skiers at once.** With $\phi_\gamma$ the share of customers in group $\gamma$, the share of skiers on color $k$ at any moment is $\sum_\gamma \phi_\gamma\,\tau_{\gamma k}$. Each color can hold no more than its capacity, so the most skiers the trails can hold is
   $$\text{skiers}_{\max} = \min_k \frac{\text{cap}_k}{\sum_\gamma \phi_\gamma\,\tau_{\gamma k}}$$
   The color that gives the smallest value is the one that fills up first.
7. **Comparison.** We repeat step 6 for a typical market of $20\%$ beginners, $60\%$ intermediates and $20\%$ advanced skiers (Aspen Skiing Company, 2018, with its ability classes grouped into three). The resort accommodates the survey's customers if it holds about as many of them as of a typical market.

**Table 7.1: Skiers per acre at one time (Aspen Skiing Company, 2018)**

| Trail color | Range in the source | Used | Check |
|---|---|---|---|
| Green | 12 to 25 | 12 | 25 |
| Blue | 6 to 15 | 6 | 15 |
| Black | 4 to 10 | 4 | 10 |

**Table 7.2: Share of skiing time on each color, measured on the final map**

| Group | Trails averaged | Green | Blue | Black |
|---|---|---|---|---|
| Beginner | — | $100\%$ | $0\%$ | $0\%$ |
| Intermediate | 44 blue trails | $37.6\%$ | $62.4\%$ | $0\%$ |
| Advanced | 61 black trails | $26.8\%$ | $30.6\%$ | $42.6\%$ |

Most black trails are short branches off long green and blue main slopes, so advanced skiers spend less than half their time on black.

### 7.2 Result

**Table 7.3: Most skiers the trails can hold at one time**

| Skiers per acre | Survey (50/35/15) | Typical market (20/60/20) | Difference | Fills up first (survey) |
|---|---|---|---|---|
| Low end (used) | **10,703** | **10,401** | **$3\%$ more** | green |
| High end (check) | 22,299 | 26,004 | $14\%$ fewer | green |

- With the densities we use, the resort holds slightly **more** survey skiers than typical ones. With the high-end densities it holds $14\%$ fewer.
- **A simpler bound.** If we ignore step 5 and let every skier spend all their time on their own color, the survey's customers fit $4\%$ fewer (low end) to $9\%$ fewer (high end) than a typical market. So under every method we tried, the survey's customers fit between $14\%$ fewer and $3\%$ more than a typical market.
- **Our answer:** the resort can accommodate the survey's customers, at about the same number of skiers as a typical market.

### 7.3 What the result means

![Skiable area against skiers, survey mix](../figures/resort/area_vs_skiers_final_w1.png)

**Figure 7.1: Trail area and skiers by color, with the survey's customers.** Grey: each color's share of the 2,015 acres of trail. Hatched: customers by ability, as if each skied only their own color. Orange: the share of skiers actually on each color, counting the time intermediate and advanced skiers spend on easier trails. Low-end densities. Made from the final map and Tables 7.1 and 7.2.

- **The trail mix does not match the survey.** By length the trails are $25\%$ green, $40\%$ blue and $35\%$ black; the customers are $50\%$, $35\%$ and $15\%$.
- **The mismatch is larger on the hill than in the survey.** Intermediate and advanced skiers also ski the green main slopes, so $67\%$ of the skiers on the hill are on green, while green is only $30\%$ of the trail area. Only $6\%$ are on black, which is $33\%$ of the area.
- **At the most skiers the trails can hold** (10,703), green is full at 12 skiers per acre, blue holds 3.7 per acre (density 6) and black only 1.0 per acre (density 4). About three quarters of the black terrain's room is unused.
- **Why it still works.** Green holds three times as many skiers per acre as black. So green has half of the capacity although it has under a third of the area.

**What the resort could do.** Beginner terrain is what a beginner-heavy market runs short of. Without changing the trail mix, the resort could:
- add a learning area beside the base, outside the 160 km of designed trails (this would also fix the beginner-terrain failure in Section 6.6);
- keep the green share at the top of its allowed range ($25\%$, as on the final map).

**Limits:**
- Time is taken as proportional to length. If skiers cover the easier trails faster, less of their time is on green, which helps the survey's customers.
- The densities come from one resort's plan, and they count skiers at one moment, not per day.
- Only the trails are checked: lift capacity, lodges and parking are not.

**Table 7.4: Variables in Section 7**

| Variable | Meaning | Unit |
|---|---|---|
| $k$ | Color: green, blue or black | none |
| $\gamma$ | Ability group: beginner, intermediate or advanced | none |
| $\text{acres}_k$ | Trail area of color $k$ | acres |
| $\rho_k$ | Skiers per acre that color $k$ holds at one time | skiers/acre |
| $\text{cap}_k$ | Skiers that color $k$ holds at one time | skiers |
| $\phi_\gamma$ | Share of customers in group $\gamma$ | none |
| $\tau_{\gamma k}$ | Share of group $\gamma$'s skiing time spent on color $k$ | none |
| $\text{skiers}_{\max}$ | Most skiers the trails can hold at one time | skiers |

## 8. Strengths, weaknesses and conclusion

### 8.1 Strengths

**Table 8.1: Strengths**

| Strength | Why it matters | Where |
|---|---|---|
| Rules and score are separate | A map that breaks a rule, such as having less than 160 km of trails, is rejected however high its score. | Section 4.1 |
| Every value is justified | Each rule and constant has a cited source, a test or a stated reason, and the values that rest on judgment are labeled **unverified**. | Sections 4, 5, 8.2 |
| The final map does not depend on one weighting | The medoid is chosen using the maps from all weightings. | Section 5.9 |
| The model is simple | It has 10 rules and 5 quality terms, and no term rewards size without limit, so the optimization cannot improve the score just by adding trails. | Section 4 |
| Beginner terrain is counted honestly | The effective color counts a green trail as harder when beginners cannot reach it or get back down from it. | Section 4.3 |
| The results can be reproduced | The model uses one fixed source for the ground and one for the boundary. | Section 3 |
| Every weighting gives a valid map | All 20 weightings passed the strict check, and their maps are similar (similarity $0.48$ to $0.87$). | Sections 5.8, 6.2 |
| The ranking is stable | Vertical drop is 5th and terrain per lift 4th on all 20 maps; skiable area is 9th to 12th. | Section 6.4 |
| The map agrees with how real ski areas are laid out | Without being told to, the trails keep off ridge crests, cluster around the lifts and have a normal length for the area: 3 of the 5 counted checks are met on all 20 maps. | Section 6.6 |
| The resort can host the Olympic alpine events | All four alpine events have a course with a vertical drop inside the official range. | Section 6.1 |

### 8.2 Weaknesses and possible improvements

**Table 8.2: Weaknesses**

| Weakness | Why it matters | Possible improvement |
|---|---|---|
| Trail width is not modeled | The model gives each trail a corridor, not a width. The real width depends on trees, rocks and small terrain features that our data does not show. | Builders choose each width inside its corridor using land-cover maps, aerial laser surveys (lidar) and site visits (see below). |
| Snow is assumed the same everywhere (Assumption 3) | North- and east-facing slopes hold snow better than south-facing ones (Arapahoe Basin Ski Area, 2025; SE Group, 2024). | Prefer trails by slope direction and elevation. |
| Terrain roughness is not modeled | Moguls, rocks and small drops affect difficulty but do not show on bare-earth data, and the model's 30 m grid misses any feature smaller than 30 m (Section 3). | Use finer elevation data, such as lidar, along each chosen trail. |
| Lifts are placed by hand | A different layout could allow a better map. | Include lift placement in the optimization, or compare several layouts. |
| Costs are not included | Construction, lift capacity and base facilities such as parking and roads limit a real resort. | Add a cost estimate as a rule or a quality term. |
| Some values rest on judgment | Unverified: the 50 m zone around lift bottoms and the $30^\circ$ angle behind the 115 m meeting zones (Section 4.2, rule 4), using the quality terms unscaled (Section 4.4), the band narrowing of $0.02$ (Section 5.3) and most annealing settings (Section 5.7). The weight bounds are a chosen range (Section 4.5). | Find sources for these values; rerun with other values. |
| $Q_2$ has too few main slopes | With about 9 main slopes in 5 length bins, $Q_2$ can take only a few values, so it hardly affects which map wins (Section 4.4). | Use 3 bins, or count every trail's length instead of main slopes only. |
| Tight turns narrow the trail | At a turn sharper than half the corridor width, the trail built there must be narrower than its corridor (Section 4.2, rule 10). | Builders check each tight switchback on site. |
| Simulated annealing gives no guarantee | It may not find the best possible map, and with one starting map we cannot tell how much a result depends on chance (Section 5.7). | Run more starting maps per weighting and compare their scores. |
| The ranking uses different measures than the design | Three quality terms ($Q_2$, $Q_4$, $Q_5$) cannot be measured for real resorts, so the ranking compares other quantities (Section 6). | Find data on real resorts' trail lengths and layouts. |

**How builders could choose trail widths.** Our map fixes where each trail goes and reserves a corridor around it: 70 m for trails that start at a platform and 45 m for the rest. Inside the corridor, the builders choose the actual width from information our model does not have:

- **Forest cover:** about three quarters of the ranch is covered by trees, while just over half of the ground above 8,000 ft is open (Zanaga et al., 2022). Open ground can take wider runs; forest must be cleared.
- **Finer terrain detail:** lidar surveys show rocks, gullies and small cliffs that a 30 m grid misses.
- **Skier traffic:** wider runs where many skiers merge, such as near lift bottoms.

**Table 8.3: Weaknesses found in the results**

| Weakness | Why it matters | Possible improvement |
|---|---|---|
| Green trails are not near the base | Beginners must ride lifts far from the base to find green trails (Section 6.6, check 4). | Add a quality term for green trails near the base, or a learning area beside the base. |
| Black trails are not the closest to straight downhill | Many black trails cross the slope at a blue grade between steep pitches (Section 6.6, check 5). | Make the drawing cost prefer the straight-downhill direction for black trails. |
| The final map's mix is at the edge of the tolerance | It is $25\%$ green and $35\%$ black, 5 percentage points from the target, so $Q_1 = 0$; most other maps are closer (Section 6.1). Its run met the mix only at step 29,250 of 30,000 (Appendix F). | Choose the medoid only among maps closer to the target mix. |
| A beginner-heavy market fills the green trails first | With the survey's customers, green is full while black is only a quarter full (Section 7.3). | Keep the green share high, or add beginner terrain outside the designed trails. |
| The skiable-area rank depends on a calibrated width | With other reasonable widths it ranks 10th to 14th, not 12th (Section 6.4). | Measure the skiable area of a few real resorts from their trail maps. |

### 8.3 Conclusion

- **Problem Part 1: the design.** Our model draws the trails on the ranch's elevation data, rejects every map that breaks one of 10 rules, and scores the rest with five quality terms. The final map, the most typical of the 20 maps from 20 weightings, has 160.3 km of trail in 122 trails, 9 main slopes of different lengths and 14 lifts. By effective color it is $25\%$ green, $40\%$ blue and $35\%$ black, within 5 percentage points of the target, and it has a course for each of the four Olympic alpine events.
- **Problem Part 2: the ranking.** Against the 16 North American resorts in the problem's data, the design ranks **5th in vertical drop**, **4th in terrain per lift** and **12th in skiable area**. These ranks hardly change across the 20 maps. It would be a resort with long descents and efficient lifts, packed onto less land than most of the large resorts it is compared with.
- **Problem Part 4: the skier mix.** With $50\%$ beginners, the trails hold about as many skiers at once as with a typical market: from $14\%$ fewer to $3\%$ more, depending on the method. So the resort can accommodate the survey's customers, but the green trails fill first while most black terrain stays empty. A learning area beside the base would add the beginner terrain this market needs without changing the trail mix.

## References

Anchorage Ski Club. (2023). *Arctic Valley master plan 2023* [Prepared by Huddle AK, SE Group, Interior Trails, & McKinley Research Group]. https://arcticvalley.org/wp/wp-content/uploads/2024/11/231009-Arctic-Valley-Master-Plan-Final.pdf

Arapahoe Basin Ski Area. (2025). *Arapahoe Basin Ski Area master development plan* [Prepared by SE Group]. USDA Forest Service, White River National Forest. https://www.fs.usda.gov/media/255839

Aspen Skiing Company. (2018). *Aspen Mountain master development plan 2018*. USDA Forest Service. https://www.fs.usda.gov/media/233276

Brent Harley and Associates. (n.d.). *Big White Ski Resort master plan (draft), Section 4: Ski resort master plan*. Province of British Columbia, Mountain Resorts Branch. https://www2.gov.bc.ca/assets/gov/farming-natural-resources-and-industry/natural-resource-use/all-seasons-resorts/big-white-project-review/big_white_ski_resort_master_plan_draft_section_4.pdf

Cochran, W. G. (1954). Some methods for strengthening the common χ² tests. *Biometrics, 10*(4), 417–451. https://doi.org/10.2307/3001616

COMAP. (2017). *HiMCM 2017 problems: Problem B, Ski slope*. https://www.contest.comap.com/highschool/contests/himcm/2017problems.html

Dijkstra, E. W. (1959). A note on two problems in connexion with graphs. *Numerische Mathematik, 1*(1), 269–271. https://doi.org/10.1007/BF01386390

Ecosign Resort Planners. (2018). *Tahoe Donner phase 1–4 technical assessment and resort concept*. https://www.tahoedonner.com/wp-content/uploads/2018/05/Ecosign-Report-for-Tahoe-Donner-2018-04-24.pdf

Eldora Mountain Resort. (2011). *2011 master plan* [Prepared by SE Group]. https://files.skimap.org/k32v057cdjnm54pq97a24gzr15a4.pdf

Föhn, P. M. B., & Meister, R. (1983). Distribution of snow drifts on ridge slopes: Measurements and theoretical approximations. *Annals of Glaciology, 4*, 52–57. https://doi.org/10.3189/S0260305500005231

International Ski and Snowboard Federation. (2026). *The international ski and snowboard competition rules (ICR), Book IV: Joint regulations for alpine skiing* (November 2026 ed.). https://assets.fis-ski.com/f/252177/x/aaa441df78/icr-17-11-2026.pdf

Jaccard, P. (1912). The distribution of the flora in the alpine zone. *New Phytologist, 11*(2), 37–50. https://doi.org/10.1111/j.1469-8137.1912.tb05611.x

Kaufman, L., & Rousseeuw, P. J. (1990). *Finding groups in data: An introduction to cluster analysis*. Wiley. https://doi.org/10.1002/9780470316801

Kirkpatrick, S., Gelatt, C. D., & Vecchi, M. P. (1983). Optimization by simulated annealing. *Science, 220*(4598), 671–680. https://doi.org/10.1126/science.220.4598.671

Loveland Ski Area. (2013). *Loveland Ski Area 2013 master plan*. https://skiloveland.com/wp-content/uploads/2015/07/Loveland-Ski-Area-2013-Master-Plan.pdf

Mount Sunapee Resort. (2020). *Five-year master development plan (2020–2025)*. https://www.nhstateparks.org/getmedia/329167c7-9ae7-444e-80ae-922a997b2a74/Mount-Sunapee_2020-2025-Master-Development-Plan_FINALpg1-55_1.pdf

SE Group. (2024). *Giants Ridge mountain operations assessment*. Minnesota Iron Range Resources and Rehabilitation. https://mn.gov/irrrb/assets/2024%20Giants%20Ridge%20Mountain%20Operations%20Assessment%20FINAL_tcm1047-767841.pdf

U.S. Geological Survey. (2024). *USGS 1/3 arc second n42w112 20240130* [Data set]. https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/13/TIFF/historical/n42w112/USGS_13_n42w112_20240130.tif

U.S. Geological Survey. (2026). *USGS 1/3 arc second n41w112 20260519* [Data set]. https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/13/TIFF/historical/n41w112/USGS_13_n41w112_20260519.tif

Wikipedia contributors. (n.d.). Comparison of North American ski resorts. In *Wikipedia*. Retrieved November 30, 2026, from https://en.wikipedia.org/wiki/Comparison_of_North_American_ski_resorts

Wolf Creek Ski Area. (2012). *Wolf Creek Ski Area master development plan: Appendices*. USDA Forest Service, Rio Grande National Forest. https://www.fs.usda.gov/sites/nfs/files/legacy-media/riogrande/WCSA%20MDP%20Appendices.pdf

Zanaga, D., Van De Kerchove, R., Daems, D., De Keersmaecker, W., Brockmann, C., Kirches, G., Wevers, J., Cartus, O., Santoro, M., Fritz, S., Lesiv, M., Herold, M., Tsendbazar, N.-E., Xu, P., Ramoino, F., & Arino, O. (2022). *ESA WorldCover 10 m 2021 v200* [Data set]. Zenodo. https://doi.org/10.5281/zenodo.7254221

## Appendix A. Seven master plans: trail width and difficulty

This appendix describes the seven ski area master plans we use, and the evidence for Assumption 2: width does not decide how hard a trail is. The same data sets the corridor widths and the minimum trail length (Section 4.2, rules 4 and 9).

**Data.** Seven resorts list every trail's length $L$ and area $\text{Area}$ in their master plans (Anchorage Ski Club, 2023; Aspen Skiing Company, 2018; Ecosign Resort Planners, 2018; Eldora Mountain Resort, 2011; Loveland Ski Area, 2013; Mount Sunapee Resort, 2020; Wolf Creek Ski Area, 2012). A trail's average width $w$, in meters, is

$$w = \frac{\text{Area}}{L}.$$

Roads and cat-tracks (narrower than 15 m) are left out, which leaves 380 runs.

**Method.** At each resort we rank the runs by width and by difficulty rating, then compare the two rankings with the Spearman rank correlation $r_s$. It runs from $-1$ to $+1$:

- $r_s = +1$: harder runs are always wider.
- $r_s = 0$: no link between width and difficulty.
- $r_s = -1$: harder runs are always narrower.

**Results.**

**Table A.1: Width and difficulty at seven resorts**

| Resort | Runs | $r_s$ (width vs. rating) | Median width |
|---|---|---|---|
| Tahoe Donner (CA) | 23 | $+0.83$ | 27 m |
| Wolf Creek (CO) | 84 | $+0.55$ | 46 m |
| Arctic Valley (AK) | 14 | $+0.53$ | 85 m |
| Loveland (CO) | 87 | $+0.36$ | 61 m |
| Mount Sunapee (NH) | 50 | $+0.01$ | 34 m |
| Eldora (CO) | 42 | $-0.01$ | 29 m |
| Aspen Mountain (CO) | 80 | $-0.11$ | 51 m |
| All seven | 380 | $+0.25$ | 45 m |

![Width vs. difficulty at seven resorts](../figures/trail_width/width_vs_rating_7_resorts.png)

**Figure A.1: Width vs. difficulty at seven resorts.** Each dot is one resort's $r_s$ from Table A.1, with its $95\%$ interval: the range that, given the number of runs, very likely contains the true value. Intervals that cross $0$ show no clear link. The dashed line is the value for all seven resorts together, $+0.25$. Made from the master plans' trail tables (data/trail_widths_7_resorts.csv).

Across all seven resorts, half of the runs are between 31 m and 71 m wide, and $6\%$ are shorter than 100 m.

**What it shows.** No resort rates narrower runs as harder. The only negative value (Aspen, $-0.11$) is too small to tell apart from zero. Where there is a link, harder runs are *wider*, because expert terrain is often open bowls and faces. So width does not make a trail harder, and we rate trails by steepness alone.

**Trails under lifts.** Four of the seven plans list official runs named for the lift line they follow: "Lift 1A Liftline" at Aspen Mountain, "D Boyce Lift Line" at Wolf Creek, "Liftline" and "Challenge Liftline" at Eldora, and "Liftline" at Mount Sunapee (Aspen Skiing Company, 2018; Eldora Mountain Resort, 2011; Mount Sunapee Resort, 2020; Wolf Creek Ski Area, 2012). This supports letting trails pass under lifts (Section 5.2).

**Table A.2: Variables in Appendix A**

| Variable | Meaning | Unit |
|---|---|---|
| $L$ | Length of a trail | m |
| $\text{Area}$ | Area of a trail | m² |
| $w$ | Average width of a trail | m |
| $r_s$ | Spearman rank correlation of width with difficulty rating ($-1$ to $+1$) | none |

## Appendix B. Terrain

This appendix shows the property's ground: its elevation and how its grades fall into the color bands (Section 3).

![Elevation data and ranch boundary](../figures/inputs/elevation_10m_ranch.png)

**Figure B.1: Elevation data and ranch boundary.** The U.S. Geological Survey's 10 m elevation grid around the ranch (U.S. Geological Survey, 2024, 2026), shaded and colored by elevation. Red: the ranch boundary read from the provided topographic map (COMAP, 2017), the three main pieces and the parcel inside them that is not part of the ranch. Orange: the three small detached parcels, which the model leaves out. Triangles: spot heights printed on the topographic map, used to check the elevation data.

![Grade bands inside the property](../figures/paper/grade_bands.png)

**Figure B.2: Grade bands inside the property.** The grade at every point of the 10 m grid, sorted into the problem's color bands (Section 1.1). Under $6\%$ (grey) is too flat to ski. The shares give Section 3.1: $32\%$ green, $25\%$ blue and $41\%$ black ground. The steep ground lies along the western ridge and the gentle ground in the northern and eastern valleys.

## Appendix C. Results of the 20 weightings

This appendix shows the final map from each of the 20 weightings (Sections 4.5 and 5) and how much the maps agree.

![Coverage across the 20 valid maps](../figures/resort/coverage.png)

**Figure C.1: Where the 20 maps agree.** For each 30 m grid cell, the share of the 20 final maps whose trail corridors cover it. Yellow cells are covered by almost every map; dark cells by only a few. The black outline is the part of the property where trails are drawn (Section 5.2); grey is the rest of the property. The maps agree on the main trails down from each platform and differ on the trails filled in between them. This is why the medoid, the most typical map, is a fair summary of all 20 (Section 5.9).

**Table C.1: The 20 weightings and their final maps**

| Weighting | $\alpha_1$ | $\alpha_2$ | $\alpha_3$ | $\alpha_4$ | $\alpha_5$ | Length (km) | Trails | Mix (green / blue / black) | $J$ |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 0.09 | 0.09 | 0.39 | 0.36 | 0.07 | 195.4 | 163 | 21 / 40 / 39 | 0.73 |
| **1 (medoid)** | 0.05 | 0.32 | 0.14 | 0.22 | 0.27 | 160.3 | 122 | 25 / 40 / 35 | 0.48 |
| 2 | 0.09 | 0.26 | 0.38 | 0.20 | 0.08 | 174.9 | 140 | 23 / 40 / 37 | 0.56 |
| 3 | 0.33 | 0.09 | 0.12 | 0.24 | 0.22 | 161.0 | 107 | 20 / 40 / 40 | 0.68 |
| 4 | 0.31 | 0.18 | 0.31 | 0.11 | 0.10 | 164.8 | 127 | 20 / 40 / 40 | 0.63 |
| 5 | 0.20 | 0.34 | 0.12 | 0.27 | 0.08 | 165.8 | 114 | 20 / 40 / 40 | 0.62 |
| 6 | 0.13 | 0.19 | 0.31 | 0.23 | 0.15 | 177.4 | 144 | 20 / 40 / 40 | 0.61 |
| 7 | 0.07 | 0.21 | 0.16 | 0.35 | 0.21 | 169.9 | 135 | 21 / 40 / 38 | 0.55 |
| 8 | 0.18 | 0.35 | 0.12 | 0.25 | 0.10 | 166.5 | 120 | 20 / 40 / 40 | 0.63 |
| 9 | 0.17 | 0.26 | 0.22 | 0.16 | 0.18 | 175.1 | 124 | 20 / 40 / 40 | 0.58 |
| 10 | 0.25 | 0.09 | 0.08 | 0.31 | 0.28 | 166.1 | 118 | 20 / 40 / 40 | 0.65 |
| 11 | 0.17 | 0.06 | 0.31 | 0.26 | 0.19 | 166.9 | 129 | 22 / 40 / 38 | 0.51 |
| 12 | 0.40 | 0.24 | 0.07 | 0.09 | 0.20 | 163.1 | 131 | 20 / 40 / 40 | 0.71 |
| 13 | 0.10 | 0.30 | 0.40 | 0.08 | 0.12 | 182.3 | 155 | 24 / 40 / 36 | 0.59 |
| 14 | 0.18 | 0.21 | 0.30 | 0.20 | 0.12 | 161.5 | 127 | 22 / 40 / 38 | 0.51 |
| 15 | 0.08 | 0.23 | 0.31 | 0.07 | 0.31 | 180.3 | 151 | 24 / 40 / 36 | 0.58 |
| 16 | 0.21 | 0.25 | 0.18 | 0.27 | 0.09 | 161.7 | 116 | 20 / 40 / 40 | 0.61 |
| 17 | 0.07 | 0.08 | 0.30 | 0.35 | 0.20 | 163.9 | 125 | 25 / 40 / 35 | 0.45 |
| 18 | 0.06 | 0.31 | 0.27 | 0.15 | 0.22 | 178.3 | 141 | 22 / 40 / 38 | 0.57 |
| 19 | 0.37 | 0.12 | 0.17 | 0.17 | 0.18 | 161.0 | 107 | 20 / 40 / 40 | 0.66 |

**Notes on Table C.1:**
- All 20 maps passed the strict check (Section 5.8). The mix is by effective color (Section 4.3), in percent.
- $J$ is each map's score under its *own* weighting, so it cannot be compared between rows.
- Weighting 1 is the medoid (Section 5.9): its map has the largest total similarity to the other 19. Its average similarity to them is $0.70$; between pairs of maps, the similarity ranges from $0.48$ to $0.87$.

**Table C.2: Variables in Appendix C**

| Variable | Meaning | Unit |
|---|---|---|
| $\alpha_1, \dots, \alpha_5$ | Weights of the quality terms $Q_1$ to $Q_5$ (Section 4.5) | none |
| $J$ | Total quality score (Section 4.5) | none |

## Appendix D. Main slopes and Olympic courses of the final map

This appendix lists the final map's main slopes and Olympic courses (Section 6.1). It shows that the map meets two parts of Problem Part 1: main slopes of different lengths, and courses for the Olympic alpine events.

**Table D.1: The 9 main slopes, longest first**

| # | From | To | Own color | Effective color | Length (m) | Drop (m) | Olympic course on it |
|---|---|---|---|---|---|---|---|
| 1 | P1 summit | base | green | green | 6,566 | 1,168 | – |
| 2 | P1 summit | T3 | black | black | 3,706 | 965 | Downhill, Super-G |
| 3 | P5 south ridge | T3 | green | green | 3,296 | 529 | – |
| 4 | P5 south ridge | T5 | green | green | 3,253 | 498 | – |
| 5 | P3 north ridge | T1 | green | green | 2,956 | 389 | – |
| 6 | P5 south ridge | T4 | green | green | 2,934 | 510 | – |
| 7 | P4 middle ridge | T3 | green | green | 2,816 | 519 | – |
| 8 | P7 south summit | T6 | black | black | 2,284 | 481 | Giant slalom |
| 9 | P3 north ridge | base | blue | blue | 2,205 | 344 | Slalom |

- A main slope runs from a platform to the base or a lift bottom (Section 1.1). Four more trails start at a platform but end by joining another trail, so they are not main slopes.
- The lengths range from 2,205 m to 6,566 m. Six of the nine are green, starting from four different platforms.
- "Own color" is the color of the trail's steepest 100 m stretch; "effective color" also counts the way to the trail and back down (Section 4.3). Here they agree for every main slope.

**Table D.2: The Olympic courses**

| Event | Starts at | Official drop range (m) | Course drop (m) | Course length (m) | Mean grade (%) |
|---|---|---|---|---|---|
| Downhill | P1 summit | 800 to 1100 | 950 | 3,575 | 27 |
| Super-G | P1 summit | 400 to 650 | 525 | 1,909 | 28 |
| Giant slalom | P7 south summit | 300 to 450 | 375 | 1,602 | 23 |
| Slalom | P3 north ridge | 180 to 220 | 200 | 1,113 | 18 |

- Each course is the top part of a main slope, from its platform down to the middle of its event's official vertical-drop range (International Ski and Snowboard Federation, 2026; Table 4.2).
- Course length is measured along the ground. Mean grade is the drop divided by the length.
- The downhill and super-G share a start; the super-G is the upper half of the downhill course. Figure 6.1 marks each course on the map.

Made from the final map's files by `models/paper_figures/appendix_tables.py`.

## Appendix E. Full ranking table

This appendix gives the full table behind Table 6.2: the 16 North American resorts in the problem's spreadsheet (COMAP, 2017) and our design, ranked in each of the three categories (Section 6.3). Rank 1 is the highest value. Resorts with equal values share a rank.

**Table E.1: The 17 resorts in the three ranking categories, sorted by vertical drop**

| Resort | Region | Vertical drop (m) | Rank | Skiable acres | Rank | Km per lift | Rank |
|---|---|---|---|---|---|---|---|
| Whistler Blackomb | British Columbia | 1,631 | 1 | 8,171 | 1 | 7.7 | 12 |
| Big Sky Resort | Montana | 1,326 | 2 | 5,800 | 3 | 8.9 | 11 |
| Jackson Hole | Wyoming | 1,261 | 3 | 2,500 | 13 | 9.7 | 5 |
| Beaver Creek | Colorado | 1,233 | 4 | 1,832 | 15 | 9.4 | 8 |
| **Our design** | Utah | 1,212 | 5 | 2,579 | 12 | 11.5 | 4 |
| Steamboat Springs | Colorado | 1,118 | 6 | 2,956 | 10 | 9.7 | 5 |
| Breckenridge | British Columbia | 1,082 | 7 | 2,500 | 13 | 15.8 | 2 |
| Lake Louis | Alberta | 991 | 8 | 4,200 | 6 | 19.9 | 1 |
| Breckenridge | Colorado | 988 | 9 | 2,908 | 11 | 6.7 | 13 |
| Vail | Colorado | 976 | 10 | 5,289 | 4 | 9.4 | 8 |
| Park City Mountain | Utah | 949 | 11 | 7,300 | 2 | 6.6 | 14 |
| Winter Park Resort | Colorado | 933 | 12 | 3,000 | 9 | 6.5 | 15 |
| Killington | Vermont | 930 | 13 | 1,509 | 16 | 6.3 | 16 |
| Sun Peaks | British Columbia | 884 | 14 | 4,270 | 5 | 15.0 | 3 |
| Squaw Valley | California | 870 | 15 | 3,600 | 7 | 4.2 | 17 |
| Sugarloaf Mountain | Maine | 860 | 16 | 1,153 | 17 | 9.2 | 10 |
| Silver Star | British Columbia | 760 | 17 | 3,269 | 8 | 9.6 | 7 |

- Names are spelled as in the spreadsheet ("Whistler Blackomb", "Lake Louis").
- "Breckenridge, British Columbia" matches no resort we could find under that name (Section 6.4).
- Vertical drop: peak minus base elevation for the resorts; highest minus lowest trail point for our design. Skiable acres: the spreadsheet's figure for the resorts; land within $\omega/2 = 44.5$ m of a trail for our design (Section 6.3). Km per lift: total trail length divided by the number of lifts.

**Table E.2: Variables in Appendix E**

| Variable | Meaning | Unit |
|---|---|---|
| $\omega$ | Width of the strip of skiable land counted around each trail (89) | m |

## Appendix F. Optimization progress

This appendix shows how simulated annealing (Section 5.7) changed the map in the run that produced the final map (weighting 1).

![Optimization progress of the final map's run](../figures/paper/optimization_progress.png)

**Figure F.1: Optimization progress, weighting 1.** Recorded every 50 of the 30,000 annealing steps. Top: the quality score $J$ (blue) and the score the optimization maximizes, $F = J - \mu V$ (orange). Middle: the total amount $V$ by which the 160 km and mix rules are broken. Bottom: total trail length, with 160 km dashed. Made from the run's record (`models/resort/results/run_w1_s0/trace.csv`) by `models/paper_figures/appendix_tables.py`.

**What it shows:**
- **The rules are met step by step.** The starting map is $160.5$ km long but off the mix ($V = 0.22$). In the first 3,000 steps the map trades length for a better mix and falls to $153.7$ km. By step 9,000 it is back above 160 km. After that, $V$ comes almost entirely from the mix, and it shrinks slowly.
- **The final map's run was the slowest to become valid.** Its rule breaking first reached $0$ at step 29,250 of 30,000. Every other weighting reached $0$ by step 21,850, and half of them by step 12,600. Weighting 1 gives the mix term $Q_1$ the smallest weight ($0.05$, Table C.1), so its score pulls least toward the target mix. This is why its mix sits at the edge of the tolerance (Section 6.1).
- **Why $F$ falls for most of the run:** the penalty weight $\mu$ grows from 1 to 100 (Section 5.6), while $V$ is still above $0$. Once $V$ reaches $0$, $F$ equals $J$.
- **The quality score rises from $0.365$ to $0.482$.** The last change is at step 29,500. The hill-climb then kept one more change (Section 5.8).

**Table F.1: Variables in Appendix F**

| Variable | Meaning | Unit |
|---|---|---|
| $J$ | Quality score (Section 4.5) | none |
| $V$ | Total amount by which rules 2 and 7 are broken | none |
| $\mu$ | Penalty weight, from 1 to 100 during the run | none |
| $F$ | Score used during optimization, $J - \mu V$ | none |

## Appendix G. Layout: platforms, terminals and lifts

This appendix lists the hand-placed layout used in every run (Section 5.2): where each platform and terminal is, and each lift's size. Positions are in meters east ($x$) and north ($y$) of the reference point near the middle of the property (Section 1.2). Elevations are from the elevation grid.

**Table G.1: Platforms and terminals**

| Name | Type | East x (m) | North y (m) | Elevation (m) |
|---|---|---|---|---|
| P1 summit | platform | -2,700 | 1,200 | 2,796 |
| P2 beginner | platform | 0 | 2,940 | 1,811 |
| P3 north ridge | platform | -300 | 2,200 | 1,970 |
| P4 middle ridge | platform | -1,200 | 300 | 2,350 |
| P5 south ridge | platform | -1,000 | -800 | 2,360 |
| P6 far-south ridge | platform | -1,320 | -3,120 | 2,524 |
| P7 south summit | platform | -1,300 | -4,000 | 2,527 |
| P8 green ridge | platform | -690 | 1,410 | 2,073 |
| base | terminal (base) | -200 | 4,300 | 1,629 |
| T1 | terminal (lift bottom) | 1,500 | 4,400 | 1,584 |
| T2 | terminal (lift bottom) | 1,500 | 1,550 | 1,699 |
| T3 | terminal (lift bottom) | 700 | 1,000 | 1,831 |
| T4 | terminal (lift bottom) | 800 | -200 | 1,850 |
| T5 | terminal (lift bottom) | 1,300 | -1,750 | 1,863 |
| T6 | terminal (lift bottom) | 800 | -3,750 | 2,039 |

**Table G.2: The 14 lifts**

| Bottom | Top | Horizontal length (m) | Vertical rise (m) | Length along the cable line (m) |
|---|---|---|---|---|
| base | P1 summit | 3,982 | 1,168 | 4,150 |
| base | P2 beginner | 1,375 | 183 | 1,387 |
| base | P3 north ridge | 2,102 | 341 | 2,130 |
| base | P8 green ridge | 2,931 | 445 | 2,965 |
| T1 | P3 north ridge | 2,843 | 386 | 2,869 |
| T1 | P4 middle ridge | 4,909 | 767 | 4,969 |
| T2 | P4 middle ridge | 2,975 | 652 | 3,046 |
| T3 | P4 middle ridge | 2,025 | 519 | 2,090 |
| T3 | P5 south ridge | 2,476 | 529 | 2,532 |
| T4 | P5 south ridge | 1,897 | 509 | 1,965 |
| T5 | P5 south ridge | 2,488 | 497 | 2,538 |
| T5 | P6 far-south ridge | 2,957 | 661 | 3,030 |
| T6 | P6 far-south ridge | 2,212 | 484 | 2,264 |
| T6 | P7 south summit | 2,115 | 488 | 2,170 |


- Each lift is a straight line from its bottom to its top (Section 5.2). Length along the cable line is $\sqrt{d^2 + \Delta z^2}$, from the horizontal length $d$ and the vertical rise $\Delta z$.
- The base has four lifts, more than any lift bottom.
- Four lifts are transfer lifts, with no trail from their top back down to their own bottom: base to P8, T1 to P4, T2 to P4 and T5 to P6 (Section 5.2).

Made from `models/resort/layout.csv` and the elevation grid by `models/paper_figures/appendix_tables.py`.

**Table G.3: Variables in Appendix G**

| Variable | Meaning | Unit |
|---|---|---|
| $x$, $y$ | Position east and north of the reference point | m |
| $d$ | Horizontal length of a lift | m |
| $\Delta z$ | Vertical rise of a lift | m |
