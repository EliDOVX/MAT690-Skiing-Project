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
