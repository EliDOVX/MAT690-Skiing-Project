"""Sensitivity of the phase 1 hub design to its unverified settings.

Run from the repo root, after models/layout/design.py:  python models/layout/sensitivity.py
(under a minute). The lifts and points stay as in design/; each case reruns design.py with one
setting changed and writes results/checks_<case>.csv, coverage_<case>.csv and lifts_<case>.csv.
The summary is results/sensitivity.csv: one row per case with the checks that failed, each lift
level, and the acres served per level (all terrain and mountain zone only).
"""
import subprocess
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
CASES = [("main", []),
         ("traverse_0", ["--traverse-deg", "0"]),      # A76: steepest grade, no switchbacks
         ("traverse_45", ["--traverse-deg", "45"]),    # A76
         ("neighbours_8", ["--neighbours", "8"]),      # A76: no knight's moves
         ("spacing_400", ["--spacing", "400"]),        # A81
         ("fan_30", ["--fan-deg", "30"]),              # A81
         ("maxlen_2000", ["--max-length", "2000"])]    # A73
rows = []
for name, extra in CASES:
    tag = "" if name == "main" else f"_{name}"
    if name != "main":
        subprocess.run([sys.executable, str(HERE / "design.py"), "--tag", tag, *extra], check=True,
                       stdout=subprocess.DEVNULL)
    lifts = pd.read_csv(HERE / ("handoff/lifts.csv" if name == "main" else f"results/lifts{tag}.csv"))
    cov = pd.read_csv(HERE / f"results/coverage{tag}.csv").set_index("level")
    chk = pd.read_csv(HERE / f"results/checks{tag}.csv")
    row = {"case": name, "settings": " ".join(extra) or "defaults",
           "failed_checks": " ".join(chk.check[~chk.passed]) or "none",
           "lift_levels_g_b_k": "/".join(str(int((lifts.level == lv).sum())) for lv in ("green", "blue", "black"))}
    for lv in ("green", "blue", "black"):
        row[f"{lv}_acres_served"] = int(cov.loc[lv, "acres_served"])
        row[f"{lv}_mountain_acres_served"] = int(cov.loc[lv, "mountain_acres_served"])
    rows.append(row)
out = pd.DataFrame(rows)
out.to_csv(HERE / "results" / "sensitivity.csv", index=False)
print(out.to_string(index=False))
