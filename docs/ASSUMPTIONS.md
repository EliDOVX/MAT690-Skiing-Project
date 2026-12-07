# Modeling assumptions

Number them sequentially and never reuse a number. If an assumption is dropped, mark it **[RETIRED]** with the reason instead of deleting it.

Format:
```
### A1. <short statement>
- Justification:
- Source (if any):
- Used by:
- Added by / date:
```

### A1. The ground surface is represented by AWS Terrain Tiles resampled to a 15 m grid in local flat (east/north metre) coordinates.
- Justification: Public, free, and about 14 m native resolution here. Over a ~25 km box the flat-earth (equirectangular) error is under 0.1 %. The highest cell, 2,957 m, matches Thurston Peak (2,958 m).
- Source (if any): https://registry.opendata.aws/terrain-tiles/ (USGS 3DEP / NED, SRTM)
- Used by: models/trail_design
- Added by / date: Claude (vigilant-mccarthy session) 2026-12-07

### A2. Trails may use only the main ranch parcel outlined on WasatchPeaksTopoMap.pdf, minus the outparcel; the three small detached parcels are left out.
- Justification: The detached squares are about 17 acres each and isolated, too small to ski. The outparcel is marked as not part of the ranch. The traced area (13,503 acres) and the relief inside it (4,757 ft) match the problem statement (almost 13,000 acres, 4,750 ft drop).
- Source (if any): WasatchPeaksTopoMap.pdf; docs/PROBLEM.md
- Used by: models/trail_design
- Added by / date: Claude (vigilant-mccarthy session) 2026-12-07

### A3. The topographic map is north-up, and its thin red grid lines are Public Land Survey section lines exactly 1 mile apart.
- Justification: Section lines are surveyed 1 mile apart on north-south / east-west lines. The measured spacing is identical in both directions (186 px at 220 dpi), which is consistent with a north-up map at uniform scale. The position fit from stream lines lands within 85 m of the Francis Peak anchor.
- Source (if any): US Public Land Survey System conventions
- Used by: models/trail_design (boundary.py)
- Added by / date: Claude (vigilant-mccarthy session) 2026-12-07

### A4. A trail's slope rating is set by its steepest 50 m stretch (mean grade over the stretch), not its steepest single point.
- Justification: The problem says a trail is rated by its most difficult part. A 50 m window (several DEM cells) keeps single-cell elevation noise from setting the rating.
- Source (if any): docs/PROBLEM.md (note on difficulty)
- Used by: models/trail_design (grading.py)
- Added by / date: Claude (vigilant-mccarthy session) 2026-12-07

### A5. Turns add difficulty only beyond 90 degrees of heading change within 50 m, in proportion to the grade where the turn happens; difficulty D = G_max + 0.5 K_max + 0.5 R.
- Justification: The problem lists sharpest turns and roughness as secondary factors. Gentle curves are normal on every trail, and a hairpin on a flat traverse is easy. The 0.5 weights are a judgement call, not calibrated.
- Source (if any): docs/PROBLEM.md (note on difficulty)
- Used by: models/trail_design (grading.py)
- Added by / date: Claude (vigilant-mccarthy session) 2026-12-07

### A6. Every trail is 40 m wide and groomed.
- Justification: Keeps width and grooming out of the rating, so ratings depend on terrain alone. 40 m is used only to measure overlap between trails.
- Source (if any): none (modeling choice)
- Used by: models/trail_design
- Added by / date: Claude (vigilant-mccarthy session) 2026-12-07

### A7. Trails start from a 450 m lattice of points over the upper 65 % (by elevation) of the bounded area.
- Justification: Stands in for lift-top locations without designing a lift network. The spacing gives about 180 start points, enough for trails to cover the mountain.
- Source (if any): none (modeling choice)
- Used by: models/trail_design (trails.py)
- Added by / date: Claude (vigilant-mccarthy session) 2026-12-07

### A8. Skiable ground has a grade between 6 % and 100 %; trails only go downhill.
- Justification: 6 % is the problem's lower bound for a beginner slope; below it skiers must pole. Above 100 % (45 degrees) is treated as a cliff.
- Source (if any): docs/PROBLEM.md (note on difficulty)
- Used by: models/trail_design (trails.py)
- Added by / date: Claude (vigilant-mccarthy session) 2026-12-07

### A9. A design can host the Olympic alpine events if five distinct black trails have vertical drops in these windows: downhill men 800 to 1,100 m, downhill women 450 to 800 m, super-G 400 to 650 m, giant slalom 250 to 450 m, slalom 140 to 220 m.
- Justification: Vertical drop is the main course requirement in the alpine competition rules. Other requirements (course width, gates, finish area) are left out.
- Source (if any): International Ski Federation (FIS), International Ski Competition Rules, alpine course specifications
- Used by: models/trail_design (objective.py)
- Added by / date: Claude (vigilant-mccarthy session) 2026-12-07

### A10. The 20 / 40 / 40 difficulty split is measured as a share of total trail length, not of trail count.
- Justification: The 160 km requirement is also about length, and counting short trails equally with long ones would misstate how much terrain each level gets. Using count instead is a one-line change in objective.py.
- Source (if any): none (interpretation of docs/PROBLEM.md)
- Used by: models/trail_design (objective.py)
- Added by / date: Claude (vigilant-mccarthy session) 2026-12-07
