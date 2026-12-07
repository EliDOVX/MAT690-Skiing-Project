"""Step 1 - download and prepare the elevation data.

Source: AWS Terrain Tiles ("terrarium" encoding), a free public mosaic of
USGS 3DEP / NED and SRTM data. Each 256x256 PNG pixel encodes elevation as
    z = (R * 256 + G + B / 256) - 32768   [metres]
We download every tile covering config.BBOX, stitch them, then resample the
web-mercator mosaic onto a local east/north metric grid so slopes can be
computed with plain finite differences.

Run:  python -m src.dem          (from models/trail_design/)
Writes: data/cache/dem.npz  (z, x, y, lat0, lon0, kx, ky); binary cache, not
committed. The bounded-area mask is added by boundary.py.
"""
import io
import math
import urllib.request

import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates

from . import config as C

URL = "https://elevation-tiles-prod.s3.amazonaws.com/terrarium/{z}/{x}/{y}.png"
R_EARTH = 6371008.8


def lonlat_to_tile(lon, lat, z):
    """Fractional slippy-map tile coordinates."""
    n = 2 ** z
    x = (lon + 180.0) / 360.0 * n
    y = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
    return x, y


def fetch_tile(z, x, y):
    cache = C.CACHE / "tiles" / f"{z}_{x}_{y}.png"
    if not cache.exists():
        cache.parent.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(URL.format(z=z, x=x, y=y), timeout=60) as r:
            cache.write_bytes(r.read())
    rgb = np.asarray(Image.open(cache).convert("RGB"), dtype=np.float64)
    return rgb[..., 0] * 256 + rgb[..., 1] + rgb[..., 2] / 256 - 32768


def build_dem():
    b, z = C.BBOX, C.TILE_ZOOM
    x0f, y0f = lonlat_to_tile(b["lon_min"], b["lat_max"], z)
    x1f, y1f = lonlat_to_tile(b["lon_max"], b["lat_min"], z)
    xs = range(int(x0f), int(x1f) + 1)
    ys = range(int(y0f), int(y1f) + 1)
    mosaic = np.vstack([np.hstack([fetch_tile(z, x, y) for x in xs]) for y in ys])
    print(f"downloaded {len(xs) * len(ys)} tiles, mosaic {mosaic.shape}")

    # Local tangent-plane grid centred on the box (equirectangular is
    # accurate to <0.1 % over a 15 km box).
    lat0 = (b["lat_min"] + b["lat_max"]) / 2
    lon0 = (b["lon_min"] + b["lon_max"]) / 2
    kx = math.radians(1) * R_EARTH * math.cos(math.radians(lat0))  # m / deg lon
    ky = math.radians(1) * R_EARTH                                  # m / deg lat
    W = (b["lon_max"] - b["lon_min"]) * kx
    H = (b["lat_max"] - b["lat_min"]) * ky
    x = np.arange(-W / 2, W / 2, C.GRID_RES_M)
    y = np.arange(-H / 2, H / 2, C.GRID_RES_M)
    X, Y = np.meshgrid(x, y)               # row = north index, col = east
    LON = lon0 + X / kx
    LAT = lat0 + Y / ky

    tx, ty = np.vectorize(lonlat_to_tile)(LON, LAT, z)
    px = (tx - xs[0]) * 256 - 0.5          # pixel centres
    py = (ty - ys[0]) * 256 - 0.5
    Z = map_coordinates(mosaic, [py, px], order=1, mode="nearest")

    C.CACHE.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(C.CACHE / "dem.npz", z=Z.astype(np.float32), x=x, y=y,
                        lat0=lat0, lon0=lon0, kx=kx, ky=ky)
    print(f"grid {Z.shape} at {C.GRID_RES_M} m, elev {Z.min():.0f}-{Z.max():.0f} m")


def load_dem():
    """DEM plus the bounded-area mask (built on first use)."""
    if not (C.CACHE / "dem.npz").exists():
        build_dem()
    d = np.load(C.CACHE / "dem.npz")
    dem = {k: d[k] for k in d.files}
    if not (C.CACHE / "mask.npy").exists():
        from .boundary import build_boundary
        build_boundary(dem)
    dem["mask"] = np.load(C.CACHE / "mask.npy")
    return dem


if __name__ == "__main__":
    build_dem()
