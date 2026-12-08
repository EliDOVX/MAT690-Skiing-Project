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
| `trails.csv` | One line per trail of the winning design. `trail_id`; `rating` (green / blue / black); `length_m`: 3-D length by numerical integration; `plan_length_m`: map-view length; `drop_m`: vertical drop; `top_elev_m`; `width_m`: chosen width (20, 40 or 60); `groomed`: yes / no; `max_grade`: steepest 50 m mean grade (rise/run); `difficulty`: score $D$; `target_grade`: the grade the tracer aimed for, or "fall line"; `n_pixels`. |
| `designs.csv` | One line per optimised design (one per sampled weighting). `design`; `w_n_trails` ... `w_fail_oly`: the weights it was optimised for; `start_score`, `opt_score`: weighted score of the best random starting design and of the optimised design (0 to 1, lower is better); `n_trails`; `total_km`; `len_std_km`; `share_green`, `share_blue`, `share_black` (share of length); `split_mse`; `meets_160km`, `olympic_ok` (1 = yes); `win_share`: share of weight samples it won; `win_share_hard`: the same with the two binaries as hard constraints. |
| `RESULTS.md` | Summary tables and figures. |
| `sensitivity.csv`, `SENSITIVITY.md` | Written by `sensitivity.py`: the robust design when A26, A27 or A28 is changed. Columns: `case`, `assumption`, `win_share`, `n_trails`, `total_km`, `share_green`, `share_blue`, `share_black`, `meets_160km`, `olympic_ok`, `n_width_20`, `n_width_40`, `n_width_60`, `n_groomed`. |
