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

- **Forest cover:** about three quarters of the ranch is covered by trees, while just over half of the ground above 8,000 ft is open (Zanaga et al., 2022; see Appendix B, Figure B.3). Open ground can take wider runs; forest must be cleared.
- **Finer terrain detail:** lidar surveys show rocks, gullies and small cliffs that a 30 m grid misses.
- **Skier traffic:** wider runs where many skiers merge, such as near lift bottoms.

*[Results-based strengths and weaknesses from Sections 6 and 7, such as how stable the ranking is and how many runs failed the strict check.]*

### 8.3 Conclusion

*[A short answer to Problem Parts 1, 2 and 4, after Sections 6 and 7 are written.]*
