"""A tool for the humans' layout decision (A52), also used to make the development
layout. It is a proposal, not a decision.

Why it's needed: trails only descend (A41), so a terminal (the base or a lift bottom)
can only collect trails from ground that has a descending path to it. On this ridge-
and-valley terrain, a terminal on an open hillside collects trails from very little
ground. Terminals belong where valleys collect the slopes above them.

The rule used here:
1. Candidate terminal sites: cells inside the property (at least 50 m from its edge)
   on drainage lines, meaning the D8 flow from at least `min_acc` cells passes through
   them (D8: each cell drains to its steepest lower neighbour).
2. For each candidate, the ground it serves is every cell with a descending path to it
   that never gets steeper than A41's maximum (generate.reach_field).
3. Greedy: repeatedly add the candidate that serves the most ground not served yet,
   until `n_terminals` are chosen. The one serving the most ground is the base.
4. Each terminal's platform is the highest cell (at least 100 m from the edge) among
   the ground it alone serves, and its lift is the straight line between them.

Run: python3 -m models.resort.optimization.propose_layout --dev [n_terminals]
Writes models/resort/layout_dev.csv (with --dev) and figures/resort/layout_proposal.png.
"""
import sys

import numpy as np

from ..common.layout import Layout
from .generate import reach_field


def d8_accumulation(z):
    ny, nx = z.shape
    zf = z.ravel()
    I, J = np.divmod(np.arange(ny * nx), nx)
    best = np.full(ny * nx, -1)
    bs = np.zeros(ny * nx)
    for di, dj in [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]:
        i2, j2 = I + di, J + dj
        ok = (i2 >= 0) & (i2 < ny) & (j2 >= 0) & (j2 < nx)
        k2 = np.where(ok, i2 * nx + j2, 0)
        sl = np.where(ok, (zf - zf[k2]) / np.hypot(di, dj), -1)
        m = sl > bs
        best[m], bs[m] = k2[m], sl[m]
    acc = np.ones(ny * nx)
    for k in np.argsort(-zf):
        if best[k] >= 0:
            acc[best[k]] += acc[k]
    return acc.reshape(z.shape)


def served(T, S, xy):
    L = Layout([("p", *xy)], [("base", *xy, None)])
    return np.isfinite(reach_field(T, L, S))


def propose(T, S, n_terminals=6, min_acc=3000, n_candidates=150, seed=0):
    acc = d8_accumulation(T.z)
    cand = np.argwhere((acc >= min_acc) & (T.inside_dist >= 50))
    rng = np.random.default_rng(seed)
    cand = cand[rng.choice(len(cand), min(n_candidates, len(cand)), replace=False)]
    xy = [(T.x0 + j * T.h, T.y0 + i * T.h) for i, j in cand]
    cover = [served(T, S, p) for p in xy]
    got = np.zeros(T.z.shape, bool)
    chosen = []
    for _ in range(n_terminals):
        gain = [np.count_nonzero(c & ~got) for c in cover]
        k = int(np.argmax(gain))
        chosen.append((xy[k], cover[k], gain[k]))
        got |= cover[k]
    terms, plats = [], []
    for n, (p, c, g) in enumerate(chosen):
        own = c & ~np.any([o[1] for m, o in enumerate(chosen) if m != n], axis=0) if len(chosen) > 1 else c
        cand_p = np.where(own & (T.inside_dist >= 100), T.z, -np.inf)
        i, j = np.unravel_index(np.argmax(cand_p), T.z.shape)
        plats.append((f"P{n + 1}", T.x0 + j * T.h, T.y0 + i * T.h))
        name = "base" if n == 0 else f"L{n}"
        terms.append((name, p[0], p[1], n))
    share = got.sum() / T.mask.sum()
    return plats, terms, share


def main():
    from ..config import Settings
    from ..common.terrain import load_terrain
    dev = "--dev" in sys.argv
    n = int(next((a for a in sys.argv[1:] if a.isdigit()), 6))
    S = Settings(dev=dev)
    T = load_terrain(S)
    plats, terms, share = propose(T, S, n)
    L = Layout(plats, terms)                      # asserts the lifts don't cross
    print(f"ground served by the {n} terminals: {100 * share:.0f} % of the property")
    rows = ["kind,name,x_m,y_m,lift_to"]
    rows += [f"platform,{a},{x:.0f},{y:.0f}," for a, x, y in plats]
    rows += [f"terminal,{a},{x:.0f},{y:.0f},{plats[k][0]}" for a, x, y, k in terms]
    for r in rows:
        print(r)
    if dev:
        (S.MODEL / "layout_dev.csv").write_text("\n".join(rows) + "\n")
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ext = [T.x0, T.x0 + T.nx * T.h, T.y0, T.y0 + T.ny * T.h]
    fig, ax = plt.subplots(figsize=(7, 12))
    ax.imshow(np.where(T.mask, T.z, np.nan), origin="lower", extent=ext, cmap="terrain")
    for a, x, y in plats:
        ax.plot(x, y, "k^", ms=8)
        ax.annotate(a, (x, y), xytext=(4, 4), textcoords="offset points")
    for a, x, y, k in terms:
        ax.plot(x, y, "ro", ms=7)
        ax.annotate(a, (x, y), xytext=(4, -10), textcoords="offset points", color="r")
        ax.plot([x, plats[k][1]], [y, plats[k][2]], "r-", lw=1)
    ys, xs = np.nonzero(T.mask)
    ax.set_xlim(T.x0 + xs.min() * T.h - 300, T.x0 + xs.max() * T.h + 300)
    ax.set_ylim(T.y0 + ys.min() * T.h - 300, T.y0 + ys.max() * T.h + 300)
    ax.set_xlabel("m east of the ranch centre")
    ax.set_ylabel("m north of the ranch centre")
    ax.set_title(f"Proposed layout: {n} terminals serve {100 * share:.0f} % of the property")
    S.FIGURES.mkdir(parents=True, exist_ok=True)
    fig.savefig(S.FIGURES / ("layout_proposal_dev.png" if dev else "layout_proposal.png"), dpi=110,
                bbox_inches="tight")


if __name__ == "__main__":
    main()
