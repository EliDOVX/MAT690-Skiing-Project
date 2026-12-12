# Problem Part 4: skier mix, case `planned`

Written by `models/resort/analysis/skier_mix.py`; do not edit by hand. Method: A63
([docs/plan/3_analysis.md](../../../../docs/plan/3_analysis.md)). Input trails: none (planned 20/40/40 trail area).
Areas are per 100 acres of trail (planned 20/40/40): green 20.0, blue 40.0, black 40.0.

## Answer

**Not fully.** At planning densities the trails hold **480** skiers at once with the survey mix
(50 / 35 / 15), against **600** with a typical market (20 / 60 / 20): **20 % fewer**
(units: per 100 acres of trail (planned 20/40/40)). The binding group for the survey mix is **beginner**.

Why: the trails' skier capacity by color is 37.5 / 37.5 /
25.0 % (green / blue / black), but the customers are 50 / 35 / 15 %. Green trails
hold the most skiers per acre (12 vs 6 and 4), yet they are still only
37.5 % of capacity, below the 50 % of customers who can only ski green.

What it would take to hold the survey mix at the typical market's 600 skiers:
- either 25.0 green acres instead of 20.0 (25 % more green), which
  changes the trail mix and so is outside the question;
- or 15.0 beginners per green acre instead of the planning 12: crowded, but inside
  Aspen's novice range of 12 to 25 (Table II-3).

## Capacity under each customer mix

| densities | customer_mix | limit_beginner | limit_beginner_intermediate | limit_all | max_skiers_at_once | binding | share_of_capacity_used | beginners_per_green_acre_at_max |
|---|---|---|---|---|---|---|---|---|
| planning | survey 50/35/15 | 480 | 565 | 640 | 480 | beginner | 0.75 | 12.0 |
| planning | typical market 20/60/20 | 1200 | 600 | 640 | 600 | beginner+intermediate | 0.938 | 6.0 |
| high | survey 50/35/15 | 1000 | 1294 | 1500 | 1000 | beginner | 0.667 | 25.0 |
| high | typical market 20/60/20 | 2500 | 1375 | 1500 | 1375 | beginner+intermediate | 0.917 | 13.8 |

*Columns: `limit_*` is the most skiers each group's terrain allows (step 3 of the method);
`max_skiers_at_once` the smallest of them; `binding` the group whose limit it is;
`share_of_capacity_used` = max skiers / total capacity; `beginners_per_green_acre_at_max` the
crowding on green at that number. Full table: `skier_mix_planned.csv`.*

![Skier mix](../../../../figures/resort/skier_mix_planned.png)

*Figure. Orange: survey customers by ability (docs/PROBLEM.md, Part 4). Blue: share of the trails'
skier capacity (acres x planning density, Aspen Skiing Company, 2018, Table II-3) open only at that
group's level: green for beginners, blue for intermediates, black for advanced. Made by
`models/resort/analysis/skier_mix.py`.*

## Sensitivity

- **High-end densities** (25 / 15 / 10): survey 1,000 vs typical 1,375, 27 % fewer.
  The conclusion holds.
- **Green density break-even:** beginners stop binding when green capacity reaches half of all capacity.
  With blue and black at 6 and 4, and a 20 / 40 / 40 area split, that needs
  $0.2\,d_g \ge 0.5\,(0.2\,d_g + 0.4 \cdot 6 + 0.4 \cdot 4)$, so $d_g \ge 20$
  skiers per acre on green: inside Aspen's novice range (12 to 25) but well above the planning value of
  12. So the survey mix fits only if beginner trails are run more crowded than planned.

## Limits

- One resort's densities are applied to another, and they count skiers at one moment, not per day.
- Capacity is terrain only: lifts, lodges and parking are not checked.
- A63 step 1 also asks that a beginner can ski back down on green; the effective color (A60) covers
  the way up only. Until trails.csv carries that, every effective green counts.
