# Paper figures

`appendix_maps.py` draws the grade-band map for the paper's Appendix B. Run from the repository root (Python 3 with numpy and matplotlib):

```bash
python3 -m models.paper_figures.appendix_maps
```

- **figures/paper/grade_bands.png:** grade at every point of the 10 m elevation grid inside the property, in the problem's color bands. Gives paper Section 3.1's shares: 32 % green, 25 % blue, 41 % black, 2 % too flat.

The numbers are in [results.md](results.md). The map is for the paper only; the model does not use it.
