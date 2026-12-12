"""The ground the model works on: a square metric grid with elevation, the property
mask, the distance to the property's edge, and the keep-out zones around lift bottoms.

Coordinates are local metres: x east and y north of (lon0, lat0), with an
equirectangular projection (m per degree from a sphere of radius 6,371,008.8 m at
lat0). Over the ranch (about 6 by 17 km) this is accurate to well under 0.1 %, the
same approach as models/trail_design/src/dem.py.

Grid cell (i, j) has its centre at x = x0 + j * h, y = y0 + i * h (row i increases
northward). Elevation between cell centres is bilinear.
"""
import csv

import numpy as np
from scipy import ndimage as ndi

R_EARTH = 6371008.8


class Terrain:
    def __init__(self, z, x0, y0, h, mask=None, lon0=0.0, lat0=0.0):
        self.z = np.asarray(z, dtype=np.float64)
        self.x0, self.y0, self.h = float(x0), float(y0), float(h)
        self.ny, self.nx = self.z.shape
        self.mask = np.ones(self.z.shape, bool) if mask is None else np.asarray(mask, bool)
        # distance (m) from each cell centre to the nearest cell outside the property
        self.inside_dist = ndi.distance_transform_edt(self.mask) * self.h
        self.lon0, self.lat0 = lon0, lat0
        self.ky = np.radians(1) * R_EARTH
        self.kx = self.ky * np.cos(np.radians(lat0))
        self.keepout = np.zeros(self.z.shape, np.int32)   # 0, or lift-bottom id + 1

    # --- coordinates -------------------------------------------------------------
    def to_ij(self, x, y):
        return (np.asarray(y) - self.y0) / self.h, (np.asarray(x) - self.x0) / self.h

    def cell_xy(self, flat):
        i, j = np.divmod(np.asarray(flat), self.nx)
        return self.x0 + j * self.h, self.y0 + i * self.h

    def lonlat(self, x, y):
        return self.lon0 + np.asarray(x) / self.kx, self.lat0 + np.asarray(y) / self.ky

    def xy(self, lon, lat):
        return (np.asarray(lon) - self.lon0) * self.kx, (np.asarray(lat) - self.lat0) * self.ky

    # --- lookups ------------------------------------------------------------------
    def _bilinear(self, grid, x, y):
        i, j = self.to_ij(x, y)
        i = np.clip(i, 0, self.ny - 1.000001)
        j = np.clip(j, 0, self.nx - 1.000001)
        i0, j0 = np.floor(i).astype(int), np.floor(j).astype(int)
        di, dj = i - i0, j - j0
        return (grid[i0, j0] * (1 - di) * (1 - dj) + grid[i0 + 1, j0] * di * (1 - dj)
                + grid[i0, j0 + 1] * (1 - di) * dj + grid[i0 + 1, j0 + 1] * di * dj)

    def elev(self, x, y):
        return self._bilinear(self.z, x, y)

    def edge_dist(self, x, y):
        """Distance (m) from a point to the property's edge; 0 outside or off the grid."""
        i, j = self.to_ij(x, y)
        ok = (i >= 0) & (j >= 0) & (i <= self.ny - 1) & (j <= self.nx - 1)
        d = self._bilinear(self.inside_dist, x, y)
        return np.where(ok, d, 0.0)

    def downhill(self, x, y):
        """Unit vector of steepest descent at a point (finite differences, one cell)."""
        e = self.h
        gx = (self.elev(x + e, y) - self.elev(x - e, y)) / (2 * e)
        gy = (self.elev(x, y + e) - self.elev(x, y - e)) / (2 * e)
        n = np.hypot(gx, gy) + 1e-12
        return -gx / n, -gy / n

    def set_keepout(self, bottoms, radius):
        """bottoms: list of (id, x, y). Marks cells within radius of each."""
        self.keepout[:] = 0
        Y, X = np.mgrid[0:self.ny, 0:self.nx]
        for k, bx, by in bottoms:
            d2 = (self.x0 + X * self.h - bx) ** 2 + (self.y0 + Y * self.h - by) ** 2
            self.keepout[d2 <= radius ** 2] = k + 1


# ---------------------------------------------------------------------------------
# Building the real terrain (inputs chosen by A37 and A38)
# ---------------------------------------------------------------------------------

def _read_boundary(path):
    shapes = {}
    with open(path) as f:
        for r in csv.DictReader(f):
            shapes.setdefault(r["shape"], []).append((float(r["lon"]), float(r["lat"])))
    return shapes


def load_terrain(settings):
    """Terrain from the elevation data and boundary named in the settings.

    usgs_10m: data/elevation_10m_grid.csv (USGS 3DEP 1/3 arc-second, docs/notes/
    elevation_data.md), bilinearly resampled onto square cells of GRID_M metres.
    geopdf: data/ranch_boundary_geopdf.csv, the topo map's own vector outline; the
    property is every parcel (main and detached) minus the outparcel.
    """
    settings.require("ELEVATION_SOURCE", "GRID_M", "BOUNDARY_SOURCE")
    assert settings.ELEVATION_SOURCE == "usgs_10m", settings.ELEVATION_SOURCE
    assert settings.BOUNDARY_SOURCE == "geopdf", settings.BOUNDARY_SOURCE
    h = float(settings.GRID_M)
    cache = settings.CACHE / f"resort_terrain_{settings.ELEVATION_SOURCE}_{h:g}m.npz"
    if cache.exists():
        d = np.load(cache)
        t = Terrain(d["z"], float(d["x0"]), float(d["y0"]), h, d["mask"],
                    float(d["lon0"]), float(d["lat0"]))
        return t

    from matplotlib.path import Path
    from scipy.ndimage import map_coordinates
    # elevation_10m_grid.csv: header "lat \ lon", then column longitudes; each row is
    # a latitude followed by elevations (m). Rows run north to south.
    with open(settings.DATA / "elevation_10m_grid.csv") as f:
        lons = np.array(f.readline().strip().split(",")[1:], float)
    arr = np.loadtxt(settings.DATA / "elevation_10m_grid.csv", delimiter=",", skiprows=1)
    lats, zz = arr[:, 0], arr[:, 1:]
    shapes = _read_boundary(settings.DATA / "ranch_boundary_geopdf.csv")
    allpts = np.array([p for s in shapes.values() for p in s])
    lon0 = float(allpts[:, 0].mean())
    lat0 = float(allpts[:, 1].mean())
    ky = np.radians(1) * R_EARTH
    kx = ky * np.cos(np.radians(lat0))
    # the metric grid covers the data's extent, trimmed to whole cells
    xmin, xmax = (lons.min() - lon0) * kx, (lons.max() - lon0) * kx
    ymin, ymax = (lats.min() - lat0) * ky, (lats.max() - lat0) * ky
    xs = np.arange(np.ceil(xmin / h) * h, xmax, h)
    ys = np.arange(np.ceil(ymin / h) * h, ymax, h)
    X, Y = np.meshgrid(xs, ys)
    LON, LAT = lon0 + X / kx, lat0 + Y / ky
    cj = (LON - lons[0]) / (lons[1] - lons[0])
    ci = (LAT - lats[0]) / (lats[1] - lats[0])
    z = map_coordinates(zz, [ci, cj], order=1, mode="nearest")
    pts = np.column_stack([X.ravel(), Y.ravel()])
    inside = np.zeros(len(pts), bool)
    out = np.zeros(len(pts), bool)
    for name, ll in shapes.items():
        ll = np.array(ll)
        poly = np.column_stack([(ll[:, 0] - lon0) * kx, (ll[:, 1] - lat0) * ky])
        hit = Path(poly).contains_points(pts)
        if name == "outparcel":
            out |= hit
        else:
            inside |= hit
    mask = (inside & ~out).reshape(X.shape)
    settings.CACHE.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(cache, z=z.astype(np.float32), mask=mask, x0=xs[0], y0=ys[0],
                        lon0=lon0, lat0=lat0)
    return Terrain(z, xs[0], ys[0], h, mask, lon0, lat0)
