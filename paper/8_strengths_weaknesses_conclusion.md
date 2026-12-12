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
