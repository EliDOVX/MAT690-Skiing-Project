# Derived data

| File | Made by | Contents |
|---|---|---|
| `georeference.csv` | `models/trail_design/src/boundary.py` | How `WasatchPeaksTopoMap.pdf` was placed on the ground. Columns: `quantity`, `value`, `note`. Includes map scale (m per pixel at 220 dpi), the fitted offset, traced area (acres) and the elevation range inside the boundary. |
| `bounded_area_outline.csv` | `models/trail_design/src/boundary.py` | Ranch outline traced from the topo map, as lon/lat vertices. Columns: `ring` (0 = the outer edge; higher numbers are separate rings, such as the outparcel hole), `vertex` (order around the ring), `lon`, `lat` (decimal degrees, WGS84). |
| `cache/` | `models/trail_design/src/dem.py`, `boundary.py` | Downloaded elevation tiles and binary arrays. Not committed; rebuilt by running the model. |

Elevation source: AWS Terrain Tiles (https://registry.opendata.aws/terrain-tiles/),
a public mosaic of USGS 3DEP / NED and SRTM data.
