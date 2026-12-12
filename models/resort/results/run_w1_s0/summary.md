# Final map: Run w1 s0

> **FINAL MAP.** This map is the design: the medoid of the 20 valid maps ([../summary.md](../summary.md)). Its analysis (skier mix, ranking, conventional-wisdom checks) is in [../../analysis/report/final_map_analysis.md](../../analysis/report/final_map_analysis.md).

Made by `python3 -m models.resort.run --weighting 1 --seed 0` (models/resort/run.py; `--all` makes the same run for every weighting).

**Strict check: passed.**

## Setup

- Grid: 30 m cells, 41162 route nodes, 264945 downhill edges.
- Layout: `layout.csv`, 8 platforms, 7 terminals.
- Platforms with no fall-line route to a terminal: none.
- Longest run for Q2 (A82): 3706 m, the fall-line route from P1 summit.
- Olympic events not served: none; courses that could not be placed: none.
- 14 lifts. Lifts for which no lift-return trail could be drawn before the starting map (the final map's transfer lifts are in the checks table below): [('base', 'P2 beginner'), ('base', 'P8 green ridge'), ('T1', 'P4 middle ridge'), ('T2', 'P4 middle ridge'), ('T5', 'P6 far-south ridge')].
- Weighting Q1 = 0.054, Q2 = 0.316, Q3 = 0.139, Q4 = 0.221, Q5 = 0.271.
- Starting map (shared by every weighting): 5770 attempted additions, built in 16 s; annealing start temperature 0.001933.
- Best valid map seen during annealing used: yes.
- Violation after repair: 0.0000. Reroutes kept by the hill-climb: 1.

## Starting map and final map

| | starting map | final map |
|---|---|---|
| trails | 126 | 122 |
| total length (km) | 160.5 | 160.3 |
| effective green / blue / black share (A60) | 0.31 / 0.47 / 0.21 | 0.25 / 0.40 / 0.35 |
| own-color shares (A29, reported only) | 0.34 / 0.47 / 0.18 | 0.31 / 0.45 / 0.24 |
| trails no route from the base reaches | 0 | 0 |
| main slopes | 9 | 9 |
| Q1 (scaled) | -2.711 | 0.003 |
| Q2 (scaled) | 0.600 | 0.600 |
| Q3 (scaled) | 0.347 | 0.293 |
| Q4 (scaled) | 0.586 | 0.538 |
| Q5 (scaled) | 0.540 | 0.494 |
| weighted quality | 0.3652 | 0.4825 |
| violation: km | 0.0000 | 0.0000 |
| violation: mix | 0.2211 | 0.0000 |

Lift returns: before the starting map, each lift without a way back down gets one trail from its platform to its own bottom terminal (directly or by joining a trail that leads there) where the terrain allows one; it can be rerouted but not removed. Lifts with none are transfer lifts.

## Strict check

| check | value |
|---|---|
| trails | 122 |
| total_km | 160.27 |
| share_green | 0.25 |
| share_blue | 0.4 |
| share_black | 0.35 |
| own_share_green | 0.307 |
| trails_not_reachable_from_base | 0 |
| transfer_lifts_no_way_back_down | ['base to P8 green ridge', 'T1 to P4 middle ridge', 'T2 to P4 middle ridge', 'T5 to P6 far-south ridge'] |
| olympic_events_missing | [] |
| every_trail_reaches_a_terminal | True |
| violation_km | 0.0 |
| violation_mix | 0.0 |

## Time (s)

| stage | seconds |
|---|---|
| annealing | 101.5 |
| repair | 0.0 |
| hill-climb | 0.4 |
| strict check | 1.4 |
| total | 103.3 |

## Files

- `trails.csv`: one row per trail. trail_id; kind (main: starts at a platform; branch: starts on a trail); start and end (platform, terminal or trail id); color (own color, A29); effective_color (A60 with Section 8 item 14: the hardest of the own color, the hardest color on the easiest way there from the base, and the hardest color on the easiest way from its start back down to a terminal); access_level (0 lifts only, 1 green, 2 blue, 3 black, 4 not reachable); exit_level (the way back down: 1 green, 2 blue, 3 black); length_m (3-D, m); plan_length_m (map view, m); drop_m; max_grade (steepest 100 m window, rise/run); in_band_share (Q5's C_i); target_grade (grade the route was drawn for); olympic (events whose course is the top of this trail); lift_return (1 if this trail is a lift's guaranteed way back down to its bottom).
- `trail_points.csv`: trail_id, order, x_m, y_m (local metres, east and north of the boundary's mean point), elevation_m. Each trail's points in order, top to bottom.
- `olympic.csv`: each event, its FIS vertical-drop range (A55), the platform whose fall-line route holds the course, that route's drop and the course's drop (A83).
- `trace.csv`: every 50 annealing steps: temperature, penalty weight, score, weighted quality, violation, trail count, total km, moves made and accepted in the last 50 steps.
- `map.png`: the final map on a slope-shaded relief with 100 m contours. Trails are colored by rating; Olympic course routes have a red underlay; dashed lines are lifts. The black outline is the ski area; the grey area outside it is the rest of the property.
