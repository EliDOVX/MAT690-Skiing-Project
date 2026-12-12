## Appendix A. Seven master plans: trail width and difficulty

This appendix describes the seven ski area master plans we use, and the evidence for Assumption 2: width does not decide how hard a trail is. The same data sets the corridor widths and the minimum trail length (Section 4.2, rules 4 and 9).

**Data.** Seven resorts list every trail's length $L$ and area $\text{Area}$ in their master plans (Anchorage Ski Club, 2023; Aspen Skiing Company, 2018; Ecosign Resort Planners, 2018; Eldora Mountain Resort, 2011; Loveland Ski Area, 2013; Mount Sunapee Resort, 2020; Wolf Creek Ski Area, 2012). A trail's average width $w$, in meters, is

$$w = \frac{\text{Area}}{L}.$$

Roads and cat-tracks (narrower than 15 m) are left out, which leaves 380 runs.

**Method.** At each resort we rank the runs by width and by difficulty rating, then compare the two rankings with the Spearman rank correlation $r_s$. It runs from $-1$ to $+1$:

- $r_s = +1$: harder runs are always wider.
- $r_s = 0$: no link between width and difficulty.
- $r_s = -1$: harder runs are always narrower.

**Results.**

**Table A.1: Width and difficulty at seven resorts**

| Resort | Runs | $r_s$ (width vs. rating) | Median width |
|---|---|---|---|
| Tahoe Donner (CA) | 23 | $+0.83$ | 27 m |
| Wolf Creek (CO) | 84 | $+0.55$ | 46 m |
| Arctic Valley (AK) | 14 | $+0.53$ | 85 m |
| Loveland (CO) | 87 | $+0.36$ | 61 m |
| Mount Sunapee (NH) | 50 | $+0.01$ | 34 m |
| Eldora (CO) | 42 | $-0.01$ | 29 m |
| Aspen Mountain (CO) | 80 | $-0.11$ | 51 m |
| All seven | 380 | $+0.25$ | 45 m |

![Width vs. difficulty at seven resorts](../figures/trail_width/width_vs_rating_7_resorts.png)

**Figure A.1: Width vs. difficulty at seven resorts.** Each dot is one resort's $r_s$ from Table A.1, with its $95\%$ interval: the range that, given the number of runs, very likely contains the true value. Intervals that cross $0$ show no clear link. The dashed line is the value for all seven resorts together, $+0.25$. Made from the master plans' trail tables (data/trail_widths_7_resorts.csv).

Across all seven resorts, half of the runs are between 31 m and 71 m wide, and $6\%$ are shorter than 100 m.

**What it shows.** No resort rates narrower runs as harder. The only negative value (Aspen, $-0.11$) is too small to tell apart from zero. Where there is a link, harder runs are *wider*, because expert terrain is often open bowls and faces. So width does not make a trail harder, and we rate trails by steepness alone.

**Trails under lifts.** Four of the seven plans list official runs named for the lift line they follow: "Lift 1A Liftline" at Aspen Mountain, "D Boyce Lift Line" at Wolf Creek, "Liftline" and "Challenge Liftline" at Eldora, and "Liftline" at Mount Sunapee (Aspen Skiing Company, 2018; Eldora Mountain Resort, 2011; Mount Sunapee Resort, 2020; Wolf Creek Ski Area, 2012). This supports letting trails pass under lifts (Section 5.2).

**Table A.2: Variables in Appendix A**

| Variable | Meaning | Unit |
|---|---|---|
| $L$ | Length of a trail | m |
| $\text{Area}$ | Area of a trail | m² |
| $w$ | Average width of a trail | m |
| $r_s$ | Spearman rank correlation of width with difficulty rating ($-1$ to $+1$) | none |
