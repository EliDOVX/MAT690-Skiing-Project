"""Sensitivity of the phase 1 layout to its unverified settings (A72 to A74, A76 to A78).

Run from the repo root, after models/layout/layout.py:  python models/layout/sensitivity.py
(about 10 minutes). Reruns layout.py with one setting changed at a time (each run writes
results/lifts_<case>.csv, checks_<case>.csv, coverage_<case>.csv) and collects the results in
results/sensitivity.csv.
"""
import csv
import subprocess
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
CASES = [("main", []),
         ("mountain_1900", ["--mountain-elev", "1900"]),        # A78
         ("mountain_none", ["--mountain-elev", "0"]),           # A78: no mountain rule
         ("traverse_0", ["--traverse-deg", "0"]),               # A76: steepest grade (old colors)
         ("traverse_45", ["--traverse-deg", "45"]),             # A76
         ("neighbours_8", ["--neighbours", "8"]),               # A76: no knight's moves
         ("lifts_17", ["--lifts", "17"]),                       # A72
         ("lifts_24", ["--lifts", "24"]),                       # A72
         ("maxlen_2000", ["--max-length", "2000"]),             # A73
         ("maxlen_3000", ["--max-length", "3000"])]             # A73
rows = []
for name, extra in CASES:
    tag = "" if name == "main" else f"_{name}"
    if name != "main":
        subprocess.run([sys.executable, str(HERE / "layout.py"), "--tag", tag, *extra], check=True,
                       stdout=subprocess.DEVNULL)
    lifts = pd.read_csv(HERE / ("handoff/lifts.csv" if name == "main" else f"results/lifts{tag}.csv"))
    cov = pd.read_csv(HERE / f"results/coverage{tag}.csv").set_index("level")
    chk = pd.read_csv(HERE / f"results/checks{tag}.csv")
    row = {"case": name, "settings": " ".join(extra) or "defaults", "lifts": len(lifts)}
    for lv in ("green", "blue", "black"):
        row[f"{lv}_lifts"] = int(cov.loc[lv, "lifts"])
        row[f"{lv}_acres_of_level"] = int(cov.loc[lv, "mountain_acres_of_level"])
        row[f"{lv}_acres_served"] = int(cov.loc[lv, "acres_served_by_lifts_of_level"])
    row["top_elev_median_m"] = round(float(lifts.top_elev_m.median()))
    row["bottom_elev_median_m"] = round(float(lifts.bottom_elev_m.median()))
    row["access_run_max_m"] = int(lifts.access_run_straight_m.max())
    row["all_checks_pass"] = bool(chk.passed.all())
    rows.append(row)
    print(row)
with open(HERE / "results" / "sensitivity.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
