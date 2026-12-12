> **DEVELOPMENT VALUES, NOT RESULTS: this run used dev_values.py for values docs/ASSUMPTIONS.md marks [INCOMPLETE].**

# Run w0 s0

Made by `python3 -m models.resort.run --dev --weighting 0 --seed 0` (models/resort/run.py).

**Strict check: FAILED.**

## Setup

- Grid: 30 m cells, 34839 route nodes, 221979 downhill edges.
- Layout: `layout_dev.csv`, 6 platforms, 6 terminals.
- Platforms with no fall-line route to a terminal: none.
- Longest run for Q2 (A74): 3693 m, the fall-line route from P1 summit.
- Olympic events not served: none; courses that could not be placed: none.
- 11 lifts. Lifts with no route back down from top to bottom (transfer lifts): [('base', 'P2 beginner'), ('base', 'P6 green ridge'), ('T1', 'P4 middle ridge'), ('T2', 'P4 middle ridge'), ('T3', 'P5 south ridge')].
- Weighting Q1 = 0.087, Q2 = 0.094, Q3 = 0.389, Q4 = 0.362, Q5 = 0.068.
- Starting map: 27838 attempted additions; annealing start temperature 0.002047.
- Best valid map seen during annealing used: no (none was valid; the final annealing map went to repair).
- Violation after repair: 0.0330. Reroutes kept by the hill-climb: 0.

## Starting map and final map

| | starting map | final map |
|---|---|---|
| trails | 168 | 176 |
| total length (km) | 160.3 | 159.8 |
| effective green / blue / black share (A60) | 0.18 / 0.27 / 0.55 | 0.18 / 0.34 / 0.48 |
| own-color shares (A29, reported only) | 0.30 / 0.27 / 0.43 | 0.33 / 0.34 / 0.33 |
| trails no route from the base reaches | 0 | 0 |
| main slopes | 11 | 11 |
| Q1 (scaled) | -1.994 | -0.526 |
| Q2 (scaled) | 0.644 | 0.644 |
| Q3 (scaled) | 0.907 | 1.000 |
| Q4 (scaled) | 0.713 | 0.731 |
| Q5 (scaled) | 0.478 | 0.522 |
| weighted quality | 0.5307 | 0.7040 |
| violation: km | 0.0000 | 0.0010 |
| violation: mix | 0.1783 | 0.0319 |

Lift returns: before the starting map, each lift without a way back down gets one trail from its platform to its own bottom terminal (directly or by joining a trail that leads there) where the terrain allows one; it can be rerouted but not removed. Lifts with none are transfer lifts.

## Strict check

| check | value |
|---|---|
| trails | 176 |
| total_km | 159.84 |
| share_green | 0.179 |
| share_blue | 0.344 |
| share_black | 0.476 |
| own_share_green | 0.334 |
| trails_not_reachable_from_base | 0 |
| transfer_lifts_no_way_back_down | ['base to P2 beginner', 'base to P6 green ridge', 'T1 to P4 middle ridge', 'T2 to P4 middle ridge', 'T3 to P5 south ridge'] |
| olympic_events_missing | [] |
| every_trail_reaches_a_terminal | True |
| violation_km | 0.001 |
| violation_mix | 0.0319 |

Problems found:

- penalized conditions not met: km, mix

## Time (s)

| stage | seconds |
|---|---|
| olympic | 0.3 |
| starting map | 162.7 |
| annealing | 124.1 |
| repair | 26.0 |
| hill-climb | 0.0 |
| strict check | 1.8 |
| total | 314.9 |

## Files

- `trails.csv`: one row per trail. trail_id; kind (main: starts at a platform; branch: starts on a trail); start and end (platform, terminal or trail id); color (own color, A29); effective_color (A60 with Section 8 item 14: the hardest of the own color, the hardest color on the easiest way there from the base, and the hardest color on the easiest way from its start back down to a terminal); access_level (0 lifts only, 1 green, 2 blue, 3 black, 4 not reachable); exit_level (the way back down: 1 green, 2 blue, 3 black); length_m (3-D, m); plan_length_m (map view, m); drop_m; max_grade (steepest 100 m window, rise/run); in_band_share (Q5's C_i); target_grade (grade the route was drawn for); olympic (events whose course is the top of this trail); lift_return (1 if this trail is a lift's guaranteed way back down to its bottom).
- `trail_points.csv`: trail_id, order, x_m, y_m (local metres, east and north of the boundary's mean point), elevation_m. Each trail's points in order, top to bottom.
- `olympic.csv`: each event, its FIS vertical-drop range (A55), the platform whose fall-line route holds the course, that route's drop and the course's drop (A75).
- `trace.csv`: every 50 annealing steps: temperature, penalty weight, score, weighted quality, violation, trail count, total km, moves made and accepted in the last 50 steps.
- `map.png`: the final map on a slope-shaded relief with 100 m contours. Trails are colored by rating; Olympic course routes have a red underlay; dashed lines are lifts. The black outline is the ski area; the grey area outside it is the rest of the property.
