# Paper figures

`appendix_maps.py` draws two maps for the paper's Appendix B. Run from the repository root (Python 3 with numpy, scipy, matplotlib; rasterio only the first time, to download the land cover):

```bash
python3 -m models.paper_figures.appendix_maps
```

- **figures/paper/grade_bands.png:** grade at every point of the 10 m elevation grid inside the property, in the problem's color bands. Gives paper Section 3.1's shares: 32 % green, 25 % blue, 41 % black, 2 % too flat.
- **figures/paper/land_cover.png:** ESA WorldCover 2021 tree cover vs open ground inside the property, with the 8,000 ft contour. 78 % trees overall; 46 % trees at or above 8,000 ft. Data in data/land_cover_30m.csv.

The full numbers are in [results.md](results.md). These maps are for the paper only; the model does not use them.
