# Open model constants: research and chosen values (2026-12-11)

Design note by Claude (Evan's constants-research session). The values were approved by Evan on 2026-12-11 (rounded at his request) and are recorded as A32 (source), A41, A43, A44, A47, A48, A55, A62, A65 and A66 in [docs/ASSUMPTIONS.md](../ASSUMPTIONS.md). The bibliography at the end lists every outside source, for the paper's references.


## A55. FIS vertical-drop range for each alpine event

**Fact from source [S1]** (FIS ICR Book IV, Nov 2026 edition; Olympic Winter Games / World Championships / World Cup ranges):

| Event | Men | Women | Rule |
|---|---|---|---|
| Downhill | $800$–$1100$ m (exceptionally $750$ m) | $450$–$800$ m | 701.1.1, 701.1.2 |
| Super-G | $400$–$650$ m | $400$–$600$ m | 1001.1.1, 1001.1.2 |
| Giant slalom | $300$–$450$ m | $300$–$400$ m | 901.1.1–901.1.3 (OWG minimum $300$ m) |
| Slalom | $180$–$220$ m | $140$–$220$ m | 801.1.1, 801.1.2 |
| Alpine combined | no own range: uses a homologated downhill or super-G course plus a slalom | | 1101.1, 1101.2 |

**Chosen:** a course qualifies for an event if its drop $\Delta z$ lies in the **men's** range. Every women's minimum is no higher than the men's, so a women's race can start lower on the same route (the women's downhill maximum is $800$ m). Combined needs no separate course. Slalom extra (fact, 802.1.1): Olympic slalom slopes are about $33$–$45\%$, steeper than about $52\%$ only in very short parts.

*Note:* in the extracted PDF text the women's headings came out as unreadable glyphs; they are identified by rule order (x.1.1 men, x.1.2 women). Worth a glance at the PDF by a human.

## A41. Minimum and maximum skiable grade

**Facts:** SE Group's terrain table [S2, p. 16] gives beginner terrain $8$–$12\%$ and expert terrain "over $55\%$ (maximum of $80\%$)". The problem says greens are $6$–$25\%$. In the repo's 7-resort master-plan data (385 runs, roads removed) the 99th percentile of a run's maximum grade is $79\%$ and the largest is $92\%$; the 1st percentile of average grade is $6.8\%$.

**Chosen:** $g_{\min} = 6\%$ (the problem's own lower green edge), $g_{\max} = 80\%$ ([S2], matching the 99th percentile of real runs).
**Sensitivity (if time allows):** $g_{\min} = 8\%$ ([S2]'s beginner floor); $g_{\max} = 70\%$ (the "extreme terrain" threshold in [S3, p. 17]).

## A48. Source for the trail-consistency term Q5

**Fact:** [S2, p. 7]: "Each run must have a relatively consistent grade corresponding with the identified ability level." [S3, p. 13] says a run's ability level depends on its *sustained* gradient, so short steep pitches don't change the rating, but a sustained steeper pitch can.
**Chosen:** cite [S2] as the design principle Q5 measures; Q5 is then **sourced**, not unverified. The share-in-band formula is still our own measure of it.

## A47. Trail-count range for Q3

**No new research needed:** data/resorts_wikipedia_comparison.csv already has run counts and skiable acres for 35 resorts [S7]. Density $d = 1000\,N_{\text{runs}}/A_{\text{acres}}$; target $N = 5.5\,d$ (5,500 acres).

Problem found: three small eastern resorts (Whiteface 314 ac, Stowe 485 ac, Tremblant 627 ac) have densities of $150$–$277$ runs per 1,000 acres, which would give $N_{\max} \approx 1{,}524$ runs. Small resorts pack runs more densely, so their density doesn't scale up to 5,500 acres.

| Resorts used | $n$ | $N_{\min}$ | $N_{25}$ | $N_{75}$ | $N_{\max}$ |
|---|---|---|---|---|---|
| All | 35 | 108 | 185 | 350 | 1,524 |
| $\ge 1{,}000$ acres | 32 | 108 | 183 | 295 | 565 |
| $\ge 2{,}500$ acres | 25 | 108 | 175 | 258 | 354 |
| **Chosen (rounded from the $\ge 2{,}500$ row)** | | **100** | **175** | **250** | **350** |

**Chosen:** resorts of at least 2,500 acres (within about a factor of 2 of the property's 5,500 acres), rounded to $(N_{\min}, N_{25}, N_{75}, N_{\max}) = (100, 175, 250, 350)$. **Sensitivity (if time allows):** the $\ge 1{,}000$-acre row, rounded to $(100, 175, 300, 550)$.

## A44. Minimum trail length

**Fact (repo data, from the master plans [S4]):** of 385 real runs, $5\%$ are shorter than $94$ m, $10\%$ shorter than $125$ m, $25\%$ shorter than $250$ m; median $381$ m.
**Chosen:** $L_{\min} = 100$ m (rounded; $6\%$ of real runs are shorter). Q3's targets come from resorts' full run counts, which include short runs, so a low cut-off keeps our count comparable; $125$ m still rules out $50$ m connectors. **Sensitivity (if time allows):** $L_{\min} = 250$ m (25th percentile). Constraint to keep: $L_{\min}$ must exceed the Q5 run-out $R$ (A45).

## A43. Turn-sharpness limit

No ski-area source gives a turning limit for downhill runs (Nordic guidance [S8] uses an inside radius of $20$–$30$ ft, far looser). **Chosen, by derivation:** a corridor of width $w$ whose center line turns with radius $r < w/2$ folds its inner edge over itself, so
$$r_{\min} = \tfrac{w}{2}.$$
An arc of length $s$ at radius $r$ turns by $s/r$ radians, so the limit is
$$\Delta\theta_{\max}(s) = \frac{2s}{w}\ \text{rad within any stretch of length } s.$$
With $s = 50$ m and $w = w_{\text{sec}} = 45$ m: $\Delta\theta_{\max} \approx 2.2$ rad, about $130^\circ$, so a full switchback ($180^\circ$) takes at least about $70$ m of trail. Main slopes use $w_{\text{main}}$. **Sensitivity (if time allows):** $r_{\min} = w$.

## A65 / A66. Corridor widths $w_{\text{main}}$, $w_{\text{sec}}$

Repo data (385 runs, [S4]): width quartiles $31$ / $45$ / $71$ m. Runs at least median length: $34$ / $46$ / $77$ m; shorter runs: $27$ / $43$ / $62$ m.
**Chosen:** $w_{\text{main}} = 70$ m (about the upper quartile: $75\%$ of real run widths fit inside), $w_{\text{sec}} = 45$ m (about the median: $51\%$ fit). **Sensitivity (if time allows):** $45$ / $30$ m (more trails fit, less room for builders).
More width data: [S5] (Big White, Table 4-1) lists width and skill class per proposed run and could be added to strengthen pooled $r_s \approx +0.25$. Not done yet.

## A32 (unverified part). Trails under lifts

**Fact (repo data, [S4]):** four of the seven master plans list runs named for the lift line they follow: Aspen "Lift 1A Liftline" (4 segments), Wolf Creek "D Boyce Lift Line" and "Gyro (Alberta Lift Line)", Eldora "Liftline" and "Challenge Liftline", Mount Sunapee "Liftline". These are official run inventories, so runs under lifts are normal practice.
**Chosen:** cite those tables and drop the "unverified" label from A32's lift part.

## A62. Conventional-wisdom checks and sources

| Check | Measured number | Expected result | Source |
|---|---|---|---|
| Ridges | share of trail length on ridge cells | low | Windward ridge crests lose snow, lee slopes hold about twice the windward depth [S6] |
| Aspect | share of trail length facing N to E | above the ranch's own share of N–E ground | [S3, p. 18] (N/NE "ideal" for snow retention); [S2, p. 13]; [S5, p. 4-9] |
| Pods | trail length per platform area; gaps | trails cluster around lifts | [S2, p. 7] (runs around each lift form its "pod") |
| Beginner terrain | mean distance and elevation above base, by color | greens nearest the base | [S5, p. 4-3]: "provide beginner terrain near the primary staging areas" |
| Fall line | mean $\cos\theta = g/S$ by color | blacks closest to the fall line | [S2, p. 7]: minimize "non-fall-line alignments" (supports, not proves, the color ordering) |
| Size | km per 1,000 acres | inside 24 to 103 | [S7] (already in repo) |
| Difficulty vs terrain | ground steepness by color | ordered green < blue < black | follows from the rating rule; report but don't count as an independent test |

Ridge cell definition (proposal): a cell higher than both neighbours along at least one of the 4 grid axes (a standard local-maximum test on the DEM); to be fixed before results exist.

## Bibliography

Check before the paper: the FIS numbers [S1] and the Big White quotes [S5] were read from the PDF text directly. The page numbers and wording for [S2] and [S3] came through a web-page reading tool, so a human should confirm them against the PDFs.


- [S1] International Ski and Snowboard Federation (FIS). *The International Ski and Snowboard Competition Rules (ICR), Book IV: Joint Regulations for Alpine Skiing.* Oberhofen, Switzerland, November 2026 edition. Arts. 701.1, 801.1, 802.1.1, 901.1, 1001.1, 1101. https://assets.fis-ski.com/f/252177/x/aaa441df78/icr-17-11-2026.pdf (listed at https://www.fis-ski.com/alpine-skiing/documents)
- [S2] SE Group. *Giants Ridge Mountain Operations Assessment.* Prepared for Giants Ridge / Minnesota IRRRB, October 2024. pp. 7, 13, 16. https://mn.gov/irrrb/assets/2024%20Giants%20Ridge%20Mountain%20Operations%20Assessment%20FINAL_tcm1047-767841.pdf
- [S3] Arapahoe Basin Ski Area. *Arapahoe Basin Ski Area Master Development Plan* (SE Group), USDA Forest Service, White River National Forest, 2025. pp. 13, 15, 17, 18. https://www.fs.usda.gov/media/255839
- [S4] The seven master plans already cited in data/README.md (Aspen Mountain 2018, Loveland 2013, Wolf Creek 2012, Eldora 2011, Mount Sunapee 2020–2025, Arctic Valley 2023, Tahoe Donner 2018), via data/trail_widths_7_resorts.csv.
- [S5] Brent Harley and Associates. *Big White Ski Resort Master Plan (Draft), Section 4: Ski Resort Master Plan.* Province of British Columbia, Mountain Resorts Branch. pp. 4-3, 4-9, Table 4-1. https://www2.gov.bc.ca/assets/gov/farming-natural-resources-and-industry/natural-resource-use/all-seasons-resorts/big-white-project-review/big_white_ski_resort_master_plan_draft_section_4.pdf
- [S6] Föhn, P. M. B., and Meister, R. (1983). Distribution of snow drifts on ridge slopes: measurements and theoretical approximations. *Annals of Glaciology* 4, 52–57. https://doi.org/10.3189/S0260305500005231
- [S7] Wikipedia, "Comparison of North American ski resorts" (retrieved 2026-11-30), as data/resorts_wikipedia_comparison.csv.
- [S8] NYS DEC / Adirondack Park Agency. *Management Guidance: Cross Country Ski Trail Design, Construction and Maintenance on Forest Preserve Lands in the Adirondack Park* (draft), October 2018, p. 7. https://apa.ny.gov/meeting/2018/12/StateLand/SkiTrailDraftGuidance.pdf (only as a contrast for A43)
