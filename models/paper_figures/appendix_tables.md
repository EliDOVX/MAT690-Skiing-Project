# Tables for paper Appendices C to E

Made by `python3 -m models.paper_figures.appendix_tables` from the final map's files (models/resort/results/run_w1_s0/) and the ranking results. Do not edit by hand.

## C. Main slopes

| # | From | To | Own color | Effective color | Length (m) | Drop (m) | Olympic course on it |
|---|---|---|---|---|---|---|---|
| 1 | P1 summit | base | green | green | 6,566 | 1,168 | – |
| 2 | P1 summit | T3 | black | black | 3,706 | 965 | Downhill, Super-G |
| 3 | P5 south ridge | T3 | green | green | 3,296 | 529 | – |
| 4 | P5 south ridge | T5 | green | green | 3,253 | 498 | – |
| 5 | P3 north ridge | T1 | green | green | 2,956 | 389 | – |
| 6 | P5 south ridge | T4 | green | green | 2,934 | 510 | – |
| 7 | P4 middle ridge | T3 | green | green | 2,816 | 519 | – |
| 8 | P7 south summit | T6 | black | black | 2,284 | 481 | Giant slalom |
| 9 | P3 north ridge | base | blue | blue | 2,205 | 344 | Slalom |

## C. Olympic courses

| Event | Starts at | Official drop range (m) | Course drop (m) | Course length (m) | Mean grade (%) |
|---|---|---|---|---|---|
| Downhill | P1 summit | 800 to 1100 | 950 | 3,575 | 27 |
| Super-G | P1 summit | 400 to 650 | 525 | 1,909 | 28 |
| Giant slalom | P7 south summit | 300 to 450 | 375 | 1,602 | 23 |
| Slalom | P3 north ridge | 180 to 220 | 200 | 1,113 | 18 |

## D. Ranking

| Resort | Region | Vertical drop (m) | Rank | Skiable acres | Rank | Km per lift | Rank |
|---|---|---|---|---|---|---|---|
| Whistler Blackomb | British Columbia | 1,631 | 1 | 8,171 | 1 | 7.7 | 12 |
| Big Sky Resort | Montana | 1,326 | 2 | 5,800 | 3 | 8.9 | 11 |
| Jackson Hole | Wyoming | 1,261 | 3 | 2,500 | 13 | 9.7 | 5 |
| Beaver Creek | Colorado | 1,233 | 4 | 1,832 | 15 | 9.4 | 8 |
| **Our design** | Utah | 1,212 | 5 | 2,579 | 12 | 11.5 | 4 |
| Steamboat Springs | Colorado | 1,118 | 6 | 2,956 | 10 | 9.7 | 5 |
| Breckenridge | British Columbia | 1,082 | 7 | 2,500 | 13 | 15.8 | 2 |
| Lake Louis | Alberta | 991 | 8 | 4,200 | 6 | 19.9 | 1 |
| Breckenridge | Colorado | 988 | 9 | 2,908 | 11 | 6.7 | 13 |
| Vail | Colorado | 976 | 10 | 5,289 | 4 | 9.4 | 8 |
| Park City Mountain | Utah | 949 | 11 | 7,300 | 2 | 6.6 | 14 |
| Winter Park Resort | Colorado | 933 | 12 | 3,000 | 9 | 6.5 | 15 |
| Killington | Vermont | 930 | 13 | 1,509 | 16 | 6.3 | 16 |
| Sun Peaks | British Columbia | 884 | 14 | 4,270 | 5 | 15.0 | 3 |
| Squaw Valley | California | 870 | 15 | 3,600 | 7 | 4.2 | 17 |
| Sugarloaf Mountain | Maine | 860 | 16 | 1,153 | 17 | 9.2 | 10 |
| Silver Star | British Columbia | 760 | 17 | 3,269 | 8 | 9.6 | 7 |

## Optimization progress (cut from the paper; numbers kept for reference)

- quality at the start 0.365, at the end 0.482; highest 0.482
- rule breaking at the start 0.221; first zero at step 29250; at the end 0.000
- length at the start 160.5 km, lowest 153.7 km, at the end 160.3 km
- last step where the quality changed: 29500

## E. Platforms and terminals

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

## E. Lifts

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
