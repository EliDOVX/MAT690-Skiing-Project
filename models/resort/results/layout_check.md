# Layout check: `layout.csv`

Made by `python3 -m models.resort.optimization.check_layout`. Routes drawn one at a time on the empty map.

## Easiest route color, platform to terminal

| platform | base | T1 | T2 | T3 | T4 | T5 | T6 |
|---|---|---|---|---|---|---|---|
| P1 summit | green | green | blue | green | green | none | none |
| P2 beginner | green | none | none | none | none | none | none |
| P3 north ridge | green | green | green | none | none | none | none |
| P4 middle ridge | none | green | green | green | green | none | none |
| P5 south ridge | none | none | none | green | green | green | none |
| P6 far-south ridge | none | none | none | none | none | none | green |
| P7 south summit | none | none | none | none | none | none | green |
| P8 green ridge | none | green | green | none | none | none | none |

## Each lift's way back down to its own bottom

| lift | easiest way back down |
|---|---|
| base to P1 summit | green |
| base to P2 beginner | green |
| base to P3 north ridge | green |
| base to P8 green ridge | none |
| T1 to P3 north ridge | green |
| T1 to P4 middle ridge | green |
| T2 to P4 middle ridge | green |
| T3 to P4 middle ridge | green |
| T3 to P5 south ridge | green |
| T4 to P5 south ridge | green |
| T5 to P5 south ridge | green |
| T5 to P6 far-south ridge | none |
| T6 to P6 far-south ridge | green |
| T6 to P7 south summit | green |

## Access from the base (hardest color on the easiest way there)

| place | access |
|---|---|
| P1 summit | lift only |
| P2 beginner | lift only |
| P3 north ridge | lift only |
| P4 middle ridge | green |
| P5 south ridge | green |
| P6 far-south ridge | green |
| P7 south summit | green |
| P8 green ridge | lift only |
| base | lift only |
| T1 | green |
| T2 | green |
| T3 | green |
| T4 | green |
| T5 | green |
| T6 | green |
