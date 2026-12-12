# Phase 1 hand-off: the resort layout for the trail optimizer (phase 2)

Made by `models/layout/layout.py` (see [../README.md](../README.md)). Phase 2 takes these as fixed input. Coordinates are WGS 84 / NAD83 latitude and longitude in degrees (the same within the data's accuracy, A69); elevations are metres (NAVD88) from the A37 grid at the point's cell.

## base.csv

One row: the base point (the centre of the base patch, A71).

| Column | Meaning | Units |
|---|---|---|
| `lat`, `lon` | base point | degrees |
| `elev_m` | elevation | m |
| `x_m`, `y_m` | metres east and north of the A37 grid's south-west cell | m |
| `base_area_acres` | gentle base patch inside the valid area; a way down that ends anywhere in it reaches the base | acres |

## lifts.csv

One row per lift. Lift tops are phase 2's platforms; lift bottoms and the base are its end points (docs/plan/2_optimization.md, Section 2).

| Column | Meaning | Units |
|---|---|---|
| `lift` | name: G = green, B = blue, K = black, numbered in the order chosen | |
| `level` | the level the lift is meant for (A72) | |
| `bottom_lat`, `bottom_lon`, `bottom_elev_m` | bottom terminal | degrees, m |
| `top_lat`, `top_lon`, `top_elev_m` | top terminal | degrees, m |
| `horizontal_length_m`, `rise_m`, `slope_length_m` | lift length on the map, rise, and length along the line | m |
| `bottom_at` | `base_area` if the bottom is in the base patch | |
| `bottom_dist_to_base_m` | straight-line distance from the bottom to the base point | m |
| `new_acres_served` | terrain of the lift's color it added when chosen (greedy step) | acres |

Several lifts may share a top or a bottom.

## lift_graph.csv

The lift graph (docs/notes/lift_placement.md, Section 6). Nodes are `base` and `<lift>_bottom`, `<lift>_top`.

| Column | Meaning |
|---|---|
| `from`, `to` | node names |
| `kind` | `lift` (bottom to top) or `ski_link` (a way down exists from a lift top to a lift bottom or the base; A74) |
| `easiest_level` | for a ski link, the easiest level with a way down: green, blue or black |

A ski link says phase 2 *can* connect the two points; it is not a trail.

## valid_area_outline.csv

The area trails may use: the development area for D = 800 m (A70, A71), a copy of `models/development_area/results/valid_area_outline.csv`. Columns `ring`, `vertex`, `lon`, `lat`; each ring is one closed outline (the largest is the outer edge, smaller ones are holes such as the outparcel).
