"""Step 4b - explicit optimisation: simulated annealing over trail subsets.

Problem solved for one weight vector w
--------------------------------------
    minimise   S_w(d) = sum_i w_i * (t_i(d) - lo_i) / span_i
    over       designs d (subsets of the candidate-trail pool)
    subject to the overlap rule: in d, no trail has more than MAX_OVERLAP
               of its footprint shared with other trails of d.
The rule does not depend on the order trails were added, so every design
that satisfies it can be reached by the search (see tests/test_search.py).

t_i are the five raw terms of objective.py. lo_i and span_i are FIXED (the
min and range of each term over the random starting designs), so S_w is one
fixed function during the search; min-max scaling inside a candidate set
would change the function whenever the set changes.

Simulated annealing
-------------------
State: the current design. Each iteration proposes one move:
    add     a random pool trail not in d (only if d stays within the rule)
    remove  a random trail of d (always allowed: it only lowers overlaps)
    swap    remove one trail of d, then add one outside it (rule checked)
The move changes the score by dS. It is accepted if dS <= 0, or otherwise
with probability exp(-dS / T). The temperature T falls geometrically from
T0 to T1 over the run, so early on the search can climb out of poor local
optima and at the end it only accepts improvements. The best design seen is
returned.

All five terms are updated in O(1) from running sums (count, sum of lengths,
sum of squared lengths, length per rating); the Olympic check reruns the
greedy matching on the design's black trails.
"""
import numpy as np

from . import config as C
from .grading import RATINGS
from .objective import TERMS, olympic_ok


class Coverage:
    """Which grid cells a design covers, and how much of each trail's
    footprint is shared, kept up to date as trails are added and removed.

    cov[c]    number of design trails covering cell c
    owner[c]  sum of the ids of those trails (= the id when cov[c] == 1)
    shared[k] number of trail k's cells that another design trail also covers
    """

    def __init__(self, feet, n_cells, tol):
        self.feet, self.tol = feet, tol
        self.size = np.array([len(f) for f in feet], float)
        self.cov = np.zeros(n_cells, np.int32)
        self.owner = np.zeros(n_cells, np.int64)
        self.shared = np.zeros(len(feet), np.int64)

    def can_add(self, k):
        cells = self.feet[k]
        before = self.cov[cells]
        if (before > 0).sum() > self.tol * self.size[k]:
            return False                                  # k itself too shared
        solo = self.owner[cells][before == 1]             # trails losing a solo cell
        if len(solo) == 0:
            return True
        ids, n = np.unique(solo, return_counts=True)
        return bool(np.all(self.shared[ids] + n <= self.tol * self.size[ids]))

    def add(self, k):
        cells = self.feet[k]
        before = self.cov[cells]
        np.add.at(self.shared, self.owner[cells][before == 1], 1)
        self.shared[k] = int((before > 0).sum())
        self.cov[cells] += 1
        self.owner[cells] += k

    def remove(self, k):
        cells = self.feet[k]
        self.cov[cells] -= 1
        self.owner[cells] -= k
        np.add.at(self.shared, self.owner[cells][self.cov[cells] == 1], -1)
        self.shared[k] = 0


class Searcher:
    def __init__(self, pool, feet, n_cells, lo, span):
        self.pool = pool
        self.feet = feet
        self.L = np.array([t.length_m for t in pool]) / 1000.0          # km
        self.r = np.array([RATINGS.index(t.rating) for t in pool])
        self.lo, self.span = np.asarray(lo, float), np.asarray(span, float)
        self.n_cells = n_cells

    # ---- state ----------------------------------------------------------
    def _load(self, trails):
        self.inside = np.zeros(len(self.pool), bool)
        self.cover = Coverage(self.feet, self.n_cells, C.MAX_OVERLAP)
        self.n = 0
        self.s1 = 0.0                                    # sum of lengths
        self.s2 = 0.0                                    # sum of squared lengths
        self.by = np.zeros(3)                            # length per rating
        for k in trails:
            self._add(k)

    def _add(self, k):
        self.inside[k] = True
        self.cover.add(k)
        self.n += 1
        self.s1 += self.L[k]
        self.s2 += self.L[k] ** 2
        self.by[self.r[k]] += self.L[k]

    def _remove(self, k):
        self.inside[k] = False
        self.cover.remove(k)
        self.n -= 1
        self.s1 -= self.L[k]
        self.s2 -= self.L[k] ** 2
        self.by[self.r[k]] -= self.L[k]

    def can_add(self, k):
        return self.cover.can_add(k)

    def raw(self):
        """The five raw terms of the current design, same as objective.raw_terms."""
        if self.n < 2:
            return None
        mean = self.s1 / self.n
        std = np.sqrt(max(self.s2 / self.n - mean * mean, 0.0))
        share = self.by / self.s1
        blacks = [self.pool[k] for k in np.nonzero(self.inside & (self.r == 2))[0]]
        return np.array([
            -self.n,
            -std,
            np.mean((share - np.array(C.TARGET_SPLIT)) ** 2),
            float(self.s1 < C.MIN_TOTAL_KM),
            float(not olympic_ok(blacks)),
        ])

    def score(self, w):
        t = self.raw()
        return np.inf if t is None else float(w @ ((t - self.lo) / self.span))

    # ---- annealing --------------------------------------------------------
    def anneal(self, w, start, rng, iters=None, T0=0.02, T1=1e-5):
        iters = iters or C.SA_ITERS
        self._load(start)
        cur = self.score(w)
        best, best_set = cur, list(start)
        decay = (T1 / T0) ** (1 / iters)
        T = T0
        N = len(self.pool)
        for _ in range(iters):
            move = rng.choice(3, p=(0.4, 0.3, 0.3))     # add, remove, swap
            ins = np.nonzero(self.inside)[0]
            out_k = int(rng.integers(N))
            undo = None
            if move == 0:
                if self.inside[out_k] or not self.can_add(out_k):
                    T *= decay
                    continue
                self._add(out_k)
                undo = lambda: self._remove(out_k)
            elif move == 1:
                if len(ins) <= 2:
                    T *= decay
                    continue
                k = int(rng.choice(ins))
                self._remove(k)
                undo = lambda: self._add(k)
            else:
                k = int(rng.choice(ins))
                self._remove(k)
                if self.inside[out_k] or not self.can_add(out_k):
                    self._add(k)
                    T *= decay
                    continue
                self._add(out_k)

                def undo(k=k, o=out_k):
                    self._remove(o)
                    self._add(k)
            new = self.score(w)
            d = new - cur
            if d <= 0 or rng.random() < np.exp(-d / T):
                cur = new
                if cur < best:
                    best, best_set = cur, list(np.nonzero(self.inside)[0])
            else:
                undo()
            T *= decay
        return [int(k) for k in best_set], best
