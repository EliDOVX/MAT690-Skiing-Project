"""Sensitivity of the phase 1 layout to its unverified settings (A72 to A75).

Run from the repo root, after models/layout/layout.py:  python models/layout/sensitivity.py
(about 3 minutes). Reruns layout.py with one setting changed at a time (each run writes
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
         ("rule_all", ["--zone-rule", "all"]),
         ("rule_none", ["--zone-rule", "none"]),
         ("lifts_17", ["--lifts", "17"]),
         ("lifts_24", ["--lifts", "24"]),
         ("maxlen_2000", ["--max-length", "2000"]),
         ("maxlen_3000", ["--max-length", "3000"])]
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
        row[f"{lv}_acres_served"] = int(cov.loc[lv, "acres_served"])
        sel = lifts[lifts.level == lv]
        row[f"{lv}_top_elev_median_m"] = round(float(sel.top_elev_m.median())) if len(sel) else ""
    row["black_bottom_elev_median_m"] = round(float(lifts[lifts.level == "black"].bottom_elev_m.median()))
    row["all_checks_pass"] = bool(chk.passed.all())
    rows.append(row)
    print(row)
with open(HERE / "results" / "sensitivity.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
