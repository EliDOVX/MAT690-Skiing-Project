> **DEVELOPMENT VALUES, NOT RESULTS: this run used dev_values.py for values docs/ASSUMPTIONS.md marks [INCOMPLETE].**

# Run w0 s0

Made by `python3 -m models.resort.run --dev --weighting 0 --seed 0` (models/resort/run.py).

**Strict check: passed.**

## Setup

- Grid: 30 m cells, 41162 route nodes, 264945 downhill edges.
- Layout: `layout_dev.csv`, 8 platforms, 7 terminals.
- Platforms with no fall-line route to a terminal: none.
- Longest run for Q2 (A74): 3693 m, the fall-line route from P1 summit.
- Olympic events not served: none; courses that could not be placed: none.
- 14 lifts. Lifts with no route back down from top to bottom (transfer lifts): [('base', 'P2 beginner'), ('base', 'P8 green ridge'), ('T1', 'P4 middle ridge'), ('T2', 'P4 middle ridge'), ('T3', 'P5 south ridge'), ('T5', 'P6 far-south ridge')].
- Weighting Q1 = 0.087, Q2 = 0.094, Q3 = 0.389, Q4 = 0.362, Q5 = 0.068.
- Starting map: 14561 attempted additions; annealing start temperature 0.008439.
- Best valid map seen during annealing used: yes.
- Violation after repair: 0.0000. Reroutes kept by the hill-climb: 29.

## Starting map and final map

| | starting map | final map |
|---|---|---|
| trails | 149 | 149 |
| total length (km) | 160.3 | 160.5 |
| effective green / blue / black share (A60) | 0.18 / 0.42 / 0.40 | 0.18 / 0.42 / 0.40 |
| own-color shares (A29, reported only) | 0.26 / 0.42 / 0.32 | 0.28 / 0.42 / 0.30 |
| trails no route from the base reaches | 0 | 0 |
| main slopes | 11 | 11 |
| Q1 (scaled) | 0.576 | 0.571 |
| Q2 (scaled) | 0.644 | 0.644 |
| Q3 (scaled) | 0.653 | 0.653 |
| Q4 (scaled) | 0.773 | 0.772 |
| Q5 (scaled) | 0.458 | 0.485 |
| weighted quality | 0.6757 | 0.6770 |
| violation: km | 0.0000 | 0.0000 |
| violation: mix | 0.0000 | 0.0000 |

Lift returns: before the starting map, each lift without a way back down gets one trail from its platform to its own bottom terminal (directly or by joining a trail that leads there) where the terrain allows one; it can be rerouted but not removed. Lifts with none are transfer lifts.

## Strict check

| check | value |
|---|---|
| trails | 149 |
| total_km | 160.5 |
| share_green | 0.179 |
| share_blue | 0.421 |
| share_black | 0.401 |
| own_share_green | 0.281 |
| trails_not_reachable_from_base | 0 |
| transfer_lifts_no_way_back_down | ['base to P2 beginner', 'base to P8 green ridge', 'T1 to P4 middle ridge', 'T2 to P4 middle ridge', 'T3 to P5 south ridge', 'T5 to P6 far-south ridge'] |
| olympic_events_missing | [] |
| every_trail_reaches_a_terminal | True |
| violation_km | 0.0 |
| violation_mix | 0.0 |

## Time (s)

| stage | seconds |
|---|---|
| olympic | 0.4 |
| starting map | 315.7 |
| annealing | 278.9 |
| repair | 0.0 |
| hill-climb | 1.4 |
| strict check | 1.8 |
| total | 598.2 |

## Files

- `trails.csv`: one row per trail. trail_id; kind (main: starts at a platform; branch: starts on a trail); start and end (platform, terminal or trail id); color (own color, A29); effective_color (A60 with Section 8 item 14: the hardest of the own color, the hardest color on the easiest way there from the base, and the hardest color on the easiest way from its start back down to a terminal); access_level (0 lifts only, 1 green, 2 blue, 3 black, 4 not reachable); exit_level (the way back down: 1 green, 2 blue, 3 black); length_m (3-D, m); plan_length_m (map view, m); drop_m; max_grade (steepest 100 m window, rise/run); in_band_share (Q5's C_i); target_grade (grade the route was drawn for); olympic (events whose course is the top of this trail); lift_return (1 if this trail is a lift's guaranteed way back down to its bottom).
- `trail_points.csv`: trail_id, order, x_m, y_m (local metres, east and north of the boundary's mean point), elevation_m. Each trail's points in order, top to bottom.
- `olympic.csv`: each event, its FIS vertical-drop range (A55), the platform whose fall-line route holds the course, that route's drop and the course's drop (A75).
- `trace.csv`: every 50 annealing steps: temperature, penalty weight, score, weighted quality, violation, trail count, total km, moves made and accepted in the last 50 steps.
- `map.png`: the final map on a slope-shaded relief with 100 m contours. Trails are colored by rating; Olympic course routes have a red underlay; dashed lines are lifts. The black outline is the ski area; the grey area outside it is the rest of the property.
