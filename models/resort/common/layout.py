"""Platforms (lift tops), terminals (the base and lift bottoms) and lifts (A32, A33, A52).

The layout is a CSV with columns kind, name, x_m, y_m, lift_to:
- kind "platform": a lift top, where main slopes start;
- kind "terminal": the base (name "base") or a lift bottom, where trails may end;
  lift_to names the platforms its lifts go up to, separated by ";" (empty if none).
x_m and y_m are local metres (models/resort/common/terrain.py). Each lift is the
straight line from its terminal to its platform. Lifts are checked once, here, for
crossing each other (A32); trails may pass under them.
"""
import csv

import numpy as np


class Layout:
    def __init__(self, platforms, terminals):
        self.platforms = platforms            # list of (name, x, y)
        self.terminals = terminals            # list of (name, x, y, tuple of platform indices)
        self.base = next(k for k, t in enumerate(terminals) if t[0] == "base")
        self.lifts = [(k, p) for k, t in enumerate(terminals) for p in t[3]]
        assert not self.lifts_cross(), "two lifts cross"

    @classmethod
    def from_csv(cls, path):
        rows = list(csv.DictReader(open(path)))
        plats = [(r["name"], float(r["x_m"]), float(r["y_m"])) for r in rows if r["kind"] == "platform"]
        names = [p[0] for p in plats]
        terms = [(r["name"], float(r["x_m"]), float(r["y_m"]),
                  tuple(names.index(n) for n in r["lift_to"].split(";") if n))
                 for r in rows if r["kind"] == "terminal"]
        return cls(plats, terms)

    def platform_xy(self, k):
        return np.array(self.platforms[k][1:3])

    def terminal_xy(self, k):
        return np.array(self.terminals[k][1:3])

    def lift_segments(self):
        return [(self.terminal_xy(t), self.platform_xy(p)) for t, p in self.lifts]

    def lifts_cross(self):
        segs = self.lift_segments()

        def cross(a, b, c, d):
            def o(p, q, r):
                return np.sign((q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0]))
            return o(a, b, c) * o(a, b, d) < 0 and o(c, d, a) * o(c, d, b) < 0
        return any(cross(*segs[i], *segs[j]) for i in range(len(segs)) for j in range(i + 1, len(segs)))
