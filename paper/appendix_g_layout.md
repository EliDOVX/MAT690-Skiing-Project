## Appendix G. Layout: platforms, terminals and lifts

This appendix lists the hand-placed layout used in every run (Section 5.2): where each platform and terminal is, and each lift's size. Positions are in meters east ($x$) and north ($y$) of the reference point near the middle of the property (Section 1.2). Elevations are from the elevation grid.

**Table G.1: Platforms and terminals**

| Name | Type | East x (m) | North y (m) | Elevation (m) |
|---|---|---|---|---|
| P1 summit | platform | -2,700 | 1,200 | 2,796 |
| P2 beginner | platform | 0 | 2,940 | 1,811 |
| P3 north ridge | platform | -300 | 2,200 | 1,970 |
| P4 middle ridge | platform | -1,200 | 300 | 2,350 |
| P5 south ridge | platform | -1,000 | -800 | 2,360 |
| P6 far-south ridge | platform | -1,320 | -3,120 | 2,524 |
| P7 south summit | platform | -1,300 | -4,000 | 2,527 |
| P8 green ridge | platform | -690 | 1,410 | 2,073 |
| base | terminal (base) | -200 | 4,300 | 1,629 |
| T1 | terminal (lift bottom) | 1,500 | 4,400 | 1,584 |
| T2 | terminal (lift bottom) | 1,500 | 1,550 | 1,699 |
| T3 | terminal (lift bottom) | 700 | 1,000 | 1,831 |
| T4 | terminal (lift bottom) | 800 | -200 | 1,850 |
| T5 | terminal (lift bottom) | 1,300 | -1,750 | 1,863 |
| T6 | terminal (lift bottom) | 800 | -3,750 | 2,039 |

**Table G.2: The 14 lifts**

| Bottom | Top | Horizontal length (m) | Vertical rise (m) | Length along the cable line (m) |
|---|---|---|---|---|
| base | P1 summit | 3,982 | 1,168 | 4,150 |
| base | P2 beginner | 1,375 | 183 | 1,387 |
| base | P3 north ridge | 2,102 | 341 | 2,130 |
| base | P8 green ridge | 2,931 | 445 | 2,965 |
| T1 | P3 north ridge | 2,843 | 386 | 2,869 |
| T1 | P4 middle ridge | 4,909 | 767 | 4,969 |
| T2 | P4 middle ridge | 2,975 | 652 | 3,046 |
| T3 | P4 middle ridge | 2,025 | 519 | 2,090 |
| T3 | P5 south ridge | 2,476 | 529 | 2,532 |
| T4 | P5 south ridge | 1,897 | 509 | 1,965 |
| T5 | P5 south ridge | 2,488 | 497 | 2,538 |
| T5 | P6 far-south ridge | 2,957 | 661 | 3,030 |
| T6 | P6 far-south ridge | 2,212 | 484 | 2,264 |
| T6 | P7 south summit | 2,115 | 488 | 2,170 |


- Each lift is a straight line from its bottom to its top (Section 5.2). Length along the cable line is $\sqrt{d^2 + \Delta z^2}$, from the horizontal length $d$ and the vertical rise $\Delta z$.
- The base has four lifts, more than any lift bottom.
- Four lifts are transfer lifts, with no trail from their top back down to their own bottom: base to P8, T1 to P4, T2 to P4 and T5 to P6 (Section 5.2).

Made from `models/resort/layout.csv` and the elevation grid by `models/paper_figures/appendix_tables.py`.

**Table G.3: Variables in Appendix G**

| Variable | Meaning | Unit |
|---|---|---|
| $x$, $y$ | Position east and north of the reference point | m |
| $d$ | Horizontal length of a lift | m |
| $\Delta z$ | Vertical rise of a lift | m |
