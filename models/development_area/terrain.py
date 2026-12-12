"""Load the team's two data files (A37 elevation, A38 boundary) as arrays for this analysis.

- Elevation: data/elevation_10m_grid.csv (USGS 3DEP 1/3 arc-second), on its native grid.
- Boundary:  data/ranch_boundary_geopdf.csv, union of the three main shapes minus the outparcel.
- Local coordinates: metres east (x) and north (y) of the grid's south-west cell, from latitude and
  longitude by the A37 formula (dx = R cos(mean lat) dlon, dy = R dlat, R = 6,371,000 m).
- Grade: fall-line grade |grad z| (m/m) after a 3 x 3 cell moving average (about 23 m x 31 m),
  so single noisy cells don't set it. Central differences with the true cell spacing.

The result is cached in data/cache/ (git-ignored) because reading the CSV takes about 20 s.
"""
from pathlib import Path

import numpy as np
import pandas as pd
from matplotlib.path import Path as Poly
from scipy import ndimage as ndi

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "data" / "cache" / "development_area_terrain.npz"
R_EARTH = 6_371_000.0
MAIN_SHAPES = ("main_south_and_centre", "main_northwest_block", "main_north_strip")


def _build():
    g = pd.read_csv(REPO / "data" / "elevation_10m_grid.csv", index_col=0)
    lat = g.index.to_numpy(float)[::-1]                 # flip so row 0 is the south edge
    lon = g.columns.to_numpy(float)
    z = g.to_numpy(float)[::-1]
    phi = np.radians(lat.mean())
    x = R_EARTH * np.cos(phi) * np.radians(lon - lon[0])
    y = R_EARTH * np.radians(lat - lat[0])
    b = pd.read_csv(REPO / "data" / "ranch_boundary_geopdf.csv")
    LON, LAT = np.meshgrid(lon, lat)
    pts = np.c_[LON.ravel(), LAT.ravel()]
    inside = lambda s: Poly(b.loc[b["shape"] == s, ["lon", "lat"]].to_numpy()).contains_points(pts).reshape(z.shape)
    mask = np.zeros(z.shape, bool)
    for s in MAIN_SHAPES:
        mask |= inside(s)
    mask &= ~inside("outparcel")
    np.savez_compressed(CACHE, z=z, x=x, y=y, lat=lat, lon=lon, mask=mask)


def load():
    if not CACHE.exists():
        CACHE.parent.mkdir(parents=True, exist_ok=True)
        _build()
    d = dict(np.load(CACHE))
    dx, dy = float(np.diff(d["x"]).mean()), float(np.diff(d["y"]).mean())
    zs = ndi.uniform_filter(d["z"], 3)
    gy, gx = np.gradient(zs, dy, dx)
    d.update(dx=dx, dy=dy, grade=np.hypot(gx, gy), cell_m2=dx * dy)
    return d


def ellipse(radius_m, dx, dy):
    """Cells within radius_m of the centre cell, on a grid with spacing dx (east) by dy (north)."""
    rj, ri = int(radius_m // dx), int(radius_m // dy)
    i, j = np.mgrid[-ri:ri + 1, -rj:rj + 1]
    return (i * dy) ** 2 + (j * dx) ** 2 <= radius_m ** 2
