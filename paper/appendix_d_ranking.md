## Appendix D. Full ranking table

This appendix gives the full table and chart behind Table 6.2: the 16 North American resorts in the problem's spreadsheet (COMAP, 2017) and our design, ranked in each of the three categories (Section 6.3). Rank 1 is the highest value. Resorts with equal values share a rank.

![Ranking of the design in three categories](../figures/resort/rank_final_w1.png)

**Figure D.1: The design against the 16 resorts.** One panel per category; each bar is a resort, and our design is in red. Made from the problem's spreadsheet (COMAP, 2017) and the final map. Made with code written by Claude (Anthropic, 2026).

**Table D.1: The 17 resorts in the three ranking categories, sorted by vertical drop**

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

- Names are spelled as in the spreadsheet ("Whistler Blackomb", "Lake Louis").
- "Breckenridge, British Columbia" matches no resort we could find under that name (Section 6.4).
- Vertical drop: peak minus base elevation for the resorts; highest minus lowest trail point for our design. Skiable acres: the spreadsheet's figure for the resorts; land within $\omega/2 = 44.5$ m of a trail for our design (Section 6.3). Km per lift: total trail length divided by the number of lifts.

**Table D.2: Variables in Appendix D**

| Variable | Meaning | Unit |
|---|---|---|
| $\omega$ | Width of the strip of skiable land counted around each trail (89) | m |
