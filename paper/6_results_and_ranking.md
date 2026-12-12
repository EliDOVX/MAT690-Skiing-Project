## 6. Results and ranking (Problem Part 2)

This section describes the final map, ranks it against North American resorts (Problem Part 2), and checks it against how real ski areas are laid out. Variables are listed in Table 6.4.

### 6.1 The final map

![The final map](../figures/resort/final_map.png)

**Figure 6.1: The final map.** Trails in their own colors; dashed lines are lifts, from terminals (squares) up to platforms (triangles). Olympic courses are marked in red (downhill), pink (super-G), purple (giant slalom) and light blue (slalom), from a start triangle to a finish dot labeled with the vertical drop. Grey areas are not used (Section 5.2). Made by our model: the weighting-1 run, the medoid of the 20 final maps.

**Table 6.1: The final map in numbers**

| Measure | Final map | Requirement |
|---|-----|----|
| Total trail length | 160.3 km | at least 160 km (rule 2) |
| Trails | 122 | — |
| Lifts | 14 | — |
| Mix by effective color (green / blue / black) | $25\%$ / $40\%$ / $35\%$ | $20\%$ / $40\%$ / $40\%$, within 5 percentage points (rule 7) |
| Main slopes | 9, from 2,205 m to 6,566 m long (Appendix D) | of varying lengths (Problem Part 1) |
| Olympic courses (vertical drop) | downhill 950 m, super-G 525 m, giant slalom 375 m, slalom 200 m | inside each event's range (rule 8, Table 4.2) |
| Trails a skier can reach from the base | all 122 | all (rule 3) |

- **Problem Part 1 is met:** main slopes of different lengths, 122 trails, more than 160 km, and a mix within 5 percentage points of 20/40/40.
- **The mix is at the edge of what is allowed.** At $25\%$ green and $35\%$ black, the map is 5 percentage points from the target in both colors, so its mix term $Q_1$ is $0$. Most of the other 19 maps are closer (Appendix C, Table C.1); the medoid was chosen because it is the most typical map, not because it has the best mix.
- **Olympic courses** (Figure 6.1): the downhill and super-G run east from the summit platform, the highest point of the resort, along the same black main slope; the giant slalom runs east from the south summit platform; the slalom runs north from the north ridge platform toward the base.

### 6.2 How much the result depends on the weighting

- **All 20 weightings gave a valid map** (Appendix C, Table C.1), with 160 to 195 km of trail, 107 to 163 trails, $20\%$ to $25\%$ green, $40\%$ blue and $35\%$ to $40\%$ black.
- **The maps are similar.** The similarity of two maps (Section 5.9) ranges from $0.48$ to $0.87$, and the medoid's average similarity to the other 19 is $0.70$. They agree on the main trails down from each platform and differ on the trails between them (Appendix C, Figure C.1).

### 6.3 How we rank the design

The problem's spreadsheet lists 16 North American resorts (COMAP, 2017). We rank the design against them in three categories that can be computed both for the resorts, from the spreadsheet, and for our design, from the map, and that depend on the design (the 160 km and the color mix do not, since the design is built to meet them).

**The three categories:**

1. **Vertical drop** (m). For a resort, its peak elevation minus its base elevation. For our design, the highest point on any trail minus the lowest. A larger vertical drop gives longer runs from top to bottom.
2. **Skiable area** (acres). For a resort, the spreadsheet's figure. For our design, the land within $\omega/2$ of any trail's center line, with overlaps counted once.
    - The strip width $\omega = 89$ m comes from the resorts themselves. Dividing each resort's skiable area by its trail length gives the width of strip each kilometer of trail stands for:
      $$\omega_{\text{resort}} = \frac{\text{skiable acres} \times 4{,}046.86\ \text{m}^2\text{/acre}}{\text{trail length (km)} \times 1{,}000\ \text{m/km}}$$
      The median over the 16 resorts is 89 m, and the middle half lies between 72 m and 119 m. So our trails are counted the way the resorts' skiable area relates to their trails.
3. **Terrain per lift** (km of trail per lift): how much skiing each lift opens.

Higher is better in every category. **We give a rank in each category and do not combine them into one overall rank.** The three measure different things, and any overall rank would depend on how we weighted them.

### 6.4 Ranking result

**Table 6.2: Rank of the design among 17 (16 resorts and our design; full table and chart in Appendix E)**

| Category | Our design | Rank | Median of the 16 resorts | Range of the 16 resorts |
|---|---|---|---|---|
| Vertical drop | 1,212 m | **5** | 982 m | 760 to 1,631 m |
| Skiable area | 2,579 acres | **12** | 3,135 acres | 1,153 to 8,171 acres |
| Terrain per lift | 11.5 km | **4** | 9.3 km | 4.2 to 19.9 km |

**What the ranks say:**

- **Strong in vertical drop (5th).** Only Whistler Blackcomb, Big Sky, Jackson Hole and Beaver Creek have more.
- **Efficient in lifts (4th),** because each platform feeds many trails that branch off long main slopes.
- **On the small side in skiable area (12th),** although it is 6th of 17 in trail length: the trails run close together on the ranch's main block (Section 5.2), 9,455 of the property's 12,998 acres, with 16.1 skiable acres per km of trail against a median of 22.1 for the resorts. Close trails let fewer lifts serve them, but leave less room per skier (Section 7).

**How stable the ranks are:** across the 20 final maps, vertical drop is 5th and terrain per lift 4th on all 20; skiable area is 9th to 12th. With the 25th or 75th percentile strip width instead of the median, skiable area is 2,353 or 2,970 acres, 14th or 10th, so it is the least certain category.

**Limits of the ranking:**

- Resort vertical drops are advertised peak-to-base figures, which a single run may not use in full.
- More terrain per lift can mean longer lift lines; the spreadsheet does not give lift capacity.
- Snow, lodging, access and reputation are left out.
- One spreadsheet row, "Breckenridge, British Columbia", matches no resort we could find. We kept it; removing it would move our design from 4th to 3rd in terrain per lift and change nothing else.

### 6.5 Comparison with Olympic venues

The spreadsheet also lists three alpine venues of recent Winter Olympics (COMAP, 2017). Our vertical drop of 1,212 m is more than both PyeongChang 2018 venues, Yongpyong (738 m) and Jeongseon (952 m), and less than Rosa Khutor, Sochi 2014 (1,380 m). Our downhill course drops 950 m, inside the men's range of 800 to 1,100 m, and all four alpine events fit on the map (Table 6.1; course details in Appendix D).

### 6.6 The map against conventional wisdom

A model can meet its own rules and still produce a map that no ski area designer would draw. So we compared the final map with six facts about how real ski areas are laid out, fixed before the final map existed; the model was not changed after seeing the results. Shares are measured along the trails, by effective color (Section 4.3).

**Table 6.3: Conventional-wisdom checks on the final map**

| # | Check | Expected | Final map | Met? | Maps meeting it (of 20) |
|-|--|------|------|-|--|
| 1 | Ridges | Few trails on ridge crests, which lose snow to wind (Föhn & Meister, 1983) | $12.4\%$ of trail length on ridge cells, against $14.9\%$ of the property's cells | yes | 20 |
| 2 | Slope direction (not counted) | More trail facing north to east than the property has (SE Group, 2024) | $52.6\%$, against $48.4\%$ | yes | 20 |
| 3 | Pods | Trails clustered around lifts (SE Group, 2024) | Trail density falls away from the lifts; no trail is more than 1 km from a lift | yes | 20 |
| 4 | Beginner terrain | Green trails nearest the base (Brent Harley and Associates, n.d.) | Average distance from the base: green 3.6 km, blue 3.2 km, black 3.6 km | **no** | 6 |
| 5 | Fall line | Black trails closest to straight downhill (SE Group, 2024) | Average $\cos\theta$: green $0.60$, blue $0.64$, black $0.60$ | **no** | 0 |
| 6 | Size | 24 to 103 km of trail per 1,000 skiable acres, the comparison resorts' range (Wikipedia contributors, n.d.) | 29.1, using the problem's 5,500 acres of potential ski slopes | yes | 20 |

- **Definitions.** A ridge cell is a grid point higher than both of its neighbors along at least one grid direction. $\cos\theta = g/S$ is the trail's grade divided by the ground's steepness (Section 3.1); it is $1$ for a trail pointing straight downhill.
- **Check 2 is not counted:** the ranch gives the trails essentially one natural direction, so it describes the property, not a choice the model made.
- **Three of the five counted checks are met** on all 20 maps, although the model was not told any of these facts (check 3 is partly built in by how trails connect).

![Checks 3 to 5 on the final map](../figures/resort/conventional_checks.png)

**Figure 6.2: Checks 3 to 5 on the final map.** Left: km of trail per km² of the ski area, by distance from the nearest lift. Middle: km of trail of each color by distance from the base. Right: how each color's length is spread over $\cos\theta$ ($1$ = straight downhill). Made from the final map's trail points and the 30 m elevation grid.

**The two failures are limitations of the model:**

- **Green trails are not near the base.** No quality term rewards this, and the spread term $Q_4$ pulls trails of every color toward the far platforms. A real resort would add a learning area beside the base, outside the 160 km of designed trails.
- **Black trails are not the closest to straight downhill.** A black trail's color comes from its steepest 100 m stretch, so between steep pitches it can cross the slope at a blue grade; the effective color also counts some easier trails as black; and the drawing cost (Section 5.3) does not prefer pointing downhill.

**Table 6.4: Variables in Section 6**

| Variable | Meaning | Unit |
|---|--------|--|
| $\omega$ | Width of the strip of skiable land counted around each trail (89) | m |
| $\omega_{\text{resort}}$ | The same width, computed for one resort from its skiable area and trail length | m |
| $g$ | Grade of a piece of trail | % |
| $S$ | Steepness of the ground at that piece | % |
| $\theta$ | Angle between the trail and the straight-downhill direction | degrees |
