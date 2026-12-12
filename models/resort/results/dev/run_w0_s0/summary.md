> **DEVELOPMENT VALUES, NOT RESULTS: this run used dev_values.py for values docs/ASSUMPTIONS.md marks [INCOMPLETE].**

# Run w0 s0

Made by `python3 -m models.resort.run --dev --weighting 0 --seed 0` (models/resort/run.py).

**Strict check: FAILED.**

## Setup

- Grid: 30 m cells, 26834 route nodes, 170855 downhill edges.
- Layout: `layout_dev.csv`, 4 platforms, 3 terminals.
- Platforms with no fall-line route to a terminal: none.
- Longest run for Q2 (A74): 3693 m, the fall-line route from P1 summit.
- Olympic events not served: none; courses that could not be placed: none.
- 6 lifts. Lifts with no route back down from top to bottom (a layout problem): [('base', 'P2 beginner'), ('T1', 'P4 middle ridge')].
- Weighting Q1 = 0.087, Q2 = 0.094, Q3 = 0.389, Q4 = 0.362, Q5 = 0.068.
- Starting map: 3972 attempted additions; annealing start temperature 0.0008292.
- Best valid map seen during annealing used: no (none was valid; the final annealing map went to repair).
- Violation after repair: 0.2874. Reroutes kept by the hill-climb: 0.

## Starting map and final map

| | starting map | final map |
|---|---|---|
| trails | 380 | 307 |
| total length (km) | 160.1 | 121.7 |
| effective green / blue / black share (A60) | 0.13 / 0.12 / 0.75 | 0.25 / 0.30 / 0.45 |
| own-color shares (A29, reported only) | 0.32 / 0.34 / 0.34 | 0.37 / 0.38 / 0.25 |
| trails no route from the base reaches | 0 | 0 |
| main slopes | 6 | 6 |
| Q1 (scaled) | -6.018 | -0.966 |
| Q2 (scaled) | 0.628 | 0.628 |
| Q3 (scaled) | 0.000 | 0.430 |
| Q4 (scaled) | 0.593 | 0.842 |
| Q5 (scaled) | 0.581 | 0.613 |
| weighted quality | -0.2093 | 0.4892 |
| violation: km | 0.0000 | 0.2391 |
| violation: mix | 0.5518 | 0.0483 |

Lift returns: before the starting map, each lift without a way back down gets one main slope from its platform to its own bottom terminal, which can be rerouted but not removed.

## Strict check

| check | value |
|---|---|
| trails | 307 |
| total_km | 121.74 |
| share_green | 0.25 |
| share_blue | 0.302 |
| share_black | 0.448 |
| own_share_green | 0.371 |
| trails_not_reachable_from_base | 0 |
| lifts_without_way_back_down | ['T1 to P4 middle ridge'] |
| olympic_events_missing | [] |
| every_trail_reaches_a_terminal | True |
| violation_km | 0.2391 |
| violation_mix | 0.0483 |

Problems found:

- penalized conditions not met: km, mix
- a lift has no way back down to its bottom

## Time (s)

| stage | seconds |
|---|---|
| olympic | 0.3 |
| starting map | 24.3 |
| annealing | 110.9 |
| repair | 58.1 |
| hill-climb | 0.0 |
| strict check | 2.9 |
| total | 196.5 |

## Files

- `trails.csv`: one row per trail. trail_id; kind (main: starts at a platform; branch: starts on a trail); start and end (platform, terminal or trail id); color (own color, A29); effective_color (A60: the harder of the own color and the hardest color on the easiest way there from the base); access_level (0 lifts only, 1 green, 2 blue, 3 black, 4 not reachable); length_m (3-D, m); plan_length_m (map view, m); drop_m; max_grade (steepest 100 m window, rise/run); in_band_share (Q5's C_i); target_grade (grade the route was drawn for); olympic (events whose course is the top of this trail); lift_return (1 if this trail is a lift's guaranteed way back down to its bottom).
- `trail_points.csv`: trail_id, order, x_m, y_m (local metres, east and north of the boundary's mean point), elevation_m. Each trail's points in order, top to bottom.
- `olympic.csv`: each event, its FIS vertical-drop range (A55), the platform whose fall-line route holds the course, that route's drop and the course's drop (A75).
- `trace.csv`: every 50 annealing steps: temperature, penalty weight, score, weighted quality, violation, trail count, total km, moves made and accepted in the last 50 steps.
- `map.png`: the final map on a slope-shaded relief with 100 m contours. Trails are colored by rating; Olympic course routes have a red underlay; dashed lines are lifts. The black outline is the ski area; the grey area outside it is the rest of the property.
