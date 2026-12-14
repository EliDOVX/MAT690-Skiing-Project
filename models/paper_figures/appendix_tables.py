"""Tables and one figure for the paper's Appendices C to E, from the final map's saved files
(no new model run). Letters are the paper's since the 2026-12-12 relettering.

  C  main slopes and Olympic courses of the final map  (results/run_w1_s0/trails.csv, olympic.csv,
                                                         trail_points.csv)
  D  full ranking table                                  (analysis/results/rank_final_w1.csv)
  -  optimization progress of the final map's run        (results/run_w1_s0/trace.csv)
  E  layout: platforms, terminals and lifts              (layout.csv and the 30 m elevation grid)

Run from the repository root:
    python3 -m models.paper_figures.appendix_tables
Writes models/paper_figures/appendix_tables.md (every table, as Markdown), the CSVs
appendix_c_main_slopes.csv, appendix_c_olympic.csv and appendix_e_lifts.csv in models/paper_figures/,
and figures/paper/optimization_progress.png.
"""
import csv
from pathlib import Path

import numpy as np

from ..resort.common.layout import Layout
from ..resort.common.terrain import load_terrain
from ..resort.config import Settings
from ..resort.run import course_part

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
RUN = REPO / "models/resort/results/run_w1_s0"
EVENT = {"downhill": "Downhill", "super_g": "Super-G", "giant_slalom": "Giant slalom", "slalom": "Slalom"}


def write_csv(path, rows):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def md_table(rows, cols):
    out = ["| " + " | ".join(c for c, _ in cols) + " |", "|" + "---|" * len(cols)]
    out += ["| " + " | ".join(str(r[k]) for _, k in cols) + " |" for r in rows]
    return "\n".join(out)


def main():
    S = Settings()
    T = load_terrain(S)
    T.restrict(S.SKI_AREA_MIN_Y)
    L = Layout.from_csv(S.MODEL / S.LAYOUT_FILE)
    trails = list(csv.DictReader(open(RUN / "trails.csv")))
    pts = {}
    for r in csv.DictReader(open(RUN / "trail_points.csv")):
        pts.setdefault(r["trail_id"], []).append((int(r["order"]), float(r["x_m"]), float(r["y_m"]),
                                                  float(r["elevation_m"])))
    pts = {k: np.array(sorted(v))[:, 1:] for k, v in pts.items()}
    md = ["# Tables for paper Appendices C to E", "",
          "Made by `python3 -m models.paper_figures.appendix_tables` from the final map's files "
          "(models/resort/results/run_w1_s0/) and the ranking results. Do not edit by hand.", ""]

    # D: main slopes (platform to a terminal, paper Section 1.1) and Olympic courses
    main = [r for r in trails if r["kind"] == "main" and not r["end"].startswith("trail ")]
    main.sort(key=lambda r: -float(r["length_m"]))
    D = [dict(n=i + 1, start=r["start"], end=r["end"], color=r["color"], eff=r["effective_color"],
              length=f"{float(r['length_m']):,.0f}", drop=f"{float(r['drop_m']):,.0f}",
              olympic=", ".join(EVENT[e] for e in r["olympic"].split(";") if e) or "–")
         for i, r in enumerate(main)]
    write_csv(HERE / "appendix_c_main_slopes.csv",
              [dict(rank_by_length=d["n"], start=d["start"], end=d["end"], own_color=d["color"],
                    effective_color=d["eff"], length_m=d["length"].replace(",", ""),
                    drop_m=d["drop"].replace(",", ""), olympic_course_on_it=d["olympic"]) for d in D])
    md += ["## C. Main slopes", "", md_table(D, [("#", "n"), ("From", "start"), ("To", "end"),
                                                 ("Own color", "color"), ("Effective color", "eff"),
                                                 ("Length (m)", "length"), ("Drop (m)", "drop"),
                                                 ("Olympic course on it", "olympic")]), ""]
    O = []
    for r in csv.DictReader(open(RUN / "olympic.csv")):
        t = next(t for t in trails if r["event"] in t["olympic"].split(";"))
        p = pts[t["trail_id"]]
        c = course_part(p[:, :2], p[:, 2], float(r["course_drop_m"]))
        zc = T.elev(c[:, 0], c[:, 1])
        length = float(np.sum(np.sqrt(np.sum(np.diff(c, axis=0) ** 2, axis=1) + np.diff(zc) ** 2)))
        O.append(dict(event=EVENT[r["event"]], start=r["platform"],
                      fis=f"{int(r['fis_min_drop_m'])} to {int(r['fis_max_drop_m'])}",
                      drop=f"{float(r['course_drop_m']):.0f}", length=f"{length:,.0f}",
                      grade=f"{100 * float(r['course_drop_m']) / length:.0f}"))
    write_csv(HERE / "appendix_c_olympic.csv",
              [dict(event=o["event"], start=o["start"], fis_range_m=o["fis"], course_drop_m=o["drop"],
                    course_length_m=o["length"].replace(",", ""), mean_grade_pct=o["grade"]) for o in O])
    md += ["## C. Olympic courses", "", md_table(O, [("Event", "event"), ("Starts at", "start"),
                                                     ("Official drop range (m)", "fis"),
                                                     ("Course drop (m)", "drop"),
                                                     ("Course length (m)", "length"),
                                                     ("Mean grade (%)", "grade")]), ""]

    # E: full ranking table
    E = []
    for r in csv.DictReader(open(REPO / "models/resort/analysis/results/rank_final_w1.csv")):
        ours = r["name"].startswith("Wasatch")
        E.append(dict(name="**Our design**" if ours else r["name"], region=r["region"] or "Utah",
                      v=f"{float(r['vertical_m']):,.0f}", vr=r["vertical_m_rank"],
                      a=f"{float(r['skiable_acres']):,.0f}", ar=r["skiable_acres_rank"],
                      k=f"{float(r['km_per_lift']):.1f}", kr=r["km_per_lift_rank"]))
    md += ["## D. Ranking", "", md_table(E, [("Resort", "name"), ("Region", "region"),
                                             ("Vertical drop (m)", "v"), ("Rank", "vr"),
                                             ("Skiable acres", "a"), ("Rank", "ar"),
                                             ("Km per lift", "k"), ("Rank", "kr")]), ""]

    # F: optimization progress figure
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    tr = list(csv.DictReader(open(RUN / "trace.csv")))
    st = np.array([int(r["step"]) for r in tr])
    get = lambda k: np.array([float(r[k]) for r in tr])
    fig, ax = plt.subplots(3, 1, figsize=(7, 7), sharex=True)
    ax[0].plot(st, get("quality"), color="#2166ac", label="quality score $J$")
    ax[0].plot(st, get("score"), color="#e66101", label=r"score used $F = J - \mu V$")
    ax[0].set_ylabel("score")
    ax[0].legend(fontsize=8)
    ax[1].plot(st, get("violation"), color="#b2182b")
    ax[1].set_ylabel("rule breaking $V$")
    ax[2].plot(st, get("total_km"), color="#333333")
    ax[2].axhline(160, color="#999999", ls="--", lw=0.8)
    ax[2].set_ylabel("total length (km)")
    ax[2].set_xlabel("annealing step")
    for a in ax:
        a.grid(alpha=0.3)
    fig.tight_layout()
    (REPO / "figures/paper").mkdir(parents=True, exist_ok=True)
    fig.savefig(REPO / "figures/paper/optimization_progress.png", dpi=150)
    plt.close(fig)
    J, V, km = get("quality"), get("violation"), get("total_km")
    first_valid = int(st[np.argmax(V == 0)]) if (V == 0).any() else None
    md += ["## Optimization progress (cut from the paper; numbers kept for reference)", "",
           f"- quality at the start {J[0]:.3f}, at the end {J[-1]:.3f}; highest {J.max():.3f}",
           f"- rule breaking at the start {V[0]:.3f}; first zero at step {first_valid}; at the end {V[-1]:.3f}",
           f"- length at the start {km[0]:.1f} km, lowest {km.min():.1f} km, at the end {km[-1]:.1f} km",
           f"- last step where the quality changed: {int(st[np.nonzero(np.diff(J))[0][-1] + 1])}", ""]

    # G: layout
    P = [dict(name=n, kind="platform", x=f"{x:,.0f}", y=f"{y:,.0f}", z=f"{float(T.elev(x, y)):,.0f}")
         for n, x, y in L.platforms]
    P += [dict(name=n, kind="terminal (base)" if n == "base" else "terminal (lift bottom)",
               x=f"{x:,.0f}", y=f"{y:,.0f}", z=f"{float(T.elev(x, y)):,.0f}") for n, x, y, _ in L.terminals]
    G = []
    for t, p in L.lifts:
        a, b = L.terminal_xy(t), L.platform_xy(p)
        za, zb = float(T.elev(*a)), float(T.elev(*b))
        d = float(np.hypot(*(b - a)))
        G.append(dict(bottom=L.terminals[t][0], top=L.platforms[p][0], horiz=f"{d:,.0f}",
                      rise=f"{zb - za:,.0f}", slope=f"{np.hypot(d, zb - za):,.0f}"))
    write_csv(HERE / "appendix_e_lifts.csv",
              [dict(bottom=g["bottom"], top=g["top"], horizontal_m=g["horiz"].replace(",", ""),
                    rise_m=g["rise"].replace(",", ""), length_m=g["slope"].replace(",", "")) for g in G])
    md += ["## E. Platforms and terminals", "", md_table(P, [("Name", "name"), ("Type", "kind"),
                                                             ("East x (m)", "x"), ("North y (m)", "y"),
                                                             ("Elevation (m)", "z")]), "",
           "## E. Lifts", "", md_table(G, [("Bottom", "bottom"), ("Top", "top"),
                                           ("Horizontal length (m)", "horiz"), ("Vertical rise (m)", "rise"),
                                           ("Length along the cable line (m)", "slope")]), ""]
    (HERE / "appendix_tables.md").write_text("\n".join(md))
    print("\n".join(md))


if __name__ == "__main__":
    main()
