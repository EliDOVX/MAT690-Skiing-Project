"""Check the simulated-annealing search against brute force.

A small made-up problem: 12 trails with random lengths, ratings and drops,
some sharing grid cells (so the overlap rule binds). Every subset is
enumerated, the overlap rule (no trail shares more than MAX_OVERLAP of its
cells with the other chosen trails) is applied, and the true minimum of S_w
is found. The annealer must reach the same minimum for several w.
Run from models/trail_design:  python tests/test_search.py
"""
import itertools
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src import config as C                # noqa: E402
from src.search import Searcher, Coverage  # noqa: E402
from src.objective import fixed_scale      # noqa: E402


def make_problem(seed=0, n=12):
    rng = np.random.default_rng(seed)
    ratings = ["green", "blue", "black"]
    pool = [SimpleNamespace(length_m=float(rng.uniform(500, 30000)),
                            rating=ratings[k % 3],
                            drop_m=float(rng.choice([180, 300, 500, 600, 900])))
            for k in range(n)]
    feet = []
    for k in range(n):               # 10 cells each; neighbours share 3-6 cells
        start = 7 * k
        feet.append(np.arange(start, start + 10))
    return pool, feet, 7 * n + 10


def feasible(sel, feet):
    """Overlap rule, checked directly: each chosen trail's share of cells also
    covered by another chosen trail must be <= MAX_OVERLAP."""
    for k in sel:
        others = set().union(*(feet[j].tolist() for j in sel if j != k))
        if np.mean([c in others for c in feet[k]]) > C.MAX_OVERLAP:
            return False
    return True


def test_matches_brute_force():
    pool, feet, n_cells = make_problem()
    lo, span = fixed_scale(pool, n_ref=len(pool))
    S = Searcher(pool, feet, n_cells, lo, span)
    rng = np.random.default_rng(1)
    for w in rng.dirichlet(np.ones(5), size=5):
        best, n_feasible = np.inf, 0
        for r in range(2, len(pool) + 1):
            for sel in itertools.combinations(range(len(pool)), r):
                if feasible(sel, feet):
                    n_feasible += 1
                    S._load(sel)
                    best = min(best, S.score(w))
        found = min(S.anneal(w, [0, 2], np.random.default_rng(s), iters=20000)[1]
                    for s in range(3))
        assert found <= best + 1e-9, (w, found, best)
        print(f"w={np.round(w, 2)}: {n_feasible} feasible designs, "
              f"brute-force min {best:.5f}, annealing {found:.5f}")


def test_coverage_bookkeeping():
    """After many random adds/removes, the running counts equal a recount."""
    pool, feet, n_cells = make_problem(n=30)
    cover = Coverage(feet, n_cells, tol=1.0)          # tol 1: every add allowed
    rng = np.random.default_rng(2)
    inside = set()
    for _ in range(2000):
        k = int(rng.integers(len(feet)))
        if k in inside:
            cover.remove(k)
            inside.discard(k)
        else:
            cover.add(k)
            inside.add(k)
        for j in inside:
            others = set().union(*(feet[i].tolist() for i in inside if i != j))
            assert cover.shared[j] == sum(c in others for c in feet[j])


if __name__ == "__main__":
    test_coverage_bookkeeping()
    print("coverage bookkeeping matches a recount")
    test_matches_brute_force()
    print("annealing matches brute force on 5 weightings")
