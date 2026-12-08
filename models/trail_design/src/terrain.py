"""Terrain helpers: bilinear elevation lookup, slope and aspect grids."""
import numpy as np


class Terrain:
    def __init__(self, dem):
        self.z = dem["z"].astype(np.float64)
        self.x, self.y = dem["x"], dem["y"]
        self.mask = dem["mask"].astype(bool)
        self.h = float(self.x[1] - self.x[0])
        gy, gx = np.gradient(self.z, self.h)       # dz/dnorth, dz/deast
        self.slope = np.hypot(gx, gy)              # rise / run (percent / 100)
        # aspect = compass bearing the slope FACES (downhill direction), deg
        self.aspect = (np.degrees(np.arctan2(-gx, -gy)) + 360) % 360

    # --- grid <-> metric coordinates -------------------------------------
    def to_ij(self, px, py):
        return (np.asarray(py) - self.y[0]) / self.h, (np.asarray(px) - self.x[0]) / self.h

    def inside(self, px, py):
        i, j = self.to_ij(px, py)
        ok = (i >= 0) & (j >= 0) & (i < self.z.shape[0] - 1) & (j < self.z.shape[1] - 1)
        ii = np.clip(np.round(i).astype(int), 0, self.z.shape[0] - 1)
        jj = np.clip(np.round(j).astype(int), 0, self.z.shape[1] - 1)
        return ok & self.mask[ii, jj]

    def _bilinear(self, grid, px, py):
        i, j = self.to_ij(px, py)
        i = np.clip(i, 0, grid.shape[0] - 1.000001)
        j = np.clip(j, 0, grid.shape[1] - 1.000001)
        i0, j0 = np.floor(i).astype(int), np.floor(j).astype(int)
        di, dj = i - i0, j - j0
        return (grid[i0, j0] * (1 - di) * (1 - dj) + grid[i0 + 1, j0] * di * (1 - dj)
                + grid[i0, j0 + 1] * (1 - di) * dj + grid[i0 + 1, j0 + 1] * di * dj)

    def elev(self, px, py):
        return self._bilinear(self.z, px, py)

    def nearest(self, grid, px, py):
        i, j = self.to_ij(px, py)
        i = np.clip(np.round(i).astype(int), 0, grid.shape[0] - 1)
        j = np.clip(np.round(j).astype(int), 0, grid.shape[1] - 1)
        return grid[i, j]
