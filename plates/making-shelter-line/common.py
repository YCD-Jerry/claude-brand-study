"""What the three plates share: the engine, and the one blue line that runs through all of them."""
import math
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, "..", "..", "skill", "specimen-plate", "scripts"))
from plate import *  # noqa: E402,F401,F403
import numpy as np  # noqa: E402

LINE = 8.5                                                              # the blue pen, the same nib on all three plates
JOIN_1, JOIN_2 = 548, 846                                               # where it leaves plate 1 for 2, and plate 2 for 3


def out(name):
    return sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, name)


def layer(p):
    m = Image.new("L", (p.w * SS, p.h * SS), 0)
    return m, ImageDraw.Draw(m)


def ribbon(d, P, w, v=255):
    """A line of thickness w (one number, or one per point), laid in short overlapping pieces so it may cross itself."""
    P = np.asarray(P, float)
    h = np.broadcast_to(np.asarray(w, float), (len(P),))[:, None] / 2
    N = normals(P)
    for i in range(0, len(P) - 1, 10):
        a, n, k = P[i:i + 12], N[i:i + 12], h[i:i + 12]
        q = np.vstack([a + n * k, (a - n * k)[::-1]]) * SS
        d.polygon([tuple(map(float, c)) for c in q], fill=v)


def blue(p, mask, box=None):
    """Whatever is white in `mask` becomes blue ink, inside `box` only."""
    if box:
        keep = Image.new("L", mask.size, 0)
        b = tuple(int(v * SS) for v in box)
        keep.paste(mask.crop(b), b[:2])
        mask = keep
    p.ink.paste(255, mask=mask)
    p.inks.paste(COBALT, mask=mask.resize((p.w, p.h), Image.BOX).point(lambda v: 255 if v > 4 else 0))


def thread(p, P, w=LINE, gap=4.0, box=None, smooth_path=True):
    """The blue line. A thin margin of bare paper on both sides keeps it off the engraving under it."""
    C = catmull(P, 3) if smooth_path else np.asarray(P, float)
    n = len(C)
    C = C + normals(C) * (.8 * p.wave(n, 30))[:, None]
    ww = w * (1 + .13 * p.wave(n, 40) + .05 * p.wave(n, 6))
    if gap:
        m, d = layer(p)
        ribbon(d, C, ww + 2 * gap)
        if box:
            k = Image.new("L", m.size, 0)
            b = tuple(int(v * SS) for v in box)
            k.paste(m.crop(b), b[:2])
            m = k
        p.ink.paste(0, mask=m)
    m, d = layer(p)
    ribbon(d, C, ww)
    for i in (0, -1):                                                   # round ends
        (x, y), h = C[i], ww[i] * .5
        d.ellipse([(x - h) * SS, (y - h) * SS, (x + h) * SS, (y + h) * SS], fill=255)
    blue(p, m, box)
    return C
