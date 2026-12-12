## 4. The objective: rules and score

### 4.1 Two layers

Our model judges a map in two steps:

- **Pass/fail rules (Section 4.2):** conditions a map must meet to be a valid ski area. A map that breaks any rule is rejected, however good it is otherwise.
- **Quality score (Section 4.4):** a number from 0 to 1 that ranks the maps that pass every rule. Higher is better.

The score measures variety, because we assume a better resort offers more variety (Assumption 1).

### 4.2 Rules for a valid map

1. **Inside the property.** Every trail and lift lies inside the ranch boundary drawn on the provided topographic map (COMAP, 2017).
2. **At least 160 km.** Total trail length is at least 160 km, as the problem requires (COMAP, 2017).
3. **Connected.** Every trail starts at a platform or on another trail, and ends at the base, a lift bottom or another trail. So every trail can be reached and left.
4. **No overlap.** No two corridors overlap.
    - Main slopes have 70 m corridors and branch trails have 45 m corridors. Half of real runs are under 45 m wide, and three quarters are under about 70 m (Appendix A). Main slopes get the wider corridor because they carry everyone coming off a lift, while a branch carries only those who turn onto it.
    - No corridor may come within 50 m of a lift bottom, except trails that end there, leaving room for skiers to queue and load. Ski area plans call for this space but give no size (Arapahoe Basin Ski Area, 2025), so the 50 m value is **unverified**. It is a round number a little wider than a branch corridor.
5. **Skiable grade.** Every 100 m stretch of every trail has a grade between $6\%$ and $80\%$. Below $6\%$ is too flat to ski, the problem's lower edge for green (COMAP, 2017). $80\%$ is the maximum for expert terrain in ski area design (SE Group, 2024).
6. **Color.** Each trail's color comes from its steepest 100 m stretch (Section 1.2). Ski areas rate a run by its steepest *sustained* section, and short pitches don't change the rating (Arapahoe Basin Ski Area, 2025).
7. **Mix near 20/40/40.** Each color's share of total trail length is within 5 percentage points of its target: green $15\%$ to $25\%$, blue and black $35\%$ to $45\%$. The problem asks for "approximately" 20/40/40, stated to the nearest $10\%$, so a share within 5 points still rounds to its target (COMAP, 2017). The mix uses each trail's effective color (Section 4.3).
8. **Olympic courses.** The problem says the resort could host the Winter Olympics (COMAP, 2017). We read this as the alpine events, the Olympic events raced on ski trails. The map needs one course per event whose vertical drop $\Delta z$ fits the men's Olympic range (International Ski and Snowboard Federation, 2026). The women's ranges start no higher, so a men's course can also host women's races.

    | Event | Vertical drop $\Delta z$ |
    |---|---|
    | Downhill | 800 to 1,100 m |
    | Super-G | 400 to 650 m |
    | Giant slalom | 300 to 450 m |
    | Slalom | 180 to 220 m |

9. **Minimum length.** Every trail is at least 100 m long, so short connectors don't count as trails. Only $6\%$ of real runs are shorter (Appendix A data).
10. **Turn sharpness.** A trail never turns more sharply than radius $r_{\min} = w/2$. A sharper turn would fold the corridor over itself. This rules out zigzags, which would add length for free, but still allows switchbacks.

### 4.3 Effective color

A green branch that leaves a black trail is green ground that only an advanced skier can reach, so it does not serve beginners. For the mix, each trail therefore counts as hard as the hardest trail a skier must use to reach it or to get back down from it:

$$c^* = \max(c,\ a,\ x)$$

- $c$ is the trail's own color, from its steepness (rule 6).
- $a$ is the hardest color on the *easiest* route from the base to the trail (lifts need no skill).
- $x$ is the hardest color on the easiest route from the trail back down to a lift or the base.

Colors are numbered green = 1, blue = 2, black = 3. The posted color of a trail is still its own color $c$.

### 4.4 The five quality terms

Each term runs from 0 (worst) to 1 (best) and measures one kind of variety.

**Q1: Closeness to the mix.** With $m_k$ the share of total length of color $k$ and $t_k$ its target (0.2, 0.4, 0.4):

$$D = \tfrac{1}{2}\sum_k |m_k - t_k|, \qquad Q_1 = 1 - \frac{D}{\delta}, \qquad \delta = 0.05$$

$Q_1 = 1$ for an exact match and $0$ at the edge of the 5-point tolerance (rule 7).

**Q2: Variety of main-slope lengths.** The problem asks for "main slopes of varying lengths" (COMAP, 2017). Main-slope lengths are sorted into $B = 5$ equal-width bins, from 100 m to the longest run the terrain allows. With $p_b$ the share of main slopes in bin $b$:

$$Q_2 = \frac{-\sum_b p_b \ln p_b}{\ln B}$$

- This is the Shannon evenness: $1$ when the slopes are spread equally across the bins, $0$ when all are in one bin.
- A share in a bin means little with fewer than about 5 slopes in it (Cochran, 1954), so 5 bins need about 25 main slopes. With fewer main slopes, we use 4 or 3 bins.

**Q3: Number of trails near typical.** The problem asks for "plenty of trails" (COMAP, 2017), but packing the mountain is not better. $Q_3$ rises from $0$ at $N_{\min} = 100$ trails to $1$ at $N_{25} = 175$, stays at $1$ up to $N_{75} = 250$, and falls back to $0$ at $N_{\max} = 350$:

$$
Q_3(N) =
\begin{cases}
\dfrac{N - N_{\min}}{N_{25} - N_{\min}} & N_{\min} \le N < N_{25} \\[6pt]
1 & N_{25} \le N \le N_{75} \\[6pt]
\dfrac{N_{\max} - N}{N_{\max} - N_{75}} & N_{75} < N \le N_{\max} \\[6pt]
0 & \text{otherwise}
\end{cases}
$$

The four numbers are the lowest, middle-half and highest trail counts of 25 large North American resorts, scaled to our 5,500 acres of potential slopes (COMAP, 2017; Wikipedia contributors, n.d.).

**Q4: Spread across the mountain.** Trails should not all crowd onto one lift. With $\ell_j$ the share of total length starting from platform $j$ (with its branches) and $P$ platforms:

$$Q_4 = \frac{-\sum_j \ell_j \ln \ell_j}{\ln P}$$

**Q5: Trail consistency.** Ski area design asks that "each run must have a relatively consistent grade corresponding with the identified ability level" (SE Group, 2024). $C_i$ is the share of trail $i$ whose 100 m grade lies in its color's band, leaving out its last $L_{\text{out}} = 50$ m, where trails normally flatten out at the bottom. $Q_5$ is the length-weighted average:

$$C_i = \frac{\text{length of trail } i \text{ in its band, excluding the last } L_{\text{out}}}{L_i - L_{\text{out}}}, \qquad Q_5 = \frac{\sum_i L_i\, C_i}{L}$$

**Scaling.** Each of Q2 to Q5 is rescaled so that $0$ and $1$ are the worst and best values a valid map can actually reach, so that every term matters. *[Scaling values to be added after the calibration runs.]*

### 4.5 Total score

$$J = \sum_{j=1}^{5} \alpha_j Q_j, \qquad \alpha_j \ge 0, \qquad \sum_j \alpha_j = 1$$

- The weight $\alpha_j$ says how much term $Q_j$ counts.
- Nothing in the problem or the data says one weighting is better than another, so every weighting within the bounds is equally likely, and we run the model for many random weightings. *[Weight bounds and number of weightings to be added.]*

### 4.6 What the score leaves out on purpose

- **Vertical drop and snow:** set by the property, not by the design.
- **Length beyond 160 km:** rule 2 sets the minimum, and Q3 keeps the number of trails typical.
- **Twistiness:** a trail's grade $g$, the ground's steepness $S$ and the angle $\theta$ between the trail and the straight-down direction satisfy $g = S\cos\theta$. Within one color, $g$ is held in a band, so twistiness is set almost entirely by the terrain and would add nothing.

**Table 4.1: Variables in Section 4**

| Variable | Meaning | Unit |
|---|---|---|
| $w$ | Corridor width (70 for main slopes, 45 for branch trails) | m |
| $r_{\min}$ | Sharpest allowed turn radius | m |
| $\Delta z$ | Vertical drop of a course | m |
| $c$, $c^*$ | Own color and effective color of a trail (1 = green, 2 = blue, 3 = black) | none |
| $a$, $x$ | Hardest color on the easiest route to a trail and back down from it | none |
| $k$ | A color (green, blue or black) | none |
| $m_k$, $t_k$ | Share of total length of color $k$, and its target | none |
| $D$ | Distance between the mix and the target | none |
| $\delta$ | Mix tolerance, $0.05$ | none |
| $B$, $b$ | Number of length bins (5), and one bin | none |
| $p_b$ | Share of main slopes in bin $b$ | none |
| $N$ | Number of trails | trails |
| $N_{\min}, N_{25}, N_{75}, N_{\max}$ | Trail counts where $Q_3$ starts, reaches, leaves and ends full credit (100, 175, 250, 350) | trails |
| $P$, $j$ | Number of platforms, and one platform | none |
| $\ell_j$ | Share of total length starting from platform $j$ | none |
| $i$ | A trail | none |
| $L_i$, $L$ | Length of trail $i$, and total length of all trails | m |
| $L_{\text{out}}$ | Bottom stretch left out of $Q_5$, 50 | m |
| $C_i$ | Share of trail $i$ in its color's band | none |
| $Q_1, \dots, Q_5$ | The five quality terms | none |
| $\alpha_j$ | Weight of quality term $Q_j$ | none |
| $J$ | Total quality score | none |
| $g$, $S$, $\theta$ | Trail grade, ground steepness, angle from straight downhill | %, %, degrees |
