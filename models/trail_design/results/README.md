# Results files (written by `run.py`)

Pixels are points of the model's 15 m grid, 1,631 rows by 1,286 columns.
Row 0 is the north edge and column 0 the west edge (image convention). A
pixel's position is

lat = 40.95 + (1630 − row) × 15 / 111,195 and
lon = −111.93 + col × 15 / 83,844

(111,195 and 83,844 are metres per degree of latitude and of longitude at
the box centre, 41.06 N).

| File | Columns |
|---|---|
| `bounded_area_rows.csv` | **Output 1.** `row`; `col_start`, `col_end`: an inclusive run of cells inside the bounded area on that row. A row can have several runs. |
| `trail_pixels.csv` | **Output 2.** `trail_id`; `order`: position along the trail, 0 = top; `row`, `col`: the pixel. |
| `trails.csv` | One line per trail of the winning design. `trail_id`; `rating` (green / blue / black); `length_m`: 3-D length by numerical integration; `plan_length_m`: map-view length; `drop_m`: vertical drop; `top_elev_m`; `max_grade`: steepest 50 m mean grade (rise/run); `difficulty`: score $D$; `target_grade`: the grade the tracer aimed for, or "fall line"; `n_pixels`. |
| `designs.csv` | One line per candidate design. `design`; `n_trails`; `total_km`; `len_std_km`; `share_green`, `share_blue`, `share_black` (share of length); `split_mse`; `meets_160km`, `olympic_ok` (1 = yes); `win_share`: share of weight samples it won; `win_share_hard`: the same with the two binaries as hard constraints. |
| `RESULTS.md` | Summary tables and figures. |
