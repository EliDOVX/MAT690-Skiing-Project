> **DEVELOPMENT VALUES, NOT RESULTS: this run used dev_values.py for values docs/ASSUMPTIONS.md marks [INCOMPLETE].**

# Layout check: `layout_dev.csv`

Made by `python3 -m models.resort.optimization.check_layout --dev`. Routes drawn one at a time on the empty map.

## Easiest route color, platform to terminal

| platform | base | T1 | T2 | T3 | T4 | T5 | T6 |
|---|---|---|---|---|---|---|---|
| P1 summit | black | black | black | blue | black | none | none |
| P2 beginner | green | none | none | none | none | none | none |
| P3 north ridge | blue | green | green | none | none | none | none |
| P4 middle ridge | none | blue | none | blue | black | none | none |
| P5 south ridge | none | none | none | none | blue | blue | none |
| P6 far-south ridge | none | none | none | none | none | none | blue |
| P7 south summit | none | none | none | none | none | none | blue |
| P8 green ridge | none | green | blue | none | none | none | none |

## Each lift's way back down to its own bottom

| lift | easiest way back down |
|---|---|
| base to P1 summit | black |
| base to P2 beginner | green |
| base to P3 north ridge | blue |
| base to P8 green ridge | none |
| T1 to P3 north ridge | green |
| T1 to P4 middle ridge | blue |
| T2 to P4 middle ridge | none |
| T3 to P4 middle ridge | blue |
| T3 to P5 south ridge | none |
| T4 to P5 south ridge | blue |
| T5 to P5 south ridge | blue |
| T5 to P6 far-south ridge | none |
| T6 to P6 far-south ridge | blue |
| T6 to P7 south summit | blue |

## Access from the base (hardest color on the easiest way there)

| place | access |
|---|---|
| P1 summit | lift only |
| P2 beginner | lift only |
| P3 north ridge | lift only |
| P4 middle ridge | green |
| P5 south ridge | blue |
| P6 far-south ridge | blue |
| P7 south summit | blue |
| P8 green ridge | lift only |
| base | lift only |
| T1 | green |
| T2 | green |
| T3 | blue |
| T4 | blue |
| T5 | blue |
| T6 | blue |
