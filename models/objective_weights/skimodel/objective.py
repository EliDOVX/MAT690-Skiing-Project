"""
The objective function.

A DESIGN is: one base area + a set of lifts + a set of trails (all picked from the
candidate menu). Its score under a weight vector w is

        J(design; w) = sum_k  w_k * s_k(design),      w_k >= 0,  sum_k w_k = 1

where every s_k is a "goodness" score scaled to 0..1, so weights are comparable and
J is also 0..1. The seven scores (order = ObjectiveSpec.features):

    skiable_km    s = 1 - exp(-km / km_scale)             more trail, diminishing returns
    vertical      s = min(1, lift-served vertical / ref)  top of highest lift - base
    snow_quality  s = length-weighted mean snow index     high + north-facing terrain
    run_variety   s = entropy of run-length histogram / log(#bins)   mix of short & long runs
    olympic       s = min(1, biggest single-run drop / 800 m)        FIS downhill minimum
    mix_match     s = 1 - (L1 distance of difficulty mix from 20/40/40) / 2
    lift_economy  s = exp(-lift capital cost / cost_scale)

Hard constraints (not in J; a design that breaks them is "infeasible"):
    total km >= 160, every difficulty share within +/- tolerance of the target,
    and the lift/trail network is connected (guaranteed by how optimize.py builds it).

J is LINEAR in w. That fact is what makes the aggregation step in consensus.py sound.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from .candidates import Candidates
from .config import Config, FT_PER_M
from .terrain import Terrain

M2_PER_ACRE = 4046.8564224


@dataclass
class Design:
    base: int                                   # station id
    lifts: list = field(default_factory=list)   # lift ids
    trails: list = field(default_factory=list)  # trail ids, in the order they were added

    def key(self) -> tuple:
        return (self.base, tuple(sorted(self.lifts)), tuple(sorted(self.trails)))


# ------------------------------------------------------------------- small pure helpers
def km_score(km, cfg: Config):
    return 1 - np.exp(-np.asarray(km) / cfg.objective.km_scale)


def variety_score(hist_counts: np.ndarray) -> np.ndarray:
    """Normalised Shannon entropy of run-length histogram(s). hist_counts: (..., nbins)."""
    h = np.asarray(hist_counts, dtype=float)
    tot = h.sum(-1, keepdims=True)
    p = np.divide(h, tot, out=np.zeros_like(h), where=tot > 0)
    ent = -np.sum(np.where(p > 0, p * np.log(np.where(p > 0, p, 1)), 0), axis=-1)
    return ent / np.log(h.shape[-1])


def mix_score(class_km: np.ndarray, cfg: Config) -> tuple[np.ndarray, np.ndarray]:
    """Return (mix fractions, mix_match score). class_km: (..., 3)."""
    k = np.asarray(class_km, dtype=float)
    tot = k.sum(-1, keepdims=True)
    frac = np.divide(k, tot, out=np.zeros_like(k), where=tot > 0)
    l1 = np.abs(frac - np.array(cfg.problem.target_mix)).sum(-1)
    return frac, 1 - l1 / 2


def mix_violation(frac: np.ndarray, cfg: Config) -> np.ndarray:
    """How far (fraction points, summed over classes) the mix is outside tolerance."""
    dev = np.abs(np.asarray(frac) - np.array(cfg.problem.target_mix)) - cfg.problem.mix_tolerance
    return np.maximum(dev, 0).sum(-1)


def run_length_bin(length_m, cfg: Config):
    return np.clip(np.digitize(np.asarray(length_m) / 1000, cfg.objective.run_length_bins_km) - 1,
                   0, len(cfg.objective.run_length_bins_km) - 2)


# ------------------------------------------------------------------ full evaluation
def evaluate(design: Design, C: Candidates, T: Terrain, cfg: Config) -> dict:
    """
    Compute every metric of a design from scratch. This is the reference implementation;
    the optimiser uses fast incremental versions of the same formulas.
    Returns a dict with raw metrics, the score vector `s`, and feasibility info.
    """
    o, p = cfg.objective, cfg.problem
    tr = C.trails.loc[design.trails]
    lf = C.lifts.loc[design.lifts]
    st = C.stations

    ncell = C.incidence.shape[1]
    used_any = np.zeros(ncell, bool)
    used_c = np.zeros((3, ncell), bool)
    total_m, class_m, snow_m = 0.0, np.zeros(3), 0.0
    for t in design.trails:
        row = C.incidence[t]
        cells, seg = row.indices, row.data
        cls = C.trails.at[t, "rated_class"]
        new = ~used_any[cells]
        total_m += seg[new].sum()
        snow_m += (seg[new] * T.snow.ravel()[cells[new]]).sum()
        class_m[cls] += seg[~used_c[cls, cells]].sum()
        used_any[cells] = True
        used_c[cls, cells] = True

    km = total_m / 1000
    base_elev = st.at[design.base, "elev_m"]
    top_elev = st.elev_m.loc[lf.top].max() if len(lf) else base_elev
    vertical_m = top_elev - base_elev
    hist = np.bincount(run_length_bin(tr.length_m, cfg), minlength=len(o.run_length_bins_km) - 1)
    frac, s_mix = mix_score(class_m / 1000, cfg)
    cost = lf.cost_musd.sum()
    max_drop = tr.drop_m.max() if len(tr) else 0.0

    s = np.array([
        km_score(km, cfg),
        min(1.0, vertical_m / o.vertical_ref_m),
        snow_m / total_m if total_m > 0 else 0.0,
        variety_score(hist),
        min(1.0, max_drop / o.olympic_downhill_m),
        s_mix,
        np.exp(-cost / o.lift_cost_scale_musd),
    ])
    width = np.array(o.trail_width_m)
    acres = float((class_m * width).sum() / M2_PER_ACRE)
    violation = max(0.0, p.min_total_km - km) / p.min_total_km + float(mix_violation(frac, cfg))
    return {
        "s": s,
        "km": km,
        "class_km": class_m / 1000,
        "mix": frac,
        "vertical_m": vertical_m,
        "vertical_ft": vertical_m * FT_PER_M,
        "top_elev_ft": top_elev * FT_PER_M,
        "base_elev_ft": base_elev * FT_PER_M,
        "n_lifts": len(lf),
        "n_runs": len(tr),
        "lift_cost_musd": cost,
        "longest_run_km": tr.length_m.max() / 1000 if len(tr) else 0.0,
        "max_run_drop_m": max_drop,
        "skiable_acres": acres,
        "violation": violation,
        "feasible": violation <= 1e-9,
    }


def score(s: np.ndarray, w: np.ndarray) -> np.ndarray:
    """J = w . s ; works for one or many weight vectors / designs via broadcasting."""
    return np.asarray(w) @ np.asarray(s).T
