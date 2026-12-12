## 8. Strengths, weaknesses and conclusion

### 8.1 Strengths

**Table 8.1: Strengths**

| Strength | Why it matters | Where |
|---|---|---|
| Rules and score are separate | A map that breaks a rule, such as having less than 160 km of trails, is rejected however high its score. | Section 4.1 |
| Every value is justified | Each rule and constant has a cited source or a stated reason, and the two values that rest on judgment are labeled as such. | Sections 4, 8.2 |
| The final map does not depend on one weighting | The medoid is chosen using the maps from all weightings. | Section 5.8 |
| The model is simple | It has 10 rules and 5 quality terms, and no term rewards size without limit, so the optimization cannot improve the score just by adding trails. | Section 4 |
| Beginner terrain is counted honestly | The effective color counts a green trail as harder when beginners cannot reach it or get back down from it. | Section 4.3 |
| The results can be reproduced | The model uses one fixed source for the ground and one for the boundary. | Section 3 |

### 8.2 Weaknesses and possible improvements

**Table 8.2: Weaknesses**

| Weakness | Why it matters | Possible improvement |
|---|---|---|
| Trail width is not modeled | The model gives each trail a corridor, not a width. The real width depends on trees, rocks and small terrain features that our data does not show. | Builders choose each width inside its corridor using land-cover maps, aerial laser surveys (lidar) and site visits (see below). |
| Snow is assumed the same everywhere (Assumption 3) | North- and east-facing slopes hold snow better than south-facing ones (Arapahoe Basin Ski Area, 2025; SE Group, 2024). | Prefer trails by slope direction and elevation. |
| Terrain roughness is not modeled | Moguls, rocks and small drops affect difficulty but do not show on 10 m bare-earth data. | Use finer elevation data, such as lidar, along each chosen trail. |
| Lifts are placed by hand | A different layout could allow a better map. | Include lift placement in the optimization, or compare several layouts. |
| Costs are not included | Construction, lift capacity and base facilities such as parking and roads limit a real resort. | Add a cost estimate as a rule or a quality term. |
| Two values rest on judgment | The 50 m zone around lift bottoms is unverified (Section 4.2, rule 4), and the weight bounds are a chosen range (Section 4.5). | Find a source for the zone size; rerun with other values of both. |
| Simulated annealing gives no guarantee | It may not find the best possible map (Section 5.6). | Run more starting maps per weighting and compare their scores. |
| The ranking uses different measures than the design | Three quality terms ($Q_2$, $Q_4$, $Q_5$) cannot be measured for real resorts, so the ranking compares other quantities (Section 6). | Find data on real resorts' trail lengths and layouts. |

**How builders could choose trail widths.** Our map fixes where each trail goes and reserves a corridor around it: 70 m for main slopes and 45 m for branch trails. Inside the corridor, the builders choose the actual width from information our model does not have:

- **Forest cover:** about three quarters of the ranch is covered by trees or scrub, while the ground above about 8,000 ft is mostly open (Zanaga et al., 2022). Open ground can take wider runs; forest must be cleared.
- **Finer terrain detail:** lidar surveys show rocks, gullies and small cliffs that a 10 m grid misses.
- **Skier traffic:** wider runs where many skiers merge, such as near lift bottoms.

*[Results-based strengths and weaknesses from Sections 6 and 7, such as how stable the ranking is and how many runs failed the strict check.]*

### 8.3 Conclusion

*[A short answer to Problem Parts 1, 2 and 4, after Sections 6 and 7 are written.]*
