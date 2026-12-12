## 1. Key terms

This section defines the words and basic calculations the rest of the paper uses. Variables are listed in Table 1.1.

### 1.1 How the model represents a resort

1. **Map:** one complete design: every trail and lift, drawn on the property.
2. **Trail:** a path of points on a square grid with 30 m spacing, where each step goes downhill to one of the 16 nearest grid points, plus a **corridor** of fixed width $w$ centered on the path. A trail that starts at a platform has $w = 70$ m and a trail that starts on another trail has $w = 45$ m. The corridor is a margin, not the trail's width: builders choose the actual width inside it, and the model never uses width to rate difficulty (Assumption 2).
3. **Main slope:** a trail from a platform to the base or a lift bottom. **Branch trail:** a trail that starts on another trail partway down. A trail ends at the base, at a lift bottom, or where it joins another trail.
4. **Lift:** a straight line from the base or a lift bottom up to a platform.
5. **Base:** where skiers arrive. **Platform:** where a lift drops skiers off. **Lift bottom:** where skiers get on a lift. **Terminal:** the base or a lift bottom, where a trail can end.
6. **Color:** a trail's difficulty rating, set by its steepest 100 m stretch (Section 1.2, item 5), using the problem's grade bands (COMAP, 2017): green (beginner) $6\%$ to $25\%$, blue (intermediate) $25\%$ to $40\%$, black (difficult) $40\%$ and over.
7. **Mix:** each color's share of total trail *length*. The target is $20\%$ green, $40\%$ blue and $40\%$ black (COMAP, 2017).
8. **Pass/fail rule:** a condition every map must meet, such as staying inside the property. **Quality score:** a number from 0 to 1 that ranks the maps that pass every rule. **Weight:** how much each part of the quality score counts.

### 1.2 Basic calculations

1. **Elevation at any point** comes from the U.S. Geological Survey's elevation grid (Section 3), resampled to the model's 30 m grid. A point between grid points gets a weighted average of the four grid heights around it, with closer points counting more (bilinear interpolation). These and all later calculations are done by the model's Python code, written by Claude (Anthropic, 2026).

2. **Horizontal distance** between two points: every point is placed in meters east ($x$) and north ($y$) of a reference point near the middle of the property, from its latitude and longitude, and
   $$d = \sqrt{\Delta x^2 + \Delta y^2}$$
   Treating the ground as flat this way is accurate to well under $0.1\%$ over a property about 6 km by 17 km.

3. **Elevation drop** between two points: $\Delta z = z_1 - z_2$. The **vertical drop** of a trail or course is its top elevation minus its bottom elevation.

4. **Trail length,** measured along the ground: split the trail into short pieces and add their lengths:
   $$L = \sum_n \sqrt{d_n^2 + \Delta z_n^2}$$

5. **Grade** (steepness), as a percent:
   $$g = \frac{\Delta z}{d} \times 100\%$$
   - A trail's color uses its **steepest 100 m stretch**, so a short steep pitch doesn't change its rating (Arapahoe Basin Ski Area, 2025).

**Table 1.1: Variables in Section 1**

| Variable | Meaning | Unit |
|---|--------|--|
| $w$ | Corridor width of a trail (70 or 45) | m |
| $z_1, z_2$ | Elevations of the two points | m |
| $x, y$ | Position east and north of the reference point | m |
| $\Delta x, \Delta y$ | East–west and north–south distance between two points | m |
| $d$ | Horizontal distance between two points | m |
| $\Delta z$ | Elevation drop between two points | m |
| $L$ | Trail length along the ground | m |
| $n$ | Number of a short piece of a trail | none |
| $d_n, \Delta z_n$ | Horizontal distance and elevation drop of piece $n$ | m |
| $g$ | Grade | % |
