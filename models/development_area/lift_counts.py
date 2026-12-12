"""How many lifts? Benchmarks from the provided resort comparison (data/ski_slope_comparison.csv).

Run from the repo root:  python models/development_area/lift_counts.py
For the 16 North American resorts: km of trail per lift and skiable acres per lift (25th, 50th,
75th percentiles), and the lift counts those ratios imply for given trail lengths and acreage.
Writes models/development_area/results/lift_count_benchmarks.csv.
"""
import csv
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parents[2]
r = pd.read_csv(REPO / "data" / "ski_slope_comparison.csv")
r = r[r["group"] == "north_america"]
km_per_lift = r["slopes_total_km"] / r["lifts"]
ac_per_lift = r["skiable_acres"] / r["lifts"]
q = (0.25, 0.5, 0.75)
rows = [["lifts_at_resorts", "count", *(round(float(r["lifts"].quantile(p)), 1) for p in q)],
        ["km_per_lift", "km", *(round(float(km_per_lift.quantile(p)), 1) for p in q)],
        ["acres_per_lift", "acres", *(round(float(ac_per_lift.quantile(p)), 1) for p in q)]]
# A high km-per-lift ratio means fewer lifts, so the 75th percentile ratio gives the low count.
for km in (160, 200, 250):
    rows.append([f"lifts_for_{km}_km", "count", *(round(km / float(km_per_lift.quantile(p)), 1) for p in q[::-1])])
rows.append(["lifts_for_5500_acres", "count", *(round(5500 / float(ac_per_lift.quantile(p)), 1) for p in q[::-1])])
with open(REPO / "models" / "development_area" / "results" / "lift_count_benchmarks.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["quantity", "unit", "low", "middle", "high"])
    w.writerows(rows)
for row in rows:
    print(row)
