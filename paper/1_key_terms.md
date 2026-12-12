## 1. Key terms

This section defines the words and basic calculations used in the rest of the paper, as our model uses them. Variables are listed in Table 1.1 at the end of the section.

### 1.1 How the model represents a resort

1. **Map:** one complete design: every trail and lift, drawn on the property.
2. **Trail:** a center line made of guide points joined by straight segments, plus a **corridor** of fixed width $w$ centered on it. Main slopes have $w = 70$ m and branch trails have $w = 45$ m. The corridor is a margin, not the trail's width: builders choose the actual width inside it, and the model never uses width to rate difficulty (Assumption 2).
3. **Main slope:** a trail from a platform to the base or a lift bottom. **Branch trail:** a trail that leaves another trail partway down and ends lower down.
4. **Lift:** a straight line from the base or a lift bottom up to a platform.
5. **Base:** where skiers arrive. **Platform:** where a lift drops skiers off. **Lift bottom:** where skiers get on a lift.
6. **Color:** a trail's difficulty rating, set by its steepest 100 m stretch (Section 1.2, item 5), using the problem's grade bands (COMAP, 2017):
    - green (beginner): $6\%$ to $25\%$
    - blue (intermediate): $25\%$ to $40\%$
    - black (difficult): $40\%$ and over
7. **Mix:** each color's share of total trail *length*. The target is $20\%$ green, $40\%$ blue and $40\%$ black (COMAP, 2017).
8. **Pass/fail rule:** a condition every map must meet, such as staying inside the property. **Quality score:** a number from 0 to 1 that ranks the maps that pass every rule. **Weight:** how much each part of the quality score counts.

### 1.2 Basic calculations

1. **Elevation at any point.** Heights come from the U.S. Geological Survey's 10 m elevation grid (Section 3). A trail point rarely falls exactly on a grid point, so we take a weighted average of the four surrounding grid heights, with closer points counting more (bilinear interpolation):
   $$z = (1-u)(1-v)\,z_{00} + u(1-v)\,z_{10} + (1-u)\,v\,z_{01} + u\,v\,z_{11}$$

2. **Horizontal distance** between two points, from their latitude and longitude:
   $$\Delta x = R\cos\bar\varphi\,\Delta\lambda, \qquad \Delta y = R\,\Delta\varphi, \qquad d = \sqrt{\Delta x^2 + \Delta y^2}$$
   - The factor $\cos\bar\varphi$ is there because lines of longitude get closer together away from the equator.

3. **Elevation drop** between two points: $\Delta z = z_1 - z_2$. The **vertical drop** of a trail or course is its top elevation minus its bottom elevation.

4. **Trail length,** measured along the ground: split the trail into short pieces and add their lengths:
   $$L = \sum_n \sqrt{d_n^2 + \Delta z_n^2}$$

5. **Grade** (steepness), as a percent:
   $$g = \frac{\Delta z}{d} \times 100\%$$
   - A trail's color uses its **steepest 100 m stretch**, so a short steep pitch doesn't change its rating.

**Table 1.1: Variables in Section 1**

| Variable | Meaning | Unit |
|---|---|---|
| $w$ | Corridor width of a trail | m |
| $z$ | Elevation (height above sea level) | m |
| $z_{00}, z_{10}, z_{01}, z_{11}$ | Heights of the four grid points around a point | m |
| $z_1, z_2$ | Elevations of the two points | m |
| $u, v$ | How far a point sits across its grid cell, east–west and north–south (0 to 1) | none |
| $\varphi, \lambda$ | Latitude and longitude | radians |
| $\bar\varphi$ | Average latitude of the two points | radians |
| $\Delta\varphi, \Delta\lambda$ | Difference in latitude and in longitude between the two points | radians |
| $R$ | Radius of the Earth, $6{,}371{,}000$ | m |
| $\Delta x, \Delta y$ | East–west and north–south distance between two points | m |
| $d$ | Horizontal distance between two points | m |
| $\Delta z$ | Elevation drop between two points | m |
| $L$ | Trail length along the ground | m |
| $n$ | Number of a short piece of a trail | none |
| $d_n, \Delta z_n$ | Horizontal distance and elevation drop of piece $n$ | m |
| $g$ | Grade | % |
