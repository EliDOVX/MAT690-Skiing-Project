"""Step 2 - the grading function.

The problem says a trail is "rated by its most difficult part" and that slope
is primary but width, turns, roughness and grooming also matter. We score

    D = G_max + TURN_WEIGHT * K_max + ROUGH_WEIGHT * R
        + WIDTH_WEIGHT * (REF_WIDTH_M - W) / REF_WIDTH_M
        + UNGROOMED_ADD * (1 if not groomed else 0)

  G_max  steepest sustained grade: the largest mean grade over any
         GRADE_WINDOW_M stretch (a window, so one noisy DEM cell cannot
         decide the rating).
  K_max  sharpest turn, weighted by where it happens: the largest value of
         (grade in the window) * max(0, heading change in the window - 90 deg)
         in radians. A hairpin on a gentle cat-track adds almost nothing; the
         same hairpin on a steep pitch adds a lot.
  R      roughness: std-dev of the grade about its windowed mean.
  W      trail width (m), a design choice: 20, 40 or 60 m. A narrower trail
         leaves less room to turn and control speed, so it rates harder
         (+0.05 at 20 m); a wider one rates easier (-0.05 at 60 m).
  groomed  a design choice. An ungroomed trail keeps moguls and natural
         snow, so it rates 0.05 harder.

Rating: D < 0.25 green, 0.25 <= D < 0.40 blue, D >= 0.40 black - the percent-
slope rule of thumb from the problem statement.
"""
import numpy as np

from . import config as C

RATINGS = ("green", "blue", "black")


def rolling_mean(a, w):
    if len(a) < w:
        return np.array([a.mean()])
    c = np.cumsum(np.r_[0, a])
    return (c[w:] - c[:-w]) / w


def rate(D):
    return "green" if D < C.GREEN_MAX else ("blue" if D < C.BLUE_MAX else "black")


def grade(terrain, t):
    ds = t.s[1] - t.s[0]
    g = -np.diff(t.z) / ds                         # local grade, + = downhill
    w = max(int(round(C.GRADE_WINDOW_M / ds)), 1)
    gw = rolling_mean(g, w)
    t.max_grade = float(gw.max())
    rough = float(np.std(g[: len(gw)] - gw)) if len(gw) > 1 else 0.0
    d = np.diff(t.xy_fine, axis=0)
    hd = np.unwrap(np.arctan2(d[:, 0], d[:, 1]))
    if len(hd) > w:
        dturn = np.abs(hd[w:] - hd[:-w])                      # per window
        excess = np.maximum(dturn - np.pi / 2, 0.0)
        n = min(len(excess), len(gw))
        turn = float((excess[:n] * np.maximum(gw[:n], 0)).max()) if n else 0.0
    else:
        turn = 0.0
    t.turn = turn
    t.rough = rough
    t.base_difficulty = t.max_grade + C.TURN_WEIGHT * turn + C.ROUGH_WEIGHT * rough
    return finish_grade(t)


def finish_grade(t):
    """Add the width and grooming terms (design choices) and rate the trail."""
    t.difficulty = (t.base_difficulty
                    + C.WIDTH_WEIGHT * (C.REF_WIDTH_M - t.width_m) / C.REF_WIDTH_M
                    + C.UNGROOMED_ADD * (0.0 if t.groomed else 1.0))
    t.rating = rate(t.difficulty)
    return t
