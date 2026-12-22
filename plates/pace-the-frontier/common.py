"""What the three plates share: the engine, and a few strokes it does not have."""
import math
import os
import sys
from contextlib import contextmanager

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, "..", "..", "skill", "specimen-plate", "scripts"))
from plate import *  # noqa: E402,F401,F403
import numpy as np  # noqa: E402

DOT = 15                                                                # the small scarlet disc, the same on all three plates


def out(name):
    return sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, name)


def ribbon(p, P, w, v=255):
    """A line whose thickness is given point by point: how a burin swells and lifts."""
    P = np.asarray(P, float)
    w = np.broadcast_to(np.asarray(w, float), (len(P),))
    N, on, i = normals(P), w > .45, 0
    while i < len(P):
        j = i
        while j < len(P) and on[j]:
            j += 1
        if j - i > 2:
            h = w[i:j, None] / 2
            p._poly(np.vstack([P[i:j] + N[i:j] * h, (P[i:j] - N[i:j] * h)[::-1]]), v)
        i = max(j, i + 1)


@contextmanager
def inside(p, x0, y0, x1, y1):
    """Ink drawn here stays inside the box: a drawing cropped exactly at its seam."""
    keep = p.ink.copy()
    yield
    box = tuple(int(v * SS) for v in (x0, y0, x1, y1))
    keep.paste(p.ink.crop(box), box[:2])
    p.ink.paste(keep)


def rod(p, a, b, profile, pitch=3.8, w=2.4, dark=1.0):
    """A turned or filed bar from a to b. `profile` is [(share of the length, half width), ...]; lit on its left edge."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    u = (b - a) / np.hypot(*(b - a))
    n = np.array([-u[1], u[0]])
    if n @ np.array([-.6, -.7]) < 0:                                    # n points to the light
        n = -n
    s = np.array([q[0] for q in profile]) * np.hypot(*(b - a))
    h = np.array([q[1] for q in profile], float)
    L = a + u * s[:, None] + n * h[:, None]
    R = a + u * s[:, None] - n * h[:, None]
    full = lambda X, Y: np.interp((X - a[0]) * u[0] + (Y - a[1]) * u[1], s, h)

    def tone(X, Y):
        v = ((X - a[0]) * n[0] + (Y - a[1]) * n[1]) / np.maximum(full(X, Y), .5)     # 1 lit edge .. -1 dark edge
        return np.clip(.34 - .55 * v + .35 * (v > .8) - .3 * (v < -.86), 0, 1) * dark - .37

    p.engrave(np.vstack([L, R[::-1]]), pitch=pitch, angle=math.atan2(u[1], u[0]), depth=0, bend=0, lo=.05, cross=1, outline=w, tone=tone)
