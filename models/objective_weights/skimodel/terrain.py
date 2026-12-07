"""
Terrain: load the 30 m elevation grid and derive the per-cell layers the model uses.

Input CSV columns (built in an earlier step from USGS 3DEP data, see README):
    lat, lon, east_m, north_m, elev_m, elev_ft, slope_pct, aspect_deg, in_ranch_outline

Grid convention used everywhere in the package:
    row index i grows NORTHWARD  (i = (north_m - north_min) / cell)
    col index j grows EASTWARD   (j = (east_m  - east_min)  / cell)
    a cell's flat id is  i * ncols + j
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy.ndimage import binary_dilation

from .config import Config


@dataclass
class Terrain:
    elev: np.ndarray        # (nrows, ncols) metres
    slope: np.ndarray       # percent grade of the fall line
    aspect: np.ndarray      # degrees, direction the slope faces (0 = north)
    ranch: np.ndarray       # bool, inside the approximate ranch outline
    usable: np.ndarray      # bool, ranch outline + small buffer: where trails/lifts may go
    snow: np.ndarray        # 0..1 snow-holding index (higher = better)
    east0: float            # east_m of column 0
    north0: float           # north_m of row 0
    lat: np.ndarray         # (nrows, ncols) for plotting / export
    lon: np.ndarray
    cell: float

    @property
    def shape(self) -> tuple[int, int]:
        return self.elev.shape

    def flat(self, i, j):
        return np.asarray(i) * self.shape[1] + np.asarray(j)

    def ij(self, flat_id):
        return np.divmod(np.asarray(flat_id), self.shape[1])

    def xy(self, flat_id):
        """Return (east_m, north_m) of cell centres."""
        i, j = self.ij(flat_id)
        return self.east0 + j * self.cell, self.north0 + i * self.cell


def snow_index(elev: np.ndarray, aspect: np.ndarray, mask: np.ndarray, cfg: Config) -> np.ndarray:
    """
    0..1 score for how well a cell holds snow.

        snow = a * elevation_rank + (1 - a) * aspect_score
        elevation_rank = (z - z_min) / (z_max - z_min) over the ranch
        aspect_score   = (1 + cos(aspect - best_aspect)) / 2   (1 = faces NNE, 0 = faces SSW)

    North/north-east faces get less sun and hold snow longest in the northern Wasatch;
    higher terrain is colder and gets more orographic snowfall.
    """
    o = cfg.objective
    z = elev[mask]
    elev_rank = np.clip((elev - z.min()) / (z.max() - z.min()), 0, 1)
    aspect_score = (1 + np.cos(np.radians(aspect - o.snow_aspect_best_deg))) / 2
    return o.snow_elev_weight * elev_rank + (1 - o.snow_elev_weight) * aspect_score


def load_terrain(cfg: Config) -> Terrain:
    t = cfg.terrain
    df = pd.read_csv(t.dem_csv)
    e0, n0 = df.east_m.min(), df.north_m.min()
    j = np.round((df.east_m - e0) / t.cell_m).astype(int).to_numpy()
    i = np.round((df.north_m - n0) / t.cell_m).astype(int).to_numpy()
    shape = (i.max() + 1, j.max() + 1)

    def grid(col, dtype=float):
        a = np.full(shape, np.nan if dtype is float else 0, dtype=dtype)
        a[i, j] = df[col].to_numpy()
        return a

    elev, slope, aspect = grid("elev_m"), grid("slope_pct"), grid("aspect_deg")
    ranch = grid("in_ranch_outline", int).astype(bool)
    usable = binary_dilation(ranch, iterations=t.outline_buffer_cells)
    return Terrain(
        elev=elev, slope=slope, aspect=aspect, ranch=ranch, usable=usable,
        snow=snow_index(elev, aspect, ranch, cfg),
        east0=float(e0), north0=float(n0),
        lat=grid("lat"), lon=grid("lon"), cell=t.cell_m,
    )
