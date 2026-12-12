> **DEVELOPMENT VALUES, NOT RESULTS: this run used dev_values.py for values docs/ASSUMPTIONS.md marks [INCOMPLETE].**

# Layout check: `layout_dev.csv`

Made by `python3 -m models.resort.optimization.check_layout --dev`. Routes drawn one at a time on the empty map.

## Easiest route color, platform to terminal

| platform | base | T1 | T2 |
|---|---|---|---|
| P1 summit | black | black | black |
| P2 beginner | green | none | none |
| P3 north ridge | blue | green | none |
| P4 middle ridge | none | blue | blue |

## Each lift's way back down to its own bottom

| lift | easiest way back down |
|---|---|
| base to P1 summit | black |
| base to P2 beginner | green |
| base to P3 north ridge | blue |
| T1 to P3 north ridge | green |
| T1 to P4 middle ridge | blue |
| T2 to P4 middle ridge | blue |

## Access from the base (hardest color on the easiest way there)

| place | access |
|---|---|
| P1 summit | lift only |
| P2 beginner | lift only |
| P3 north ridge | lift only |
| P4 middle ridge | green |
| base | lift only |
| T1 | green |
| T2 | blue |
