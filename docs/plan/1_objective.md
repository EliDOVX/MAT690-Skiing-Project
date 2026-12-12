# Part 1: the objective function and valid weights

Part of the [modeling plan](README.md). This part defines:

- what counts as a **valid map** (pass/fail conditions, Section 2);
- how valid maps are **scored** (quality terms, Sections 3 and 4);
- the **weights** that [Part 2](2_optimization.md) samples (Section 5).

**Status:** provisionally decided (team, 2026-12-09); open items are marked. Build it so terms are easy to add, remove or redefine, because the checks in Section 6 may change the list. Section 8 is history; where it differs from Sections 2 to 5, those win.

---

## 1. Structure (decided)

- **Pass/fail conditions:** a map must meet them to be a valid ski area.
- **Quality terms:** they rank valid maps.
- **Quality is measured as variety** ([A35](../ASSUMPTIONS.md#a35-quality-means-variety), unverified): a more varied resort appeals to more kinds of skiers.

---

## 2. Pass/fail conditions

How each is handled during the search: [Part 2](2_optimization.md), Section 5.1. All are checked strictly on the final map (Part 2, Section 7).

| Condition | Rule |
|---|---|
| Inside the property | Inside the ranch boundary (A38). |
| At least 160 km | Stated requirement. |
| Connected | Every trail starts at a platform or on another trail, and ends at the base, a lift bottom or another trail. |
| No overlap | Corridors don't overlap, and stay out of lift keep-out zones (A53). |
| Skiable grade | Every section between 6 % and 80 % (A41). |
| Rated by steepest section | Own color from the steepest window (A29, A40). |
| Mix near 20/40/40 | Each effective color within 5 points of its target (A42, A60). |
| Olympic courses | One per alpine event, chosen first and locked (A34, A55). |
| Minimum trail length | 100 m (A44). |
| Turn sharpness | Radius at least $w/2$ (A43). |

**Why two of these were added:**
- **Minimum trail length:** without it, a 50 m connector counts as a full trail and inflates Q3; no-overlap doesn't prevent that. It is also the lower end of Q2's bins.
- **Turn sharpness:** stops zigzags, which would add length toward 160 km and lower grades for free, while still allowing switchbacks, which greens need on steep ground. Limiting only the angle between consecutive guide points would wrongly ban switchbacks (nearly 180°).

**Beginner access** is not a separate condition: it is handled by effective colors ([A60](../ASSUMPTIONS.md#a60-beginner-access-effective-color), Evan, 2026-12-12), so greens beginners can't reach count as blue or black in the mix.

### 2.1 Rules for a valid map

The values that make the conditions above checkable. Moved here from `docs/ASSUMPTIONS.md` on 2026-12-12 (Evan): they are rules of a valid system more than assumptions. Numbers unchanged.

| No. | Rule | Value |
|---|---|---|
| A40 | Grade window | $\ell = 100$ m |
| A41 | Skiable grade | $6\,\%$ to $80\,\%$ |
| A42 | Mix tolerance | $\pm 5$ points |
| A43 | Turn sharpness | radius $\ge w/2$ |
| A44 | Minimum trail length | $100$ m |
| A53 | Keep-out radius (**unverified**) | $50$ m |
| A55 | Olympic drops | FIS men's ranges |
| A65 | Main-slope corridor | $70$ m |
| A66 | Branch-trail corridor | $45$ m |

**7-resort data** (used by several entries): `data/trail_widths_7_resorts.csv`, 385 runs with roads removed, from the terrain tables of seven master plans (Anchorage Ski Club, 2023; Aspen Skiing Company, 2018; Ecosign Resort Planners, 2018; Eldora Mountain Resort, 2011; Loveland Ski Area, 2013; Mount Sunapee Resort, 2020; Wolf Creek Ski Area, 2012). Details of every value: [docs/notes/constants_research.md](../notes/constants_research.md).

#### A40. Grade window
**Rule:** A trail's grade at any point is its mean grade over a window of $\ell = 100$ m of trail centred there. The rating (A29) uses the steepest window; Q5 uses the same window.

**Definition:** with $s$ the distance along the trail (m) and $z$ the elevation (m),
$$\bar g(s) = \frac{\lvert z(s-\ell/2) - z(s+\ell/2)\rvert}{\ell}.$$

**Why a window:** ski areas rate a run by its "maximum sustained gradient"; "short sections of a trail can be more or less steep without affecting the overall run designation", and only "a sustained steeper pitch" moves it up (Arapahoe Basin Ski Area, 2025, p. 14). The source gives no length, so the window makes "sustained" precise.

**Why 100 m (derivation):**
- A window grade uses two elevations, each with error $\sigma$ (m), so its error is about $\varepsilon \approx \sqrt{2}\,\sigma/\ell$.
- Two elevation grids compared in [docs/notes/elevation_data.md](../notes/elevation_data.md) (check 5) differ by a median of 2.4 m, so $\sigma \approx 2.5$ m per grid.
- That gives about 7 points of grade error at $\ell = 50$ m and 3.5 points at $\ell = 100$ m. The blue band is 15 points wide, so 100 m keeps the error well inside one band. (An upper bound: the 10 m USGS data alone is likely more accurate.)

**Worked example:** a 400 m trail at 30 % with one 40 m pitch at 50 %:
- steepest 50 m window: $(40 \times 0.50 + 10 \times 0.30)/50 = 46\,\%$ (black);
- steepest 100 m window: $(40 \times 0.50 + 60 \times 0.30)/100 = 38\,\%$ (blue), its sustained grade.

**Notes:** $\ell$ equals the minimum trail length (A44), so every trail has a full window. A longer window rates trails easier, so the paper should state it. **Sensitivity check (if time allows):** rerun with $\ell = 50$ m.

**Source:** Arapahoe Basin Ski Area (2025, p. 14); docs/notes/elevation_data.md, check 5. **Added:** Claude, 2026-12-10, as [INCOMPLETE]; completed 2026-12-12, approved by Evan ("commit").

#### A41. Skiable grade
**Rule:** Every section of every trail has a grade between $g_{\min} = 6\,\%$ and $g_{\max} = 80\,\%$ (measured over the A40 window).

**Why:**
- **Minimum:** 6 % is the problem's lower edge of the green band (COMAP, 2017).
- **Maximum:** SE Group puts expert terrain at "over 55% (maximum of 80%)" (SE Group, 2024, p. 16).
- **Check against the 7-resort data:** the 99th percentile of a run's maximum grade is 79 % (largest 92 %); the 1st percentile of a run's average grade is 6.8 %.

**Sensitivity check (if time allows):** rerun with $g_{\min} = 8\,\%$ (SE Group's beginner lower edge) and $g_{\max} = 70\,\%$ (the "extreme terrain" threshold, Arapahoe Basin Ski Area, 2025, p. 17).

**Source:** COMAP (2017); SE Group (2024, p. 16); Arapahoe Basin Ski Area (2025, p. 17); 7-resort data. **Added:** Claude, 2026-12-10, as [INCOMPLETE]; completed 2026-12-11, approved by Evan (rounded).

#### A42. Mix tolerance
**Rule:** The 20 / 40 / 40 mix passes when each color's share of total length (A30) is within 5 points of its target: green 15–25 %, blue 35–45 %, black 35–45 %. Q1 uses $\delta = 0.05$.

**How it is used:** with $m_k$ color $k$'s share and $t_k$ its target, $D = \tfrac12 \sum_k \lvert m_k - t_k\rvert$ and $Q_1 = 1 - D/\delta$ (Section 4). If every color is within 5 points, $D \le 0.05$, so $Q_1$ runs from 0 at the edge to 1 for an exact match.

**Why 5 points:**
- The problem asks for "approximately" 20/40/40 (COMAP, 2017), stated to the nearest 10 %. A share within 5 points still rounds to its target, so any passing map can honestly be called 20/40/40; 28 % green would round to 30 %.
- The design chooses every trail, so it can control its mix closely, unlike a real resort.

**Worked example:** 22/38/40 gives $D = 0.02$, $Q_1 = 0.60$; 24/36/40 gives $D = 0.04$, $Q_1 = 0.20$; 28/35/37 fails.

**Feasibility:** inside the boundary, 33 % of the ground is 6–25 %, 26 % is 25–40 % and 40 % is steeper (10 m data). A trail can hold a blue grade across steeper ground by traversing it ($g = S\cos\theta$, Section 3), so 40 % blue should be reachable.

**Fallback, fixed now:** if the calibration runs can't stay within 5 points, the tolerance becomes 10 points and the reason is logged. **Sensitivity check (if time allows):** rerun at 10 points.

**Source:** COMAP (2017). **Added:** Claude, 2026-12-10, as [INCOMPLETE]; completed 2026-12-12, approved by Evan ("commit").

#### A43. Turn sharpness
**Rule:** A trail's center line never turns more sharply than radius $r_{\min} = w/2$, with $w$ its corridor width (A65, A66). Equivalently, its direction changes by at most $\Delta\theta_{\max}(s) = 2s/w$ radians within any stretch of length $s$; the check uses $s = 50$ m.

**Derivation** (no ski-area source gives a turning limit for downhill runs):
- Where the center line turns with radius $r$, the corridor's inner edge turns with radius $r - w/2$. For $r < w/2$ that is negative: the corridor folds over itself. So $r_{\min} = w/2$ is the sharpest turn a corridor can make.
- An arc of length $s$ at radius $r$ turns through $s/r$ radians, which gives $\Delta\theta_{\max}(s) = 2s/w$.

**Worked example:** with $w_{\text{sec}} = 45$ m and $s = 50$ m, $\Delta\theta_{\max} \approx 2.2$ rad $\approx 130^\circ$. A full switchback ($180^\circ$) needs at least about 70 m of trail: switchbacks stay possible, zigzags are ruled out.

**Comparison:** Nordic trail guidance allows an inside turning radius of 20 to 30 ft (New York State Department of Environmental Conservation & Adirondack Park Agency, 2018, p. 7), much looser, so this limit is not stricter than practice. **Sensitivity check (if time allows):** rerun with $r_{\min} = w$.

**Source:** derivation above; NYS DEC & APA (2018, p. 7). **Added:** Claude, 2026-12-10, as [INCOMPLETE]; completed 2026-12-11, approved by Evan.

#### A44. Minimum trail length
**Rule:** Every trail is at least $L_{\min} = 100$ m long.

**Why:**
- **7-resort data:** 6 % of real runs are shorter than 100 m and 25 % shorter than 250 m; the median is 381 m.
- Q3's targets (A47) come from resorts' full run counts, which include short runs, so the cut-off is low enough to count trails the way resorts do.
- 100 m still rules out the 50 m connectors the plan doesn't want counted as trails.
- It is the lower end of Q2's bins, and must stay above the Q5 run-out (A45).

**Sensitivity check (if time allows):** rerun with $L_{\min} = 250$ m (the 25th percentile).

**Source:** 7-resort data. **Added:** Claude, 2026-12-10, as [INCOMPLETE]; completed 2026-12-11, approved by Evan.

#### A53. Keep-out radius (unverified)
**Rule:** Each lift bottom station has a circular keep-out zone of radius $r_k = 50$ m (A32). No trail corridor may enter it, except trails meant to end at that station. **Unverified.**

**What it is for:** trails may pass under lift lines (A32), but not through the ground around a bottom station, where skiers queue and load.
- The zone applies to the whole corridor, so a main slope's center line passes at least $50 + 35 = 85$ m from a station and a branch's at least $50 + 22.5 = 72.5$ m (A65, A66).
- The zone covers $\pi r_k^2 \approx 7{,}850$ m² (about 0.8 ha).
- It is enforced through the no-overlap penalty and must be zero on the final map ([Part 2](2_optimization.md), Sections 2.2 and 5.1).

**Facts from sources:**
- Arapahoe Basin lists "the need for circulation space at the lower and upper terminal sites" as a lift-design consideration, but gives no size (Arapahoe Basin Ski Area, 2025, p. 15).
- The Alta assessment gives the footprint "for both terminals" of a small fixed-grip lift as "approximately 110 feet long and 75 feet wide" (U.S. Department of Agriculture, Forest Service, 2018, p. 23), about 34 × 23 m, so a terminal fits inside the zone with about 30 m or more to spare on every side.

**Why unverified:** no source found sizes the loading area and queue (checked: Arapahoe Basin 2025, Monarch 2011, Loveland 2013, Wolf Creek 2012, Snowmass EA, Alta EA 2018). 50 m is a round number a little wider than the 45 m branch corridor. The expected effect is small: only trails passing close to a few stations are affected.

**Sensitivity check (if time allows):** rerun with $r_k = 25$ m and 100 m. **Open:** find a source for the queue size (task in docs/TASKS.md).

**Source:** Arapahoe Basin Ski Area (2025, p. 15); U.S. Department of Agriculture, Forest Service (2018, p. 23). **Added:** Claude, 2026-12-10; completed 2026-12-12; Evan asked that it be recorded as unverified with a source to be found.

#### A55. Olympic drops
**Rule:** A fall-line route qualifies as an Olympic course if its vertical drop $\Delta z$ (m) lies in the FIS men's range for Olympic Winter Games:

| Event | Drop (m) |
|---|---|
| Downhill | $800 \le \Delta z \le 1100$ |
| Super-G | $400 \le \Delta z \le 650$ |
| Giant slalom | $300 \le \Delta z \le 450$ |
| Slalom | $180 \le \Delta z \le 220$ |

Alpine combined needs no separate course.

**Facts from the source** (International Ski and Snowboard Federation [FIS], 2026):
- Downhill: men 800 m (exceptionally 750 m) to 1100 m, women 450 to 800 m (art. 701.1).
- Slalom: men 180 to 220 m, women 140 to 220 m (art. 801.1).
- Giant slalom: men 250 to 450 m, women 250 to 400 m, Olympic minimum 300 m for both (art. 901.1).
- Super-G: men 400 to 650 m, women 400 to 600 m (art. 1001.1).
- Alpine combined is a downhill or super-G run plus a slalom on courses homologated for those events (art. 1101).
- Olympic slalom slopes are about 33 % to 45 %, above about 52 % only in very short parts (art. 802.1.1); the chosen slalom route can report this.

**Why the men's range:** in every event the women's minimum is no higher than the men's, so a route that fits the men's range can also host a women's race by starting lower.

**Source:** FIS (2026), arts. 701.1, 801.1, 802.1.1, 901.1, 1001.1, 1101. **Added:** Claude, 2026-12-10, as [INCOMPLETE]; completed 2026-12-11, approved by Evan.

#### A65. Main-slope corridor
**Rule:** Every main slope has corridor width $w_{\text{main}} = 70$ m (A64).

**Why:**
- **7-resort data:** run widths have quartiles of 31, 45 and 71 m.
- The corridor is room for the builders (A64), so it should hold most real widths: 75 % of real runs are 70 m wide or less.
- Main slopes carry more traffic, so they get the larger corridor (A64). Rounded from the upper quartile at Evan's request.

**Sensitivity check (if time allows):** rerun with 45 m main and 30 m branch corridors (median and lower quartile): more trails fit, less room for builders.

**Source:** 7-resort data; docs/notes/trail_width.md. **Added:** Claude, 2026-12-11; approved by Evan (rounded).

#### A66. Branch-trail corridor
**Rule:** Every branch trail has corridor width $w_{\text{sec}} = 45$ m, so $w_{\text{sec}} < w_{\text{main}}$.

**Why:**
- **7-resort data:** 45 m is the median run width; 51 % of real runs are 45 m wide or less.
- A branch carries less traffic than the slope it leaves (A64), so it gets the typical width, not the upper quartile.

**Sensitivity check (if time allows):** the paired rerun in A65.

**Source:** 7-resort data. **Added:** Claude, 2026-12-11; approved by Evan (rounded).

### 2.2 How the problem's rating factors are handled (team, 2026-12-09)

The problem lists these factors only to say how difficulty is rated. So the model controls difficulty through **steepness** and keeps the other factors from changing it.

| Factor | How the model handles it | Why |
|---|---|---|
| Steepness | **Modeled:** sets the rating, from the steepest section (A29). | The problem's main factor; comes straight from the elevation data. |
| Trail width | **Not modeled:** a fixed corridor by trail type, a margin for builders (A64 to A66). | Real data shows no "narrower is harder" link, and width would be a free variable (A64). |
| Sharpest turns | **Ruled out** by the turn-sharpness condition (A43). | With no sharp turns, turns don't raise any rating. |
| Grooming | **Every trail is groomed.** | Like width, a resort choice that would otherwise be a free variable. |
| Roughness | **Not modeled.** | The grid can't resolve moguls or rocks. |

- **Width evidence:** Evan (2026-12-11) asked for more data behind $r_s \approx +0.25$ (task in docs/TASKS.md).
- **Sensitivity check (if time allows):** shift the grade bands by ±5 points (A29). This stands in for the fixed factors, which in reality could make a trail rate a little harder or easier.

---

## 3. Quality terms

Five terms, each scaled to 0–1 over the range valid maps reach, higher better (Section 4).

| # | Term | Captures | Goal |
|---|---|---|---|
| Q1 | Closeness to 20/40/40 | Variety across ability levels | Problem |
| Q2 | Length variety of main slopes | "Main slopes of varying lengths" | Problem |
| Q3 | Trail count near typical | "Plenty of trails", without oversaturation | Problem |
| Q4 | Spread across platforms | Variety of setting; less crowding | Variety principle |
| Q5 | Trail consistency | Each trail skis like its color | Problem's bands; A48 |

**What each term adds:**
- **Q2** counts main slopes (not length) across length bins, colors pooled (team, 2026-12-09). Not standard deviation (Section 8).
- **Q3:** the no-overlap condition and minimum length stop near-duplicate or tiny trails from inflating the count.
- **Q4:** without it, nothing stops all trails packing onto one face, as happened in the objective-weights model.
- **Q5:** a skier who picks a blue expects blue terrain. A blue that is mostly 10 % with one 35 % pitch is rated blue but doesn't ski like one. This makes the ratings, and so the variety terms, meaningful. It mostly affects blues and blacks, since the minimum grade keeps greens in band. Sourced in [A48](../ASSUMPTIONS.md#a48-q5-measures-trail-consistency).

**Choices made:**
- **No steepness-variety term within colors:** trails take the grade the terrain gives, and Q4 spreads trails across the mountain, so it should arise by itself. It is checked instead (Section 6).
- **Share-in-band, not average ÷ steepest grade:** most trails flatten at the bottom. That run-out is normal, but a ratio would penalize it (see A45).
- **Twistiness dropped** (team, 2026-12-09). A trail's grade $g$, the terrain's steepness $S$ and the angle $\theta$ from the fall line satisfy $g = S\cos\theta$, so fall-line alignment is $\cos\theta = g/S$. Within one color $g$ is held in a band, so alignment is set almost entirely by the terrain. The term would duplicate terrain steepness and location. **The paper should state this argument.** Turn sharpness stays, as a realism rule.

**Every term must pass four tests:**
1. It measures something the others don't (Section 6).
2. Something limits it, so the optimizer can't push it to an extreme for free. Trail width failed this (Section 8).
3. There's a stated reason it makes a better resort, from the problem or a source.
4. Dropping it changes the final map (drop-one test, Section 6).

**Rules for any term:**
- **No term rewards size without limit** (team, 2026-12-09): each is a share (Q1, Q2, Q4, Q5) or peaked around a typical value (Q3). This stops the search packing the mountain.
- **Check pass/fail first:** minimum grade, connectivity and no overlap already rule out many bad maps.

**State in the paper:**
- The objective doesn't reward vertical drop, snow, or km beyond 160. This is deliberate (simplicity rule).
- Q2, Q4 and Q5 can't be computed for real resorts, so the design score and any ranking score differ ([Part 3](3_analysis.md), Section 3).

---

## 4. Precise definitions (team, 2026-12-09)

**Notation:**
- Trails $i = 1, \dots, N$, with length $L_i$ (m, along the ground); total $L = \sum_i L_i$.
- Own color $c_i$ (A29) and effective color $c^*_i$ (A60), each in $\{g, b, k\}$ (green, blue, black).
- Grade bands $[a_c, b_c]$: green 6–25 %, blue 25–40 %, black 40–80 % (A41).
- $\bar g_i(s)$: trail $i$'s grade over the 100 m window around point $s$ (A40).

**Scaling to the reachable range:**
- A weight only works if its term varies across valid maps. Example: with a 10-point tolerance, the raw mix distance is at most 0.1 for any valid map, so "1 minus distance" stays between 0.9 and 1 and barely matters.
- So each term is scaled so 0 and 1 are the worst and best values a valid map can reach.
- Q1 is scaled by hand (below). For the others, **calibration runs** maximize each term alone to find its range; those constants (A49) are then fixed for every main run.

**Q1, closeness to the mix.** With effective-color shares $m_k = \frac{1}{L}\sum_{i:\,c^*_i = k} L_i$ and targets $t = (0.2, 0.4, 0.4)$:
$$D = \tfrac12 \sum_k |m_k - t_k|, \qquad Q_1 = 1 - \frac{D}{\delta}, \qquad \delta = 0.05 \text{ (A42)}.$$
$Q_1$ is 0 at the edge of the tolerance and 1 for an exact match.

**Q2, length variety of main slopes.** Only main slopes count ("main slopes of varying lengths"; [Part 2](2_optimization.md), Section 2.3). Split main-slope lengths into $B = 5$ equal-width bins (A46) from the minimum trail length to the longest run the terrain allows. With $p_b$ the share of main slopes (counted) in bin $b$:
$$Q_2 = \frac{-\sum_b p_b \ln p_b}{\ln B}$$
- Shannon evenness: 1 when spread equally, 0 when all in one bin.
- **Counted, not length-weighted:** variety is about the choice of runs on offer.
- **Colors pooled:** with few platforms, each color may have only a handful of main slopes, too few for evenness to mean much.
- **Revert rule (fixed before the runs, A46):** if every color has at least 25 main slopes, use the per-color version, $Q_2 = \tfrac13(E_{\text{green}} + E_{\text{blue}} + E_{\text{black}})$. It guarantees, for example, both short and long greens.

**Q3, trail count near typical.** A flat-topped (trapezoid) function of the number of trails $N$, with $(N_{\min}, N_{25}, N_{75}, N_{\max}) = (100, 175, 250, 350)$ (A47):

$$
Q_3(N) =
\begin{cases}
\dfrac{N - N_{\min}}{N_{25} - N_{\min}} & N_{\min} \le N < N_{25} \\[4pt]
1 & N_{25} \le N \le N_{75} \\[4pt]
\dfrac{N_{\max} - N}{N_{\max} - N_{75}} & N_{75} < N \le N_{\max}
\end{cases}
$$

and $Q_3 = 0$ outside $[N_{\min}, N_{\max}]$.

- The four values are real resorts' run counts per 1,000 skiable acres, times the problem's "estimated 5,500 acres of potential ski slopes" (A47).
- **Why scale by area:** the median comparison resort has about 143 km, below the 160 km minimum; by density, the median is about 45 km per 1,000 acres, about 250 km for 5,500 acres. So density is the right basis.
- The flat-top shape is a stated choice; test it if time allows.

**Why this shape:**
- **More trails is better, up to a point:** more choice for more skiers, and the problem asks for "plenty of trails".
- **Too many is worse:** with no limit the search packs the mountain. The earlier trail-design model's winners were always among the largest (336 to 395 km). Real resorts leave space for cost, grooming, safety and experience.
- **Balance:** full credit across the middle half of real resorts, falling off gently toward the extremes. Within that range, the other terms decide how trails are used.
- **Why not a hard cap:** the design would just sit at the cap, an arbitrary number. A peaked score has no boundary to push against.

**Total length has no term.** It can't fall below 160 km (pass/fail) or grow without limit (count held near typical; length limited by terrain). It is checked instead: km per 1,000 acres against real resorts ([Part 3](3_analysis.md), A62 check 6).

**Q4, spread across the mountain.** With $\ell_j$ the share of total length in platform $j$'s area (trails from platform $j$ plus their branches) and $P$ platforms:
$$Q_4 = \frac{-\sum_j \ell_j \ln \ell_j}{\ln P}$$
- **By platform, not by slope direction:** an even spread across directions would push trails onto south faces, which lose snow fastest, contradicting a conventional-wisdom check (A62). Spread by platform measures crowding across lifts; terrain variety comes from where platforms are placed.

**Q5, trail consistency.** With run-out $R = 50$ m (A45):
$$C_i = \frac{\text{length of trail } i \text{ with } \bar g_i(s) \in [a_{c_i}, b_{c_i}], \text{ excluding its last } R}{L_i - R}, \qquad Q_5 = \frac{\sum_i L_i\, C_i}{L}$$
It uses each trail's own color $c_i$ (A60).

**Full objective:**
$$J = \sum_{j=1}^{5} w_j Q_j - \lambda(t)\, V, \qquad w_j \ge 0, \quad \sum_j w_j = 1$$
- $V$: total violation of the penalized conditions ([Part 2](2_optimization.md), Section 5.1).
- $\lambda(t)$: the penalty weight, which grows during the run (Part 2, Section 5.2). It isn't one of the sampled weights.

---

## 5. Weights

- **Not from real-resort data.** The original plan bounded weights by real mountains' proportions (such as km per lift). With hand-placed lifts and terms that can't be computed for real resorts, that no longer works. The ranges are **chosen from a stated principle** (team, 2026-12-09), and the paper shows how much they matter.
- **Sampling:** uniform on the simplex within the bounds ([A36](../ASSUMPTIONS.md#a36-weightings-equally-likely)).
- **Still to choose (A51, deferred):** the bounds, a possible combined minimum, and the number of weightings. Suggestions for the team:
  - each weight between $w_{\min} = 0.05$ and $w_{\max} = 0.40$: every term matters, so none gets zero; no single aspect defines quality, so none gets more than 0.40;
  - Q1 to Q3 together at least 0.5, so the problem's stated criteria always count for half;
  - about 50 to 100 weightings, depending on runtime.
- **Sensitivity check (if time allows):** recompute the medoid with wider (0 to 1) and narrower (0.10 to 0.25) ranges. If it barely changes, the exact ranges don't matter much, the strongest justification available.

### 5.1 Constants of the quality terms and weights

Moved here from `docs/ASSUMPTIONS.md` on 2026-12-12 (Evan); numbers unchanged. **[INCOMPLETE] entries have no value yet; no model code may use them.**

| No. | Constant | Value | Status |
|---|---|---|---|
| A45 | Q5 run-out | $R = 50$ m | Chosen |
| A46 | Q2 bins, revert rule | $B = 5$; per-color at 25 per color | Chosen |
| A47 | Q3 trapezoid | $(100, 175, 250, 350)$ | Chosen |
| A49 | Scaling constants | none yet | **[INCOMPLETE]** |
| A51 | Weight bounds, number of weightings | none yet | **[INCOMPLETE]**, deferred |

#### A45. Q5 run-out
**Rule:** Q5 leaves out the last $R = 50$ m of each trail (the bottom run-out).

**What it is for:** most trails flatten as they reach the base or a lift bottom, and Q5 shouldn't penalize that normal finish.

**Why 50 m:**
1. $R$ must be shorter than the minimum trail length (100 m, A44). Half of it keeps half of even the shortest trail in Q5.
2. With the 100 m window (A40), the window grades in the last 50 m are the ones that straddle the flat finish, so this removes exactly those.
3. A trail that goes flat well above its end still loses Q5 for that stretch, so the exception can't excuse a badly placed trail.

**Worked example:** a 600 m blue trail, in band for 520 m and then at 15 % for 80 m, has $C = 520/600 = 0.87$ with $R = 0$ and $C = 520/550 = 0.95$ with $R = 50$ m.

**Sensitivity check (if time allows):** rerun with $R = 0$. **Source:** the model's own rules (A40, A44). **Added:** Claude, 2026-12-10, as [INCOMPLETE]; completed 2026-12-12, approved by Evan ("commit").

#### A46. Q2 length bins
**Rule:** Q2 uses $B = 5$ equal-width length bins, from $L_{\min} = 100$ m to the longest run the terrain allows, colors pooled. It switches to the per-color version only if every color has at least 25 main slopes. If the calibration runs give fewer than 25 main slopes in total, $B$ drops to 4 (20 needed) or 3 (15), fixed before the main runs.

**Why:**
- **At least 5 per bin (source):** Cochran's rule for binned counts asks for an expected count of at least 5 in at least 80 % of the bins (Cochran, 1954, p. 420). With 5 bins that needs about $5 \times 5 = 25$ main slopes.
- **5 bins:** the most a resort with a handful of platforms can fill under that rule. Fewer bins only separate short, medium and long.
- **Revert rule:** by the same rule, the per-color version needs 25 main slopes of each color. Fixed before any runs, so it can't be chosen after seeing results.

**Worked example (30 main slopes):**

| Counts per bin | $Q_2$ |
|---|---|
| (6, 6, 6, 6, 6) | 1.00 |
| (12, 8, 5, 3, 2) | 0.89 |
| (10, 10, 10, 0, 0) | 0.68 |
| all in one bin | 0 |

**Sensitivity check (if time allows):** report the final map's $Q_2$ with $B = 3$ and $B = 7$. **Source:** Cochran (1954, p. 420). **Added:** Claude, 2026-12-10, as [INCOMPLETE]; completed 2026-12-12, approved by Evan ("commit").

#### A47. Q3 trapezoid
**Rule:** $(N_{\min}, N_{25}, N_{75}, N_{\max}) = (100, 175, 250, 350)$ trails.

**How it was computed:**
- `data/resorts_wikipedia_comparison.csv` gives run counts $N_{\text{runs}}$ and skiable acres $A$ for 35 resorts (Wikipedia contributors, n.d.).
- Each resort's density $d = 1000\,N_{\text{runs}}/A$ (runs per 1,000 acres) is scaled to the property as $N = 5.5\,d$ (5,500 acres; COMAP, 2017).
- Only resorts of at least 2,500 acres (25 resorts) are used, about half the property's size or more. The three smallest (Whiteface 314, Stowe 485, Mont Tremblant 627 acres) pack 150 to 277 runs per 1,000 acres, which would give $N_{\max} \approx 1{,}500$: a small resort's density doesn't carry over to a large one.
- The 25 resorts give minimum, quartiles and maximum of 108, 175, 258 and 354, rounded.

**Sensitivity check (if time allows):** all resorts of at least 1,000 acres (32 resorts) give $(100, 175, 300, 550)$ rounded.

**Source:** Wikipedia contributors (n.d.); COMAP (2017). **Added:** Claude, 2026-12-10, as [INCOMPLETE]; completed 2026-12-11, approved by Evan (rounded).

#### A49. [INCOMPLETE] Scaling constants
- **Covers:** the constants that map each of Q1 to Q5 to 0–1 over the range valid maps reach (Section 4).
- **Open because:** set from the calibration runs, which don't exist yet.
- **Added:** Claude, 2026-12-10, at Evan's request.

#### A51. [INCOMPLETE] Weight bounds and number of weightings
- **Covers:** $w_{\min}$, $w_{\max}$, whether Q1 to Q3 get a combined minimum, and how many weightings (A36).
- **Controls:** which weightings are sampled, and how many maps feed the medoid.
- **Open because:** bounds are for the humans (critical; suggestions in Section 5), deferred by Evan (2026-12-12); the number is set from runtime.
- **Added:** Claude, 2026-12-10, at Evan's request.

---

## 6. Checks on the quality terms

**Correlation between terms:**
- Use correlation, not covariance: covariance depends on each term's scale, so pairs can't be compared.
- Compute every term on two sets of maps:
  - **the optimized maps** across all weightings (most important: terms can be unrelated across random maps but tied among good ones);
  - **random valid maps**, as a baseline.
- Report the table of correlations for every pair.
- A pair with $\lvert r\rvert \ge 0.7$ is redundant ([A50](3_analysis.md#a50-redundancy-threshold)): merge them, drop one, or keep both with a reason in the paper (the shared idea would otherwise get double weight unchosen).
- **Limit:** correlation only catches straight-line links.
- If cheap, report twistiness against terrain steepness, as evidence for dropping it (Section 3).

**Steepness range within each color:** report it for the final map. It isn't optimized; this confirms it arises by itself.

**Drop-one test:** rerun with each term removed in turn. If the final map barely changes, the term does nothing: remove it and say so. Correlation shows overlap; drop-one shows whether a term matters. Report both.

---

## 7. Values

All values for this part are chosen except A49 and A51 (Section 5.1). Where each lives:

- **Pass/fail rules:** Section 2.1 (A40 to A44, A53, A55, A65, A66).
- **Quality-term constants and weights:** Section 5.1 (A45 to A47, A49, A51).
- **Q5's source:** [A48](../ASSUMPTIONS.md#a48-q5-measures-trail-consistency) (SE Group, 2024).
- **Weight sampling:** [A36](../ASSUMPTIONS.md#a36-weightings-equally-likely).
- **Redundancy threshold:** [A50](3_analysis.md#a50-redundancy-threshold).

---

## 8. History

How Sections 2 to 5 came about. Sections 2 to 5 win where they differ.

### 8.1 The team's first variable list

- **Pass/fail:** Olympic standard; over 160 km; inside the property.
- **Quality, from the problem:** standard deviation from 20/40/40; standard deviation of trail lengths.
- **Quality, added:** standard deviation of trail widths, tortuosity, steepness, and elevation drop.

### 8.2 Review of the first list

**Pass/fail:**
- The Olympic standard is the team's interpretation of "could perhaps host the Winter Olympics"; define it narrowly (FIS drop ranges).
- Missing conditions were added: connectivity, no overlap, skiable and correctly rated trails, a mix tolerance, and (optionally) beginner access, since the earlier design let beginners reach only 6 of 41 km of green.
- The boundary disagreement between the two earlier models is settled by A38.

**Quality terms from the problem:**
- **20/40/40:** a distance from the target, not a standard deviation.
- **Trail lengths:** standard deviation is wrong. It is largest when trails split between very short and very long, and it grows whenever trails get longer. An evenness measure across length bins fixes both.
- **"Plenty of trails"** was missing; it became Q3.

**The four added terms were dropped:**
- **Width:** chosen, not set by terrain, so nothing limits it. The trail-design model's optimizer made most trails 20 m wide to fit more in.
- **Tortuosity:** winding mostly comes from switchbacks that keep easy trails easy; rewarding it rewards pointless winding.
- **Steepness:** ratings come from steepness, so it mostly repeats the mix term, and maximizing it pushes greens flatter and blacks steeper.
- **Elevation drop:** roughly length times grade, so it adds little.
- None of the four can be computed for real resorts, which matters for the ranking.

**Number of terms:** seven was too many to weight and justify. The suggested core was three quality terms (mix, length evenness, trail count) plus the pass/fail list above; Q4 and Q5 were added later for reasons in Section 3.

**One correction since:** steepness variety is redundant with the mix only *across* colors; *within* a color it isn't covered by Q1 (Section 3).

## References (APA 7th edition)

Outside sources cited in this document, alphabetical, with the entries that use each in brackets. *Check* marks an author line still to confirm.

Anchorage Ski Club. (2023). *Arctic Valley master plan 2023* [Prepared by Huddle AK, SE Group, Interior Trails, & McKinley Research Group]. https://arcticvalley.org/wp/wp-content/uploads/2024/11/231009-Arctic-Valley-Master-Plan-Final.pdf [A41, A44, A65, A66]

Arapahoe Basin Ski Area. (2025). *Arapahoe Basin Ski Area master development plan* [Prepared by SE Group]. USDA Forest Service, White River National Forest. https://www.fs.usda.gov/media/255839 [A40, A41, A53]

Aspen Skiing Company. (2018). *Aspen Mountain master development plan 2018*. USDA Forest Service. https://www.fs.usda.gov/media/233276 (Tables II-3 and IV-4 are in the parts at https://www.fs.usda.gov/media/233284 and https://www.fs.usda.gov/media/233288) [A41, A44, A65, A66] *Check: the cover names no author; Aspen Skiing Company holds the Aspen Mountain permit.*

Cochran, W. G. (1954). Some methods for strengthening the common χ² tests. *Biometrics, 10*(4), 417–451. https://doi.org/10.2307/3001616 [A46]

COMAP. (2017). *HiMCM 2017 problems: Problem B, Ski slope*. https://www.contest.comap.com/highschool/contests/himcm/2017problems.html (copied verbatim in docs/PROBLEM.md; provided data in data/ski_slope_comparison.csv) [A41, A42, A47]

Ecosign Resort Planners. (2018). *Tahoe Donner phase 1–4 technical assessment and resort concept*. https://www.tahoedonner.com/wp-content/uploads/2018/05/Ecosign-Report-for-Tahoe-Donner-2018-04-24.pdf [A41, A44, A65, A66]

Eldora Mountain Resort. (2011). *2011 master plan* [Prepared by SE Group]. https://files.skimap.org/k32v057cdjnm54pq97a24gzr15a4.pdf [A41, A44, A65, A66]

International Ski and Snowboard Federation. (2026). *The international ski and snowboard competition rules (ICR), Book IV: Joint regulations for alpine skiing* (November 2026 ed.). https://assets.fis-ski.com/f/252177/x/aaa441df78/icr-17-11-2026.pdf [A55]

Loveland Ski Area. (2013). *Loveland Ski Area 2013 master plan*. https://skiloveland.com/wp-content/uploads/2015/07/Loveland-Ski-Area-2013-Master-Plan.pdf [A41, A44, A65, A66]

Mount Sunapee Resort. (2020). *Five-year master development plan (2020–2025)*. https://www.nhstateparks.org/getmedia/329167c7-9ae7-444e-80ae-922a997b2a74/Mount-Sunapee_2020-2025-Master-Development-Plan_FINALpg1-55_1.pdf [A41, A44, A65, A66] *Check: the cover's author line did not come through in the text.*

New York State Department of Environmental Conservation & Adirondack Park Agency. (2018). *Management guidance: Cross country ski trail design, construction and maintenance on Forest Preserve lands in the Adirondack Park* [Draft]. https://apa.ny.gov/meeting/2018/12/StateLand/SkiTrailDraftGuidance.pdf [A43]

SE Group. (2024). *Giants Ridge mountain operations assessment*. Minnesota Iron Range Resources and Rehabilitation. https://mn.gov/irrrb/assets/2024%20Giants%20Ridge%20Mountain%20Operations%20Assessment%20FINAL_tcm1047-767841.pdf [A41]

U.S. Department of Agriculture, Forest Service. (2018). *Environmental assessment: Alta master development plan improvement projects*. Uinta-Wasatch-Cache National Forest, Salt Lake Ranger District. https://files.skimap.org/ak1tmtvddn0la5juasuq2cm9vlyi.pdf [A53]

Wikipedia contributors. (n.d.). Comparison of North American ski resorts. In *Wikipedia*. Retrieved November 30, 2026, from https://en.wikipedia.org/wiki/Comparison_of_North_American_ski_resorts [A47]

Wolf Creek Ski Area. (2012). *Wolf Creek Ski Area master development plan: Appendices*. USDA Forest Service, Rio Grande National Forest. https://www.fs.usda.gov/sites/nfs/files/legacy-media/riogrande/WCSA%20MDP%20Appendices.pdf [A41, A44, A65, A66]
