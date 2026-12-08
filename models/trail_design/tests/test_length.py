"""Check the numerical length integral against exact answers.

On the plane z = a*x + b*y, a straight trail of plan length P has exact
3-D length P*sqrt(1 + g^2), g = grade along the trail. A circle of radius r
on that plane has an exact length given by an elliptic integral; we compare
with a very fine numerical value and check the error shrinks with ds.
Run from models/trail_design:  python tests/test_length.py
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.terrain import Terrain          # noqa: E402
from src.trails import Trail, measure    # noqa: E402


def plane_terrain(a=0.3, b=-0.4, h=15.0, n=400):
    x = np.arange(n) * h - n * h / 2
    y = np.arange(n) * h - n * h / 2
    X, Y = np.meshgrid(x, y)
    return Terrain(dict(z=a * X + b * Y, x=x, y=y, mask=np.ones_like(X, bool)))


def test_straight_line_exact():
    T = plane_terrain()
    xy = np.array([[0.0, 0.0], [600.0, -800.0]])        # plan length 1000 m
    t = measure(T, Trail(xy=xy, start_id=0, target=None))
    g = (0.3 * 600 + (-0.4) * -800) / 1000.0            # rise per run = 0.5
    assert abs(t.length_m - 1000 * np.sqrt(1 + g * g)) < 1e-6


def test_circle_converges():
    T = plane_terrain()
    th = np.linspace(0, 2 * np.pi, 4001)
    xy = np.c_[500 * np.cos(th), 500 * np.sin(th)]
    ref = measure(T, Trail(xy=xy, start_id=0, target=None), ds=0.05).length_m
    errs = [abs(measure(T, Trail(xy=xy, start_id=0, target=None), ds=ds).length_m - ref)
            for ds in (40, 20, 10, 5)]
    assert all(e1 >= e2 for e1, e2 in zip(errs, errs[1:]))
    assert errs[-1] / ref < 1e-3


if __name__ == "__main__":
    test_straight_line_exact()
    test_circle_converges()
    print("length integration tests passed")
