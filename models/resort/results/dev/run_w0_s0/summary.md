> **DEVELOPMENT VALUES, NOT RESULTS: this run used dev_values.py for values docs/ASSUMPTIONS.md marks [INCOMPLETE].**

# Run w0 s0

Made by `python3 -m models.resort.run --dev --weighting 0 --seed 0` (models/resort/run.py).

**Strict check: passed.**

## Setup

- Grid: 30 m cells, 41162 route nodes, 264945 downhill edges.
- Layout: `layout_dev.csv`, 7 platforms, 7 terminals.
- Platforms with no fall-line route to a terminal: none.
- Longest run for Q2 (A74): 3693 m, the fall-line route from P1 summit.
- Olympic events not served: none; courses that could not be placed: none.
- Weighting Q1 = 0.087, Q2 = 0.094, Q3 = 0.389, Q4 = 0.362, Q5 = 0.068.
- Starting map: 4259 attempted additions; annealing start temperature 0.0008418.
- Best valid map seen during annealing used: no (none was valid; the final annealing map went to repair).
- Violation after repair: 0.0000. Reroutes kept by the hill-climb: 42.

## Starting map and final map

| | starting map | final map |
|---|---|---|
| trails | 260 | 240 |
| total length (km) | 160.0 | 160.0 |
| green / blue / black share | 0.26 / 0.39 / 0.34 | 0.15 / 0.45 / 0.40 |
| beginner-usable share of green (A60) | 0.23 | 0.50 |
| main slopes | 12 | 12 |
| Q1 (scaled) | -0.292 | 0.028 |
| Q2 (scaled) | 0.552 | 0.552 |
| Q3 (scaled) | 0.900 | 1.000 |
| Q4 (scaled) | 0.750 | 0.784 |
| Q5 (scaled) | 0.457 | 0.391 |
| weighted quality | 0.6792 | 0.7537 |
| violation: km | 0.0000 | 0.0000 |
| violation: mix | 0.0205 | 0.0000 |
| violation: beginner | 0.2693 | 0.0000 |

## Strict check

| check | value |
|---|---|
| trails | 240 |
| total_km | 160.01 |
| share_green | 0.151 |
| share_blue | 0.448 |
| share_black | 0.401 |
| beginner_share | 0.501 |
| olympic_events_missing | [] |
| every_trail_reaches_a_terminal | True |
| violation_km | 0.0 |
| violation_mix | 0.0 |
| violation_beginner | 0.0 |

## Time (s)

| stage | seconds |
|---|---|
| olympic | 0.2 |
| starting map | 37.2 |
| annealing | 116.8 |
| repair | 37.5 |
| hill-climb | 13.2 |
| strict check | 2.6 |
| total | 207.5 |

## Files

- `trails.csv`: one row per trail. trail_id; kind (main: starts at a platform; branch: starts on a trail); start and end (platform, terminal or trail id); color (A29); length_m (3-D, m); plan_length_m (map view, m); drop_m; max_grade (steepest 100 m window, rise/run); in_band_share (Q5's C_i); target_grade (grade the route was drawn for); olympic (events whose course is the top of this trail).
- `trail_points.csv`: trail_id, order, x_m, y_m (local metres, east and north of the boundary's mean point), elevation_m. Each trail's points in order, top to bottom.
- `olympic.csv`: each event, its FIS vertical-drop range (A55), the platform whose fall-line route holds the course, that route's drop and the course's drop (A75).
- `trace.csv`: every 50 annealing steps: temperature, penalty weight, score, weighted quality, violation, trail count, total km, moves made and accepted in the last 50 steps.
- `map.png`: the final map on a slope-shaded relief with 100 m contours. Trails are colored by rating; Olympic course routes have a red underlay; dashed lines are lifts. The black outline is the ski area; the grey area outside it is the rest of the property.
