"""Figures. Each function writes one PNG and returns its path."""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LightSource

from .candidates import CLASS_NAMES, Candidates
from .objective import Design
from .terrain import Terrain

# Standard North American trail-sign colours (green circle / blue square / black diamond).
CLASS_COLORS = ("#1a9641", "#1f5fbf", "#111111")
INK, MUTED = "#222222", "#666666"
plt.rcParams.update({"font.size": 9, "axes.edgecolor": MUTED, "axes.labelcolor": INK,
                     "xtick.color": MUTED, "ytick.color": MUTED})


def _basemap(ax, T: Terrain):
    # LightSource assumes row 0 is the NORTH edge; our row 0 is the south edge, so flip
    # before shading and flip back, otherwise the relief looks inverted.
    hs = np.flipud(LightSource(azdeg=315, altdeg=40).hillshade(
        np.flipud(np.nan_to_num(T.elev)), vert_exag=1.5, dx=T.cell, dy=T.cell))
    ext = [T.east0 / 1000, (T.east0 + T.shape[1] * T.cell) / 1000,
           T.north0 / 1000, (T.north0 + T.shape[0] * T.cell) / 1000]
    ax.imshow(hs, origin="lower", extent=ext, cmap="gray", vmin=0, vmax=1.3, zorder=0)
    ax.contour(np.linspace(ext[0], ext[1], T.shape[1]), np.linspace(ext[2], ext[3], T.shape[0]),
               T.ranch.astype(float), levels=[0.5], colors="#c00000", linewidths=1.2,
               linestyles="--", zorder=1)
    ax.set_xlabel("East (km)")
    ax.set_ylabel("North (km)")
    ax.set_aspect("equal")
    r = np.argwhere(T.usable)
    ax.set_xlim(T.east0 / 1000 + (r[:, 1].min() - 10) * T.cell / 1000,
                T.east0 / 1000 + (r[:, 1].max() + 10) * T.cell / 1000)
    ax.set_ylim(T.north0 / 1000 + (r[:, 0].min() - 10) * T.cell / 1000,
                T.north0 / 1000 + (r[:, 0].max() + 10) * T.cell / 1000)


def _xy_km(T: Terrain, cells):
    x, y = T.xy(cells)
    return np.asarray(x) / 1000, np.asarray(y) / 1000


def design_map(design: Design, metrics: dict, C: Candidates, T: Terrain, path: Path, title: str) -> Path:
    fig, ax = plt.subplots(figsize=(8, 10))
    _basemap(ax, T)
    for t in design.trails:
        x, y = _xy_km(T, C.trail_cells[t])
        ax.plot(x, y, color=CLASS_COLORS[C.trails.at[t, "rated_class"]], lw=1.4, alpha=0.9, zorder=2)
    st = C.stations
    for l in design.lifts:
        b, tp = C.lifts.at[l, "bottom"], C.lifts.at[l, "top"]
        ax.plot(st.east_m[[b, tp]] / 1000, st.north_m[[b, tp]] / 1000, color="#e66101", lw=2.2, zorder=3)
        ax.plot(st.east_m[tp] / 1000, st.north_m[tp] / 1000, "o", ms=4, color="#e66101", zorder=3)
    ax.plot(st.east_m[design.base] / 1000, st.north_m[design.base] / 1000, "*", ms=16,
            mfc="#ffd400", mec=INK, zorder=4)
    mix = metrics["mix"]
    handles = [plt.Line2D([], [], color=c, lw=2, label=f"{n.capitalize()} ({100*m:.0f}% of km)")
               for c, n, m in zip(CLASS_COLORS, CLASS_NAMES, mix)]
    handles += [plt.Line2D([], [], color="#e66101", lw=2.2, label=f"Lift ({metrics['n_lifts']})"),
                plt.Line2D([], [], marker="*", ls="", ms=12, mfc="#ffd400", mec=INK, label="Base area"),
                plt.Line2D([], [], color="#c00000", ls="--", label="Approx. ranch outline")]
    ax.legend(handles=handles, loc="lower right", framealpha=0.92, fontsize=8)
    ax.set_title(f"{title}\n{metrics['km']:.0f} km of trails, {metrics['n_runs']} runs, "
                 f"{metrics['vertical_ft']:,.0f} ft lift-served vertical", fontsize=10, color=INK)
    fig.savefig(path, dpi=180, bbox_inches="tight")
    plt.close(fig)
    return path


def frequency_map(freq: np.ndarray, C: Candidates, T: Terrain, path: Path, n_designs: int) -> Path:
    fig, ax = plt.subplots(figsize=(8, 10))
    _basemap(ax, T)
    cmap = plt.get_cmap("Blues")
    for t in np.argsort(freq):
        if freq[t] < 0.10:
            continue
        x, y = _xy_km(T, C.trail_cells[t])
        ax.plot(x, y, color=cmap(0.25 + 0.75 * freq[t]), lw=0.6 + 2.4 * freq[t], zorder=2)
    sm = plt.cm.ScalarMappable(cmap=cmap, norm=plt.Normalize(0, 1))
    cb = fig.colorbar(sm, ax=ax, shrink=0.5, pad=0.02)
    cb.set_label("Share of admissible optimal designs that include the trail")
    ax.set_title(f"Trail frequency across {n_designs} admissible weightings\n"
                 "(darker = chosen under more weightings; trails under 10% hidden)", fontsize=10, color=INK)
    fig.savefig(path, dpi=180, bbox_inches="tight")
    plt.close(fig)
    return path


def weight_bounds_plot(W: np.ndarray, admissible: np.ndarray, features, path: Path) -> Path:
    fig, ax = plt.subplots(figsize=(8, 4))
    k = len(features)
    rng = np.random.default_rng(0)
    for i in range(k):
        jit = rng.uniform(-0.18, 0.18, len(W))
        ax.scatter(W[~admissible, i], i + jit[~admissible], s=8, color="#bbbbbb", lw=0, zorder=1)
        ax.scatter(W[admissible, i], i + jit[admissible], s=10, color="#1f5fbf", lw=0, zorder=2)
        if admissible.any():
            lo, hi = np.percentile(W[admissible, i], [5, 95])
            ax.plot([lo, hi], [i + 0.3, i + 0.3], color=INK, lw=2)
    ax.set_yticks(range(k), [f.replace("_", " ") for f in features])
    ax.invert_yaxis()
    ax.set_xlabel("Weight value")
    ax.set_title("Sampled weights: blue = admissible (design looks like a real resort), grey = rejected;\n"
                 "black bar = data-implied 5-95% range", fontsize=10, color=INK)
    ax.grid(axis="x", alpha=0.3)
    fig.savefig(path, dpi=180, bbox_inches="tight")
    plt.close(fig)
    return path


def ranking_plot(table, path: Path, highlight: str, top_n: int = 20) -> Path:
    t = table.head(top_n)
    if highlight not in set(t.name):  # always show our design, even outside the top N
        t = pd.concat([t, table[table.name == highlight]])
    t = t.iloc[::-1]
    fig, ax = plt.subplots(figsize=(8, 0.32 * len(t) + 1.2))
    y = np.arange(len(t))
    is_ours = (t.name == highlight).to_numpy()
    ax.hlines(y, t.rank_p05, t.rank_p95, color=np.where(is_ours, "#e66101", "#9aa5b1"), lw=3)
    ax.plot(t.median_rank, y, "o", color=INK, ms=5)
    ax.set_yticks(y, t.name)
    for lbl, o in zip(ax.get_yticklabels(), is_ours):
        lbl.set_fontweight("bold" if o else "normal")
    ax.set_xlabel("Rank (1 = best). Dot = median rank, bar = 90% interval over random weightings")
    ax.set_title(f"Top {top_n} resorts by median rank (plus our design)", fontsize=10, color=INK)
    ax.grid(axis="x", alpha=0.3)
    fig.savefig(path, dpi=180, bbox_inches="tight")
    plt.close(fig)
    return path
