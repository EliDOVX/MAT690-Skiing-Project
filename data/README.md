# Derived data

Each file in this folder is derived from a provided file or a public source. The sections below give the source and describe the columns.

## ski_slope_comparison.csv

- **Source:** `SkiSlopeComparison.xlsx` (problem attachment, sheet "Problem Data"), exported unchanged on 2026-12-07. The spreadsheet itself cites Wikipedia's *Comparison of North American ski resorts* and skiresort.info.
- **Rows:** the 16 North American resorts in the spreadsheet's "Partial List" table, followed by the 3 resorts in its "Winter Olympic Venues (2018, 2014)" table.
- **Names are copied exactly, typos included:** "Lake Louis" (Lake Louise), "Whistler Blackomb" (Whistler Blackcomb), "YongPong Alpine" (Yongpyong). The spreadsheet lists two resorts named "Breckenridge": one in Colorado and one in British Columbia. The British Columbia row doesn't match any resort we know of by that name, so check it before relying on it.
- **Check:** for every row, `green_km + blue_km + black_km` equals `slopes_total_km`.

| Column | Meaning | Units |
|---|---|---|
| `group` | `north_america` or `olympic_venue_2014_2018` (which table in the spreadsheet the row came from) | |
| `name` | Resort name as written in the spreadsheet | |
| `region` | State or province (for Olympic venues, the host city) | |
| `country` | Country | |
| `peak_elev_m` | Peak (top) elevation | m |
| `base_elev_m` | Base elevation | m |
| `skiable_acres` | Skiable area (blank for the Olympic venues) | acres |
| `slopes_total_km` | Total length of marked slopes | km |
| `green_km` | Length rated beginner (green circle) | km |
| `blue_km` | Length rated intermediate (blue square) | km |
| `black_km` | Length rated difficult (black diamond) | km |
| `lifts` | Number of lifts | count |
