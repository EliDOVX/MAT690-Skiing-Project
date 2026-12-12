## Appendix F. Optimization progress

This appendix shows how simulated annealing (Section 5.7) changed the map in the run that produced the final map (weighting 1).

![Optimization progress of the final map's run](../figures/paper/optimization_progress.png)

**Figure F.1: Optimization progress, weighting 1.** Recorded every 50 of the 30,000 annealing steps. Top: the quality score $J$ (blue) and the score the optimization maximizes, $F = J - \mu V$ (orange). Middle: the total amount $V$ by which the 160 km and mix rules are broken. Bottom: total trail length, with 160 km dashed. Made from the run's record (`models/resort/results/run_w1_s0/trace.csv`) by `models/paper_figures/appendix_tables.py`.

**What it shows:**
- **The rules are met step by step.** The starting map is $160.5$ km long but off the mix ($V = 0.22$). In the first 3,000 steps the map trades length for a better mix and falls to $153.7$ km. By step 9,000 it is back above 160 km. After that, $V$ comes almost entirely from the mix, and it shrinks slowly.
- **The final map's run was the slowest to become valid.** Its rule breaking first reached $0$ at step 29,250 of 30,000. Every other weighting reached $0$ by step 21,850, and half of them by step 12,600. Weighting 1 gives the mix term $Q_1$ the smallest weight ($0.05$, Table C.1), so its score pulls least toward the target mix. This is why its mix sits at the edge of the tolerance (Section 6.1).
- **Why $F$ falls for most of the run:** the penalty weight $\mu$ grows from 1 to 100 (Section 5.6), while $V$ is still above $0$. Once $V$ reaches $0$, $F$ equals $J$.
- **The quality score rises from $0.365$ to $0.482$.** The last change is at step 29,500. The hill-climb then kept one more change (Section 5.8).

**Table F.1: Variables in Appendix F**

| Variable | Meaning | Unit |
|---|---|---|
| $J$ | Quality score (Section 4.5) | none |
| $V$ | Total amount by which rules 2 and 7 are broken | none |
| $\mu$ | Penalty weight, from 1 to 100 during the run | none |
| $F$ | Score used during optimization, $J - \mu V$ | none |
