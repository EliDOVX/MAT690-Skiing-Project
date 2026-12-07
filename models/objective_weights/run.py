"""
Run the whole objective-weights model end to end.

    python models/objective_weights/run.py                # 200 weightings, about 70 s on 4 cores
    python models/objective_weights/run.py --samples 40   # quick run

Writes CSV / Markdown / GeoJSON to models/objective_weights/results/ and PNG figures to
figures/objective_weights/. results/RESULTS.md is the human-readable summary.

Steps (each maps to one module in skimodel/):
    1. terrain.py     load 30 m elevation grid, slope, aspect, snow index
    2. candidates.py  build the menu of possible lifts and trails
    3. weights.py     sample weightings; real-resort envelope
    4. optimize.py    optimal design for every weighting
    5. weights.py     keep admissible weightings -> data-implied weight bounds
    6. consensus.py   mean-weight design, trail frequency, minimax-regret final choice
    7. ranking.py     rank the final design against real resorts
    8. plots.py       figures
"""
from __future__ import annotations

import argparse
import json
import time
from dataclasses import replace
from multiprocessing import get_context

import numpy as np
import pandas as pd

from skimodel.candidates import CLASS_NAMES, generate_candidates
from skimodel.config import DEFAULT, Config
from skimodel.consensus import choose_minimax_regret, frequencies
from skimodel.objective import Design
from skimodel.optimize import GreedyBuilder
from skimodel.plots import design_map, frequency_map, ranking_plot, weight_bounds_plot
from skimodel.ranking import OURS, load_official, load_wikipedia, rank_resorts
from skimodel.report import write_results_md
from skimodel.terrain import load_terrain
from skimodel.weights import check_admissible, resort_envelope, sample_weights, weight_bounds

_BUILDER: GreedyBuilder | None = None  # set in the parent before forking workers


def _solve(w):
    return _BUILDER.best_design(np.asarray(w))


def main(cfg: Config, workers: int) -> None:
    global _BUILDER
    out, figdir = cfg.results_dir, cfg.figures_dir
    out.mkdir(parents=True, exist_ok=True)
    figdir.mkdir(parents=True, exist_ok=True)
    feats = list(cfg.objective.features)
    t0 = time.time()

    print("1. Loading terrain")
    T = load_terrain(cfg)

    print("2. Generating lift and trail candidates")
    C = generate_candidates(T, cfg)
    _BUILDER = GreedyBuilder(C, T, cfg)

    print("3. Real-resort envelope and weight samples")
    resorts = load_official(cfg)
    env = resort_envelope(resorts, cfg)
    print(env.round(2).to_string())
    W = sample_weights(cfg)

    print(f"4. Optimising {len(W)} weightings on {workers} processes")
    with get_context("fork").Pool(workers) as pool:
        results = pool.map(_solve, list(W), chunksize=4)
    designs = [r[0] for r in results]
    metrics = [r[1] for r in results]

    print("5. Admissibility")
    adm, why = zip(*(check_admissible(m, env) for m in metrics))
    adm = np.array(adm)
    print(f"   {adm.sum()} of {len(W)} weightings admissible")
    if adm.sum() == 0:
        raise SystemExit("No admissible weighting: loosen WeightSpec.envelope_percentiles or check data.")
    bounds = weight_bounds(W, adm, cfg)

    print("6. Aggregating")
    w_mean = W[adm].mean(0)
    d_mean, m_mean = _BUILDER.best_design(w_mean)
    # Pool of distinct admissible designs + the mean-weight design.
    pool, labels, seen = [], [], set()
    for i in np.flatnonzero(adm):
        if designs[i].key() not in seen:
            seen.add(designs[i].key())
            pool.append((designs[i], metrics[i]))
            labels.append(f"sample_{i:03d}")
    mean_ok, _ = check_admissible(m_mean, env)
    if mean_ok:
        pool.append((d_mean, m_mean))
        labels.append("mean_weight")
    S_pool = np.array([m["s"] for _, m in pool])
    best, regret_table = choose_minimax_regret(S_pool, W[adm], labels)
    final, m_final = pool[best]
    freq_t, freq_l = frequencies([designs[i] for i in np.flatnonzero(adm)], len(C.trails), len(C.lifts))
    print(f"   final design = {labels[best]} (max regret {regret_table.max_regret.iloc[0]:.3f})")

    print("7. Ranking against real resorts")
    rank_table, rank_features = rank_resorts(resorts, m_final, cfg.ranking.official_features, cfg)
    ours = rank_table[rank_table.name == OURS].iloc[0]
    print(f"   official set: median rank {ours.median_rank:.0f} of {len(rank_table)} "
          f"(90% interval {ours.rank_p05:.0f}-{ours.rank_p95:.0f}), equal-weight rank {ours.equal_weight_rank}")
    # Sensitivity check: a different, larger comparison set with different features.
    wiki_table, wiki_features = rank_resorts(load_wikipedia(cfg), m_final, cfg.ranking.wikipedia_features, cfg)
    ours_w = wiki_table[wiki_table.name == OURS].iloc[0]
    print(f"   Wikipedia set: median rank {ours_w.median_rank:.0f} of {len(wiki_table)}")

    print("8. Writing outputs")
    sweep = pd.DataFrame(W, columns=[f"w_{f}" for f in feats])
    for f, col in zip(feats, np.array([m["s"] for m in metrics]).T):
        sweep[f"s_{f}"] = col
    for k in ("km", "n_lifts", "n_runs", "vertical_ft", "skiable_acres", "lift_cost_musd", "feasible"):
        sweep[k] = [m[k] for m in metrics]
    sweep["admissible"] = adm
    sweep["rejected_because"] = [";".join(r) for r in why]
    sweep.to_csv(out / "weight_sweep.csv", index_label="sample")
    bounds.round(4).to_csv(out / "weight_bounds.csv", index=False)
    env.round(3).to_csv(out / "resort_envelope.csv", index_label="ratio")
    regret_table.round(4).to_csv(out / "regret_table.csv", index=False)
    rank_table.to_csv(out / "ranking.csv", index=False)
    rank_features.round(3).to_csv(out / "ranking_features.csv", index=False)
    wiki_table.to_csv(out / "ranking_wikipedia_sensitivity.csv", index=False)
    wiki_features.round(3).to_csv(out / "ranking_wikipedia_features.csv", index=False)
    _write_design_tables(final, m_final, C, T, freq_t, freq_l, out)

    figs = [
        design_map(final, m_final, C, T, figdir / "fig1_final_design.png", "Recommended design (minimax regret)"),
        frequency_map(freq_t, C, T, figdir / "fig2_trail_frequency.png", int(adm.sum())),
        weight_bounds_plot(W, adm, feats, figdir / "fig3_weight_bounds.png"),
        ranking_plot(rank_table, figdir / "fig4_ranking.png", OURS),
        design_map(d_mean, m_mean, C, T, figdir / "fig5_mean_weight_design.png", "Optimal design for the mean admissible weight"),
    ]
    summary = {
        "final_design": labels[best],
        "metrics": _jsonable(m_final),
        "mean_weight_vector": dict(zip(feats, w_mean.round(4))),
        "mean_weight_design_metrics": _jsonable(m_mean),
        "n_weightings": int(len(W)),
        "n_admissible": int(adm.sum()),
        "n_candidate_trails": int(len(C.trails)),
        "n_candidate_lifts": int(len(C.lifts)),
        "ranking": {k: (v.item() if hasattr(v, "item") else v) for k, v in ours.to_dict().items()},
        "runtime_s": round(time.time() - t0, 1),
        "figures": [p.name for p in figs],
    }
    summary["ranking_wikipedia"] = {k: (v.item() if hasattr(v, "item") else v) for k, v in ours_w.to_dict().items()}
    (out / "summary.json").write_text(json.dumps(summary, indent=2))
    write_results_md(out / "RESULTS.md", cfg, summary, bounds, env, regret_table, rank_table,
                     wiki_table, m_final, m_mean, labels[best])
    print(f"Done in {summary['runtime_s']} s -> {out} and {figdir}")


def _write_design_tables(d: Design, m: dict, C, T, freq_t, freq_l, out):
    st = C.stations
    tr = C.trails.loc[d.trails].copy()
    tr["difficulty"] = [CLASS_NAMES[c] for c in tr.rated_class]
    tr["frequency_across_weightings"] = freq_t[d.trails]
    tr[["id", "difficulty", "length_m", "drop_m", "hardest_grade_pct", "snow_mean", "top", "end",
        "frequency_across_weightings"]].round(3).to_csv(out / "final_trails.csv", index=False)
    lf = C.lifts.loc[d.lifts].copy()
    lf["bottom_elev_ft"] = (st.elev_m[lf.bottom].to_numpy() * 3.28084).round()
    lf["top_elev_ft"] = (st.elev_m[lf.top].to_numpy() * 3.28084).round()
    lf["frequency_across_weightings"] = freq_l[d.lifts]
    lf.round(3).to_csv(out / "final_lifts.csv", index=False)

    # GeoJSON (lon/lat) so the design can be opened in QGIS, geojson.io, Google Earth, ...
    lat, lon = T.lat.ravel(), T.lon.ravel()
    feats = []
    for t in d.trails:
        cells = C.trail_cells[t]
        feats.append({"type": "Feature",
                      "properties": {"kind": "trail", "id": int(t),
                                     "difficulty": CLASS_NAMES[C.trails.at[t, "rated_class"]],
                                     "length_m": round(float(C.trails.at[t, "length_m"]), 1)},
                      "geometry": {"type": "LineString",
                                   "coordinates": [[round(float(lon[c]), 6), round(float(lat[c]), 6)] for c in cells]}})
    for l in d.lifts:
        ends = st.cell[[C.lifts.at[l, "bottom"], C.lifts.at[l, "top"]]]
        feats.append({"type": "Feature", "properties": {"kind": "lift", "id": int(l)},
                      "geometry": {"type": "LineString",
                                   "coordinates": [[round(float(lon[c]), 6), round(float(lat[c]), 6)] for c in ends]}})
    b = st.cell[d.base]
    feats.append({"type": "Feature", "properties": {"kind": "base"},
                  "geometry": {"type": "Point", "coordinates": [round(float(lon[b]), 6), round(float(lat[b]), 6)]}})
    (out / "final_design.geojson").write_text(json.dumps({"type": "FeatureCollection", "features": feats}))


def _jsonable(m: dict) -> dict:
    o = {}
    for k, v in m.items():
        if isinstance(v, np.ndarray):
            o[k] = [round(float(x), 4) for x in v]
        elif isinstance(v, (np.floating, float)):
            o[k] = round(float(v), 4)
        elif isinstance(v, (np.integer, int, bool, np.bool_)):
            o[k] = v.item() if hasattr(v, "item") else v
        else:
            o[k] = v
    return o


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--samples", type=int, default=DEFAULT.weights.n_samples, help="number of weightings")
    ap.add_argument("--workers", type=int, default=DEFAULT.optimizer.n_workers)
    a = ap.parse_args()
    main(replace(DEFAULT, weights=replace(DEFAULT.weights, n_samples=a.samples)), a.workers)
