"""Maps of the phase 1 layout: a plan view and 3D views of the mountain colored by grade.

Run from the repo root, after models/layout/layout.py:
    python models/layout/plots.py
Writes figures/layout/layout_map.png, layout_3d_from_north.png, layout_3d_from_east.png and,
if the plotly package is installed, figures/layout/layout_3d.html (interactive, opens in a browser;
it loads plotly's script from the web).

Colors are the problem's grade bands for the grade a skier meets on a trail (A76): the steepest grade
of each cell (after the light smoothing in models/development_area/terrain.py) times cos(30 deg),
because a trail may run up to 30 deg off the fall line. Green under 25 %, blue 25-40 %, black 40-80 %
(over 80 %: dark grey, too steep to ski, A41). Below the mountain height (A78) the colors are faded.
Inside the ranch but outside the valid area: pale red. Thin dotted lines show which lift's runs each
lift starts from (A77).
"""
import sys
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LightSource, ListedColormap, to_rgba

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "models" / "development_area"))
import terrain  # noqa: E402

FIG = REPO / "figures" / "layout"
FIG.mkdir(parents=True, exist_ok=True)
d = terrain.load()
z, g, mask, x, y = d["z"], d["grade"], d["mask"], d["x"], d["y"]
a = np.load(terrain.CACHE.parent / "development_area_main.npz")
keep, base_pt = a["keep"], tuple(a["base_point"])
L = np.load(terrain.CACHE.parent / "layout.npz")
pi, pj, lifts, levels, names = L["pi"], L["pj"], L["lifts"], L["levels"], L["names"]
parent_lift, TRAV, Z_T = L["parent_lift"], float(L["traverse_deg"]), float(L["z_t"])
X, Y = np.meshgrid(x, y)

COL = {"flat": "#c8c8c8", "green": "#2e9e44", "blue": "#1f5fd1", "black": "#2b2b2b", "cliff": "#6e6e6e",
       "dropped": "#f2b8b8", "outside": "#ececec",
       "green_low": "#b5dcbd", "blue_low": "#b3c8ee", "black_low": "#a9a9a9"}   # faded: below mountain height
LIFT_COL = {"green": "#ffd400", "blue": "#ff8c00", "black": "#e0115f"}   # lifts drawn bright on the terrain
ge = g * np.cos(np.radians(TRAV))                       # grade a skier meets on a trail (A76)
low = z < Z_T
cls = np.select([~mask, ~keep, low & (ge < 0.25), low & (ge < 0.40), low & (ge <= 0.80),
                 ge < 0.25, ge < 0.40, ge <= 0.80], [0, 1, 2, 3, 4, 5, 6, 7], 8)   # 0 outside .. 8 cliff
CLASSES = ("outside", "dropped", "green_low", "blue_low", "black_low", "green", "blue", "black", "cliff")
cmap = ListedColormap([COL[k] for k in CLASSES])
ys_, xs_ = np.nonzero(mask)
win = (slice(max(ys_.min() - 30, 0), ys_.max() + 30), slice(max(xs_.min() - 40, 0), xs_.max() + 40))
ys3, xs3 = np.nonzero(keep)                              # 3D views: the valid area plus about 600 m
win3 = (slice(max(ys3.min() - 60, 0), ys3.max() + 60), slice(max(xs3.min() - 80, 0), xs3.max() + 80))
LS = LightSource(azdeg=315, altdeg=40)                   # hillshade so the shape shows through the colors


def legend_handles(ax):
    for k, lab in (("green", "green, under 25 %"), ("blue", "blue, 25-40 %"), ("black", "black, 40-80 %"),
                   ("cliff", "over 80 % (too steep)"), ("green_low", "faded: below mountain height"),
                   ("dropped", "ranch, outside valid area")):
        ax.plot([], [], "s", color=COL[k], ms=9, label=lab)
    for lv, c in LIFT_COL.items():
        ax.plot([], [], "-", color=c, lw=2.5, label=f"{lv} lift")
    ax.plot([], [], "*", color="gold", mec="k", ms=12, label="base")


# ---------------------------------------------------------------- plan view
fig, ax = plt.subplots(figsize=(8, 11))
ax.imshow(cls, origin="lower", cmap=cmap, vmin=-0.5, vmax=8.5, extent=[x[0], x[-1], y[0], y[-1]],
          interpolation="nearest")
ax.contour(x, y, z, levels=np.arange(1500, 3000, 100), colors="#8a6d3b", linewidths=0.3)
ax.contour(x, y, z, levels=[Z_T], colors="#ff00ff", linewidths=1.2, linestyles="--")
for (b, t), q in zip(lifts, parent_lift):                 # which lift's runs each lift starts from
    if q >= 0:
        tq = lifts[q][1]
        ax.plot([X[pi[tq], pj[tq]], X[pi[b], pj[b]]], [Y[pi[tq], pj[tq]], Y[pi[b], pj[b]]], ":", color="k", lw=0.9)
for (b, t), lv, nm in zip(lifts, levels, names):
    ax.plot([X[pi[b], pj[b]], X[pi[t], pj[t]]], [Y[pi[b], pj[b]], Y[pi[t], pj[t]]], "-",
            color=LIFT_COL[str(lv)], lw=2.5, solid_capstyle="round", path_effects=None)
    ax.plot(X[pi[t], pj[t]], Y[pi[t], pj[t]], "o", color=LIFT_COL[str(lv)], mec="k", ms=5)
    ax.annotate(str(nm), (X[pi[t], pj[t]], Y[pi[t], pj[t]]), xytext=(4, 3), textcoords="offset points",
                fontsize=7, color="k", bbox=dict(boxstyle="round,pad=0.1", fc="white", ec="none", alpha=0.8))
ax.plot(X[base_pt], Y[base_pt], "*", color="gold", mec="k", ms=18, zorder=5)
ax.plot([], [], "--", color="#ff00ff", label=f"mountain height, {Z_T:,.0f} m")
ax.plot([], [], ":", color="k", label="skied from that lift's top to this lift's bottom")
legend_handles(ax)
ax.legend(loc="lower left", fontsize=7.5, framealpha=0.95)
ax.set_xlim(x[win[1].start], x[min(win[1].stop, len(x) - 1)])
ax.set_ylim(y[win[0].start], y[min(win[0].stop, len(y) - 1)])
ax.set_aspect("equal")
ax.set_xlabel("east (m)")
ax.set_ylabel("north (m)")
ax.set_title(f"Phase 1 layout: {len(lifts)} connected lifts chosen by the greedy rule\n"
             f"(G green, B blue, K black lifts; colors: grade on a trail up to {TRAV:.0f}° off the fall line)")
fig.tight_layout()
fig.savefig(FIG / "layout_map.png", dpi=130)
plt.close(fig)

# ---------------------------------------------------------------- 3D views (matplotlib)
s = 3                                                     # every 3rd cell: about 23 m x 31 m
ZW, XW, YW, CW = (arr[win3][::s, ::s] for arr in (z, X, Y, cls))
rgb = np.array([to_rgba(cmap.colors[int(c)])[:3] for c in CW.ravel()]).reshape(CW.shape + (3,))
fc = LS.shade_rgb(rgb, ZW, vert_exag=1.5, dx=s * d["dx"], dy=s * d["dy"], blend_mode="soft")
EXAG = 1.5
for view, (elev, azim) in {"from_north": (28, 75), "from_east": (25, 5)}.items():
    fig = plt.figure(figsize=(11, 9))
    ax = fig.add_subplot(projection="3d")
    ax.plot_surface(XW, YW, ZW, facecolors=fc, rstride=1, cstride=1, linewidth=0, antialiased=False, shade=False)
    for (b, t), lv, nm in zip(lifts, levels, names):
        xb, yb, xt, yt = X[pi[b], pj[b]], Y[pi[b], pj[b]], X[pi[t], pj[t]], Y[pi[t], pj[t]]
        zb_, zt_ = z[pi[b], pj[b]] + 25, z[pi[t], pj[t]] + 25
        ax.plot([xb, xt], [yb, yt], [zb_, zt_], color=LIFT_COL[str(lv)], lw=2.5, zorder=10)
        ax.text(xt, yt, zt_ + 40, str(nm), fontsize=7, zorder=11)
    ax.scatter([X[base_pt]], [Y[base_pt]], [z[base_pt] + 40], marker="*", s=250, color="gold", edgecolor="k", zorder=12)
    rx, ry = XW.max() - XW.min(), YW.max() - YW.min()
    ax.set_box_aspect((rx, ry, (ZW.max() - ZW.min()) * EXAG))
    ax.view_init(elev=elev, azim=azim)
    ax.set_xlabel("east (m)")
    ax.set_ylabel("north (m)")
    ax.set_zlabel("elevation (m)")
    legend_handles(ax)
    ax.legend(loc="upper left", fontsize=8)
    ax.set_title(f"The valid area in 3D, colored by grade on a trail, with the {len(lifts)} lifts "
                 f"(G green, B blue, K black; vertical exaggeration {EXAG}x)")
    fig.tight_layout()
    fig.savefig(FIG / f"layout_3d_{view}.png", dpi=120)
    plt.close(fig)

# ---------------------------------------------------------------- interactive 3D (plotly, optional)
try:
    import plotly.graph_objects as go
except ImportError:
    print("plotly not installed: skipped figures/layout/layout_3d.html")
else:
    s2 = 4
    ZI, XI, YI, CI = (arr[win3][::s2, ::s2] for arr in (z, X, Y, cls))
    ZI, XI, YI = np.round(ZI, 0), np.round(XI, 0), np.round(YI, 0)   # whole metres keep the file small
    steps = []
    nc = len(CLASSES)
    for k in range(nc):                                  # stepwise colorscale: one flat color per class
        steps += [[k / nc, cmap.colors[k]], [(k + 1) / nc, cmap.colors[k]]]
    data = [go.Surface(x=XI, y=YI, z=ZI, surfacecolor=CI, cmin=-0.5, cmax=nc - 0.5, colorscale=steps,
                       showscale=False, hoverinfo="z", lighting=dict(ambient=0.75, diffuse=0.6))]
    for (b, t), lv, nm in zip(lifts, levels, names):
        data.append(go.Scatter3d(
            x=[X[pi[b], pj[b]], X[pi[t], pj[t]]], y=[Y[pi[b], pj[b]], Y[pi[t], pj[t]]],
            z=[z[pi[b], pj[b]] + 25, z[pi[t], pj[t]] + 25], mode="lines+text", text=["", str(nm)],
            line=dict(color=LIFT_COL[str(lv)], width=7), name=f"{nm} ({lv})", textfont=dict(size=11)))
    data.append(go.Scatter3d(x=[X[base_pt]], y=[Y[base_pt]], z=[z[base_pt] + 40], mode="markers+text",
                             text=["base"], marker=dict(size=8, color="gold", symbol="diamond"), name="base"))
    rx, ry = XI.max() - XI.min(), YI.max() - YI.min()
    fig = go.Figure(data)
    fig.update_layout(
        title="Phase 1 layout in 3D (green/blue/black = grade on a trail; faded = below the mountain height; "
              "pale red = ranch outside the valid area; lifts: yellow green, orange blue, pink black; vertical x1.5)",
        scene=dict(aspectmode="manual", aspectratio=dict(x=rx / ry, y=1, z=(ZI.max() - ZI.min()) * EXAG / ry),
                   xaxis_title="east (m)", yaxis_title="north (m)", zaxis_title="elevation (m)"),
        margin=dict(l=0, r=0, t=40, b=0))
    fig.write_html(FIG / "layout_3d.html", include_plotlyjs="cdn")
    print("wrote", FIG / "layout_3d.html")
