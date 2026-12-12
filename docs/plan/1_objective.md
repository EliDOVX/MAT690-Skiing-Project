# Part 1: the objective function and valid weights

Part of the [modeling plan](README.md). This part defines what counts as a valid map, how valid maps are scored, and the range of weights the optimization (Part 2) samples. Status: provisionally decided (team, 2026-12-09); open items are marked. Build it so terms are easy to add, remove or redefine, because the checks in Section 6 may change the list.

**History:** Section 8 records the team's first variable list and the review of it. Where they differ from Sections 2 to 5, Sections 2 to 5 win.

---

## 1. Structure (decided)

The objective separates two kinds of conditions:

- **Pass/fail conditions** that a map must meet to be a valid ski area.
- **Quality terms** that rank valid maps.

**Quality is measured as variety.** Quality is subjective and hard to define, so the team's position is that more variety is better, because a more varied resort appeals to more kinds of skiers.

## 2. Pass/fail conditions

How each is handled during the search is in [2_optimization.md](2_optimization.md), Section 5.1. All are checked strictly on the final map ([2_optimization.md](2_optimization.md), Section 7).

| Condition | Notes |
|---|---|
| Inside the property | **Chosen 2026-12-12 (A38):** the outline read from the topo map's vector layer, `data/ranch_boundary_geopdf.csv` (main ranch minus the outparcel, 12,939 acres; detached parcels left out). It is the only boundary the model uses. |
| At least 160 km of trail | Stated requirement. |
| Connected | Every trail starts at a platform or on another trail, and ends at the base, a lift bottom or another trail ([2_optimization.md](2_optimization.md), Section 2). |
| No overlap | Includes the keep-out zones around lift bottom stations ([2_optimization.md](2_optimization.md), Section 2.2). |
| Skiable grade | No section flatter than the minimum or steeper than the maximum grade (values in Section 7). |
| Rated by steepest section | Each trail's rating comes from its steepest section, using the problem's grade bands. The other factors the problem lists are held fixed or ruled out instead of modeled (below). |
| Mix near 20/40/40 | Each color's share of length within a tolerance of its target (value in Section 7). |
| Olympic courses | Chosen first and locked ([2_optimization.md](2_optimization.md), Section 4). |
| **Minimum trail length** | Every trail at least a set length (the trail-design model used 400 m). Without it, a 50 m connector counts as a full trail and inflates Q3; no-overlap doesn't prevent that. It's also the lower end of Q2's length bins. |
| **Turn sharpness** | No more than a set change of direction within any stretch of set length (for example, at most X° within any 50 m). This is a minimum turning radius. It stops unrealistic zigzags, which would otherwise add length toward the 160 km and lower trail grades for free, while still allowing switchbacks, which greens need to cross steep ground. **Don't** limit only the angle between consecutive guide points: a switchback is a turn of nearly 180°, so that rule would ban switchbacks outright. |
| Beginner access | **Chosen 2026-12-12 (A60, Evan):** not a separate condition. Each trail's **effective color** is the harder of its own rating and the hardest color on the easiest route to it from the base; the mix (Q1 and its tolerance) counts effective colors, so greens beginners can't reach count as blue or black. |

### 2.1 Rules for a valid map (moved from docs/ASSUMPTIONS.md, 2026-12-12)

These are the values and definitions that make the pass/fail conditions above checkable. At Evan's request (2026-12-12) they live here rather than in [`docs/ASSUMPTIONS.md`](../ASSUMPTIONS.md), because they are rules of a valid system more than assumptions about the world. Each keeps its number (A40 to A44, A53, A55, A65, A66), its justification and its sources, and ASSUMPTIONS.md keeps a one-line stub under each number. Outside sources are listed in APA style in [References](#references-apa-7th-edition) at the end of this document.

| No. | Rule | Value |
|---|---|---|
| A40 | Grade window | $\ell = 100$ m |
| A41 | Skiable grade range | $6\,\%$ to $80\,\%$ |
| A42 | Mix tolerance | $\pm 5$ percentage points |
| A43 | Turn sharpness | radius $\ge w/2$ |
| A44 | Minimum trail length | $100$ m |
| A53 | Lift-bottom keep-out radius (**unverified**) | $50$ m |
| A55 | Olympic vertical-drop windows | FIS men's Olympic ranges |
| A65 | Main-slope corridor width | $70$ m |
| A66 | Branch-trail corridor width | $45$ m |

#### A40. A trail's grade at any point is its mean grade over a window of $\ell = 100$ m of trail centred there. The rating (A29) uses the steepest such window, and Q5 uses the same window.
- Justification: **Definition.** With $s$ the distance along the trail (m) and $z$ the ground elevation (m), the window grade is $\bar g(s) = \lvert z(s-\ell/2) - z(s+\ell/2)\rvert / \ell$. **Why a window at all (source):** ski areas rate a run by its "maximum sustained gradient", and "short sections of a trail can be more or less steep without affecting the overall run designation"; only "a sustained steeper pitch" moves a trail up a rating (Arapahoe Basin Ski Area, 2025, p. 14). The source gives no length for "sustained", so the window makes it precise. **Why 100 m (derivation):** a window grade uses two elevations, each with error $\sigma$ (m), so its error is about $\varepsilon \approx \sqrt{2}\,\sigma/\ell$. The two elevation grids compared in [docs/notes/elevation_data.md](../notes/elevation_data.md) (check 5) differ by a median of 2.4 m, which corresponds to $\sigma \approx 2.5$ m per grid; that gives about 7 percentage points of grade error at $\ell = 50$ m and 3.5 points at $\ell = 100$ m. The blue band is 15 points wide (25 to 40 %), so 100 m keeps the error well inside one band. This is an upper bound, since the 10 m USGS data alone is likely more accurate and nearby errors are correlated. **Worked example:** a 400 m trail at 30 % with one 40 m pitch at 50 % has a steepest 50 m window of $(40 \times 0.50 + 10 \times 0.30)/50 = 46\,\%$ (black) and a steepest 100 m window of $(40 \times 0.50 + 60 \times 0.30)/100 = 38\,\%$ (blue); the source above would rate it by its sustained grade, blue. **Fit with other values:** $\ell$ equals the minimum trail length (A44), so every trail has at least one full window. **Effect:** a longer window rates trails easier, so the window should be stated plainly in the paper. **Sensitivity check (if time allows):** rerun with $\ell = 50$ m (the earlier models' A4 and the A43 turn window) and report the change in the color mix and the final map.
- Source (if any): Arapahoe Basin Ski Area Master Development Plan (SE Group), USDA Forest Service, 2025, p. 14, https://www.fs.usda.gov/media/255839; docs/notes/elevation_data.md check 5 (elevation differences). **APA references:** Arapahoe Basin Ski Area (2025) (full entries in [References](#references-apa-7th-edition) at the end of this file).
- Used by: docs/plan; models/resort (planned)
- Added by / date: Claude (Evan's objective-model session) 2026-12-10 as [INCOMPLETE], at Evan's request; completed 2026-12-12 by Claude (Evan's blocker-recommendations session), value approved by Evan ("commit", 2026-12-12) after a detailed write-up of each option
- Moved: from docs/ASSUMPTIONS.md to this document on 2026-12-12 at Evan's request (text unchanged; links adjusted). The number stays A40; ASSUMPTIONS.md keeps a stub.

#### A41. Every section of every trail has a grade between $g_{\min} = 6\,\%$ and $g_{\max} = 80\,\%$ (grade measured over the A40 window).
- Justification: **Minimum:** $6\,\%$ is the problem's own lower edge of the green band (COMAP, 2017), so no section is flatter than the gentlest terrain the problem rates. **Maximum:** SE Group's ski-terrain criteria put expert terrain at "over 55% (maximum of 80%)" (SE Group, 2024, p. 16). Check against data in the repo: across 385 runs at 7 resorts (data/trail_widths_7_resorts.csv, roads under 15 m removed; Anchorage Ski Club, 2023; Aspen Skiing Company, 2018; Ecosign Resort Planners, 2018; Eldora Mountain Resort, 2011; Loveland Ski Area, 2013; Mount Sunapee Resort, 2020; Wolf Creek Ski Area, 2012), the 99th percentile of a run's maximum grade is $79\,\%$ (largest $92\,\%$), and the 1st percentile of a run's average grade is $6.8\,\%$. **Sensitivity check (if time allows):** rerun with $g_{\min} = 8\,\%$ (SE Group's lower edge for beginner terrain, same source) and with $g_{\max} = 70\,\%$ (the "extreme terrain" threshold in Arapahoe Basin Ski Area, 2025, p. 17), and report the change in the color mix and the final map. Replaces archived A8 (6 % to 100 %, no source). Details and bibliography: [docs/notes/constants_research.md](../notes/constants_research.md).
- Source (if any): docs/PROBLEM.md; SE Group, *Giants Ridge Mountain Operations Assessment*, Oct 2024, p. 16, https://mn.gov/irrrb/assets/2024%20Giants%20Ridge%20Mountain%20Operations%20Assessment%20FINAL_tcm1047-767841.pdf; Arapahoe Basin Ski Area *Master Development Plan* (SE Group), USDA Forest Service, 2025, p. 17, https://www.fs.usda.gov/media/255839; data/trail_widths_7_resorts.csv. **APA references:** Arapahoe Basin Ski Area (2025); COMAP (2017); SE Group (2024); Anchorage Ski Club (2023); Aspen Skiing Company (2018); Ecosign Resort Planners (2018); Eldora Mountain Resort (2011); Loveland Ski Area (2013); Mount Sunapee Resort (2020); Wolf Creek Ski Area (2012) (full entries in [References](#references-apa-7th-edition) at the end of this file).
- Used by: docs/plan; models/resort (planned)
- Added by / date: Claude (Evan's objective-model session) 2026-12-10 as [INCOMPLETE]; completed by Claude (Evan's constants-research session) 2026-12-11; values approved by Evan 2026-12-11 (rounded at his request)
- Moved: from docs/ASSUMPTIONS.md to this document on 2026-12-12 at Evan's request (text unchanged; links adjusted). The number stays A41; ASSUMPTIONS.md keeps a stub.

#### A42. The 20 / 40 / 40 mix passes when each color's share of total trail length is within 5 percentage points of its target: green 15 to 25 %, blue 35 to 45 %, black 35 to 45 % (A30). Q1 uses the matching tolerance $\delta = 0.05$.
- Justification: **How it is used.** With $m_k$ color $k$'s share of length and $t_k$ its target, $D = \tfrac12 \sum_k \lvert m_k - t_k\rvert$ and $Q_1 = 1 - D/\delta$ (docs/plan/1_objective.md, Section 4). If every color is within 5 points, $D \le 0.05$ (for example 25/35/40 gives $D = 0.05$), so $Q_1$ runs from 0 at the edge of the tolerance to 1 for an exact match. **Why 5 points (logic):** the problem asks for "approximately" 20/40/40 (COMAP, 2017), and those targets are stated to the nearest 10 %. A share within 5 points of its target still rounds to that target at the nearest 10 %, so any passing map can honestly be described as 20/40/40; a map at 28 % green would round to 30 %. The design chooses every trail, so it can control its mix closely, unlike a real resort whose mix comes from its mountain. **Worked example:** 22/38/40 gives $D = 0.02$ and $Q_1 = 0.60$; 24/36/40 gives $D = 0.04$ and $Q_1 = 0.20$; 28/35/37 fails. **Feasibility:** inside the ranch boundary read from the topo map, 33 % of the ground is 6 to 25 %, 26 % is 25 to 40 % and 40 % is steeper (10 m data), and a trail can run at a blue grade across steeper ground by traversing it ($g = S\cos\theta$, docs/plan/1_objective.md, Section 3), so 40 % blue is expected to be reachable. **Fallback, fixed now:** if the calibration runs cannot stay within 5 points, the tolerance becomes 10 points (archived A13) and the reason is logged. **Sensitivity check (if time allows):** rerun at 10 points and report the change in the final map.
- Source (if any): docs/PROBLEM.md; docs/plan/1_objective.md §2, §4, §7. **APA references:** COMAP (2017) (full entries in [References](#references-apa-7th-edition) at the end of this file).
- Used by: docs/plan; models/resort/objective (planned)
- Added by / date: Claude (Evan's objective-model session) 2026-12-10 as [INCOMPLETE], at Evan's request; completed 2026-12-12 by Claude (Evan's blocker-recommendations session), value approved by Evan ("commit", 2026-12-12) after a detailed write-up of each option
- Moved: from docs/ASSUMPTIONS.md to this document on 2026-12-12 at Evan's request (text unchanged; links adjusted). The number stays A42; ASSUMPTIONS.md keeps a stub.

#### A43. A trail's center line never turns more sharply than radius $r_{\min} = w/2$, where $w$ is the trail's corridor width ($w_{\text{main}}$ or $w_{\text{sec}}$, A65, A66). Equivalently, its direction changes by at most $\Delta\theta_{\max}(s) = 2s/w$ radians within any stretch of length $s$; the check uses $s = 50$ m.
- Justification: **Derivation (no ski-area source gives a turning limit for downhill runs).** A trail is a corridor of width $w$ centred on its center line (A64). Where the center line turns with radius $r$, the inner edge of the corridor turns with radius $r - w/2$; for $r < w/2$ that radius is negative, so the inner edge folds over itself and the corridor overlaps itself. So $r_{\min} = w/2$ is the sharpest turn a corridor of width $w$ can make. An arc of length $s$ at radius $r$ turns through $s/r$ radians, which gives $\Delta\theta_{\max}(s) = 2s/w$. With $w_{\text{sec}} = 45$ m and $s = 50$ m this is about $2.2$ rad, about $130^\circ$, so a full switchback ($180^\circ$) needs at least about $70$ m of trail: switchbacks stay possible, zigzags are ruled out, as the plan requires (docs/plan/1_objective.md, Section 2). For comparison, Nordic trail guidance allows an inside turning radius of 20 to 30 ft (New York State Department of Environmental Conservation & Adirondack Park Agency, 2018, p. 7), much looser than this limit, so the limit is not stricter than ski-trail practice requires of the trail itself. **Sensitivity check (if time allows):** rerun with $r_{\min} = w$ and report the change in the final map. Details: [docs/notes/constants_research.md](../notes/constants_research.md).
- Source (if any): derivation above; docs/plan/1_objective.md §2; NYS DEC / Adirondack Park Agency, *Management Guidance: Cross Country Ski Trail Design, Construction and Maintenance on Forest Preserve Lands in the Adirondack Park* (draft), Oct 2018, p. 7, https://apa.ny.gov/meeting/2018/12/StateLand/SkiTrailDraftGuidance.pdf. **APA references:** New York State Department of Environmental Conservation & Adirondack Park Agency (2018) (full entries in [References](#references-apa-7th-edition) at the end of this file).
- Used by: docs/plan; models/resort (planned)
- Added by / date: Claude (Evan's objective-model session) 2026-12-10 as [INCOMPLETE]; completed by Claude (Evan's constants-research session) 2026-12-11; values approved by Evan 2026-12-11 (rounded at his request)
- Moved: from docs/ASSUMPTIONS.md to this document on 2026-12-12 at Evan's request (text unchanged; links adjusted). The number stays A43; ASSUMPTIONS.md keeps a stub.

#### A44. Every trail is at least $L_{\min} = 100$ m long.
- Justification: **Data in the repo:** of 385 real runs at 7 resorts (data/trail_widths_7_resorts.csv, roads removed; Anchorage Ski Club, 2023; Aspen Skiing Company, 2018; Ecosign Resort Planners, 2018; Eldora Mountain Resort, 2011; Loveland Ski Area, 2013; Mount Sunapee Resort, 2020; Wolf Creek Ski Area, 2012), $6\,\%$ are shorter than $100$ m and $25\,\%$ shorter than $250$ m; the median is $381$ m. Q3's targets (A47) come from resorts' full run counts, which include short runs, so the cut-off is set low enough that the design counts trails the way resorts do. $100$ m still rules out the $50$ m connectors the plan wants to stop counting as trails (docs/plan/1_objective.md, Section 2). It is also the lower end of Q2's length bins. Must stay greater than the Q5 run-out (A45). **Sensitivity check (if time allows):** rerun with $L_{\min} = 250$ m (the 25th percentile) and report the change in trail count and the final map. Details: [docs/notes/constants_research.md](../notes/constants_research.md).
- Source (if any): data/trail_widths_7_resorts.csv (master-plan terrain tables listed in data/README.md). **APA references:** Anchorage Ski Club (2023); Aspen Skiing Company (2018); Ecosign Resort Planners (2018); Eldora Mountain Resort (2011); Loveland Ski Area (2013); Mount Sunapee Resort (2020); Wolf Creek Ski Area (2012) (full entries in [References](#references-apa-7th-edition) at the end of this file).
- Used by: docs/plan; models/resort (planned)
- Added by / date: Claude (Evan's objective-model session) 2026-12-10 as [INCOMPLETE]; completed by Claude (Evan's constants-research session) 2026-12-11; values approved by Evan 2026-12-11 (rounded at his request)
- Moved: from docs/ASSUMPTIONS.md to this document on 2026-12-12 at Evan's request (text unchanged; links adjusted). The number stays A44; ASSUMPTIONS.md keeps a stub.

#### A53. **Unverified.** Each lift bottom station has a circular keep-out zone of radius $r_k = 50$ m (A32). No trail corridor may enter it, except trails meant to end at that station.
- Justification: **What it is for.** Trails may pass under lift lines (A32), but not through the ground around a bottom station, where skiers queue and load. The zone applies to a trail's whole corridor (A64), so a main slope's centre line passes at least $r_k + w_{\text{main}}/2 = 50 + 35 = 85$ m from a station, and a branch trail's at least $50 + 22.5 = 72.5$ m (A65, A66). The zone covers $\pi r_k^2 \approx 7{,}850$ m$^2$ (about 0.8 ha). It is enforced through the no-overlap penalty during the search and must be zero on the final map (docs/plan/2_optimization.md, Sections 2.2 and 5.1). **Facts from sources:** the Arapahoe Basin master plan lists "the need for circulation space at the lower and upper terminal sites" as a lift-design consideration (Arapahoe Basin Ski Area, 2025, p. 15), but gives no size. The Alta environmental assessment gives the disturbance footprint "for both terminals" of a small fixed-grip lift as "approximately 110 feet long and 75 feet wide" (U.S. Department of Agriculture, Forest Service, 2018, p. 23), about $34 \times 23$ m, so a terminal fits inside the zone with roughly 30 m or more to spare on every side for the loading area and queue. **The choice:** no source found sizes the loading area and queue (checked: Arapahoe Basin 2025, Monarch 2011, Loveland 2013, Wolf Creek 2012, Snowmass EA, Alta EA 2018). So $50$ m is a round number chosen to be a little wider than the $45$ m branch-trail corridor (A66), and the entry is labelled **unverified**, as CLAUDE.md requires. Expected effect is small: only trails passing close to a few stations are affected, and trails ending at a station are exempt. **Sensitivity check (if time allows):** rerun with $r_k = 25$ m and $r_k = 100$ m and report how much the final map changes. **Open:** find a source for the size of the queue and loading area (task in docs/TASKS.md); if one is found, revise $r_k$ and remove the unverified label.
- Source (if any): Arapahoe Basin Ski Area Master Development Plan (SE Group), USDA Forest Service, 2025, p. 15, https://www.fs.usda.gov/media/255839; USDA Forest Service, Uinta-Wasatch-Cache National Forest, *Environmental Assessment: Alta Master Development Plan Improvement Projects*, April 2018, p. 23 (Section 2.4.4.1, Flora Lift), https://files.skimap.org/ak1tmtvddn0la5juasuq2cm9vlyi.pdf. **APA references:** Arapahoe Basin Ski Area (2025); U.S. Department of Agriculture, Forest Service (2018) (full entries in [References](#references-apa-7th-edition) at the end of this file).
- Used by: none yet; planned for models/resort/optimization
- Added by / date: Claude (Evan's objective-model session) 2026-12-10, at Evan's request; completed 2026-12-12 by Claude (Evan's blocker-recommendations session): Evan asked that the value be recorded and noted as unverified, with a source to be found (docs/LOG.md)
- Moved: from docs/ASSUMPTIONS.md to this document on 2026-12-12 at Evan's request (text unchanged; links adjusted). The number stays A53; ASSUMPTIONS.md keeps a stub.

#### A55. A fall-line route qualifies as an Olympic course for an event if its vertical drop $\Delta z$ (m) lies in the FIS men's range for Olympic Winter Games: downhill $800 \le \Delta z \le 1100$, super-G $400 \le \Delta z \le 650$, giant slalom $300 \le \Delta z \le 450$, slalom $180 \le \Delta z \le 220$. Alpine combined needs no separate course.
- Justification: **Cited source (facts):** FIS International Competition Rules, Book IV, November 2026 edition (International Ski and Snowboard Federation [FIS], 2026). For Olympic Winter Games, World Championships and World Cups: downhill men 800 m (exceptionally 750 m) to 1100 m, women 450 to 800 m (art. 701.1); slalom men 180 to 220 m, women 140 to 220 m (art. 801.1); giant slalom men 250 to 450 m, women 250 to 400 m, with an Olympic minimum of 300 m for both (art. 901.1); super-G men 400 to 650 m, women 400 to 600 m (art. 1001.1). Alpine combined is a downhill or super-G run plus a slalom run on courses homologated for those events (art. 1101), so it reuses those courses. **Choice:** the men's range is used. In every event the women's minimum drop is no higher than the men's, so a route that fits the men's range can also serve a women's race by starting lower on it (the women's downhill maximum is 800 m). Also from the source: Olympic slalom slopes are about 33 % to 45 %, above about 52 % only in very short parts (art. 802.1.1), which a check of the chosen slalom route can report. Replaces archived A9 (no source). Details: [docs/notes/constants_research.md](../notes/constants_research.md).
- Source (if any): International Ski and Snowboard Federation (FIS), *The International Ski and Snowboard Competition Rules (ICR), Book IV: Joint Regulations for Alpine Skiing*, Nov 2026 edition, arts. 701.1, 801.1, 802.1.1, 901.1, 1001.1, 1101, https://assets.fis-ski.com/f/252177/x/aaa441df78/icr-17-11-2026.pdf. **APA references:** International Ski and Snowboard Federation (2026) (full entries in [References](#references-apa-7th-edition) at the end of this file).
- Used by: docs/plan; models/resort (planned)
- Added by / date: Claude (Evan's objective-model session) 2026-12-10 as [INCOMPLETE]; completed by Claude (Evan's constants-research session) 2026-12-11; values approved by Evan 2026-12-11 (rounded at his request)
- Moved: from docs/ASSUMPTIONS.md to this document on 2026-12-12 at Evan's request (text unchanged; links adjusted). The number stays A55; ASSUMPTIONS.md keeps a stub.

#### A65. Every main slope has corridor width $w_{\text{main}} = 70$ m (A64).
- Justification: **Data in the repo:** run widths at 7 resorts (385 runs, data/trail_widths_7_resorts.csv, roads removed; Anchorage Ski Club, 2023; Aspen Skiing Company, 2018; Ecosign Resort Planners, 2018; Eldora Mountain Resort, 2011; Loveland Ski Area, 2013; Mount Sunapee Resort, 2020; Wolf Creek Ski Area, 2012) have quartiles of $31$, $45$ and $71$ m. The corridor is room for the builders, who choose the actual width inside it (A64), so it should hold most real run widths: $75\,\%$ of real runs are $70$ m wide or less. Main slopes get the larger corridor because they carry more traffic (A64). Rounded from the upper quartile at Evan's request. **Sensitivity check (if time allows):** rerun with $w_{\text{main}} = 45$ m, $w_{\text{sec}} = 30$ m (median and lower quartile, rounded), which fits more trails but leaves less room for builders. Details: [docs/notes/constants_research.md](../notes/constants_research.md).
- Source (if any): data/trail_widths_7_resorts.csv; docs/notes/trail_width.md. **APA references:** Anchorage Ski Club (2023); Aspen Skiing Company (2018); Ecosign Resort Planners (2018); Eldora Mountain Resort (2011); Loveland Ski Area (2013); Mount Sunapee Resort (2020); Wolf Creek Ski Area (2012) (full entries in [References](#references-apa-7th-edition) at the end of this file).
- Used by: docs/plan; models/resort (planned)
- Added by / date: Claude (Evan's trail-width session) 2026-12-11 as [INCOMPLETE]; completed by Claude (Evan's constants-research session) 2026-12-11; values approved by Evan 2026-12-11 (rounded at his request)
- Moved: from docs/ASSUMPTIONS.md to this document on 2026-12-12 at Evan's request (text unchanged; links adjusted). The number stays A65; ASSUMPTIONS.md keeps a stub.

#### A66. Every branch (secondary) trail has corridor width $w_{\text{sec}} = 45$ m, so $w_{\text{sec}} < w_{\text{main}}$ (A64, A65).
- Justification: **Data in the repo:** $45$ m is the median width of 385 real runs (data/trail_widths_7_resorts.csv, roads removed; Anchorage Ski Club, 2023; Aspen Skiing Company, 2018; Ecosign Resort Planners, 2018; Eldora Mountain Resort, 2011; Loveland Ski Area, 2013; Mount Sunapee Resort, 2020; Wolf Creek Ski Area, 2012); $51\,\%$ of real runs are $45$ m wide or less. A branch carries less traffic than the main slope it leaves (A64), so it gets the typical run width rather than the upper-quartile one. **Sensitivity check (if time allows):** the paired rerun in A65 ($45$ / $30$ m). Details: [docs/notes/constants_research.md](../notes/constants_research.md).
- Source (if any): data/trail_widths_7_resorts.csv. **APA references:** Anchorage Ski Club (2023); Aspen Skiing Company (2018); Ecosign Resort Planners (2018); Eldora Mountain Resort (2011); Loveland Ski Area (2013); Mount Sunapee Resort (2020); Wolf Creek Ski Area (2012) (full entries in [References](#references-apa-7th-edition) at the end of this file).
- Used by: docs/plan; models/resort (planned)
- Added by / date: Claude (Evan's trail-width session) 2026-12-11 as [INCOMPLETE]; completed by Claude (Evan's constants-research session) 2026-12-11; values approved by Evan 2026-12-11 (rounded at his request)
- Moved: from docs/ASSUMPTIONS.md to this document on 2026-12-12 at Evan's request (text unchanged; links adjusted). The number stays A66; ASSUMPTIONS.md keeps a stub.

### How the problem's rating factors are handled (team, 2026-12-09)

The problem lists these factors only to say how a trail's difficulty is rated. So the model needs to control difficulty, not model every factor. It lets **steepness** set difficulty and keeps the other factors from changing it:

| Factor in the problem | How the model handles it | Why |
|---|---|---|
| Steepness (slope gradient) | **Modeled.** It sets the rating, using the steepest section. | It's the problem's main factor and comes straight from the elevation data. |
| Trail width | **Not modeled. Each trail gets an assigned corridor width by type, not optimized (Evan, 2026-12-11).** Main slopes get a corridor width $w_{\text{main}}$ (m); branch trails, the secondary trails, get a smaller one, $w_{\text{sec}} < w_{\text{main}}$ (m). This is a **margin, not a decided trail width**: the model's output is each trail's **center line** with a corridor of that width centred on it, handed to the people who build the trails. They choose the actual trail width inside the corridor from on-the-ground data the model doesn't have, such as rock locations and tree density. The two values are still to choose ([2_optimization.md](2_optimization.md), Section 10). | **Why width is not a modeled parameter.** The only reason to model width would be its effect on difficulty, the quantity the rating factors control, and real-resort data shows no such effect. At 7 real resorts (380 runs), no resort rates narrower runs harder: the Spearman correlation $r_s$ of width with rating runs from $-0.11$ to $+0.83$ by resort and is $r_s \approx +0.25$ pooled, so where there is a link, harder runs are *wider*, not narrower (`data/trail_width_correlations.csv`; [`docs/notes/trail_width.md`](../notes/trail_width.md)). Width is also a resort's choice, not set by terrain, so optimizing it adds a free variable with nothing to limit it (Section 8.2). So width stays out of the rating, and difficulty varies through steepness. Within the model, the corridor widths matter only for footprints (the no-overlap check) and the space each trail reserves. Replaces the single 45 m width of 2026-12-10. Evan (2026-12-11): more data could strengthen the $r_s \approx +0.25$ figure (task in `docs/TASKS.md`). |
| Sharpest turns | **Ruled out by the turn-sharpness condition** above. | With no sharp turns on any trail, turns don't raise any rating. |
| Grooming | **Every trail is groomed.** | Same reasoning as width: a resort choice that would otherwise be a free variable. |
| Roughness | **Not modeled.** | The elevation data can't resolve surface roughness (moguls, rocks) at its grid spacing. |

**Sensitivity check (if time allows):** shift the grade bands by ±5 percentage points and report how much the color mix and the final map change. This stands in for the factors held fixed, which in reality could make a trail rate a bit harder or easier than its grade alone.

This replaces the earlier trail-design model's approach (per-trail width and grooming, assumptions A26 and A27) for the plan's model only. The earlier model is unchanged.

## 3. Quality terms

Five terms. Each is scaled to 0–1 over the range valid maps can reach, with higher better (Section 4). Quality is measured as variety (Section 1), plus one term (Q5) for the quality of individual trails.

| # | Term | What it captures | Goal it serves |
|---|---|---|---|
| Q1 | Closeness to 20/40/40: $1 - \tfrac12 \sum_k \lvert m_k - t_k \rvert$, with $m_k$ each color's share of length and $t_k$ its target | Variety across ability levels | Problem |
| Q2 | Length variety of **main slopes only**, **all colors pooled** (team, 2026-12-09): how evenly main slopes (counted, not by length) spread across length bins. Not standard deviation (Section 8.2). | "Main slopes of varying lengths." | Problem |
| Q3 | Number of trails **near what's typical** for a resort this size, with a flat top (team, 2026-12-09) | "Plenty of trails," balanced against oversaturation (Section 4). The no-overlap condition and minimum trail length stop near-duplicate or tiny trails from inflating the count. | Problem |
| Q4 | Spread across the mountain: how evenly trail length is spread across the platforms' areas | Variety of terrain and setting (sun and shade, snow, views); less crowding. Without it, nothing stops all trails packing onto one face, as happened in the objective-weights model. | Team's variety principle |
| Q5 | **Trail consistency** (decided 2026-12-09): the share of each trail's length whose grade falls within its own color's band, averaged over trails and weighted by length. A short run-out at the bottom of each trail may be excluded (length to be set). | The quality of individual trails: a skier who picks a blue expects blue terrain. A blue that's mostly 10 % with one 35 % pitch is rated blue but doesn't ski like one. This term makes the ratings meaningful, which in turn makes the variety terms meaningful; that's why it's the one term that isn't about variety. Mostly affects blues and blacks, since the minimum-grade condition already keeps greens in their band. | Problem's grade bands; needs a trail-design source or the unverified label |

**Notes on the quality terms:**
- **Why not steepness variety within each color** (the other Q5 option): it should appear on its own, because trails take the grade the terrain gives them and Q4 spreads trails across different parts of the mountain. **Check it instead of optimizing it:** report the range of steepness within each color for the final map (Section 6). If it's narrow, revisit this choice.
- **Why the share-in-band measure, not average ÷ steepest grade:** most trails flatten as they reach the base or a lift bottom. That run-out is normal, but a ratio would penalize it.
- **Twistiness was dropped (team, 2026-12-09).** It was briefly Q6, measured as variety in how closely trails follow the fall line. The trail's grade $g$, the terrain's steepness $S$ (the grade straight down the fall line) and the angle $\theta$ between the trail and the fall line are related by $g = S\cos\theta$. So a trail's fall-line alignment is $\cos\theta = g/S$. Within one color the trail's grade is held inside a band, so alignment is decided almost entirely by how steep the terrain under the trail is. The term would measure the same thing as terrain steepness and location. **The paper should state this argument.** The turn-sharpness condition stays: it's about realistic trail shape, not quality.
- **Justification still needed** (repo standard): a source on trail design for Q5, or the **unverified** label with a sensitivity check. A small amount of targeted research is allowed.
- **Each term must pass four tests:**
  1. It measures something the others don't (Section 6).
  2. Something limits it, so the optimizer can't push it to an extreme for free. Trail width failed this test (Section 8.2).
  3. There's a stated reason it makes a better resort, from the problem or a cited source.
  4. Dropping it changes the final map (drop-one test, Section 6). If it doesn't, remove it and say so in the paper.
- **No quality term may reward size without limit** (team, 2026-12-09). Each term is either a ratio or share (Q1, Q2, Q4, Q5) or peaked around a typical value (Q3). This is what prevents the search from packing the mountain with trails (Section 4, Q3). Any new term must follow the same rule.
- **Before adding a term, check whether a pass/fail condition already covers it.** Minimum grade, connectivity and no overlap already rule out many bad maps.
- **Part II ranking:** Q4 and Q5 (and Q2, which needs per-trail lengths) can't be computed for real resorts from the comparison spreadsheet. If ranking uses the same kind of score, it can only use the terms that can be computed for real resorts: the mix, and roughly the trail count. So the design score and the ranking score differ, and the paper must say so.
- **State in the paper:** the objective doesn't reward vertical drop, snow, or km beyond 160. This is a deliberate choice under the simplicity rule.

## 4. Precise definitions (team, 2026-12-09)

**Notation.**
- Trails $i = 1, \dots, N$, each with length $L_i$ measured along the ground and color $c_i \in \{g, b, k\}$ (green, blue, black). Total length $L = \sum_i L_i$.
- Grade bands $[a_c, b_c]$ from the problem: green 6 to 25 %, blue 25 to 40 %, black 40 % up to the maximum skiable grade.
- $\bar g_i(s)$: trail $i$'s grade averaged over a window around point $s$ along it, the same window used for ratings (for example 50 m), so single noisy grid cells don't decide anything.

**Scaling to the reachable range.** A weight only does what's intended if its term actually varies across valid maps. For example, with a 10-point mix tolerance, the raw mix distance $\tfrac12 \sum_k |m_k - t_k|$ can be at most 0.1 for a valid map. A raw score of 1 minus that distance would always be between 0.9 and 1, and would barely affect which map wins whatever its weight. So every term is scaled so that 0 and 1 are the worst and best values a valid map can actually reach:
- Q1 is scaled by hand (below).
- For the others, use **calibration runs**. Before the main runs, run the optimization once per term, maximizing that term alone, to find its reachable range. Fix the scaling constants from these runs and keep them fixed for every main run.

**Q1, closeness to the mix.** With $m_k = \frac{1}{L}\sum_{i:\,c^*_i = k} L_i$, where $c^*_i$ is trail $i$'s effective color (A60, 2026-12-12: own rating, raised to the hardest color needed to reach the trail), and targets $t = (t_g, t_b, t_k) = (0.2, 0.4, 0.4)$:
$$D = \tfrac12 \sum_k |m_k - t_k|, \qquad Q_1 = 1 - \frac{D}{\delta}$$
where $\delta$ is the mix tolerance (for example 0.10). $Q_1$ is 0 at the edge of the tolerance and 1 for an exact match.

**Q2, length variety of main slopes (colors pooled).** Only **main slopes** count, matching the problem's wording, "main slopes of varying lengths" (team, 2026-12-09). A main slope starts at a platform and ends at the base or a lift bottom; branch trails are not main slopes ([Part 2](2_optimization.md), Section 2.3). Divide main-slope lengths into $B$ equal-width bins between the minimum trail length and the longest run the terrain allows (the highest platform down to the base). Both ends come from the map's geometry, not a guess. Let $p_b$ be the share of all main slopes (counted) in bin $b$:
$$Q_2 = \frac{-\sum_b p_b \ln p_b}{\ln B}$$
$Q_2$ is Shannon evenness: 1 when main slopes are spread equally across the bins, 0 when they're all in one. A possible $B$ is 5.
- Trails are counted, not weighted by length, because variety is about the choice of runs on offer.
- **Colors are pooled** (team, 2026-12-09), to keep things simple. There are only a few platforms, so there will be few main slopes, and split by color each color might have only a handful: too few for evenness across bins to mean much.
- **Revert rule:** if the runs turn out to have enough main slopes of each color, switch back to the per-color version: compute the evenness $E_k$ within each color $k$ and average, $Q_2 = \tfrac13(E_{\text{green}} + E_{\text{blue}} + E_{\text{black}})$. That version guarantees, for example, that beginners get both short and long greens, which the pooled version doesn't. "Enough" should be fixed before the runs (for example, at least $2B$ main slopes of each color) so the choice isn't made by looking at the results.

**Q3, number of trails near typical (team, 2026-12-09).** A flat-topped (trapezoid) function of the number of trails $N$:

$$
Q_3(N) =
\begin{cases}
\dfrac{N - N_{\min}}{N_{25} - N_{\min}} & N_{\min} \le N < N_{25} \\[4pt]
1 & N_{25} \le N \le N_{75} \\[4pt]
\dfrac{N_{\max} - N}{N_{\max} - N_{75}} & N_{75} < N \le N_{\max}
\end{cases}
$$

and $Q_3 = 0$ outside $[N_{\min}, N_{\max}]$.

- $N_{\min}$, $N_{25}$, $N_{75}$, $N_{\max}$ are the lowest, lower-quartile, upper-quartile and highest trail counts of the comparison resorts, **scaled to this property's size.** Convert each resort's run count to runs per 1,000 skiable acres, then multiply by the problem's "estimated 5,500 acres of potential ski slopes."
- **Why scale by area:** resorts differ a lot in size. In raw terms, the median comparison resort has only about 143 km of slopes, below the problem's 160 km minimum. In density terms, the median is about 45 km per 1,000 skiable acres, which is about 250 km for 5,500 acres. So the 160 km minimum fits a property this large, and density is the right basis for comparison.
- **Data:** the comparison spreadsheet has km and acres but not run counts. The counts need targeted research (task in `docs/TASKS.md`). The Wikipedia table already in the repo (`data/resorts_wikipedia_comparison.csv`) has run counts and may be enough. Keep within the data rules: one dataset, not mass collection.
- The flat-top shape is a stated choice; the paper should test it with a sensitivity check (if time allows).

**Why this shape (the justification to give in the paper).** Two goals pull in opposite directions:
- **More trails is better, up to a point.** The team's principle is that quality means variety, and more trails means more choice for more kinds of skiers. The problem also asks for "plenty of trails." This pushes the count up.
- **Too many trails is worse.** Without a limit, more trails always scores higher. The search then packs the mountain as tightly as the spacing rules allow. The earlier trail-design model showed this: its winning design was always one of the largest, at 336 to 395 km. Real resorts leave trees and space between trails for cost, grooming, safety and the skiing experience, so a packed map isn't realistic. This pushes the count down.
- **In balance:** a count near what real resorts of this size have. The flat top gives full credit anywhere in the middle half of real resorts, so the design isn't pushed to any particular number. Within that range, the other quality terms decide how the trails are used. The score falls off gently toward the smallest and largest real resorts, so going near either end costs a little, not a lot.
- **Why not a hard cap:** a cap (for example, at the median density) makes the cap the most the design can have. Because more trails would still always score higher, the design would just sit at the cap, an arbitrary number. A peaked score has no such boundary to push against.

**Total length has no quality term of its own.** It can't fall below 160 km (pass/fail), and it can't grow without limit, because the trail count is held near typical and each trail's length is limited by the terrain. Check it instead: report the design's km per 1,000 acres against the comparison resorts ([Part 3](3_analysis.md), Section 2). If it lands well outside their range, revisit.

**Q4, spread across the mountain.** Let $\ell_j$ be the share of total length in platform $j$'s area: trails that start at platform $j$, plus branches off them. With $P$ platforms:
$$Q_4 = \frac{-\sum_j \ell_j \ln \ell_j}{\ln P}$$
**Why by platform and not by the direction slopes face:** an even spread across directions would push trails onto south-facing slopes, which lose snow fastest. That contradicts one of the conventional-wisdom checks ([3_analysis.md](3_analysis.md), Section 2), and the model ignores snow. Spread by platform measures how evenly skiers are spread across the lifts, which is the crowding goal. Variety of terrain comes from where the platforms are placed.

**Q5, trail consistency.** Let $R$ be the bottom run-out length excluded from the measure (for example 150 m):
$$C_i = \frac{\text{length of trail } i \text{ with } \bar g_i(s) \in [a_{c_i}, b_{c_i}], \text{ excluding its last } R \text{ m}}{L_i - R}, \qquad Q_5 = \frac{\sum_i L_i\, C_i}{L}$$

**Full objective.**
$$J = \sum_{j=1}^{5} w_j Q_j - \lambda(t)\, V, \qquad w_j \ge 0, \quad \sum_j w_j = 1$$
$V$ is the total amount of violation of the penalized conditions ([2_optimization.md](2_optimization.md), Section 5.1), and $\lambda(t)$ the penalty weight, which grows during the run ([2_optimization.md](2_optimization.md), Section 5.2). The penalty isn't part of the sampled weights.

## 5. Weights

- **The ranges can't come from real-resort data.** The team's original plan was to bound the weights using real mountains. The objective-weights model did this by checking whether each weighting's design had realistic proportions, such as km per lift. With hand-placed lifts, and terms that can't be computed for real resorts (Q2, Q4, Q5), that no longer works. **The ranges will be chosen qualitatively, from a stated principle** (team, 2026-12-09). The paper should show how much they matter.
- **Critical task, not yet done:** choose the ranges (task in `docs/TASKS.md`). The setup session's suggestion, for the team to consider:
  - Each weight between $w_{\min} = 0.05$ and $w_{\max} = 0.40$, sampled uniformly among weightings that sum to 1. In practice, draw from the uniform distribution on the simplex (Dirichlet(1, …, 1)) and discard draws outside the bounds.
  - Justification: each term is in the objective because it matters, so none gets zero weight; no single aspect defines quality, so none gets more than 0.40.
- **Open suggestion:** require the three problem terms (Q1 to Q3) to have a combined weight of at least 0.5, so the problem's stated criteria always count for at least half.
- **Number of weightings:** about 50 to 100, depending on how long one run takes (the calibration runs will show this).
- **Sensitivity check (if time allows):** recompute the medoid with wider ranges (0 to 1) and narrower ones (for example 0.10 to 0.25). If the medoid barely changes, the exact ranges don't matter much. That's the strongest justification available for them.

### 5.1 Constants of the quality terms and the weights (moved from docs/ASSUMPTIONS.md, 2026-12-12)

The constants inside the quality terms (Section 4) and the weights (above). Moved here from [`docs/ASSUMPTIONS.md`](../ASSUMPTIONS.md) at Evan's request (2026-12-12), like the pass/fail rules in Section 2.1. Each keeps its number and full text; ASSUMPTIONS.md keeps a stub. **Entries marked [INCOMPLETE] have no value yet and no model code may use them** (each has a task in [`docs/TASKS.md`](../TASKS.md)). Outside sources are in [References](#references-apa-7th-edition) at the end of this document.

| No. | Constant | Value | Status |
|---|---|---|---|
| A45 | Bottom run-out left out of Q5 | $R = 50$ m | Chosen |
| A46 | Length bins for Q2, revert rule | $B = 5$; per-color at $\ge 25$ main slopes per color | Chosen |
| A47 | Q3 trail-count trapezoid | $(100, 175, 250, 350)$ trails | Chosen |
| A49 | Scaling constants for Q1 to Q5 | none yet (from the calibration runs) | **[INCOMPLETE]** |
| A51 | Weight bounds, combined minimum, number of weightings | none yet (deferred by Evan, 2026-12-12) | **[INCOMPLETE]** |

#### A45. Q5 leaves out the last $R = 50$ m of each trail (the bottom run-out).
- Justification: **What it is for.** Most trails flatten in their last stretch as they reach the base or a lift bottom, and Q5 should not penalize that normal finish (docs/plan/1_objective.md, Section 3). With $C_i$ trail $i$'s in-band share, $C_i = (\text{in-band length of trail } i \text{ above its last } R) / (L_i - R)$. **Why 50 m (logic):** (1) the plan requires $R$ to be shorter than the minimum trail length, $L_{\min} = 100$ m (A44); 50 m is half of it, so even the shortest trail keeps half its length in Q5. (2) With the 100 m window (A40), the window grades in the last 50 m are the ones that straddle the flat finish, so leaving out the last 50 m removes exactly the windows pulled down by the run-out. (3) A trail that goes flat well above its end still loses Q5 for that stretch, so the exception cannot excuse a badly placed trail. **Worked example:** a 600 m blue trail, in band for 520 m and then at 15 % for 80 m, has $C = 520/600 = 0.87$ with $R = 0$ and $C = 520/550 = 0.95$ with $R = 50$ m. **Sensitivity check (if time allows):** rerun with $R = 0$ and report the change in the final map.
- Source (if any): docs/plan/1_objective.md §3, §4, §7; A40, A44. **APA references:** none (an argument from the model's own rules).
- Used by: docs/plan; models/resort/objective (planned)
- Added by / date: Claude (Evan's objective-model session) 2026-12-10 as [INCOMPLETE], at Evan's request; completed 2026-12-12 by Claude (Evan's blocker-recommendations session), value approved by Evan ("commit", 2026-12-12) after a detailed write-up of each option
- Moved: from docs/ASSUMPTIONS.md to this document on 2026-12-12 at Evan's request (text unchanged; links adjusted). The number stays A45; ASSUMPTIONS.md keeps a stub.

#### A46. Q2 uses $B = 5$ equal-width length bins, from $L_{\min} = 100$ m to the longest run the terrain allows, with colors pooled. It switches to the per-color version only if every color has at least 25 main slopes. If the calibration runs give fewer than 25 main slopes in total, $B$ drops to 4 (20 needed) or 3 (15), fixed before the main runs.
- Justification: **How it is used.** $Q_2 = -\sum_b p_b \ln p_b / \ln B$, with $p_b$ the share of main slopes in bin $b$ (docs/plan/1_objective.md, Section 4): 1 when main slopes are spread equally over the bins, 0 when all are in one. **Why at least 5 per bin (source):** evenness is estimated from counts in bins, and Cochran's rule for binned counts asks for an expected count of at least 5 in at least 80 % of the bins (Cochran, 1954, p. 420). With 5 bins that needs about $5 \times 5 = 25$ main slopes. **Why 5 bins:** it is the most bins that a resort with a handful of platforms, each with several main slopes, can fill under that rule, and it is the plan's suggested value. Fewer bins only separate short, medium and long. **Revert rule:** by the same rule, the per-color version needs at least 25 main slopes of each color. This is fixed before any runs, as the plan requires, so it cannot be chosen after seeing results. **Worked example (30 main slopes):** counts (6, 6, 6, 6, 6) give $Q_2 = 1.00$; (12, 8, 5, 3, 2) give 0.89; (10, 10, 10, 0, 0) give 0.68; all in one bin gives 0. **Sensitivity check (if time allows):** report $Q_2$ of the final map with $B = 3$ and $B = 7$.
- Source (if any): Cochran, W. G. (1954), Biometrics 10(4), p. 420; docs/plan/1_objective.md §4, §7. **APA references:** Cochran (1954) (full entries in [References](#references-apa-7th-edition) at the end of this file).
- Used by: docs/plan; models/resort/objective (planned)
- Added by / date: Claude (Evan's objective-model session) 2026-12-10 as [INCOMPLETE], at Evan's request; completed 2026-12-12 by Claude (Evan's blocker-recommendations session), value approved by Evan ("commit", 2026-12-12) after a detailed write-up of each option
- Moved: from docs/ASSUMPTIONS.md to this document on 2026-12-12 at Evan's request (text unchanged; links adjusted). The number stays A46; ASSUMPTIONS.md keeps a stub.

#### A47. The Q3 trail-count trapezoid is $(N_{\min}, N_{25}, N_{75}, N_{\max}) = (100, 175, 250, 350)$ trails.
- Justification: **Data in the repo:** data/resorts_wikipedia_comparison.csv (Wikipedia contributors, n.d.) gives run counts $N_{\text{runs}}$ and skiable acres $A$ for 35 resorts. Each resort's density is $d = 1000\,N_{\text{runs}}/A$ (runs per 1,000 acres), scaled to the property as $N = 5.5\,d$ (5,500 acres; COMAP, 2017), as the plan specifies (docs/plan/1_objective.md, Section 4). Only resorts of at least 2,500 acres (25 resorts) are used, about half the property's size or more: the three smallest resorts (Whiteface 314, Stowe 485, Mont Tremblant 627 acres) pack 150 to 277 runs per 1,000 acres, which scaled to 5,500 acres would give $N_{\max} \approx 1{,}500$ runs; a small resort's density doesn't carry over to a large one. The 25 resorts give minimum, quartiles and maximum of $108$, $175$, $258$, $354$ trails, rounded to $(100, 175, 250, 350)$. **Sensitivity check (if time allows):** rerun with all resorts of at least 1,000 acres (32 resorts: $108$, $183$, $295$, $565$, rounded to $(100, 175, 300, 550)$). Details: [docs/notes/constants_research.md](../notes/constants_research.md).
- Source (if any): data/resorts_wikipedia_comparison.csv (Wikipedia, "Comparison of North American ski resorts", retrieved 2026-11-30); docs/plan/1_objective.md §4. **APA references:** COMAP (2017); Wikipedia contributors (n.d.) (full entries in [References](#references-apa-7th-edition) at the end of this file).
- Used by: docs/plan; models/resort (planned)
- Added by / date: Claude (Evan's objective-model session) 2026-12-10 as [INCOMPLETE]; completed by Claude (Evan's constants-research session) 2026-12-11; values approved by Evan 2026-12-11 (rounded at his request)
- Moved: from docs/ASSUMPTIONS.md to this document on 2026-12-12 at Evan's request (text unchanged; links adjusted). The number stays A47; ASSUMPTIONS.md keeps a stub.

#### A49. [INCOMPLETE] The scaling constants that map each quality term Q1 to Q5 to 0–1.
- Justification: **Incomplete: no value chosen yet.** Controls: makes each weight do what's intended by scaling to the range valid maps actually reach. Still open because: set from the calibration runs, which don't exist yet. Archived candidate: none. The justification is written when the value is chosen.
- Source (if any): docs/plan/1_objective.md §4, §7; task in docs/TASKS.md: Part 1 sub-task: scaling constants
- Used by: none until completed (no model code may use it); planned for models/resort
- Added by / date: Claude (Evan's objective-model session) 2026-12-10, at Evan's request
- Moved: from docs/ASSUMPTIONS.md to this document on 2026-12-12 at Evan's request (text unchanged; links adjusted). The number stays A49; ASSUMPTIONS.md keeps a stub.

#### A51. [INCOMPLETE] The weight bounds $w_{\min}$ and $w_{\max}$, whether Q1 to Q3 get a combined minimum, and the number of weightings (A36).
- Justification: **Incomplete: no value chosen yet.** Controls: which weightings are sampled, and how many optimized maps feed the medoid. Still open because: bounds and the combined minimum are for the humans (critical; suggested 0.05 to 0.40 and 0.5). The number (about 50 to 100) is set from runtime. Archived candidate: A19, A20 (methods the plan replaced). The justification is written when the value is chosen.
- Source (if any): docs/plan/1_objective.md §5, §7; task in docs/TASKS.md: For the humans: "CRITICAL: choose the weight ranges"; Part 1 sub-task: number of weightings
- Used by: none until completed (no model code may use it); planned for models/resort
- Added by / date: Claude (Evan's objective-model session) 2026-12-10, at Evan's request
- Moved: from docs/ASSUMPTIONS.md to this document on 2026-12-12 at Evan's request (text unchanged; links adjusted). The number stays A51; ASSUMPTIONS.md keeps a stub.

## 6. Checks on the quality terms

**Correlation between terms.**
- Use correlation, not covariance. Covariance depends on each term's units and scale, so its size can't be compared across pairs. Correlation runs from −1 to 1.
- Compute every quality term for two sets of maps:
  - **the final maps from the optimization** across all weightings. This set matters most, because two terms can be unrelated across random maps but tied together among good maps;
  - **random valid maps**, as a baseline.
- Report the table of correlations between every pair of terms.
- A strongly correlated pair (for example, above 0.8 in absolute value; the threshold is in Section 7) measures nearly the same thing: merge the terms or drop one.
- **Limits:** correlation only catches straight-line relationships, so two terms can be strongly linked in a curved way and still show a correlation near 0. Independence isn't strictly required: the actual problem with a correlated pair is that the shared idea gets double weight without anyone choosing that. If a correlated pair is kept, the paper must say so and explain why.
- Twistiness was dropped on the strength of the identity $g = S\cos\theta$ (Section 3). If cheap, report its correlation with terrain steepness anyway, as evidence for that argument.

**Steepness range within each color.** Report it for the final map. It isn't optimized (Section 3, Q5); this check confirms it arises on its own.

**Drop-one test.** Rerun the optimization with each quality term removed in turn. If the final map barely changes, the term isn't doing anything: remove it and say so in the paper. Correlation shows whether terms overlap; the drop-one test shows whether a term matters. Report both.

## 7. Values still to choose

Each needs a justification that meets the standard in `CLAUDE.md`, or an **unverified** label and a sensitivity check. Once a value is chosen, number it in [`docs/ASSUMPTIONS.md`](../ASSUMPTIONS.md).

- Minimum and maximum skiable grade. **Chosen 2026-12-11 (A41):** $6\,\%$ to $80\,\%$.
- Tolerance for the 20/40/40 mix. **Chosen 2026-12-12 (A42):** $\pm 5$ percentage points ($\delta = 0.05$).
- Turn-sharpness limit: the maximum change of direction and the distance it's measured over (for example, X° within 50 m). **Chosen 2026-12-11 (A43):** radius at least $w/2$, i.e. at most $2s/w$ radians within any stretch of length $s = 50$ m.
- Minimum trail length. **Chosen 2026-12-11 (A44):** $100$ m.
- Number of length bins $B$ for Q2, and the per-color count that would trigger the revert rule. **Chosen 2026-12-12 (A46):** $B = 5$; revert when a color has at least 25 main slopes.
- $N_{\min}$, $N_{25}$, $N_{75}$, $N_{\max}$ for Q3: real resorts' run counts per 1,000 skiable acres (research task), times 5,500 acres. **Chosen 2026-12-11 (A47):** $(100, 175, 250, 350)$.
- Grade window for ratings and for Q5. **Chosen 2026-12-12 (A40):** $\ell = 100$ m.
- Source (or the **unverified** label with a sensitivity check) for Q5. **Chosen 2026-12-11 (A48):** sourced (SE Group 2024).
- Scaling constants for each quality term, from the calibration runs.
- Weight ranges $w_{\min}$, $w_{\max}$ (critical task), and whether the problem terms get a combined minimum.
- Length of the bottom run-out excluded from the consistency measure (Q5). **Chosen 2026-12-12 (A45):** $R = 50$ m.
- Correlation threshold for calling two quality terms redundant (Section 6). **Chosen 2026-12-12 (A50):** $|r| \ge 0.7$.
- How weightings are sampled (uniform on the simplex within the bounds), and how many.

## 8. History

### 8.1 The team's first variable list

Pass/fail:
- Meets the Olympic standard
- Total trail length over 160 km
- Within the bounds of the property

Quality terms from the problem:
- Standard deviation from the 20 % green, 40 % blue, 40 % black distribution
- Standard deviation of trail lengths

Additional quality terms:
- Standard deviation of trail widths
- Standard deviation of trail tortuosity (how winding a trail is)
- Standard deviation of steepness
- Standard deviation of elevation drop

### 8.2 Review of the first list

These comments led to Sections 2 to 5. One correction since: steepness variety is redundant with the 20/40/40 term only **across** colors. Variety **within** a color isn't covered by Q1, which is why it's an option for Q5.

**Pass/fail conditions:**
- **Property bounds:** use the boundary traced from the provided topo map (`data/bounded_area_outline.csv`). *(Superseded 2026-12-12: the model uses `data/ranch_boundary_geopdf.csv`, A38.)* The two existing models use different outlines that overlap by only about 70 % (see `docs/TASKS.md`). Settle this first.
- **160 km:** a stated requirement.
- **Olympic standard:** the problem says the resort could *potentially* host the Olympics, so making it pass/fail is the team's interpretation, and the paper should say so. If kept, define it narrowly so it can be checked: separate black trails whose vertical drops fall in each alpine event's required range from the International Ski Federation (FIS) competition rules. The property's 4,750 ft drop should make this easy to meet.
- **Missing pass/fail conditions:**
  - **Connectivity:** every trail starts where skiers can get to it and ends at a lift bottom, the base, or another trail. Otherwise disconnected lines count as a resort. This is now handled by how maps are built ([2_optimization.md](2_optimization.md), Section 2).
  - **No overlap**, or a minimum distance between trails. Otherwise 160 km can be met with near-duplicate trails side by side.
  - **Every trail is skiable and correctly rated:** grade at least about 6 % (or skiers must pole), no cliff-steep ground, and the rating comes from the trail's steepest section, as the problem says.
  - **Beginner access** (optional): every trail can be reached from the base without skiing anything harder than it. Part IV found beginners can reach only 6 of 41 km of green in the existing design.
- **20/40/40 tolerance:** "approximately" suggests a pass/fail tolerance as well (for example, each share within 10 percentage points), with the quality term preferring closer matches.

**Quality terms from the problem:**
- **20/40/40 term:** this is a distance from the target, not a standard deviation. For example, half the sum of the absolute differences in share. Lower is better, while the variety terms are higher-is-better, so the signs need care.
- **Trail-length term:** standard deviation is the wrong measure.
  - It's largest when trails are split between very short and very long, with nothing in between. That's an odd reading of "main slopes of varying lengths."
  - It grows whenever trails get longer, even if lengths aren't more varied.
  - Dividing by the mean (coefficient of variation) fixes the second problem. A measure of how evenly lengths spread across length bins fixes both.
- **Missing: "plenty of trails."** The problem lists it, and nothing in the list covers it. Either a minimum trail count justified from the comparison resorts, or trail count as a quality term. With the no-overlap rule, it can't be gamed with duplicate trails.

**The four additional terms:** the recommendation is to drop all four.
- **Width:** width is chosen, not set by terrain, so nothing in the model limits it. An optimizer would pick extreme widths to maximize spread. The trail-design model's optimizer already showed a version of this: it made most trails 20 m wide to fit more trails in. Width also changes a trail's difficulty rating, according to the problem's note.
- **Tortuosity:** winding mostly comes from switchbacking to keep easy trails easy on steep ground. Rewarding variety in it rewards pointlessly winding trails. It's also awkward to define.
- **Steepness:** ratings come from steepness, so this mostly repeats the 20/40/40 term. Maximizing it pushes greens flatter and blacks steeper, which works against the target mix.
- **Elevation drop:** roughly length times grade, so it adds little beyond the length and mix terms.
- **Part II ranking:** none of the four can be computed for real resorts. The comparison spreadsheet gives only km by difficulty, acreage, lifts and elevations. If the objective is also used to rank the design against existing resorts, every term has to be computable for them.

**Number of terms:**
- Seven quality terms is too many. With that many, most of the result depends on how they're weighted, and the terms overlap and can't all be justified from the problem.
- Two or three quality terms keeps the weighting explainable and testable.
- Too few pass/fail conditions.

Suggested list:

| Type | Item |
|---|---|
| Pass/fail | Inside the traced boundary |
| Pass/fail | At least 160 km |
| Pass/fail | Connected to lifts and base |
| Pass/fail | No overlapping trails |
| Pass/fail | Every trail skiable and rated by its steepest section |
| Pass/fail | Mix within a tolerance of 20/40/40 |
| Pass/fail (team's call) | Olympic drop windows; beginner access |
| Quality | Closeness to 20/40/40 |
| Quality | Evenness of trail lengths |
| Quality | Number of trails |

**State this in the paper:** this objective doesn't reward vertical drop, snow, or km beyond 160. That fits the simplicity rule, but the paper should say it's a deliberate choice.

## References (APA 7th edition)

Outside sources used by the rules in Section 2.1 and the constants in Section 5.1, in APA 7th edition, alphabetical, with the rules that use each in brackets. Copied from the list in [`docs/ASSUMPTIONS.md`](../ASSUMPTIONS.md) on 2026-12-12; add new sources for these rules here.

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
