"""The five moves (Part 2, Section 3.1) and how one is chosen (Section 3.2).

With probability p_trail a trail move (add or remove, equally likely); otherwise a
point move: one guide point picked uniformly from all movable trails' guide points
(Olympic courses are locked), then nudge, insert or delete, equally likely.

- Nudge: move the point by a normal step of standard deviation sigma in each
  direction (sigma shrinks as the run cools, A58). Not a trail's first or last point,
  which sit on their anchors.
- Insert: a new point at the midpoint of the segment after the picked point, moved by
  the same normal step, so the trail can bend there.
- Delete: remove the point, unless it is a first or last point or another trail is
  anchored to it.
- Add trail: propose_new_trail (generate.py).
- Remove trail: a random non-Olympic trail that no other trail starts or ends on, so
  removing it never disconnects another trail.

Each function returns a change {tid: Trail or None} or None if the move can't be made.
"""
import numpy as np

from .generate import propose_new_trail


def movable(state):
    return [t for t in state.trails.values() if not t.locked]


def point_move(state, rng, sigma):
    ts = movable(state)
    if not ts:
        return None
    n = np.array([len(t.pts) for t in ts], float)
    t = ts[int(rng.choice(len(ts), p=n / n.sum()))]
    i = int(rng.integers(len(t.pts)))
    kind = int(rng.integers(3))
    last = len(t.pts) - 1
    if kind == 0:                                     # nudge
        if i == 0 or i == last:
            return None
        pts = t.pts.copy()
        pts[i] += rng.normal(0, sigma, 2)
        return {t.tid: t.with_pts(pts)}
    if kind == 1:                                     # insert
        j = i if i < last else i - 1
        q = (t.pts[j] + t.pts[j + 1]) / 2 + rng.normal(0, sigma, 2)
        pid = int(state.new_pids(1)[0])
        return {t.tid: t.with_pts(np.insert(t.pts, j + 1, q, axis=0), np.insert(t.pids, j + 1, pid))}
    if i == 0 or i == last or len(t.pts) <= 2:         # delete
        return None
    if int(t.pids[i]) in state.anchored_pids(t.tid):
        return None
    return {t.tid: t.with_pts(np.delete(t.pts, i, axis=0), np.delete(t.pids, i))}


def removable(state):
    anchored = set()
    for t in state.trails.values():
        for a in (t.start, t.end):
            if a[0] == "trail":
                anchored.add(a[1])
    return [tid for tid, t in state.trails.items() if not t.locked and tid not in anchored]


def remove_move(state, rng, among=None):
    r = removable(state) if among is None else [t for t in removable(state) if t in among]
    if not r:
        return None
    return {r[int(rng.integers(len(r)))]: None}


def propose(state, rng, sigma, p_trail):
    if rng.random() < p_trail:
        if rng.random() < 0.5:
            return propose_new_trail(state, rng)
        return remove_move(state, rng)
    return point_move(state, rng, sigma)
