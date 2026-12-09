"""Sensitivity of the trail-design result to the unverified assumptions
A26 (width term), A27 (grooming term) and A28 (overlap limit).

    cd models/trail_design && python sensitivity.py      (~10 min)

Each case changes one number, reruns the optimisation with a smaller budget
(N_OPT weightings, ITERS annealing steps each, same seed for every case) and
records the robust design. Writes results/sensitivity.csv and
results/SENSITIVITY.md.
"""
import csv

import numpy as np

from src import config as C
from src.dem import load_dem
from src.terrain import Terrain
from src.trails import build_pool, expand_options
from src.grading import grade
from src.objective import TERMS, raw_terms, fixed_scale
from src.optimize import sample_designs, win_counts, footprint
from src.search import Searcher

N_OPT, ITERS, N_START = 30, 10000, 200
CASES = [  # (label, assumption, config name, value)
    ("baseline", "", None, None),
    ("no width effect", "A26", "WIDTH_WEIGHT", 0.0),
    ("double width effect", "A26", "WIDTH_WEIGHT", 0.20),
    ("no grooming effect", "A27", "UNGROOMED_ADD", 0.0),
    ("double grooming effect", "A27", "UNGROOMED_ADD", 0.10),
    ("overlap limit 20 %", "A28", "MAX_OVERLAP", 0.20),
    ("overlap limit 50 %", "A28", "MAX_OVERLAP", 0.50),
]


def run_case(T, traces):
    rng = np.random.default_rng(C.RANDOM_SEED)
    pool = expand_options(traces)                     # re-rates with current config
    feet = [footprint(T, t) for t in pool]
    starts = sample_designs(T, pool, N_START, rng, feet)
    lo, span = fixed_scale(pool, n_ref=max(-d["terms"]["n_trails"] for d in starts))
    N0 = (np.array([[d["terms"][t] for t in TERMS] for d in starts]) - lo) / span
    S = Searcher(pool, feet, T.z.size, lo, span)
    designs = []
    for w in rng.dirichlet(np.ones(len(TERMS)), size=N_OPT):
        trails, _ = S.anneal(w, starts[int(np.argmin(N0 @ w))]["trails"], rng, iters=ITERS)
        designs.append(dict(trails=trails, terms=raw_terms([pool[k] for k in trails])))
    wins = win_counts(designs, rng, lo, span)
    b = int(np.argmax(wins))
    win = [pool[k] for k in designs[b]["trails"]]
    m = designs[b]["terms"]
    return dict(win_share=wins[b] / wins.sum(), n=len(win), km=m["total_km"],
                g=m["share_green"], bl=m["share_blue"], k=m["share_black"],
                ok160=not m["fail_160"], oly=not m["fail_oly"],
                w20=sum(t.width_m == 20 for t in win), w40=sum(t.width_m == 40 for t in win),
                w60=sum(t.width_m == 60 for t in win), groomed=sum(t.groomed for t in win))


def main():
    T = Terrain(load_dem())
    _, traces = build_pool(T, np.random.default_rng(C.RANDOM_SEED))
    for t in traces:
        grade(T, t)
    rows = []
    for label, a, name, value in CASES:
        old = getattr(C, name) if name else None
        if name:
            setattr(C, name, value)
        r = run_case(T, traces)
        if name:
            setattr(C, name, old)
        rows.append((label, a, r))
        print(label, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()})

    with open(C.OUT / "sensitivity.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["case", "assumption", "win_share", "n_trails", "total_km", "share_green",
                    "share_blue", "share_black", "meets_160km", "olympic_ok", "n_width_20",
                    "n_width_40", "n_width_60", "n_groomed"])
        for label, a, r in rows:
            w.writerow([label, a, round(r["win_share"], 3), r["n"], round(r["km"], 1),
                        round(r["g"], 3), round(r["bl"], 3), round(r["k"], 3), int(r["ok160"]),
                        int(r["oly"]), r["w20"], r["w40"], r["w60"], r["groomed"]])
    lines = ["# Sensitivity of the trail design to A26, A27 and A28", "",
             "Written by `sensitivity.py`. Each case changes one number and reruns the "
             f"optimisation with a smaller budget ({N_OPT} weightings x {ITERS:,} annealing "
             f"steps, {N_START} starting designs, same seed), so the baseline differs a little "
             "from `RESULTS.md`.", "",
             "| Case | Assumption | Trails | km | Green/Blue/Black | Widths 20/40/60 m | Groomed | 160 km | Olympic |",
             "|---|---|---|---|---|---|---|---|---|"]
    for label, a, r in rows:
        lines.append(f"| {label} | {a or '-'} | {r['n']} | {r['km']:.0f} | "
                     f"{r['g']:.0%}/{r['bl']:.0%}/{r['k']:.0%} | {r['w20']}/{r['w40']}/{r['w60']} | "
                     f"{r['groomed']} of {r['n']} | {'yes' if r['ok160'] else 'no'} | "
                     f"{'yes' if r['oly'] else 'no'} |")
    (C.OUT / "SENSITIVITY.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
