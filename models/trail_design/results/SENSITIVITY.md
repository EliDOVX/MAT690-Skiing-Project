# Sensitivity of the trail design to A22, A23 and A24

Written by `sensitivity.py`. Each case changes one number and reruns the optimisation with a smaller budget (30 weightings x 10,000 annealing steps, 200 starting designs, same seed), so the baseline differs a little from `RESULTS.md`.

| Case | Assumption | Trails | km | Green/Blue/Black | Widths 20/40/60 m | Groomed | 160 km | Olympic |
|---|---|---|---|---|---|---|---|---|
| baseline | - | 236 | 370 | 14%/44%/42% | 124/65/47 | 104 of 236 | yes | yes |
| no width effect | A22 | 222 | 356 | 18%/42%/40% | 116/56/50 | 120 of 222 | yes | yes |
| double width effect | A22 | 233 | 355 | 16%/39%/45% | 119/70/44 | 124 of 233 | yes | yes |
| no grooming effect | A23 | 235 | 358 | 20%/43%/38% | 115/71/49 | 123 of 235 | yes | yes |
| double grooming effect | A23 | 231 | 375 | 11%/42%/47% | 109/73/49 | 114 of 231 | yes | yes |
| overlap limit 20 % | A24 | 176 | 283 | 17%/42%/41% | 85/62/29 | 98 of 176 | yes | yes |
| overlap limit 50 % | A24 | 294 | 460 | 13%/40%/47% | 149/88/57 | 154 of 294 | yes | yes |
