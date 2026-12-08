"""
Optimiser: for ONE weight vector w, build the design that (approximately) maximises
J(design; w) subject to the hard constraints.

Method: constructive greedy search on the lift/trail network.

    state   = base + chosen lifts + chosen trails
    network = stations a skier can reach AND get back to the base from:
              the base, every chosen lift's bottom and top, every station a chosen trail
              passes through.

    Two kinds of move keep the network connected by construction:
      (a) add a TRAIL from the top of a chosen lift down to a station already in the network
      (b) add a LIFT whose bottom is in the network, together with one trail from its top
          back down into the network (or to its own bottom)

    Each step scores every legal move with   key = J(w) - penalty * violation
    (violation = shortfall from 160 km + difficulty-mix excess beyond tolerance)
    and applies the best one. It stops when no move improves the key and the design is
    feasible. Each base candidate is tried and the best result kept.

Greedy search is not guaranteed optimal; it is fast (about a second per weight vector),
deterministic and easy to explain, which is what the weight sweep needs. See README
"Limitations" for what a stronger solver (e.g. an integer program) would change.
"""
from __future__ import annotations

import numpy as np

from .candidates import Candidates
from .config import Config
from .objective import Design, evaluate, km_score, mix_score, mix_violation, run_length_bin, variety_score
from .terrain import Terrain


class GreedyBuilder:
    """Holds the precomputed arrays that are the same for every weight vector."""

    def __init__(self, C: Candidates, T: Terrain, cfg: Config):
        self.C, self.T, self.cfg = C, T, cfg
        tr, lf, st = C.trails, C.lifts, C.stations
        self.A = C.incidence
        self.A_snow = C.incidence.multiply(T.snow.ravel()[None, :]).tocsr()
        self.t_top = tr.top.to_numpy()
        self.t_end = tr.end.to_numpy()
        self.t_cls = tr.rated_class.to_numpy()
        self.t_len = tr.length_m.to_numpy()
        self.t_drop = tr.drop_m.to_numpy()
        self.t_bin = run_length_bin(self.t_len, cfg)
        self.l_bot = lf.bottom.to_numpy()
        self.l_top = lf.top.to_numpy()
        self.l_cost = lf.cost_musd.to_numpy()
        self.st_elev = st.elev_m.to_numpy()
        self.n_st = len(st)
        self.nbins = len(cfg.objective.run_length_bins_km) - 1
        self.trails_from = {s: np.flatnonzero(self.t_top == s) for s in np.unique(self.t_top)}
        self.bases = st.id[st.kind == "base"].to_numpy()

    # ------------------------------------------------------------------ public API
    def best_design(self, w: np.ndarray) -> tuple[Design, dict]:
        """Run the greedy from every base candidate; return the best (design, metrics)."""
        best = None
        for b in self.bases:
            d = self.build(w, b)
            m = evaluate(d, self.C, self.T, self.cfg)
            key = float(m["s"] @ w) - self.cfg.optimizer.penalty * m["violation"]
            if best is None or key > best[0]:
                best = (key, d, m)
        return best[1], best[2]

    def build(self, w: np.ndarray, base: int) -> Design:
        cfg, o = self.cfg, self.cfg.objective
        ncell = self.A.shape[1]
        used_any = np.zeros(ncell)          # 1.0 where some chosen trail already runs
        used_c = np.zeros((3, ncell))
        sel_trail = np.zeros(len(self.t_top), bool)
        sel_lift = np.zeros(len(self.l_top), bool)
        net = np.zeros(self.n_st, bool)
        net[base] = True
        is_top = np.zeros(self.n_st, bool)
        total_m, snow_m, class_m = 0.0, 0.0, np.zeros(3)
        hist = np.zeros(self.nbins)
        max_drop, top_elev, cost = 0.0, self.st_elev[base], 0.0
        design = Design(base=base)
        cur_key = -np.inf

        for _ in range(cfg.optimizer.max_steps):
            mv_t, mv_l = self._legal_moves(sel_trail, sel_lift, net, is_top)
            if len(mv_t) == 0:
                break
            # New length each trail would add (vectorised over all trails, then indexed).
            new_any = self.A @ (1 - used_any)
            new_snow = self.A_snow @ (1 - used_any)
            new_cls = np.stack([self.A @ (1 - used_c[c]) for c in range(3)])[self.t_cls, np.arange(len(self.t_cls))]
            frac_new = new_any[mv_t] / self.t_len[mv_t]
            ok = frac_new >= cfg.optimizer.min_new_fraction
            mv_t, mv_l = mv_t[ok], mv_l[ok]
            if len(mv_t) == 0:
                break

            # Score of the design after each candidate move.
            tot = total_m + new_any[mv_t]
            cls_km = np.tile(class_m, (len(mv_t), 1))
            cls_km[np.arange(len(mv_t)), self.t_cls[mv_t]] += new_cls[mv_t]
            frac, s_mix = mix_score(cls_km / 1000, cfg)
            h = np.tile(hist, (len(mv_t), 1))
            h[np.arange(len(mv_t)), self.t_bin[mv_t]] += 1
            has_lift = mv_l >= 0
            new_top = np.where(has_lift, self.st_elev[self.l_top[np.maximum(mv_l, 0)]], top_elev)
            new_cost = cost + np.where(has_lift, self.l_cost[np.maximum(mv_l, 0)], 0.0)
            S = np.column_stack([
                km_score(tot / 1000, cfg),
                np.minimum(1, (np.maximum(top_elev, new_top) - self.st_elev[base]) / o.vertical_ref_m),
                (snow_m + new_snow[mv_t]) / tot,
                variety_score(h),
                np.minimum(1, np.maximum(max_drop, self.t_drop[mv_t]) / o.olympic_downhill_m),
                s_mix,
                np.exp(-new_cost / o.lift_cost_scale_musd),
            ])
            viol = (np.maximum(0, cfg.problem.min_total_km - tot / 1000) / cfg.problem.min_total_km
                    + mix_violation(frac, cfg))
            key = S @ w - cfg.optimizer.penalty * viol
            k = int(np.argmax(key))
            cur_viol = (max(0, cfg.problem.min_total_km - total_m / 1000) / cfg.problem.min_total_km
                        + mix_violation(mix_score(class_m, cfg)[0], cfg))
            if key[k] <= cur_key + 1e-9 and cur_viol <= 1e-9:
                break  # feasible and nothing improves: done

            # Apply the move.
            t, l = mv_t[k], mv_l[k]
            if l >= 0:
                sel_lift[l] = True
                design.lifts.append(int(l))
                is_top[self.l_top[l]] = True
                net[[self.l_bot[l], self.l_top[l]]] = True
                top_elev = max(top_elev, self.st_elev[self.l_top[l]])
                cost += self.l_cost[l]
            sel_trail[t] = True
            design.trails.append(int(t))
            net[self.C.trail_stations[t]] = True
            net[self.t_end[t]] = True
            row = self.A[t]
            used_any[row.indices] = 1
            used_c[self.t_cls[t], row.indices] = 1
            total_m += new_any[t]
            snow_m += new_snow[t]
            class_m[self.t_cls[t]] += new_cls[t]
            hist[self.t_bin[t]] += 1
            max_drop = max(max_drop, self.t_drop[t])
            cur_key = key[k]
        return design

    # ------------------------------------------------------------------ helpers
    def _legal_moves(self, sel_trail, sel_lift, net, is_top):
        """Return parallel arrays (trail id, lift id or -1) of every legal move."""
        # (a) trail-only moves
        a = np.flatnonzero(~sel_trail & is_top[self.t_top] & net[self.t_end])
        mv_t, mv_l = [a], [np.full(len(a), -1)]
        # (b) lift + return-trail moves
        for l in np.flatnonzero(~sel_lift & net[self.l_bot] & ~is_top[self.l_top]):
            ts = self.trails_from.get(self.l_top[l])
            if ts is None:
                continue
            ts = ts[~sel_trail[ts] & (net[self.t_end[ts]] | (self.t_end[ts] == self.l_bot[l]))]
            mv_t.append(ts)
            mv_l.append(np.full(len(ts), l))
        return np.concatenate(mv_t), np.concatenate(mv_l)
