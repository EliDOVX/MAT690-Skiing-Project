# Part 1: the objective function and valid weights

Part of the [modeling plan](README.md). This part defines:

- what counts as a **valid map** (pass/fail conditions, Section 2);
- how valid maps are **scored** (quality terms, Sections 3 and 4);
- the **weights** that [Part 2](2_optimization.md) samples (Section 5).

**Status:** provisionally decided (team, 2026-12-09); open items are marked. Build it so terms are easy to add, remove or redefine, because the checks in Section 6 may change the list. Section 8 is history; where it differs from Sections 2 to 5, those win. Each rule and constant is justified where it is introduced; the assumptions the plan relies on are in [`docs/ASSUMPTIONS.md`](../ASSUMPTIONS.md).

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
| Turn sharpness | Radius at least $w/4$ (A43). |

**7-resort data** (used by several entries): `data/trail_widths_7_resorts.csv`, 385 runs with roads removed, from the terrain tables of seven master plans (Anchorage Ski Club, 2023; Aspen Skiing Company, 2018; Ecosign Resort Planners, 2018; Eldora Mountain Resort, 2011; Loveland Ski Area, 2013; Mount Sunapee Resort, 2020; Wolf Creek Ski Area, 2012). Details of every value: [docs/notes/constants_research.md](../notes/constants_research.md).

Each condition follows with its values and their justification.

### 2.1 Inside the property

#### A38. Ranch boundary
**Rule:** The model's only ranch boundary is `data/ranch_boundary_geopdf.csv`. The property is the union of its three main shapes (`main_south_and_centre`, `main_northwest_block`, `main_north_strip`) minus the `outparcel`: 12,939 acres. The three detached parcels are left out. A point is on the property when it is inside at least one main shape and not inside the outparcel.

**Why:**
- **What it controls:** where guide points, trails and lift ends may go (the "inside the property" condition, docs/plan/1_objective.md, Section 2).
- **Why this file:** it is the outline exactly as drawn in the vector layer of the provided `WasatchPeaksTopoMap.pdf`, converted with the map's own georeference (A68). Nothing is traced or fitted by hand.
- **Check against the problem:** 12,939 acres matches "almost 13,000 acre ranch", and the drop is 4,724 ft against "a 4750 foot drop" (COMAP, 2017; docs/notes/elevation_data.md, check 3).
- **Why the three main shapes count together:** they are drawn separately but sit about 14 m and 70 m apart (about one line width), and only together do they give the stated acreage.
- **Why the detached parcels are left out:** they total 110 acres (under 1 %) and are separate from the main ranch, so a trail or lift there could not connect to the resort without leaving the property. Adding them later changes only which shapes count.
- **Why the outparcel is removed:** the map marks it as not part of the ranch.
- **Worked example:** the earlier traced outline (`data/bounded_area_outline.csv`) covers 13,503 acres, and 637 acres of it lie outside this outline, mostly the 82 m width of the map's red line (check 5). Trails placed with it could leave the property.
- **Datum:** the outline is in WGS 84 and the elevation grid in NAD83; see A69.

**Source:** data/ranch_boundary_geopdf.csv and data/README.md; WasatchPeaksTopoMap.pdf; docs/notes/elevation_data.md, checks 3 and 5. COMAP (2017).
**Used by:** models/resort (planned): the "inside the property" condition.
**Added:** Claude, 2026-12-10, as [INCOMPLETE]; completed 2026-12-12 after Evan chose the file as the single source of truth. Leaving out the detached parcels was Claude's recommendation, not addressed by Evan; it can be revisited.

### 2.2 At least 160 km

The problem requires "a total of at least 160 km of slopes (main slopes and trails)" (COMAP, 2017).

#### A80. Every trail counts
**Rule:** Every trail counts toward the 160 km, the mix (Q1 and its tolerance), the trail count (Q3), the spread (Q4) and consistency (Q5): main slopes, branches, Olympic courses and lift returns alike. Q2 alone counts only main slopes (Section 4.3).

**Why:**
- The problem's total is of "main slopes and trails" (COMAP, 2017), so branches count.
- Olympic courses and lift returns are open to the public like any other trail; they are only fixed in place by the search (docs/plan/2_optimization.md, Sections 4 and 2.2).
- Q2 counts main slopes only by team decision (docs/DECISIONS.md, 2026-12-09).

**Used by:** models/resort/objective/terms.py. **Added:** Claude (setup session), 2026-12-12, documenting a choice the model code already made (it had cited a number with no entry); part of the approved simplified search.

### 2.3 Connected

Every trail starts at a platform or on another trail, and ends at the base, a lift bottom or another trail, so every trail can be reached and left. The way the search builds trails guarantees it ([Part 2](2_optimization.md), Section 2.3).

### 2.4 No overlap: corridors and keep-out zones

#### A79. Junction zones
**Rule:** Trails must meet where one joins or leaves another, so the no-overlap test leaves out every cell within $r_J = w_{\text{main}} + w_{\text{sec}} = 115$ m of a trail's own two ends and of every platform and terminal. Outside those zones, two trails' center lines stay at least $(w_a + w_b)/2$ apart. Every trail must have at least 100 m (A44) of its path outside the zones.

**Why:**
- **Derivation:** two corridors are clear of each other once their center lines are $(w_a + w_b)/2$ apart, at most $(70 + 45)/2 = 57.5$ m (A65, A66). A trail leaving another at an angle $\alpha$ gets that far after $57.5 / \sin\alpha$ m; with $r_J = 115$ m that allows any departure angle of $30^\circ$ or more.
- The $30^\circ$ is not from a source (**unverified**). A smaller $r_J$ (70 m) was tried: the ring between the 50 m keep-out zone and $r_J$ became too thin to route into, and green capacity fell from 27.7 km to 3.2 km (models/resort/IMPLEMENTATION_PLAN.md, Section 8, finding 16).
- **100 m outside the zones:** without it, short trails could lie entirely inside junction zones and stack on top of each other (Section 8, item 15 and finding 13).

**Used by:** models/resort/config.py (`JUNCTION_R`), optimization/network.py. **Added:** Claude (setup session), 2026-12-12, documenting a choice the model code already made (it had cited a number with no entry); part of the approved simplified search.

#### A64. Width not modeled; corridors
**Rule:** Trail width is not modeled. Each trail is output as its center line with a corridor of constant width centred on it: $w_{\text{main}}$ (m) for every main slope and $w_{\text{sec}}$ (m) for every branch trail, with $w_{\text{sec}} < w_{\text{main}}$ (values A65 = 70 m, A66 = 45 m). The corridor is a margin for the trail builders, who choose the actual width inside it. It is not optimized and doesn't change a trail's color. It is the trail's footprint for the no-overlap check and the map-similarity measure.

**Why:**
- **Width has no effect on difficulty:** assumption A29, with the evidence from seven resorts ([docs/ASSUMPTIONS.md](../ASSUMPTIONS.md)).
- **Width is free:** it is a resort's choice, not set by terrain, so optimizing it adds a variable with nothing to limit it. When the team tried, the optimizer pushed widths to an extreme (docs/plan/1_objective.md, Sections 2 and 8.2).
- **Why a corridor:** a real trail's width depends on ground data the model lacks (rocks, tree density). The model fixes where each trail goes and reserves room; builders choose the width inside it (Evan, 2026-12-11). Because no-overlap uses the whole corridor, a trail built at any width inside it can't run into another.
- **Consequence:** $\sum_i w_i L_i$, with $L_i$ trail $i$'s length (m), is the area reserved, an upper bound on cut trail area, not the actual area.
- **Why two widths:** a main slope takes skiers straight off a lift; a branch takes only those who turn off an existing trail (docs/plan/2_optimization.md, Section 2.3). So a main slope carries at least as much traffic as any branch leaving it and gets the larger corridor.
- **Sensitivity check (if time allows):** the width check in docs/TASKS.md (Part 3) is to be reworked for $w_{\text{main}}$ and $w_{\text{sec}}$.

**Source:** docs/DECISIONS.md (Evan, 2026-12-11, two entries); docs/plan/1_objective.md, Section 2; docs/plan/2_optimization.md, Sections 2.3, 3, 8.3 and 10; data/trail_widths_7_resorts.csv. APA entries listed above.
**Used by:** docs/plan; models/resort (planned).
**Added:** Claude (trail-width session), 2026-12-11, at Evan's request; restated the same day after Evan clarified that the width is the margin.

#### A81. Which trails get the main-slope corridor
**Rule:** A trail that starts at a platform gets $w_{\text{main}}$ (A65), wherever it ends; a trail that starts on another trail gets $w_{\text{sec}}$ (A66).

**Why:** A64's reason for the wider corridor is that a trail starting at a platform takes skiers straight off a lift, which holds whether it ends at a terminal or joins another trail. (Q2's "main slope", Section 4.3, still means platform to terminal.)

**Used by:** models/resort/common/trail.py. **Added:** Claude (setup session), 2026-12-12, documenting a choice the model code already made (it had cited a number with no entry); part of the approved simplified search.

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

### 2.5 Rating and skiable grade

**Own color (decision based on A29):** a trail's own color $c(t)$ is set by the grade of its steepest window (A40), using the problem's bands: green 6 to 25 %, blue 25 to 40 %, black 40 % and over (COMAP, 2017). The mix and the Problem Part 4 check use the effective color $c^*(t)$ of A60, which can be harder. **Sensitivity check (if time allows):** the bands are a "rule of thumb" in the problem, so shift the band edges by ±5 percentage points and report how the mix and the final map change.

#### A40. Grade window
**Rule:** A trail's grade at any point is its mean grade over a window of $\ell = 100$ m of trail centred there. The rating (A29) uses the steepest window; Q5 uses the same window.

**Definition:** with $s$ the distance along the trail (m) and $z$ the elevation (m),
$$\bar g(s) = \frac{\lvert z(s-\ell/2) - z(s+\ell/2)\rvert}{\ell}.$$

**Why a window:** ski areas rate a run by its "maximum sustained gradient"; "short sections of a trail can be more or less steep without affecting the overall run designation", and only "a sustained steeper pitch" moves it up (Arapahoe Basin Ski Area, 2025, p. 13). The source gives no length, so the window makes "sustained" precise.

**Why 100 m (derivation):**
- A window grade uses two elevations, each with error $\sigma$ (m), so its error is about $\varepsilon \approx \sqrt{2}\,\sigma/\ell$.
- Two elevation grids compared in [docs/notes/elevation_data.md](../notes/elevation_data.md) (check 5) differ by a median of 2.4 m, so $\sigma \approx 2.5$ m per grid.
- That gives about 7 points of grade error at $\ell = 50$ m and 3.5 points at $\ell = 100$ m. The blue band is 15 points wide, so 100 m keeps the error well inside one band. (An upper bound: the 10 m USGS data alone is likely more accurate.)

**Worked example:** a 400 m trail at 30 % with one 40 m pitch at 50 %:
- steepest 50 m window: $(40 \times 0.50 + 10 \times 0.30)/50 = 46\,\%$ (black);
- steepest 100 m window: $(40 \times 0.50 + 60 \times 0.30)/100 = 38\,\%$ (blue), its sustained grade.

**Notes:** $\ell$ equals the minimum trail length (A44), so every trail has a full window. A longer window rates trails easier, so the paper should state it. **Sensitivity check (if time allows):** rerun with $\ell = 50$ m.

**Source:** Arapahoe Basin Ski Area (2025, p. 13); docs/notes/elevation_data.md, check 5. **Added:** Claude, 2026-12-10, as [INCOMPLETE]; completed 2026-12-12, approved by Evan ("commit").

#### A41. Skiable grade
**Rule:** Every section of every trail has a grade between $g_{\min} = 6\,\%$ and $g_{\max} = 80\,\%$ (measured over the A40 window).

**Why:**
- **Minimum:** 6 % is the problem's lower edge of the green band (COMAP, 2017).
- **Maximum:** SE Group puts expert terrain at "over 55% (maximum of 80%)" (SE Group, 2024, p. 16).
- **Check against the 7-resort data:** the 99th percentile of a run's maximum grade is 79 % (largest 92 %); the 1st percentile of a run's average grade is 6.8 %.

**Sensitivity check (if time allows):** rerun with $g_{\min} = 8\,\%$ (SE Group's beginner lower edge) and $g_{\max} = 70\,\%$ (the "extreme terrain" threshold, Arapahoe Basin Ski Area, 2025, p. 17).

**Source:** COMAP (2017); SE Group (2024, p. 16); Arapahoe Basin Ski Area (2025, p. 17); 7-resort data. **Added:** Claude, 2026-12-10, as [INCOMPLETE]; completed 2026-12-11, approved by Evan (rounded).

### 2.6 Mix near 20/40/40

#### A30. Mix measured by length
**Rule:** The 20 / 40 / 40 mix is each color's share of total trail length, not of trail count, using each trail's effective color $c^*$ (A60).

**Why:**
- The mix requirement sits next to "at least 160 km of slopes", which is a length (COMAP, 2017).
- The comparison spreadsheet the problem provides reports each resort's mix as km of green, blue and black (data/ski_slope_comparison.csv, `green_km`, `blue_km`, `black_km`), so this is how the problem's own data measures it.
- Counting trails would let many short trails of one color meet the mix while most of the length is another color.

**Source:** docs/PROBLEM.md; docs/plan/1_objective.md, Section 4 (Q1). COMAP (2017).
**Used by:** Q1 and the mix tolerance (A42); models/resort/objective (planned).
**Added:** Claude, 2026-12-10, recording the team's plan; data reason added and amended for A60, 2026-12-12.

#### A42. Mix tolerance
**Rule:** The 20 / 40 / 40 mix passes when each color's share of total length (A30) is within 5 points of its target: green 15–25 %, blue 35–45 %, black 35–45 %. Q1 uses $\delta = 0.05$.

**How it is used:** with $m_k$ color $k$'s share and $t_k$ its target, $D = \tfrac12 \sum_k \lvert m_k - t_k\rvert$ and $Q_1 = 1 - D/\delta$ (Section 4). If every color is within 5 points, $D \le 0.05$, so $Q_1$ runs from 0 at the edge to 1 for an exact match.

**Why 5 points:**
- The problem asks for "approximately" 20/40/40 (COMAP, 2017), stated to the nearest 10 %. A share within 5 points still rounds to its target, so any passing map can honestly be called 20/40/40; 28 % green would round to 30 %.
- The design chooses every trail, so it can control its mix closely, unlike a real resort.

**Worked example:** 22/38/40 gives $D = 0.02$, $Q_1 = 0.60$; 24/36/40 gives $D = 0.04$, $Q_1 = 0.20$; 28/35/37 fails.

**Feasibility:** inside the boundary, 32 % of the ground is 6–25 %, 25 % is 25–40 % and 41 % is steeper (10 m data, final boundary; models/paper_figures/results.md). A trail can hold a blue grade across steeper ground by traversing it ($g = S\cos\theta$, Section 3), so 40 % blue should be reachable.

**Fallback, fixed now:** if the calibration runs can't stay within 5 points, the tolerance becomes 10 points and the reason is logged. **Sensitivity check (if time allows):** rerun at 10 points.

**Source:** COMAP (2017). **Added:** Claude, 2026-12-10, as [INCOMPLETE]; completed 2026-12-12, approved by Evan ("commit").

#### A60. Beginner access: effective color
**Rule:** A trail's **effective color** is the hardest of its own color (A29), the hardest color a skier must ski on the easiest route to it from the base, and the hardest color on the easiest route from it back down to a terminal. The mix, the per-color counts and the problem Part 4 check use effective colors. Branches may be easier than the trail they leave.

**Definitions:**
- Colors are ordered $c = 1, 2, 3$ for green, blue, black; $c(t)$ is trail $t$'s own color (A29).
- Lifts carry skiers up and need no ski ability.
- A route to $t$ is a sequence of lift rides and trail stretches from the base to the point where $t$ starts; $\Pi(t)$ is the set of such routes. A **stretch** of trail $u$ is the part a skier actually skis: from where they get on (the top of $u$, or the point where the trail they came down joins $u$) to where they leave (a branch, or the end of $u$).
- The color $c(u; e, f)$ of the stretch of $u$ from plan distance $e$ to $f$ (m from the top of $u$) is set by the steepest A40 grade window of $u$ that overlaps $(e, f)$, with the same bands as $c$. Over the whole trail it is $c(u)$.
- The **access color** is
  $$a(t) = \min_{\pi \in \Pi(t)} \ \max\Big(\{0\} \cup \{\, c(u; e, f) : (u; e, f) \in \pi \,\}\Big).$$
- A way down from $t$ is a sequence of trail stretches from the start of $t$ to a terminal; $\Delta(t)$ is the set of such ways. The **exit color** and the **effective color** are
  $$x(t) = \min_{\pi \in \Delta(t)} \ \max\{\, c(u; e, f) : (u; e, f) \in \pi \,\}, \qquad c^*(t) = \max\big(c(t),\ a(t),\ x(t)\big).$$
  The trail $t$ itself counts at its whole-trail color $c(t)$ through the max. From a terminal, lifts carry the skier on, so reaching any terminal is enough.
- So $a(t)$ is the hardest color on the *easiest* way there (0 if only lifts are needed), and $x(t)$ the hardest on the easiest way back down. It is a "minimax path" on the lift-and-trail network, found with a version of Dijkstra's algorithm in which a route's cost is its largest color.

**Where each color is used:**
- $c^*$ (who can ski it): Q1 and the mix tolerance (A30, A42), per-color Q2 (A46), problem Part 4 (A63).
- $c$ (the slope itself): grade limits (A41), Q5 (A48), Olympic courses (A34, A55). Maps report both.

**Why:**
- **The problem:** branch trails start partway down another trail (docs/plan/2_optimization.md, Section 2.3), so a green branch off a black slope is green ground only a black-level skier can reach. The earlier design had only 6 of 41 km of green beginner-reachable (models/objective_weights/results/SKIER_MIX.md, removed from main 2026-12-12; in git history at commit eda133c).
- **Reasoning:** the mix exists so each ability group has its share of terrain, and a beginner skis only green (COMAP, 2017; the ability rule of A63). A green reachable only over black serves no beginner, so counting it at its access color keeps the mix honest. No extra constant, condition or weight is needed.
- **What it departs from:** resorts rate a run by its own gradient (Arapahoe Basin Ski Area, 2025, p. 13), and the problem rates a trail "by its most difficult part" (COMAP, 2017). That rule still sets $c(t)$ and the color signed on the map; $c^*(t)$ is the team's reading of what the mix should count, and the paper should say so.

**Worked example 1 (a small network):** a lift runs from the base to platform $P$. From $P$, green main slope $G_1$ and black main slope $K_1$ run to the base; green branch $G_2$ leaves $K_1$ 600 m below $P$; blue branch $U$ leaves $G_1$.
- $a(G_1) = a(K_1) = 0$, so $c^*(G_1)$ = green and $c^*(K_1)$ = black.
- $a(U) = 1$ (via $G_1$), so $c^*(U) = \max(2, 1)$ = blue.
- $a(G_2) = 3$ (via $K_1$), so $c^*(G_2) = \max(1, 3)$ = **black**.
- A green branch $G_3$ leaves $G_1$ and ends on $K_1$ above its steepest section: $a(G_3) = 1$, but its only way down continues on $K_1$ through the black section, so $x(G_3) = 3$ and $c^*(G_3)$ = **black**.
- If $K_1$'s only black section is its top 300 m, the stretch of $K_1$ below it is blue, say. Then $G_2$ (leaving $K_1$ 600 m below $P$) still has $a(G_2) = 3$, because the skier must ski $K_1$ from its top. But if $G_3$ joined $K_1$ below that section, $K_1$ would count only from the joining point down: blue, so $x(G_3) = 2$ and $c^*(G_3)$ = blue.

**Worked example 2 (effect on Q1):** own-color totals 40 / 80 / 80 km. If 10 km of green is reachable only over blue (6 km) or black (4 km), the effective totals are 30 / 86 / 84 km, shares $m = (0.15, 0.43, 0.42)$, so $D = \tfrac12(0.05 + 0.03 + 0.02) = 0.05$ and $Q_1 = 1 - 0.05/0.05 = 0$ with $\delta = 0.05$ (A42). The map is at the edge of failing the mix, so the search is pushed to put greens where beginners can reach them.

**Rejected alternatives:**
- **Strict branch rule:** a branch may not be easier than the trail it leaves, and no trail may end on a harder one. It forbids every green branch off blue or black; in the earlier design that would have removed about 35 of 41 km of green, making the map too difficult (Evan, 2026-12-12).
- **Own colors plus a reach check:** keep $c(t)$ and require at least $\rho_{\min} = 0.5$ of green length reachable on lifts and green alone. The mix would still count unreachable greens as beginner terrain, and it needs an extra constant.

**Limits:**
- A route's trails count only over the stretch skied, so no level is too hard because of a section the skier never reaches. A stretch's color comes from the A40 windows that overlap it, so a steep window just above the skier's entry point can still count (each window is 100 m of plan distance).
- Both the way to a trail and the way back down are checked, so A63's way-back step removes no trail.
- Relabeling only makes trails harder, so it can only lower the green share.
- **Sensitivity check (if time allows):** report the final map's mix under both $c$ and $c^*$.

**Source:** docs/PROBLEM.md; models/objective_weights/results/SKIER_MIX.md (commit eda133c); docs/plan/2_optimization.md, Section 2.3. Arapahoe Basin Ski Area (2025); COMAP (2017).
**Used by:** docs/plan (Q1, mix tolerance, per-color Q2, problem Part 4); models/resort (planned).
**Added:** Claude, 2026-12-10, as [INCOMPLETE]; completed 2026-12-12 as a reach check, then rewritten the same day to Evan's relabel rule (his choice on a decision card). Earlier version: commit bcc881b. Extended 2026-12-12 to count the way back down ($x(t)$), approved by a team member in a Claude session after the development maps showed effective greens and blues with no way down at their color (models/resort/IMPLEMENTATION_PLAN.md, Section 8, item 14). Changed 2026-12-12 so that route trails count only over the stretch skied, approved by a team member in a Claude session; before, they counted at their whole-trail color (Section 8, item 18).

### 2.7 Olympic courses

#### A34. Olympics means alpine courses
**Rule:** "Could host the Olympics" means alpine events only. It is checked by having one course per alpine event whose vertical drop fits that event's FIS range (A55). Courses are fall-line routes from the platforms, chosen automatically before the optimization and then locked.

**Why:**
- The problem says the resort "could perhaps host the Winter Olympics" (COMAP, 2017), so making it pass/fail is the team's interpretation; the paper should say so.
- **Alpine only:** the problem asks the team to "identify potential ski slopes and trails", and the alpine events (downhill, super-G, giant slalom, slalom, combined) are the Olympic events raced on such slopes (International Ski and Snowboard Federation [FIS], 2026, arts. 701, 801, 901, 1001, 1101). Jumping, cross-country, biathlon and the freestyle and snowboard park events use purpose-built venues that are not part of a slope design.
- **Chosen first, then locked:** avoids a search that gets stuck or bends a course to make room for other trails (docs/plan/2_optimization.md, Section 4).
- The property's 4,750 ft drop is well above a downhill course's drop, so the condition should be easy to meet.

**Source:** docs/PROBLEM.md; docs/plan/2_optimization.md, Section 4. COMAP (2017); International Ski and Snowboard Federation (2026).
**Used by:** docs/plan; models/resort/optimization (planned).
**Added:** Claude, 2026-12-10, recording the team's plan (scope decision, team 2026-12-09); alpine-only reason added 2026-12-12.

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

### 2.8 Minimum trail length

**Why this condition:**
- **Minimum trail length:** without it, a 50 m connector counts as a full trail and inflates Q3; no-overlap doesn't prevent that. It is also the lower end of Q2's bins.

#### A44. Minimum trail length
**Rule:** Every trail is at least $L_{\min} = 100$ m long.

**Why:**
- **7-resort data:** 6 % of real runs are shorter than 100 m and 25 % shorter than 250 m; the median is 381 m.
- Q3's targets (A47) come from resorts' full run counts, which include short runs, so the cut-off is low enough to count trails the way resorts do.
- 100 m still rules out the 50 m connectors the plan doesn't want counted as trails.
- It is the lower end of Q2's bins, and must stay above the Q5 run-out (A45).

**Sensitivity check (if time allows):** rerun with $L_{\min} = 250$ m (the 25th percentile).

**Source:** 7-resort data. **Added:** Claude, 2026-12-10, as [INCOMPLETE]; completed 2026-12-11, approved by Evan.

### 2.9 Turn sharpness

**Why this condition:**
- **Turn sharpness:** stops zigzags, which would add length toward 160 km and lower grades for free, while still allowing switchbacks, which greens need on steep ground. Limiting only the angle between consecutive guide points would wrongly ban switchbacks (nearly 180°).

#### A43. Turn sharpness
**Rule:** A trail's center line never turns more sharply than radius $r_{\min} = w/4$, with $w$ its corridor width (A65, A66). Equivalently, its direction changes by at most $\Delta\theta_{\max}(s) = 4s/w$ radians within any stretch of length $s$; the check uses $s = 50$ m. (Radius $w/2$ until 2026-12-12; see **Changed** below.)

**Derivation** (no ski-area source gives a turning limit for downhill runs):
- Where the center line turns with radius $r$, the corridor's inner edge turns with radius $r - w/2$. For $r < w/2$ that is negative: the corridor folds over itself. So $r_{\min} = w/2$ is the sharpest turn a corridor can make.
- An arc of length $s$ at radius $r$ turns through $s/r$ radians, which gives $\Delta\theta_{\max}(s) = 2s/w$ for $r_{\min} = w/2$.
- **Why $w/4$ is used anyway:** the corridor is a margin for the builders, not the trail (A64). At a turn of radius $r$ between $w/4$ and $w/2$, the corridor's inner edge folds over, so the trail built there must be at most $2r$ wide (at least $w/2$: 22.5 m for a branch, 35 m for a main slope), narrower than the corridor. Real switchbacks are narrower than the runs they join, so this asks nothing unusual of the builders.

**Worked example:** with $w_{\text{sec}} = 45$ m and $s = 50$ m, $\Delta\theta_{\max} \approx 4.4$ rad, more than a full switchback ($\pi$ rad), so a branch may make a hairpin of any radius the grid allows (the 30 m grid's 16 step directions; models/resort). For $w_{\text{main}} = 70$ m, $\Delta\theta_{\max} \approx 2.9$ rad $\approx 164^\circ$: a full switchback needs at least about 55 m of trail. With $r_{\min} = w/2$ a branch's switchback needed about 70 m and was rarely possible on the grid.

**Comparison:** Nordic trail guidance allows an inside turning radius of 20 to 30 ft (New York State Department of Environmental Conservation & Adirondack Park Agency, 2018, p. 7), much looser, so this limit is not stricter than practice. **Sensitivity check (if time allows):** rerun with $r_{\min} = w$.

**Source:** derivation above; NYS DEC & APA (2018, p. 7). **Added:** Claude, 2026-12-10, as [INCOMPLETE]; completed 2026-12-11, approved by Evan. **Changed** 2026-12-12 from $r_{\min} = w/2$ to $w/4$, approved by a team member in a Claude session: on development runs, $w/2$ blocked the switchbacks that hold green on steep ground; with $w/4$ (and a route cost that keeps grades in band) two seeds reached the 20/40/40 mix exactly and weighted quality 0.83, from 0.66 (models/resort/IMPLEMENTATION_PLAN.md, Section 8, item 19 and finding 18).

### 2.10 How the problem's rating factors are handled (team, 2026-12-09)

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
- **Q5:** a skier who picks a blue expects blue terrain. A blue that is mostly 10 % with one 35 % pitch is rated blue but doesn't ski like one. This makes the ratings, and so the variety terms, meaningful. It mostly affects blues and blacks, since the minimum grade keeps greens in band. Sourced in [A48](#a48-q5-measures-trail-consistency).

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

### 4.1 Scaling to the reachable range

- A weight only works if its term varies across valid maps. Example: with a 10-point tolerance, the raw mix distance is at most 0.1 for any valid map, so "1 minus distance" stays between 0.9 and 1 and barely matters.
- So each term is scaled so 0 and 1 are the worst and best values a valid map can reach.
- Q1 is scaled by hand (below). For the others, **calibration runs** maximize each term alone to find its range; those constants (A49) are then fixed for every main run.

#### A49. Scaling constants (**unverified**)
- **Covers:** the constants that map each of Q1 to Q5 to 0–1 over the range valid maps reach (Section 4).
- **Value:** none: Q2 to Q5 are used unscaled ($lo = 0$, $hi = 1$; models/resort/config.py, `TERM_SCALE`). Q1 is scaled by hand (Section 4.2).
- **Why:** each of Q2 to Q5 already lies in 0 to 1 by its definition, so the weighted sum is defined without calibration. The calibration runs were not made.
- **Limit:** a term whose values on valid maps span a narrow range moves the score less than its weight suggests. On the development runs Q2 spanned 0.60 to 0.68 and Q5 0.43 to 0.60 (models/resort/IMPLEMENTATION_PLAN.md, Section 8, findings 10 and 17), so both count for less than their weights. **Sensitivity check (if time allows):** rescale each term to the range the valid maps of the final batch reach and recompute the medoid.
- **Added:** Claude, 2026-12-10, at Evan's request. **Set** 2026-12-12 by a team member (in a Claude session, 2026-12-12: "You may implement final decisions for development values and approvals are all made").

### 4.2 Q1, closeness to the mix

With effective-color shares $m_k = \frac{1}{L}\sum_{i:\,c^*_i = k} L_i$ and targets $t = (0.2, 0.4, 0.4)$:
$$D = \tfrac12 \sum_k |m_k - t_k|, \qquad Q_1 = 1 - \frac{D}{\delta}, \qquad \delta = 0.05 \text{ (A42)}.$$
$Q_1$ is 0 at the edge of the tolerance and 1 for an exact match.

### 4.3 Q2, length variety of main slopes

Only main slopes count ("main slopes of varying lengths"; [Part 2](2_optimization.md), Section 2.3). Split main-slope lengths into $B = 5$ equal-width bins (A46) from the minimum trail length to the longest run the terrain allows. With $p_b$ the share of main slopes (counted) in bin $b$:
$$Q_2 = \frac{-\sum_b p_b \ln p_b}{\ln B}$$
- Shannon evenness: 1 when spread equally, 0 when all in one bin.
- **Counted, not length-weighted:** variety is about the choice of runs on offer.
- **Colors pooled:** with few platforms, each color may have only a handful of main slopes, too few for evenness to mean much.
- **Revert rule (fixed before the runs, A46):** if every color has at least 25 main slopes, use the per-color version, $Q_2 = \tfrac13(E_{\text{green}} + E_{\text{blue}} + E_{\text{black}})$. It guarantees, for example, both short and long greens.

#### A46. Q2 length bins
**Rule:** Q2 uses $B = 5$ equal-width length bins, from $L_{\min} = 100$ m to the longest run the terrain allows, colors pooled. It switches to the per-color version only if every color has at least 25 main slopes. $B$ stays at 5 whatever the number of main slopes. (Until 2026-12-12 the rule said $B$ drops to 4 or 3 with fewer than 25 main slopes; the final run used 5 bins with 9 main slopes, and Evan chose to keep 5 and say so rather than rerun: docs/DECISIONS.md, 2026-12-12.)
- **Limit:** with about 9 main slopes, 5 bins hold fewer than 5 slopes each, below Cochran's rule, so Q2 can take only a few values and hardly changes between maps (0.60 on 17 of 20 final maps).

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

#### A82. The longest run for Q2
**Rule:** "The longest run the terrain allows" (A46) is the length of the steepest route that passes the built-in rules from the highest platform that has one, drawn on the empty map: 3,706 m (P1 summit) for the final layout. A main slope longer than that falls in the top bin.

**Why:**
- It is computed by the same route search as every trail, from the point with the most drop, so it follows the terrain and layout rather than a chosen number.
- It is not a strict maximum: a route with switchbacks can be longer. Such routes are counted in the top bin, so Q2 stays defined.

**Used by:** models/resort/run.py (`setup`), objective/terms.py. **Added:** Claude (setup session), 2026-12-12, documenting a choice the model code already made (it had cited a number with no entry); part of the approved simplified search.

### 4.4 Q3, trail count near typical

A flat-topped (trapezoid) function of the number of trails $N$, with $(N_{\min}, N_{25}, N_{75}, N_{\max}) = (100, 175, 250, 350)$ (A47):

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

#### A47. Q3 trapezoid
**Rule:** $(N_{\min}, N_{25}, N_{75}, N_{\max}) = (100, 175, 250, 350)$ trails.

**How it was computed:**
- `data/resorts_wikipedia_comparison.csv` gives run counts $N_{\text{runs}}$ and skiable acres $A$ for 35 resorts (Wikipedia contributors, n.d.).
- Each resort's density $d = 1000\,N_{\text{runs}}/A$ (runs per 1,000 acres) is scaled to the property as $N = 5.5\,d$ (5,500 acres; COMAP, 2017).
- Only resorts of at least 2,500 acres (25 resorts) are used, about half the property's size or more. The three smallest (Whiteface 314, Stowe 485, Mont Tremblant 627 acres) pack 150 to 277 runs per 1,000 acres, which would give $N_{\max} \approx 1{,}500$: a small resort's density doesn't carry over to a large one.
- The 25 resorts give minimum, quartiles and maximum of 108, 175, 258 and 354, rounded.

**Sensitivity check (if time allows):** all resorts of at least 1,000 acres (32 resorts) give $(100, 175, 300, 550)$ rounded.

**Source:** Wikipedia contributors (n.d.); COMAP (2017). **Added:** Claude, 2026-12-10, as [INCOMPLETE]; completed 2026-12-11, approved by Evan (rounded).

### 4.5 Q4, spread across the mountain

With $\ell_j$ the share of total length in platform $j$'s area (trails from platform $j$ plus their branches) and $P$ platforms:
$$Q_4 = \frac{-\sum_j \ell_j \ln \ell_j}{\ln P}$$
- **By platform, not by slope direction:** an even spread across directions would push trails onto south faces, which lose snow fastest, contradicting a conventional-wisdom check (A62). Spread by platform measures crowding across lifts; terrain variety comes from where platforms are placed.

### 4.6 Q5, trail consistency

With run-out $R = 50$ m (A45):
$$C_i = \frac{\text{length of trail } i \text{ with } \bar g_i(s) \in [a_{c_i}, b_{c_i}], \text{ excluding its last } R}{L_i - R}, \qquad Q_5 = \frac{\sum_i L_i\, C_i}{L}$$
It uses each trail's own color $c_i$ (A60).

#### A45. Q5 run-out
**Rule:** Q5 leaves out the last $R = 50$ m of each trail (the bottom run-out).

**What it is for:** most trails flatten as they reach the base or a lift bottom, and Q5 shouldn't penalize that normal finish.

**Why 50 m:**
1. $R$ must be shorter than the minimum trail length (100 m, A44). Half of it keeps half of even the shortest trail in Q5.
2. With the 100 m window (A40), the window grades in the last 50 m are the ones that straddle the flat finish, so this removes exactly those.
3. A trail that goes flat well above its end still loses Q5 for that stretch, so the exception can't excuse a badly placed trail.

**Worked example:** a 600 m blue trail, in band for 520 m and then at 15 % for 80 m, has $C = 520/600 = 0.87$ with $R = 0$ and $C = 520/550 = 0.95$ with $R = 50$ m.

**Sensitivity check (if time allows):** rerun with $R = 0$. **Source:** the model's own rules (A40, A44). **Added:** Claude, 2026-12-10, as [INCOMPLETE]; completed 2026-12-12, approved by Evan ("commit").

#### A48. Q5 measures trail consistency
**Rule:** Q5 (trail consistency) measures a stated ski-area design principle: each run should have a fairly consistent grade that matches its rating.

**Why:**
- SE Group's run-design criteria state that "each run must have a relatively consistent grade corresponding with the identified ability level" (SE Group, 2024, p. 7).
- The Arapahoe Basin plan rates a run by its sustained gradient: short steeper pitches don't change the rating, a sustained steeper pitch can (Arapahoe Basin Ski Area, 2025, p. 13).
- The principle is sourced; Q5's share-in-band formula is the team's own measure of it (docs/plan/1_objective.md, Section 4). Its effect is tested by the drop-one test (Section 6). Not unverified.

**Source:** [docs/notes/constants_research.md](../notes/constants_research.md). SE Group (2024); Arapahoe Basin Ski Area (2025).
**Used by:** docs/plan; models/resort (planned).
**Added:** Claude, 2026-12-10, as [INCOMPLETE]; completed 2026-12-11, approved by Evan.

### 4.7 Full objective

$$J = \sum_{j=1}^{5} w_j Q_j - \lambda(t)\, V, \qquad w_j \ge 0, \quad \sum_j w_j = 1$$
- $V$: total violation of the penalized conditions ([Part 2](2_optimization.md), Section 5.1).
- $\lambda(t)$: the penalty weight, which grows during the run (Part 2, Section 5.2). It isn't one of the sampled weights.

---

## 5. Weights

- **Not from real-resort data.** The original plan bounded weights by real mountains' proportions (such as km per lift). With hand-placed lifts and terms that can't be computed for real resorts, that no longer works. The ranges are **chosen from a stated principle** (team, 2026-12-09), and the paper shows how much they matter.
- **Sampling:** uniform on the simplex within the bounds ([A36](#a36-weightings-equally-likely)).
- **Chosen (A51, 2026-12-12):** the first suggestion below, no combined minimum, and 20 weightings. The suggestions were:
  - each weight between $w_{\min} = 0.05$ and $w_{\max} = 0.40$: every term matters, so none gets zero; no single aspect defines quality, so none gets more than 0.40;
  - Q1 to Q3 together at least 0.5, so the problem's stated criteria always count for half;
  - about 50 to 100 weightings, depending on runtime.
- **Sensitivity check (if time allows):** recompute the medoid with wider (0 to 1) and narrower (0.10 to 0.25) ranges. If it barely changes, the exact ranges don't matter much, the strongest justification available.

#### A36. Weightings equally likely
**Rule:** Every weighting of the quality terms within the bounds (A51) is equally likely: weights are drawn uniformly from the simplex (Dirichlet(1, ..., 1)), and draws outside the bounds are discarded.

**Why:**
- Nothing in the problem or the data ranks one acceptable weighting above another. The uniform distribution adds no preference; any other shape would need a reason the team doesn't have.
- Bounding weights by real-resort data was rejected, because lifts are hand-placed and Q2, Q4 and Q5 can't be measured for real resorts (docs/plan/1_objective.md, Section 5).
- **Check:** with five terms and bounds of 0.05 to 0.40, about 19 % of draws fall inside (one million draws, 2026-12-10), so rejection sampling is cheap.

**Source:** docs/plan/1_objective.md, Section 5. No outside source.
**Used by:** docs/plan; models/resort/objective (planned).
**Added:** Claude, 2026-12-10, recording the team's plan.

#### A51. Weight bounds and number of weightings
- **Covers:** $w_{\min}$, $w_{\max}$, whether Q1 to Q3 get a combined minimum, and how many weightings (A36).
- **Controls:** which weightings are sampled, and how many maps feed the medoid.
- **Value:** $w_{\min} = 0.05$, $w_{\max} = 0.40$, no combined minimum for Q1 to Q3, **20 weightings** (models/resort/config.py).
- **Why:** the bounds are the suggestion in Section 5 (every term matters; no term defines quality alone). The number is set from runtime, as this entry planned: one batch of all weightings should take about 10 minutes on 4 processor cores, and one weighting takes about 1.5 to 2 minutes (models/resort/results/summary.md, "Time"). Weighting $k$ is the same draw whatever the number, so more can be added later.
- **Added:** Claude, 2026-12-10, at Evan's request. **Set** 2026-12-12 by a team member (in a Claude session, 2026-12-12: "You may implement final decisions for development values and approvals are all made").

---

## 6. Checks on the quality terms

**Correlation between terms:**
- Use correlation, not covariance: covariance depends on each term's scale, so pairs can't be compared.
- Compute every term on two sets of maps:
  - **the optimized maps** across all weightings (most important: terms can be unrelated across random maps but tied among good ones);
  - **random valid maps**, as a baseline.
- Report the table of correlations for every pair.
- A pair with $\lvert r\rvert \ge 0.7$ is redundant ([A50](#a50-redundancy-threshold)): merge them, drop one, or keep both with a reason in the paper (the shared idea would otherwise get double weight unchosen).
- **Limit:** correlation only catches straight-line links.
- If cheap, report twistiness against terrain steepness, as evidence for dropping it (Section 3).

**Steepness range within each color:** report it for the final map. It isn't optimized; this confirms it arises by itself.

**Drop-one test:** rerun with each term removed in turn. If the final map barely changes, the term does nothing: remove it and say so. Correlation shows overlap; drop-one shows whether a term matters. Report both.

#### A50. Redundancy threshold
**Rule:** Two quality terms are redundant when the absolute value of their correlation across the optimized maps is at least 0.7, $\lvert r \rvert \ge 0.7$.

**How it is used:**
- $r$ is computed for every pair of quality terms across the optimized maps (one per weighting), and across random valid maps as a baseline ([Part 1](1_objective.md), Section 6).
- A flagged pair is merged, one term is dropped, or both are kept with an explanation in the paper. The drop-one test then shows whether each term changes the final map.

**Why 0.7:**
- In a large simulation study, a pairwise correlation of 0.7 "was an appropriate indicator for when collinearity begins to severely distort model estimation" (Dormann et al., 2013).
- Their setting is regression, not a weighted objective, but the concern is the same: two terms that move together blur what each contributes, and their shared idea gets double weight.
- **In plain terms:** at $\lvert r\rvert = 0.7$, one term accounts for about half the variation of the other ($0.7^2 = 0.49$).

**Limit:** correlation only detects straight-line links, which is why it is paired with the drop-one test. **Sensitivity check (if time allows):** report which pairs would be flagged at 0.5 and 0.8.

**Added:** Claude, 2026-12-10, as [INCOMPLETE]; completed 2026-12-12, value approved by Evan ("commit").

---

## 7. Open values

- None. A49 and A51 were set on 2026-12-12 (A49 unverified).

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

Outside sources cited in this document, alphabetical, with the entries that use each in brackets. 

Anchorage Ski Club. (2023). *Arctic Valley master plan 2023* [Prepared by Huddle AK, SE Group, Interior Trails, & McKinley Research Group]. https://arcticvalley.org/wp/wp-content/uploads/2024/11/231009-Arctic-Valley-Master-Plan-Final.pdf

Arapahoe Basin Ski Area. (2025). *Arapahoe Basin Ski Area master development plan* [Prepared by SE Group]. USDA Forest Service, White River National Forest. https://www.fs.usda.gov/media/255839 [A53, A40, A41, A60, A48]

Aspen Skiing Company. (2018). *Aspen Mountain master development plan 2018*. USDA Forest Service. https://www.fs.usda.gov/media/233276 (Tables II-3 and IV-4 are in the parts at https://www.fs.usda.gov/media/233284 and https://www.fs.usda.gov/media/233288) (The cover names no author, checked 2026-12-12; Aspen Skiing Company, which holds the Aspen Mountain permit, is used as the group author.)

Cochran, W. G. (1954). Some methods for strengthening the common χ² tests. *Biometrics, 10*(4), 417–451. https://doi.org/10.2307/3001616 [A46]

COMAP. (2017). *HiMCM 2017 problems: Problem B, Ski slope*. https://www.contest.comap.com/highschool/contests/himcm/2017problems.html (copied verbatim in docs/PROBLEM.md; provided data in data/ski_slope_comparison.csv) [A38, A53, A41, A30, A42, A60, A34, A47]

Dormann, C. F., Elith, J., Bacher, S., Buchmann, C., Carl, G., Carré, G., García Marquéz, J. R., Gruber, B., Lafourcade, B., Leitão, P. J., Münkemüller, T., McClean, C., Osborne, P. E., Reineking, B., Schröder, B., Skidmore, A. K., Zurell, D., & Lautenbach, S. (2013). Collinearity: A review of methods to deal with it and a simulation study evaluating their performance. *Ecography, 36*(1), 27–46. https://doi.org/10.1111/j.1600-0587.2012.07348.x [A50]

Ecosign Resort Planners. (2018). *Tahoe Donner phase 1–4 technical assessment and resort concept*. https://www.tahoedonner.com/wp-content/uploads/2018/05/Ecosign-Report-for-Tahoe-Donner-2018-04-24.pdf

Eldora Mountain Resort. (2011). *2011 master plan* [Prepared by SE Group]. https://files.skimap.org/k32v057cdjnm54pq97a24gzr15a4.pdf

International Ski and Snowboard Federation. (2026). *The international ski and snowboard competition rules (ICR), Book IV: Joint regulations for alpine skiing* (November 2026 ed.). https://assets.fis-ski.com/f/252177/x/aaa441df78/icr-17-11-2026.pdf [A34, A55]

Loveland Ski Area. (2013). *Loveland Ski Area 2013 master plan*. https://skiloveland.com/wp-content/uploads/2015/07/Loveland-Ski-Area-2013-Master-Plan.pdf

Mount Sunapee Resort. (2020). *Five-year master development plan (2020–2025)*. https://www.nhstateparks.org/getmedia/329167c7-9ae7-444e-80ae-922a997b2a74/Mount-Sunapee_2020-2025-Master-Development-Plan_FINALpg1-55_1.pdf (The cover's "Prepared by" line is blank, checked 2026-12-12; the resort is used as the group author.)

New York State Department of Environmental Conservation & Adirondack Park Agency. (2018). *Management guidance: Cross country ski trail design, construction and maintenance on Forest Preserve lands in the Adirondack Park* [Draft]. https://apa.ny.gov/meeting/2018/12/StateLand/SkiTrailDraftGuidance.pdf [A43]

SE Group. (2024). *Giants Ridge mountain operations assessment*. Minnesota Iron Range Resources and Rehabilitation. https://mn.gov/irrrb/assets/2024%20Giants%20Ridge%20Mountain%20Operations%20Assessment%20FINAL_tcm1047-767841.pdf [A41, A48]

U.S. Department of Agriculture, Forest Service. (2018). *Environmental assessment: Alta master development plan improvement projects*. Uinta-Wasatch-Cache National Forest, Salt Lake Ranger District. https://files.skimap.org/ak1tmtvddn0la5juasuq2cm9vlyi.pdf [A53]

Wikipedia contributors. (n.d.). Comparison of North American ski resorts. In *Wikipedia*. Retrieved November 30, 2026, from https://en.wikipedia.org/wiki/Comparison_of_North_American_ski_resorts [A47]

Wolf Creek Ski Area. (2012). *Wolf Creek Ski Area master development plan: Appendices*. USDA Forest Service, Rio Grande National Forest. https://www.fs.usda.gov/sites/nfs/files/legacy-media/riogrande/WCSA%20MDP%20Appendices.pdf
