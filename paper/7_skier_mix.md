## 7. Skier mix (Teacher extension)

**The question.** A market survey says that $50\%$ of the resort's customers will be beginners, $35\%$ intermediates and $15\%$ advanced skiers. Without changing the trail mix, can the resort accommodate them?

**Short answer: yes, but green trails are the limit.** The trails hold up to 10,703 of the survey's customers at once, $75\%$ of their total capacity, because green trails hold the most skiers per acre, not because the trail mix matches the survey. Variables are listed in Table 7.3 at the end of the section.

### 7.1 Method

We measure how many of the survey's customers the final map's trails, unchanged, can hold **at one time**, and how much of the trails' room that uses.

1. **Who skis what** (Assumption 4). Beginners ski green only. Intermediates ski green and blue. Advanced skiers ski any trail.
2. **Trail area of each color.** Each trail's length times its corridor width (70 m or 45 m; Section 1.1), grouped by effective color (Section 4.3). On the final map this gives 599 acres of green, 755 of blue and 661 of black, 2,015 acres in total.
3. **Skiers per acre** $\rho_k$, from the planning densities in the Aspen Mountain master plan (Aspen Skiing Company, 2018): green 12 to 25, blue 6 to 15, black 4 to 10. We use the low end (12, 6, 4) and the high end as a check.
4. **Capacity of each color:** its area times its density,
   $$\text{cap}_k = \text{acres}_k \times \rho_k$$
   On the final map: green 7,191 skiers, blue 4,531 and black 2,644. So green holds $50\%$ of the total capacity, although it is only $30\%$ of the area.
5. **Time on each color.** A skier who comes for a black run also skis from the platform to it and from its end down to a terminal, often on easier trails. Taking one run as the way from the platform, the trail and the way down, with time proportional to length, and averaging over all trails of each color gives $\tau_{\gamma k}$, the share of its time that group $\gamma$ spends on color $k$ (Table 7.1).
6. **Most skiers at once.** With $\phi_\gamma$ the share of customers in group $\gamma$, the share of skiers on color $k$ at any moment is $\sum_\gamma \phi_\gamma\,\tau_{\gamma k}$. Each color can hold no more than its capacity, so the most skiers the trails can hold is
   $$\text{skiers}_{\max} = \min_k \frac{\text{cap}_k}{\sum_\gamma \phi_\gamma\,\tau_{\gamma k}}$$
   The color that gives the smallest value is the one that fills up first.
7. **Share of capacity used:** $\text{skiers}_{\max}$ divided by the total capacity, $\sum_k \text{cap}_k$. The resort accommodates the survey's customers if every group has trails it can ski and the trails hold most of their capacity before one color fills.

**Table 7.1: Share of skiing time on each color, measured on the final map** Computed with code written by Claude (Anthropic, 2026).

| Group | Trails averaged | Green | Blue | Black |
|---|---|---|---|---|
| Beginner | — | $100\%$ | $0\%$ | $0\%$ |
| Intermediate | 44 blue trails | $37.6\%$ | $62.4\%$ | $0\%$ |
| Advanced | 61 black trails | $26.8\%$ | $30.6\%$ | $42.6\%$ |

Most black trails are short branches off long green and blue main slopes, so advanced skiers spend less than half their time on black.

### 7.2 Result

**Table 7.2: Most of the survey's customers the trails can hold at one time**

| Skiers per acre | Most skiers at once | Total capacity | Share of capacity used | Fills up first |
|---|---|---|---|---|
| Low end (used) | **10,703** | 14,366 | **$75\%$** | green |
| High end (check) | 22,299 | 32,919 | $68\%$ | green |

- **Our answer:** the resort can accommodate the survey's customers. Every group has trails it can ski, and the trails hold three quarters of their capacity before the green trails fill.

### 7.3 What the result means

![Skiable area against skiers, survey mix](../figures/resort/area_vs_skiers_final_w1.png)

**Figure 7.1: Trail area and skiers by color, with the survey's customers.** Grey: each color's share of the 2,015 acres of trail. Hatched: customers by ability, as if each skied only their own color. Orange: the share of skiers actually on each color, counting the time intermediate and advanced skiers spend on easier trails. Low-end densities. Made from the final map and Table 7.1 with code written by Claude (Anthropic, 2026).

- **The trail mix does not match the survey,** and the mismatch is larger on the hill. The trails are $25\%$ green, $40\%$ blue and $35\%$ black by length, the customers $50\%$, $35\%$ and $15\%$. Because intermediate and advanced skiers also ski the green main slopes, $67\%$ of the skiers on the hill are on green, which is only $30\%$ of the trail area, and $6\%$ on black, which is $33\%$.
- **At the most skiers the trails can hold** (10,703), green is full at 12 skiers per acre, blue holds 3.7 per acre (density 6) and black only 1.0 per acre (density 4). About three quarters of the black terrain's room is unused.
- **Why it still works.** Green holds three times as many skiers per acre as black, so it has half of the capacity although it has under a third of the area.

**What the resort could do.** Without changing the trail mix, the resort could add a learning area beside the base, outside the 160 km of designed trails (which would also fix the beginner-terrain failure in Section 6.5), and keep the green share at the top of its allowed range ($25\%$, as on the final map).

**Limits:** time is taken as proportional to length (if skiers cover easier trails faster, less of their time is on green, which helps the survey's customers); the densities come from one resort's plan; and lift capacity, lodges and parking are not checked.

**Table 7.3: Variables in Section 7**

| Variable | Meaning | Unit |
|---|--------|--|
| $k$ | Color: green, blue or black | none |
| $\gamma$ | Ability group: beginner, intermediate or advanced | none |
| $\text{acres}_k$ | Trail area of color $k$ | acres |
| $\rho_k$ | Skiers per acre that color $k$ holds at one time | skiers/acre |
| $\text{cap}_k$ | Skiers that color $k$ holds at one time | skiers |
| $\phi_\gamma$ | Share of customers in group $\gamma$ | none |
| $\tau_{\gamma k}$ | Share of group $\gamma$'s skiing time spent on color $k$ | none |
| $\text{skiers}_{\max}$ | Most skiers the trails can hold at one time | skiers |
