"""collage: found material, one exact sign, one line that runs through. The abstract way to make a plate.

    from plate import *; from collage import *
    p = Plate(2000, 1125, paper=PAPER, seed="limit")
    left, right = halves(p, .5)
    material(p, left, "sky", *TONES["slate"])            # a photograph in two muted inks
    sheet(p, right, PAPER, grid=60)                      # graph paper
    run(p, [(0, 700), (400, 300), (1000, 562)], 12, INK) # one line over the seam
    lattice(p, spots(right, 6, 1), 30, CREAM)            # equal discs at equal distances

Everything here is a relation (straight or bent, loose or ordered, many or one), never a portrait of a thing.
`material` prints any picture of `materials/` (see SOURCES.md there), or a file of your own, in two inks from dark to light. That is
what keeps a plate in one family of colour, whatever the picture looked like.
"""
from __future__ import annotations

import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from plate import INK, catmull, ellipse, normals, smooth

HERE_ = os.path.dirname(os.path.abspath(__file__))
STOCK = os.path.join(HERE_, "..", "materials")

# Papers and flat colours, all of them a little grey. One hue to a plate, beside paper and near-black.
PAPER, CREAM, SAND, LEDGER, BLUSH = (227, 218, 201), (236, 228, 210), (208, 189, 162), (218, 202, 171), (221, 202, 185)
SOOT, DUSK, HAZE, PINE, MOSS, CLAY, OCHER, PLUM = ((32, 28, 26), (53, 77, 101), (112, 140, 162), (51, 88, 70), (120, 133, 90), (164, 98, 72),
                                                  (200, 158, 84), (122, 104, 124))
# (dark ink, light ink) for `material`
TONES = {"soot": (SOOT, (214, 206, 190)), "night": ((26, 24, 25), (150, 158, 164)), "slate": ((36, 50, 64), (176, 192, 202)), "haze": ((74, 100, 122), (205, 212, 212)),
         "pine": ((28, 48, 40), (164, 182, 164)), "moss": ((66, 74, 50), (196, 198, 164)), "clay": ((74, 44, 34), (222, 178, 146)), "plum": ((56, 46, 58), (204, 190, 198)),
         "paper": ((70, 60, 50), PAPER), "faint": ((168, 156, 138), PAPER)}


# How a plate is cut, in fractions. Of 109 covers counted, 27 are one field, 46 two, 23 three, 13 four and more: let the thought decide.
CUTS = {"one": [(0, 0, 1, 1)], "two": [(0, 0, .5, 1), (.5, 0, 1, 1)], "two thirds": [(0, 0, 2 / 3, 1), (2 / 3, 0, 1, 1)], "upper lower": [(0, 0, 1, .5), (0, .5, 1, 1)],
        "three": [(i / 3, 0, (i + 1) / 3, 1) for i in range(3)], "one and two": [(0, 0, .5, 1), (.5, 0, 1, .5), (.5, .5, 1, 1)],
        "two and one": [(0, 0, .5, .5), (0, .5, .5, 1), (.5, 0, 1, 1)], "one over two": [(0, 0, 1, .5), (0, .5, .5, 1), (.5, .5, 1, 1)],
        "small and large": [(0, 0, 1 / 3, .5), (0, .5, 1 / 3, 1), (1 / 3, 0, 1, 1)], "four": [(i / 2, j / 2, i / 2 + .5, j / 2 + .5) for j in range(2) for i in range(2)],
        "strips": [(i / 4, 0, (i + 1) / 4, 1) for i in range(4)], "six": [(i / 3, j / 2, (i + 1) / 3, j / 2 + .5) for j in range(2) for i in range(3)]}


def cut_up(p, how):
    """The fields of a plate in pixels, row by row: a name of `CUTS`, or your own list of boxes in fractions."""
    return [tuple(round(v * s) for v, s in zip(b, (p.w, p.h, p.w, p.h))) for b in (CUTS[how] if isinstance(how, str) else how)]


def halves(p, at=.5):
    """Two fields side by side, the seam anywhere."""
    return cut_up(p, [(0, 0, at, 1), (at, 0, 1, 1)])


def inset(box, w=.6, h=.7, x=.5, y=.5):
    """A smaller field in the middle of a field, for a picture in a picture. Shares of the box."""
    x0, y0, x1, y1 = box
    W, H = x1 - x0, y1 - y0
    return tuple(round(v) for v in (x0 + W * (x - w / 2), y0 + H * (y - h / 2), x0 + W * (x + w / 2), y0 + H * (y + h / 2)))


def full(p):
    return 0, 0, p.w, p.h


def _mask(p, shapes):
    """One mask, exact edges, for outlines in pixels."""
    m = Image.new("L", (p.w * 4, p.h * 4), 0)
    d = ImageDraw.Draw(m)
    for q in shapes:
        d.polygon([(float(x) * 4, float(y) * 4) for x, y in q], fill=255)
    return m.resize((p.w, p.h), Image.BOX)


def material(p, box, name, dark=SOOT, light=PAPER, at=(.5, .5), zoom=1., gain=1., lift=0., screen=0, through=None, flip=False):
    """Print a picture into a field, in two inks.

    name     a file of `materials/` without its ending, or a path of your own (public domain or yours: write the source down)
    at, zoom the place of the picture that lies in the middle of the field, and how far it is enlarged. Large is better
    gain, lift  contrast and brightness: 1.4 for a photocopy, .5 for a sheet that should stay behind
    screen   pixels between the dots of an enlarged newspaper picture, 9 to 16; 0 for a photograph
    through  outlines: the picture shows only there, as through holes cut in the sheet above
    """
    x0, y0, x1, y1 = (int(round(v)) for v in box)
    W, H = x1 - x0, y1 - y0
    path = name if os.path.exists(name) else os.path.join(STOCK, name + ".jpg")
    im = Image.open(path).convert("L")
    if flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    k = max(W / im.width, H / im.height) * zoom
    w, h = W / k, H / k
    cx, cy = np.clip(at[0] * im.width, w / 2, im.width - w / 2), np.clip(at[1] * im.height, h / 2, im.height - h / 2)
    im = im.resize((W, H), Image.LANCZOS, (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2))
    a = np.asarray(im, np.float32) / 255
    a = np.clip((a - .5) * gain + .5 + lift, 0, 1)
    if screen:
        Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
        u, v = (X + Y) / screen / 1.414, (X - Y) / screen / 1.414
        d = np.hypot(u - np.round(u), v - np.round(v))
        soft = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(screen * .5)), np.float32) / 255
        a = np.clip((np.sqrt(1 - soft) * .74 - d) * screen * -.7 + .5, 0, 1)
    a = np.clip(a + p.R.normal(0, .022, (H, W)).astype(np.float32), 0, 1)[..., None]         # the grain of the print
    out = Image.fromarray((np.array(dark, np.float32) * (1 - a) + np.array(light, np.float32) * a).astype(np.uint8))
    p.ground.paste(out, (x0, y0), _mask(p, through).crop((x0, y0, x1, y1)) if through is not None else None)


def sheet(p, box, color=PAPER, grid=0, dots=0, ink=None, alpha=.5, ink_on=INK):
    """A field of bare paper, with ruled squares or printed dots `grid` or `dots` pixels apart."""
    box = tuple(int(round(v)) for v in box)
    p.ground.paste(color, box)
    for im in (p.inks, p.own):
        im.paste(ink_on, box)
    if grid:
        p.grid(*box, pitch=grid, color=ink or (118, 108, 96), alpha=alpha)
    if dots:
        p.dotted(*box, pitch=dots, color=ink or (118, 108, 96), alpha=alpha)


def spots(box, cols, rows, pad=.5, skip=()):
    """Places of a regular lattice in a field: a list of x, y, row by row. `pad` is the margin in steps, `skip` what is left out."""
    x0, y0, x1, y1 = box
    sx, sy = (x1 - x0) / (cols - 1 + 2 * pad), (y1 - y0) / (rows - 1 + 2 * pad)
    return [(x0 + sx * (c + pad), y0 + sy * (r + pad)) for r in range(rows) for c in range(cols) if r * cols + c not in skip]


def disc(x, y, r, inner=0):
    """The outline of an exact disc, or of a ring."""
    e = ellipse(x, y, r, r, 0, 180)
    return e if not inner else np.vstack([e, e[:1], ellipse(x, y, inner, inner, 0, 180)[::-1], ellipse(x, y, inner, inner, 0, 180)[-1:], e[:1]])


def rect(box):
    """The outline of a field. `material(p, full(p), ..., through=[rect(left)])` prints one picture over a seam, here whole, there cut."""
    x0, y0, x1, y1 = box
    return np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], float)


def square(x, y, r):
    return np.array([(x - r, y - r), (x + r, y - r), (x + r, y + r), (x - r, y + r)], float)


def lattice(p, places, r, color, shape=disc, glass=False):
    """The same exact mark at every place. With `glass` what is printed below stays visible in it, stained."""
    p.over.append((_mask(p, [shape(x, y, r) for x, y in places]), color, .72 if glass else 1., .25 if glass else -1))


def run(p, pts, w=12, color=CREAM, smooth_path=True):
    """The one line: exact, one thickness, on top of everything. Let it join the fields, or change on its way."""
    P = catmull(pts, 3) if smooth_path else np.asarray(pts, float)
    N = normals(P)
    m = Image.new("L", (p.w * 4, p.h * 4), 0)
    d = ImageDraw.Draw(m)
    for i in range(0, len(P) - 1, 8):
        a, b = P[i:i + 10], N[i:i + 10] * w / 2
        d.polygon([(float(x) * 4, float(y) * 4) for x, y in np.vstack([a + b, (a - b)[::-1]])], fill=255)
    p.over.append((m.resize((p.w, p.h), Image.BOX), color, 1., -1))
    return P


def net(p, box, step=75, warp=None, w=3.2, color=None, origin=None, wob=.5):
    """Coordinate lines, photocopied from an old chart. `warp(P) -> P` moves their points: this is how a field is drawn."""
    x0, y0, x1, y1 = box
    ox, oy = origin or (x0 + step / 2, y0 + step / 2)
    far = 6 * step
    X = np.arange(ox - np.ceil((ox - x0 + far) / step) * step, x1 + far, step)
    Y = np.arange(oy - np.ceil((oy - y0 + far) / step) * step, y1 + far, step)
    lines = [np.stack([np.full(400, x), np.linspace(y0 - far, y1 + far, 400)], 1) for x in X]
    lines += [np.stack([np.linspace(x0 - far, x1 + far, 700), np.full(700, y)], 1) for y in Y]

    def go():
        for L in lines:
            Q = warp(L) if warp else L
            jump = np.r_[0, np.where(np.hypot(*np.diff(Q, axis=0).T) > step)[0] + 1, len(Q)]
            for a, b in zip(jump[:-1], jump[1:]):
                if b - a > 3:
                    q = Q[a:b] + normals(Q[a:b]) * (p.wave(b - a, 30) * wob)[:, None]
                    p.ribbon(q, w * (1 + .14 * p.wave(b - a, 18)))
    with p.inside(*box):
        if color:
            with p.colored(color):
                go()
        else:
            go()


def lens(cx, cy, r, start=None, soft=260):
    """A warp for `net` and `run`: a mass at cx, cy that is not drawn. What lies behind it is pushed out and leaves a round empty
    place of radius r. `start` is the x of the seam: there the lines are still where they were, `soft` pixels later they bend."""
    def move(P):
        P = np.asarray(P, float)
        d = P - (cx, cy)
        q = np.maximum(np.hypot(*d.T), 1e-3)
        out = q / 2 + np.sqrt(q * q / 4 + r * r)                       # where the light of a point at distance q is seen
        k = smooth(start, start + soft, P[:, 0]) if start is not None else 1.
        return P + d / q[:, None] * ((out - q) * k)[:, None]
    return move
