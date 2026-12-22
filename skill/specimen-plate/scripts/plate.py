"""specimen-plate: draw collage plates that look like 18th/19th-century scientific engravings.

Only needs numpy and Pillow. Units are pixels of the final picture; ink is drawn at 2x and reduced.

    from plate import Plate, BEIGE, SAGE, LEAF, OCHRE
    p = Plate(2000, 1125, paper=BEIGE, seed="memory")
    with p.panel(4, 562, 1012, 1140, SAGE):
        p.tube([(300, 1200), (310, 700)], [40, 34], cap=True)
    p.compass(160, 150, 112)
    p.bar(56, 151, 214, color=LEAF)
    p.label("a", 580, 797)
    p.save("memory.png")

Three kinds of mark, and the difference between them is the style:
  hand     compass, ruled, stroke         slightly wrong every time (seeded)
  engraved tube, lathe, engrave, leaf ... black hatching, light from the upper left
  machine  bar, dot, ring, square, cut    perfectly regular, flat colour
Fields under them: tile (hard seam, may change the ink colour), panel, torn; and papers: grid, dotted, lined,
halftone, marble, writing.
"""
from __future__ import annotations

import math
import os
import zlib
from contextlib import contextmanager, nullcontext

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "..", "fonts", "IMFellEnglish-Italic.woff")

# Papers. The quiet ones carry the drawing; a plate has at most one loud one.
BEIGE, BONE, IVORY, STRAW = (202, 196, 177), (227, 217, 205), (246, 245, 239), (236, 214, 160)
SAGE, MINT, OLIVE, ICE = (162, 189, 166), (188, 209, 202), (121, 140, 94), (197, 210, 226)
SKY, SLATE, LILAC, KRAFT = (157, 176, 184), (116, 134, 140), (204, 202, 222), (165, 137, 97)
ROSE, MAUVE, PEACH, AMBER = (196, 154, 154), (173, 99, 124), (235, 167, 114), (239, 172, 85)
CORAL, SCARLET, SUN, CLOVER = (224, 109, 102), (246, 78, 74), (253, 218, 89), (86, 167, 90)
AZURE, CYANOTYPE, VIOLET, NIGHT = (108, 154, 204), (39, 91, 153), (91, 70, 138), (36, 31, 30)
# Accents (bars, dots, cut paper)
LEAF, OCHRE, BRICK, INDIGO = (138, 177, 146), (237, 186, 58), (196, 88, 62), (74, 98, 146)
BUTTER = (243, 207, 128)
# Inks. CHALK is for dark papers: white plants on CYANOTYPE, white lines on NIGHT.
INK, SEPIA, CHALK, COBALT = (24, 22, 20), (92, 66, 44), (236, 234, 224), (26, 74, 196)

SS = 2  # ink supersampling


# ---------------------------------------------------------------- small maths

def catmull(pts, step=3.0):
    """Smooth, evenly spaced points through the control points `pts`, flat or in space."""
    P = np.asarray(pts, float)
    far = (lambda d: np.hypot(*d)) if P.shape[1] == 2 else np.linalg.norm
    if len(P) == 2:
        n = max(2, int(far(P[1] - P[0]) / step))
        return P[0] + (P[1] - P[0]) * np.linspace(0, 1, n + 1)[:, None]
    ext = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    for a, b, c, d in zip(ext[:-3], ext[1:-2], ext[2:-1], ext[3:]):
        n = max(2, int(far(c - b) / step))
        t = np.linspace(0, 1, n, endpoint=False)[:, None]
        out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2
                         + (3 * b - a - 3 * c + d) * t ** 3))
    return np.vstack(out + [P[-1:]])


def closed(pts, step=3.0):
    """A smooth closed outline through `pts` (do not repeat the first point). Use it for every organic silhouette."""
    k = list(map(tuple, pts))
    n = len(k)
    P = np.array(k[-2:] + k + k[:2], float)
    out = []
    for i in range(2, n + 2):
        a, b, c, d = P[i - 1], P[i], P[i + 1], P[(i + 2) if i + 2 < len(P) else 4]
        m = max(2, int(np.hypot(*(c - b)) / step))
        t = np.linspace(0, 1, m, endpoint=False)[:, None]
        out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.vstack(out)


def normals(P):
    d = np.gradient(P, axis=0)
    d /= np.maximum(np.hypot(d[:, 0], d[:, 1]), 1e-6)[:, None]
    return np.stack([-d[:, 1], d[:, 0]], 1)


def ellipse(cx, cy, rx, ry, rot=0, n=72):
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    x, y, c, s = rx * np.cos(a), ry * np.sin(a), math.cos(rot), math.sin(rot)
    return np.stack([cx + x * c - y * s, cy + x * s + y * c], 1)


def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


class Plate:
    def __init__(self, w=2000, h=1125, paper=BEIGE, seed="plate"):
        self.w, self.h, self.paper = w, h, paper
        self.key = zlib.crc32(str(seed).encode())
        self.R = np.random.default_rng(self.key)
        self.ground = Image.new("RGB", (w, h), paper)
        self.ink = Image.new("L", (w * SS, h * SS), 0)
        self.inks = Image.new("RGB", (w, h), INK)    # the ink colour at every point
        self.own = self.inks.copy()                  # the same without what was drawn in another colour
        self.below = None                            # the ink outside of `colored`
        self.d = ImageDraw.Draw(self.ink)
        self.over = []           # machine marks: (mask, colour, alpha on paper, alpha on ink)
        self.window = None       # the box that `inside` crops to
        self.clean = []          # boxes without flecks of ink, see `keep_clean`
        self.fine = False        # set by what needs exact edges between inks: see `render`

    # ------------------------------------------------------------ random help

    def r(self, a, b=None):
        return self.R.uniform(-a, a) if b is None else self.R.uniform(a, b)

    def wave(self, n, period):
        """Smooth 1-D noise, about -1..1, `period` samples per swing."""
        k = max(4, int(n / max(period, 1)) + 4)
        return catmull_1d(self.R.uniform(-1, 1, k), n)

    def field(self, w, h, cx, cy=None):
        """Smooth 2-D noise 0..1 (float32); cell cx by cy pixels."""
        cy = cy or cx
        small = self.R.integers(0, 256, (max(2, int(h / cy) + 2), max(2, int(w / cx) + 2)), np.uint8)
        return np.asarray(Image.fromarray(small).resize((w, h), Image.BICUBIC), np.float32) / 255

    # ------------------------------------------------------------ panels

    def tile(self, x0, y0, x1, y1, color, ink=None):
        """A hard-edged field, given in fractions of the picture: tile(0, 0, .5, 1, BONE) is the left half.

        It changes the paper, and with `ink` the ink colour, but it does not crop. So one drawing made afterwards runs
        across the seam and turns from black on paper into white on blue at the exact edge.
        """
        box = (round(x0 * self.w), round(y0 * self.h), round(x1 * self.w), round(y1 * self.h))
        self.ground.paste(color, box)
        for im in (self.inks, self.own):
            im.paste(ink or INK, box)
        return box

    @contextmanager
    def panel(self, x0, y0, x1, y1, color=SAGE, skew=5, soft=1.2, ink=None):
        """A trimmed sheet in pixels, its corners nudged off square. Ink drawn inside is cropped to it.

        With `skew=0, soft=0` it is a hard-edged field that still crops.
        """
        c = [(x0 + self.r(skew * .5), y0 + self.r(skew)), (x1 + self.r(skew * .5), y0 + self.r(skew)),
             (x1 + self.r(skew * .5), y1 + self.r(skew)), (x0 + self.r(skew * .5), y1 + self.r(skew))]
        edge = []
        for a, b in zip(c, c[1:] + c[:1]):
            P = catmull([a, b], 14)
            edge.append((P + normals(P) * (self.wave(len(P), 9) * min(.7, skew))[:, None])[:-1])
        yield from self._sheet(np.vstack(edge), color, soft, ink)

    @contextmanager
    def torn(self, pts, color=SKY, rough=5, ink=None):
        """A torn scrap with outline `pts`: a ragged edge with a pale core showing."""
        P = catmull(list(pts) + [pts[0]], 4)
        n = len(P)
        off = self.wave(n, 11) * rough + self.wave(n, 2.2) * rough * .45
        off *= np.minimum(1, np.minimum(np.arange(n), np.arange(n)[::-1]) / 12)
        P = P + normals(P) * off[:, None]
        lip = P + normals(P) * (np.abs(self.wave(n, 5)) * rough * .9 + 1)[:, None] * self._outward(P)
        pale = tuple(int(v + (244 - v) * .6) for v in self.paper)
        self.ground.paste(pale, mask=self._mask(lip, 1.0))
        yield from self._sheet(P, color, .7, ink)

    @staticmethod
    def _outward(P):
        x, y = P[:, 0], P[:, 1]
        return 1 if np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y) < 0 else -1

    def _mask(self, poly, soft=0.0):
        m = Image.new("L", (self.w * SS, self.h * SS), 0)
        ImageDraw.Draw(m).polygon([(float(x) * SS, float(y) * SS) for x, y in poly], fill=255)
        m = m.resize((self.w, self.h), Image.BOX)
        return m.filter(ImageFilter.GaussianBlur(soft)) if soft else m

    def _sheet(self, poly, color, soft, ink=None):
        mask = self._mask(poly, soft)
        self.ground.paste(color, mask=mask)
        for im in (self.inks, self.own):
            im.paste(ink or INK, mask=mask.point(lambda v: 255 * (v > 127)))
        big = mask.resize((self.w * SS, self.h * SS), Image.BILINEAR)
        outer, self.ink = self.ink, Image.new("L", self.ink.size, 0)
        self.d = ImageDraw.Draw(self.ink)
        try:
            yield self
        finally:
            inner = np.asarray(self.ink)
            m = np.asarray(big) > 127
            merged = np.where(m, inner, np.asarray(outer))   # a sheet covers what lies under it
            self.ink = Image.fromarray(merged.astype(np.uint8))
            self.d = ImageDraw.Draw(self.ink)

    # ------------------------------------------------------------ hand marks

    def _poly(self, pts, v=255):
        if len(pts) > 2:
            self.d.polygon([(float(x) * SS, float(y) * SS) for x, y in pts], fill=v)

    def knock(self, poly):
        """Erase ink under an outline, so a nearer object hides what is behind it."""
        self._poly(poly, 0)
        if self.fine:
            m = Image.new("L", self.ink.size, 0)
            ImageDraw.Draw(m).polygon([(float(x) * SS, float(y) * SS) for x, y in poly], fill=255)
            self.hide(m)

    def hide(self, mask, x=0, y=0):
        """Like `knock`, under a mask of SS dots to the pixel whose corner is at x, y: the ink goes, and the colour it had."""
        whole = Image.new("L", self.ink.size, 0)
        whole.paste(mask, (x * SS, y * SS))
        if self.window:
            box = tuple(int(v) * SS for v in self.window)
            part = whole.crop(box)
            whole = Image.new("L", self.ink.size, 0)
            whole.paste(part, box[:2])
        for im in (self.ink, self.below):
            if im:
                im.paste(0, mask=whole)
        self.inks.paste(self.own, mask=whole.resize((self.w, self.h), Image.BOX).point(lambda v: 255 * (v > 127)))

    def stroke(self, pts, w=2.2, taper=.35, wob=.7, dry=0.0, smooth_path=True, press=.3, grain=0.0):
        """One pen stroke. `dry` 0..1 is how often the pen runs out; `taper` thins both ends.

        `grain` 0..1 changes the pen for a crayon or soft pencil: the paper shows through the line.
        """
        P = catmull(pts) if smooth_path else np.asarray(pts, float)
        n = len(P)
        if n < 2:
            return
        N = normals(P)
        P = P + N * (self.wave(n, 22) * wob)[:, None]
        t = np.linspace(0, 1, n)
        width = w * (1 + press * self.wave(n, 16))
        if taper:
            width *= np.minimum(1, .25 + np.minimum(t, 1 - t) / max(taper * .5, 1e-3) * .75)
        keep = np.ones(n, bool)
        if dry:                                                   # first the line thins, then it breaks
            load = .5 + .5 * self.wave(n, 40) + .22 * self.wave(n, 5)
            width *= np.clip(1 - dry * 1.25 * (1 - load), .3, 1.1)
            keep = load > dry * .42 - .2
        half = np.maximum(width, .5)[:, None] / 2
        i = 0
        while i < n:
            if not keep[i]:
                i += 1
                continue
            j = i
            while j < n and keep[j]:
                j += 1
            if j - i > 1:
                a, b, k = P[i:j], N[i:j], half[i:j]
                self._poly(np.vstack([a + b * k, (a - b * k)[::-1]]), int(255 - 158 * grain))
            i = j

    def compass(self, cx, cy, r, w=2.6, dry=None, gap=0):
        """A circle by an unsteady hand: not quite round, uneven pressure, and the ends overshoot."""
        dry = self.R.choice([0, 0, .1, .3, .5]) if dry is None else dry
        start, over = self.r(0, 2 * math.pi), self.r(.12, .75)
        n = int(r * 1.6) + 24
        a = start + np.linspace(0, 2 * math.pi + over - gap, n)
        e, tilt = self.r(.012), self.r(0, math.pi)
        rad = r * (1 + e * np.cos(2 * (a - tilt)) + .004 * self.wave(n, n / 9))
        rad = rad + np.linspace(0, self.r(2, 6) * self.R.choice([-1, 1]), n)   # the pen drifts: the ends miss
        P = np.stack([cx + rad * np.cos(a), cy + rad * np.sin(a)], 1)
        self.stroke(P, w, taper=.05, wob=.5, dry=dry, smooth_path=False, press=.45)

    # ------------------------------------------------------------ helpers for ink

    def ribbon(self, pts, w, v=255):
        """A line whose thickness is given point by point (or once): how a burin swells and lifts. It may cross itself."""
        P = np.asarray(pts, float)
        w = np.broadcast_to(np.asarray(w, float), (len(P),))
        N, i = normals(P), 0
        while i < len(P) - 1:
            j = min(i + 12, len(P))
            if np.max(w[i:j]) > .45:
                h = np.maximum(w[i:j, None], .3) / 2
                self._poly(np.vstack([P[i:j] + N[i:j] * h, (P[i:j] - N[i:j] * h)[::-1]]), v)
            i += 10

    def thread(self, pts, w=8, gap=4, color=None, smooth_path=True):
        """A line that stays readable on top of an engraving, because a margin of bare paper keeps it free.

        Good for the one thing that runs through a whole plate or a series. Returns its points.
        """
        P = catmull(pts, 3) if smooth_path else np.asarray(pts, float)
        n = len(P)
        P = P + normals(P) * (.8 * self.wave(n, 30))[:, None]
        ww = w * (1 + .13 * self.wave(n, 40) + .05 * self.wave(n, 6))
        self.ribbon(P, ww + 2 * gap, 0)
        with self.colored(color) if color else nullcontext():
            self.ribbon(P, ww)
            for i in (0, -1):
                self._poly(ellipse(*P[i], ww[i] / 2, ww[i] / 2, 0, 16))
        return P

    @contextmanager
    def inside(self, x0, y0, x1, y1):
        """Whatever is drawn here stays inside the box (pixels): one drawing cropped exactly at its seam."""
        keep, n = [im.copy() for im in (self.ground, self.inks, self.own, self.ink)], len(self.over)
        outer, self.window, self.fine = self.window, (x0, y0, x1, y1), True
        try:
            yield self
        finally:
            self.window = outer
            box = tuple(int(v) for v in (x0, y0, x1, y1))
            for now, was in zip((self.ground, self.inks, self.own, self.ink), keep):
                b = tuple(v * SS for v in box) if now is self.ink else box
                was.paste(now.crop(b), b[:2])
                now.paste(was)
            for i, (m, *how) in enumerate(self.over[n:], n):
                part = Image.new("L", m.size, 0)
                part.paste(m.crop(box), box[:2])
                self.over[i] = part, *how

    @contextmanager
    def colored(self, color):
        """Ink drawn here prints in `color`: a blue pen, red chalk, the second block of a two-colour print."""
        before = self.below
        outer = self.below = self.ink
        self.ink, self.fine = Image.new("L", outer.size, 0), True
        self.d = ImageDraw.Draw(self.ink)
        try:
            yield self
        finally:
            self.below = before
            m = self.ink.resize((self.w, self.h), Image.BOX).point(lambda v: 255 if v > 4 else 0)
            self.inks.paste(color, mask=m)
            self.ink = ImageChops.lighter(outer, self.ink)
            self.d = ImageDraw.Draw(self.ink)

    def ruled(self, a, b, w=2.2, over=7, dry=0.0):
        """A line drawn against a ruler: straight, but it runs past its marks."""
        a, b = np.asarray(a, float), np.asarray(b, float)
        u = (b - a) / max(np.hypot(*(b - a)), 1e-6)
        a, b = a - u * self.r(0, over), b + u * self.r(0, over)
        self.stroke([a + self.r(1.2), b + self.r(1.2)], w, taper=.04, wob=.35, dry=dry)

    def crayon(self, poly, dark=.6, angle=.9, w=7, layers=2):
        """Fill a shape with soft pencil or crayon, stroke beside stroke. `dark` 0..1."""
        Q = np.asarray(poly, float)
        keep, self.ink = self.ink, Image.new("L", self.ink.size, 0)
        self.d = ImageDraw.Draw(self.ink)
        c, size = (Q.min(0) + Q.max(0)) / 2, float(np.hypot(*(Q.max(0) - Q.min(0)))) / 2 + w
        for k in range(layers):
            a = angle + k * .5
            u, v = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
            t = -size
            while t < size:
                m = c + v * t
                self.stroke([m - u * size, m + v * self.r(3), m + u * size], w * self.r(.7, 1.3), taper=0, wob=1.2,
                            grain=float(np.clip(1.12 - dark * .9 + self.r(.1), 0, 1)))
                t += w * self.r(.6, 1.25) * (1.5 - dark * .8)
        m = Image.new("L", keep.size, 0)
        ImageDraw.Draw(m).polygon([(float(x) * SS, float(y) * SS) for x, y in Q], fill=255)
        keep.paste(self.ink, mask=m)
        self.ink = keep
        self.d = ImageDraw.Draw(self.ink)

    def scribble(self, pts, w=3, loops=0, size=60, **kw):
        """A free line through `pts` that never lifts. With `loops` it curls round itself on the way."""
        P = catmull(pts, 4)
        if loops:
            t = np.linspace(0, 1, len(P))
            a = 2 * math.pi * loops * t + self.wave(len(P), len(P) / (loops * 2 + 1)) * 1.1
            k = size * np.minimum(1, np.minimum(t, 1 - t) * 6) * (1 + .35 * self.wave(len(P), len(P) / (loops + 1)))
            P = P + np.stack([np.cos(a), np.sin(a)], 1) * k[:, None]
        self.stroke(P, w, taper=.02, wob=.6, smooth_path=False, **kw)

    def burst(self, cx, cy, r0, r1, n=16, w=3, **kw):
        """A hand-drawn zigzag star, no two spikes alike."""
        P = [(cx + math.cos(a) * r, cy + math.sin(a) * r) for i in range(n * 2 + 1)
             for a, r in [(math.pi * i / n + self.r(.07), (r1 if i % 2 else r0) * self.r(.82, 1.18))]]
        P[-1] = P[0]
        for a, b in zip(P, P[1:]):
            self.stroke([a, b], w, taper=0, wob=.5, **kw)

    # ------------------------------------------------------------ engraved marks

    def tube(self, spine, radii, cap=False, foot=False, w=2.6, density=1.0, bark=1.0, pith=True):
        """A branch, stem, bone, pipe or rod: outline, then broken hatching along its length."""
        P = catmull(spine, 4)
        n = len(P)
        N = normals(P)
        rad = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(radii)), radii)
        rad = rad * (1 + .035 * bark * self.wave(n, 14))
        L, Rr = P + N * rad[:, None], P - N * rad[:, None]
        self.knock(np.vstack([L, Rr[::-1]]))
        mean = float(np.mean(N, 0) @ np.array([-.75, -.66]))      # > 0: the +N side faces the light
        side = 1 if mean >= 0 else -1
        lines = max(5, int(np.mean(rad) * 2 / 2.7 * density))
        for k in range(lines):
            u = -1 + 2 * (k + .5) / lines + self.r(.5 / lines)
            shade = 1 - smooth(-.95, .35, u * side) + .55 * smooth(.62, 1.0, u * side)
            i = int(self.r(0, 14))
            while i < n - 3:
                run = int(self.r(8, 30) * (.35 + 1.5 * shade)) + 3
                if self.R.random() < .2 + shade * .95:
                    j = min(n - 1, i + run)
                    seg = P[i:j + 1] + N[i:j + 1] * (rad[i:j + 1] * u)[:, None]
                    self.stroke(seg, .9 + 1.9 * shade, taper=.5, wob=.45 * bark, smooth_path=False)
                i += run + int(self.r(1, 12) * (1.5 - min(1.2, shade)))
        self.stroke(L, w * (.8 if side > 0 else 1.35), taper=0, wob=.8 * bark, smooth_path=False)
        self.stroke(Rr, w * (1.35 if side > 0 else .8), taper=0, wob=.8 * bark, smooth_path=False)
        for on, i in ((cap, -1), (foot, 0)):
            if on:
                d = P[i] - P[i - 1 if i else 1]
                rot = math.atan2(d[1], d[0]) + math.pi / 2 + self.r(.16)
                rx = float(rad[i])
                E = ellipse(*P[i], rx, rx * .42, rot)
                self.knock(E)
                self.stroke(np.vstack([E, E[:3]]), w, taper=0, wob=.5, smooth_path=False)
                if pith and rx > 9:
                    q = P[i] + [self.r(rx * .1), self.r(rx * .05)]
                    self.stroke(np.vstack([e := ellipse(*q, rx * .2, rx * .12, rot, 24), e[:2]]), w * .6, taper=0,
                                wob=.3, smooth_path=False)

    def engrave(self, poly, pitch=5.0, angle=.5, depth=.5, light=(-.6, -.7), lo=.2, dark=1.0, cross=.68,
                bend=1.0, outline=2.6, tone=None, holes=()):
        """Turn any silhouette into an engraved solid.

        The shape is puffed up like a cushion, lit from `light`, and the shadow is written in lines that swell,
        break off and curve over the form. `angle` is the line direction in radians, `depth` 0..1 how round it is,
        `lo` the tone below which the paper stays bare, `cross` the tone above which a second set crosses.
        `tone(x, y)` may return an array 0 (light) .. 1 (dark) to add your own shading.
        """
        Q = np.asarray(poly, float)
        self.knock(Q)
        x0, y0 = np.maximum(np.floor(Q.min(0)).astype(int) - 4, 0)
        x1, y1 = np.minimum(np.ceil(Q.max(0)).astype(int) + 4, [self.w, self.h])
        if x1 <= x0 or y1 <= y0:
            return
        W, H = (x1 - x0) * SS, (y1 - y0) * SS
        m = Image.new("L", (W, H), 0)
        md = ImageDraw.Draw(m)
        md.polygon([((x - x0) * SS, (y - y0) * SS) for x, y in Q], fill=255)
        for h in holes:
            md.polygon([((x - x0) * SS, (y - y0) * SS) for x, y in h], fill=0)
        size = float(min(Q.max(0) - Q.min(0)))
        small = m.resize((max(2, W // 4), max(2, H // 4)), Image.BOX)
        ht = sum(np.asarray(small.filter(ImageFilter.GaussianBlur(max(.6, size * SS / 4 * k))), np.float32)
                 for k in (.03, .08, .18, .3)) / (4 * 255)
        ht = np.sqrt(np.clip(ht, 0, 1)) * (size * SS / 4) * depth * 1.5
        gy, gx = np.gradient(ht)
        nz = 1 / np.sqrt(1 + gx ** 2 + gy ** 2)
        lx, ly = np.array(light) / np.hypot(*light) * .78
        lit = np.clip((-gx * lx - gy * ly) * nz + nz * .63, 0, 1)
        up = lambda a: np.asarray(Image.fromarray(a.astype(np.float32)).resize((W, H), Image.BILINEAR))
        T = up(1 - lit)
        X, Y = np.meshgrid(np.arange(x0, x1, 1 / SS, np.float32)[:W], np.arange(y0, y1, 1 / SS, np.float32)[:H])
        if tone is not None:
            T = np.clip(T + tone(X, Y), 0, 1)
        bulge = up(ht) / (size * SS / 4 + 1e-6) * size * .28 * bend
        warp = (self.field(W, H, 130) - .5) * pitch * 1.6
        M = np.asarray(m) > 127
        out = self._lines(X, Y, T, pitch, angle, bulge + warp, lo, dark)
        if cross < 1:
            C = self._lines(X, Y, (T - cross) / (1 - cross) * .75, pitch * 1.05, angle + 1.0, bulge * .6 - warp, .12, dark)
            out = np.maximum(out, C)
        box = (x0 * SS, y0 * SS)
        cur = np.asarray(self.ink.crop((*box, box[0] + W, box[1] + H)))
        self.ink.paste(Image.fromarray(np.where(M, np.maximum(cur, out), cur).astype(np.uint8)), box)
        if outline:
            C = np.vstack([Q, Q[:1]])
            self.outline(C, outline, light)
            for h in holes:
                self.outline(np.vstack([h, h[:1]]), outline, light)

    def _lines(self, X, Y, T, pitch, angle, shift, lo, dark):
        s, c = math.sin(angle), math.cos(angle)
        v = (-X * s + Y * c + shift) / pitch
        idx = np.floor(v).astype(np.int32)
        idx -= idx.min()
        n = int(idx.max()) + 1
        jit = self.R.uniform(-.09, .09, n).astype(np.float32)[idx]            # every line has its own weight
        u = X * c + Y * s
        pos = (u / (pitch * 7) + self.R.uniform(0, 99, n).astype(np.float32)[idx])
        cell = self.R.uniform(-.13, .13, 4096).astype(np.float32)
        k = np.floor(pos).astype(np.int32)
        f = pos - k
        brk = cell[(k + idx * 31) % 4096] * (1 - f) + cell[(k + 1 + idx * 31) % 4096] * f   # and stops where it likes
        tone = np.clip((T + jit + brk - lo) / (1 - lo), 0, 1) ** .85 * dark
        dist = np.abs(v - np.floor(v) - .5) * 2                              # 0 at the middle of a line
        half = tone * .86
        aa = 2 / (pitch * SS)
        return np.where(tone > .03, np.clip((half - dist) / aa + .5, 0, 1), 0) * 255

    def outline(self, P, w=2.6, light=(-.6, -.7), wob=.6, dry=0.0):
        """A contour that is thin where the light falls and heavy on the shadow side."""
        P = np.asarray(P, float)
        C = P if len(P) > 60 else catmull(P, 4) if len(P) > 24 else np.vstack(
            [catmull([a, b], 4)[:-1] for a, b in zip(P[:-1], P[1:])] + [P[-1:]])
        n = len(C)
        N = normals(C) * self._outward(C)
        k = (N @ (np.array(light) / np.hypot(*light)))
        k = np.convolve(np.pad(k, 6, mode="edge"), np.ones(13) / 13, "valid")
        width = w * (1 - .42 * k) * (1 + .22 * self.wave(n, 18))
        C = C + N * (self.wave(n, 20) * wob)[:, None]
        half = width[:, None] / 2
        for i in range(0, n - 1, 24):
            a, b, h = C[i:i + 26], N[i:i + 26], half[i:i + 26]
            if dry and self.R.random() < dry:
                continue
            self._poly(np.vstack([a + b * h, (a - b * h)[::-1]]))

    def facet(self, poly, tone=.5, angle=.6, pitch=5, w=2.2):
        """A flat face (crystal, box, cut paper) filled with even lines. `tone` 0 bare .. 1 nearly black."""
        self.engrave(poly, pitch=pitch, angle=angle, depth=0, lo=.05, cross=.8, bend=0, outline=w,
                     tone=lambda X, Y: tone - .37)

    def lathe(self, cx, y0, profile, pitch=5, glass=False, level=None, w=2.6, squash=.2, lo=.2):
        """A turned object standing upright: flask, pot, bulb, bell jar, column, spinning top.

        `profile` is [(distance down from y0, radius), ...]. Glass is mostly outline, with a fill line at `level`.
        """
        pr = catmull(profile, 4)
        ys, rs = y0 + pr[:, 0], np.maximum(pr[:, 1], .5)
        left, right = np.stack([cx - rs, ys], 1), np.stack([cx + rs, ys], 1)
        a = np.linspace(0, math.pi, 24)
        base = np.stack([cx + rs[-1] * np.cos(a), ys[-1] + rs[-1] * squash * np.sin(a)], 1)
        poly = np.vstack([left[::-1], right, base])
        rim = ellipse(cx, ys[0], rs[0], rs[0] * squash)
        if glass:
            self.knock(poly)
            self.outline(np.vstack([poly, poly[:1]]), w)
            for off, dry in ((.86, .35), (.78, .6), (-.84, .5)):       # reflections run beside the walls
                q = np.stack([cx + rs * off, ys], 1)[int(len(ys) * .12):int(len(ys) * .93)]
                self.stroke(q, 1.5, dry=dry, wob=.3, smooth_path=False)
            if level is not None:
                r = float(np.interp(level, pr[:, 0], rs))
                E = ellipse(cx, y0 + level, r, r * squash)
                self.stroke(np.vstack([E, E[:2]]), w * .7, taper=0, wob=.3, smooth_path=False)
                for t in np.arange(level + pitch * 1.6, pr[-1, 0], pitch * 1.5):
                    r = float(np.interp(t, pr[:, 0], rs)) * .97
                    b = np.linspace(self.r(.1, .5), math.pi - self.r(.05, .9), 26)
                    self.stroke(np.stack([cx + r * np.cos(b), y0 + t + r * squash * np.sin(b)], 1), 1.5, dry=.25,
                                wob=.3, smooth_path=False)
        else:
            self.engrave(poly, pitch=pitch, angle=self.r(.03), depth=.6, bend=0, outline=w, lo=lo)
        self.knock(rim)
        self.stroke(np.vstack([rim, rim[:2]]), w * .85, taper=0, wob=.3, smooth_path=False)

    def leaf(self, x, y, angle, length=70, width=.28, curl=.25, w=2.0, shade=True):
        """One leaf from its stalk at x, y. `angle` in radians, `curl` bends the midrib."""
        t = np.linspace(0, 1, 26)
        a = angle + curl * t * 2 + self.r(.05)
        step = length / 25
        mid = np.stack([x + np.cumsum(np.cos(a)) * step, y + np.cumsum(np.sin(a)) * step], 1)
        N = normals(mid)
        half = length * width * .5 * np.sin(np.pi * t ** .8) * (1 + .06 * self.wave(26, 4))
        L, Rr = mid + N * half[:, None], mid - N * (half * self.r(.75, 1.05))[:, None]
        self.knock(np.vstack([L, Rr[::-1]]))
        self.stroke(L, w, taper=.3, wob=.4, smooth_path=False)
        self.stroke(Rr, w * 1.3, taper=.3, wob=.4, smooth_path=False)
        self.stroke(mid[:-2], w * .7, taper=.6, wob=.3, dry=.15, smooth_path=False)
        if length > 120:                                                  # a big leaf shows its veins
            for i in range(3, 22, 2):
                for edge in (L, Rr):
                    j = min(25, i + 4)
                    q = mid[i] + (edge[j] - mid[i]) * .9
                    m = (mid[i] + q) / 2 + (mid[min(25, i + 2)] - mid[i]) * .35 * -1
                    self.stroke([mid[i], m, q], 1.6, taper=.6, wob=.3)
        if shade and length > 26:
            low = Rr if N[12, 1] * -1 > 0 else L                         # hatch the half turned to the ground
            for i in np.arange(3, 22, np.clip(110 / length, .34, 3)).astype(int):
                j = min(25, i + 3)
                if self.R.random() < .85:
                    q = mid[i] + (low[j] - mid[i]) * self.r(.55, .95)
                    self.stroke([mid[i], q], 1.1, taper=.7, wob=.2)

    def foliage(self, path, every=26, size=44, start=.12, droop=.35, w=1.9):
        """Leaves set alternately along a twig, as in an orchard manual."""
        P = catmull(path, 3)
        N = normals(P)
        i, side = int(len(P) * start), 1
        while i < len(P) - 1:
            d = P[min(i + 2, len(P) - 1)] - P[i - 1]
            a = math.atan2(d[1], d[0]) + side * self.r(.6, 1.25)
            self.leaf(*P[i], a, size * self.r(.7, 1.2), self.r(.22, .34), side * -.1 + droop * math.cos(a) * self.r(.4, 1.2),
                      w, shade=size > 40)
            side, i = -side, i + max(1, int(every / 3 * self.r(.7, 1.3)))

    def soil(self, x0, x1, y, depth=26, w=1.8):
        """A tuft of ground: short curved strokes, dense in the middle, ragged at the ends."""
        for _ in range(int((x1 - x0) * min(.9, .1 + depth * .03))):
            t = np.clip(self.R.normal(.5, .23), 0, 1)
            env = math.sin(math.pi * t) ** .6
            x, yy = x0 + (x1 - x0) * t, y + self.r(-depth * .35, depth) * env
            ln = self.r(6, 24) * (.5 + env)
            self.stroke([(x, yy), (x + ln * .5, yy - self.r(-2, 7)), (x + ln, yy + self.r(3))], w * self.r(.6, 1.3), wob=.3)

    # ------------------------------------------------------------ things on the paper itself

    def _tint(self, draw, color, alpha, soft=.4):
        """Draw with `draw(ImageDraw, scale)` as coloured ink soaked into the ground."""
        m = Image.new("L", (self.w * SS, self.h * SS), 0)
        draw(ImageDraw.Draw(m), SS)
        m = m.resize((self.w, self.h), Image.BOX).filter(ImageFilter.GaussianBlur(soft))
        m = Image.fromarray((np.asarray(m, np.float32) * alpha * (.72 + .5 * self.field(self.w, self.h, 60))).clip(0, 255).astype(np.uint8))
        self.ground.paste(color, mask=m)

    def grid(self, x0, y0, x1, y1, pitch=34, color=(126, 74, 84), alpha=.55, w=1.3, major=0):
        """Ruled graph paper: spacing and slope both drift a little."""
        def go(d, s):
            tilt = self.r(.0022)
            for ax in (0, 1):
                lo, hi, a, b = (x0, x1, y0, y1) if ax == 0 else (y0, y1, x0, x1)
                n, v = 0, lo + pitch * self.r(.2, .9)
                while v < hi:
                    q, k = v + self.r(.9), tilt * (b - a) * (1 if ax else -1)
                    ww = w * (1.8 if major and n % major == 0 else 1) * self.r(.8, 1.2)
                    line = [(q, a), (q + k, b)] if ax == 0 else [(a, q), (b, q + k)]
                    d.line([(px * s, py * s) for px, py in line], fill=255, width=max(1, round(ww * s)))
                    v, n = v + pitch + self.r(.6), n + 1
        self._tint(go, color, alpha)

    def dotted(self, x0, y0, x1, y1, pitch=38, color=(150, 150, 170), alpha=.75, r=1.7):
        """Dot-grid notebook paper."""
        self._tint(lambda d, s: [d.ellipse([(x - r) * s, (y - r) * s, (x + r) * s, (y + r) * s], fill=255)
                                 for x in np.arange(x0 + pitch * .6, x1 - r, pitch)
                                 for y in np.arange(y0 + pitch * .6, y1 - r, pitch)], color, alpha, .3)

    def lined(self, x0, y0, x1, y1, lead=46, color=(126, 158, 184), margin=(206, 120, 120), alpha=.6):
        """Ruled notebook or ledger paper, with a double margin line when `margin` is a colour."""
        def rules(d, s):
            y = y0 + lead * 1.6
            while y < y1 - 3:
                d.line([(x0 * s, (y + self.r(.8)) * s), ((x1 - 1) * s, (y + self.r(.8)) * s)], fill=255, width=round(1.3 * s))
                y += lead
        self._tint(rules, color, alpha)
        if margin:
            x = x0 + (x1 - x0) * .1
            for off in (0, 7):
                self.tint_line((x + off, y0 + 1), (x + off - 1, y1 - 1), margin, 1.6, .7)

    def halftone(self, x0, y0, x1, y1, pitch=11, color=(70, 58, 52), size=.62, alpha=.8, angle=45):
        """The dot screen of an enlarged newspaper picture. A sheet of it is a quiet neighbour for a drawing."""
        x0, y0, x1, y1 = (int(round(v)) for v in (x0, y0, x1, y1))
        W, H = (x1 - x0) * SS, (y1 - y0) * SS
        X, Y = np.meshgrid(np.arange(W, dtype=np.float32) / SS, np.arange(H, dtype=np.float32) / SS)
        a = math.radians(angle)
        u = (X * math.cos(a) + Y * math.sin(a)) / pitch
        v = (-X * math.sin(a) + Y * math.cos(a)) / pitch
        d = np.hypot(u - np.round(u), v - np.round(v)) * 2
        r = size * (.66 + .5 * self.field(W, H, 520)) + (self.field(W, H, 5) - .5) * .3
        m = Image.fromarray((np.clip((r - d) * pitch * .45 + .5, 0, 1) * 255).astype(np.uint8)).resize((x1 - x0, y1 - y0), Image.BOX)
        m = np.asarray(m.filter(ImageFilter.GaussianBlur(.6)), np.float32) * alpha
        self.ground.paste(color, (x0, y0), Image.fromarray(m.astype(np.uint8)))

    def marble(self, x0, y0, x1, y1, colors=(STRAW, (22, 92, 158), SUN, (170, 188, 184)), drops=420, combs=16):
        """Marbled endpaper: drops of colour on water, then drawn through with a comb. First colour is the ground."""
        x0, y0, x1, y1 = (int(round(v)) for v in (x0, y0, x1, y1))
        W, H = x1 - x0, y1 - y0
        X, Y = (g.astype(np.float32) for g in np.meshgrid(np.arange(W), np.arange(H)))
        for _ in range(combs):                                   # undo the strokes, last one first
            cx, cy, a = self.r(0, W), self.r(0, H), self.r(0, 2 * math.pi)
            if self.R.random() < .45:                            # a swirl
                q = np.hypot(X - cx, Y - cy)
                t = self.r(1.2, 3.2) * self.R.choice([-1, 1]) * np.exp(-q / self.r(70, 210))
                c, s = np.cos(t), np.sin(t)
                X, Y = cx + (X - cx) * c - (Y - cy) * s, cy + (X - cx) * s + (Y - cy) * c
            else:                                                # a straight stroke
                q = np.abs((X - cx) * -math.sin(a) + (Y - cy) * math.cos(a))
                k = self.r(90, 280) * np.exp(-q / self.r(14, 60))
                X, Y = X - k * math.cos(a), Y - k * math.sin(a)
        X += (self.field(W, H, 46) - .5) * 16
        Y += (self.field(W, H, 46) - .5) * 16
        idx = np.zeros((H, W), np.uint8)
        for i in range(drops):
            cx, cy, r = self.r(-W * .3, W * 1.3), self.r(-H * .3, H * 1.3), self.r(5, 20) + self.R.exponential(15)
            q = (X - cx) ** 2 + ((Y - cy) * self.r(.8, 1.25)) ** 2
            idx[q < r * r] = 1 + i % (len(colors) - 1)
            idx[q < (r * self.r(.45, .85)) ** 2] = 0 if i % 3 else 1 + (i + 1) % (len(colors) - 1)
        im = Image.fromarray(np.array(colors, np.uint8)[idx]).filter(ImageFilter.GaussianBlur(.8))
        self.ground.paste(im, (x0, y0))

    def writing(self, x0, y0, x1, y1, lead=30, color=SEPIA, alpha=.5, size=9):
        """Lines of old handwriting that cannot be read. It is texture; never fake a real document with it."""
        def go(d, s):
            y = y0 + lead
            while y < y1:
                x, slope, lean = x0 + self.r(0, 26), self.r(.006), self.r(.4, .62)
                while x < x1 - size * 3:
                    x = self._word(d, s, x, y + slope * (x - x0), size, lean, x1) + size * self.r(.9, 1.7)
                y += lead + self.r(1.5)
        self._tint(go, color, alpha, .5)

    def _word(self, d, s, x, y, size, lean, stop):
        """One illegible word: arches, bowls and tall strokes, joined as a running hand joins them."""
        P = [(x, y)]
        for _ in range(int(self.r(2, 9))):
            k, g, up = self.R.choice(5, p=[.4, .2, .16, .12, .12]), size * self.r(.55, .95), size * self.r(.75, 1.1)
            if k == 0:      # arch, as in n or m
                P += [(x + g * .3, y - up), (x + g * .75, y - up * .8), (x + g * .8, y - 1), (x + g * 1.1, y - up * .1)]
            elif k == 1:    # bowl, as in a or o
                P += [(x + g * .9, y - up * .9), (x + g * .3, y - up), (x + g * .1, y - up * .3), (x + g * .6, y),
                      (x + g * 1.05, y - up * .5), (x + g * 1.2, y - up * .1)]
            elif k == 2:    # small loop, as in e
                P += [(x + g * .7, y - up * .6), (x + g * .45, y - up), (x + g * .2, y - up * .3), (x + g * .8, y)]
            elif k == 3:    # tall stroke, as in l or t
                P += [(x + g * .7, y - up * 2.4), (x + g * .45, y - up * 2.5), (x + g * .3, y - 2), (x + g * .9, y - 1)]
            else:           # tail, as in g or y
                P += [(x + g * .2, y - up * .7), (x + g * .7, y - up * .1), (x + g * .75, y + up * 1.3),
                      (x + g * .3, y + up * 1.3), (x + g * 1.0, y - up * .1)]
            x = P[-1][0]
            if x > stop - size:
                break
        Q = catmull(P, 2)
        Q[:, 0] += (y - Q[:, 1]) * lean
        w = 1.15 + .55 * self.wave(len(Q), 7)
        for i in range(0, len(Q) - 1, 3):
            d.line([(a * s, b * s) for a, b in Q[i:i + 4]], fill=255, width=max(1, round(float(w[i]) * s)))
        return x

    def pencil(self, paths, w=1.5, color=SEPIA, alpha=.6):
        """Soft lead on the paper itself, under all ink: construction lines, a first attempt, a note to oneself. One path or a list."""
        P = [catmull(q, 4) if len(q) < 12 else np.asarray(q, float) for q in ([paths] if len(paths) and np.ndim(paths[0][0]) == 0 else paths)]
        self._tint(lambda d, s: [d.line([(x * s, y * s) for x, y in q[i:i + 9]], fill=int(self.r(120, 255)), width=max(1, round(w * s * self.r(.6, 1.2))))
                                 for q in P for i in range(0, len(q) - 1, 8)], color, alpha, .5)

    def tint_line(self, a, b, color=(168, 88, 80), w=1.5, alpha=.6):
        """One coloured rule printed on the paper: a ledger margin, a baseline, an axis."""
        q = [(a[0] + self.r(1), a[1] + self.r(1)), (b[0] + self.r(1), b[1] + self.r(1))]
        self._tint(lambda d, s: d.line([(x * s, y * s) for x, y in q], fill=255, width=max(1, round(w * s))), color, alpha)

    def wash(self, poly, color, alpha=.8, soft=1.0):
        """A flat tint under the ink, a little off register, like a hand-coloured print."""
        dx, dy = self.r(3), self.r(3)
        m = self._mask(np.asarray(poly, float) + [dx, dy], soft)
        self.ground.paste(color, mask=m.point(lambda v: int(v * alpha)))

    # ------------------------------------------------------------ machine marks

    def _over(self, draw, color, paper_a, ink_a):
        m = Image.new("L", (self.w * 4, self.h * 4), 0)
        draw(ImageDraw.Draw(m))
        self.over.append((m.resize((self.w, self.h), Image.BOX), color, paper_a, ink_a))

    def bar(self, x, y, length, thick=6, angle=0, color=LEAF, alpha=.95):
        """A flat rule starting at x, y. Keep length and thickness identical through a set."""
        c, s, t = math.cos(math.radians(angle)), math.sin(math.radians(angle)), thick / 2
        q = [(x + s * t, y - c * t), (x + length * c + s * t, y + length * s - c * t),
             (x + length * c - s * t, y + length * s + c * t), (x - s * t, y + c * t)]
        self._over(lambda d: d.polygon([(a * 4, b * 4) for a, b in q], fill=255), color, alpha, .55)

    def dot(self, x, y, r=26, color=BUTTER, alpha=.92):
        """A flat disc that marks a point. The engraving stays visible through it."""
        self._over(lambda d: d.ellipse([(x - r) * 4, (y - r) * 4, (x + r) * 4, (y + r) * 4], fill=255), color, alpha, .3)

    def ring(self, x, y, r=40, thick=6, color=OCHRE, alpha=.95):
        self._over(lambda d: d.ellipse([(x - r) * 4, (y - r) * 4, (x + r) * 4, (y + r) * 4], outline=255, width=thick * 4),
                   color, alpha, .5)

    def cut(self, poly, color=SCARLET, alpha=.98, cover=True):
        """A shape cut from coloured paper, for the one thing that differs.

        It hides the ink under it; with `cover=False` the ink prints on top of it.
        """
        q = [(float(x) * 4, float(y) * 4) for x, y in poly]
        self._over(lambda d: d.polygon(q, fill=255), color, alpha, -1 if cover else 0)

    def square(self, x, y, side=40, color=OCHRE, alpha=.92):
        self._over(lambda d: d.rectangle([x * 4, y * 4, (x + side) * 4, (y + side) * 4], fill=255), color, alpha, .3)

    def label(self, text, x, y, size=44, dot=True, r=26, color=BUTTER):
        """An italic key letter, never quite centred on its disc."""
        if dot:
            self.dot(x, y, r, color)
        f = ImageFont.truetype(FONT, size * SS)
        x0, y0, x1, y1 = f.getbbox(text)
        im = Image.new("L", (x1 - x0 + 20, y1 - y0 + 20), 0)
        ImageDraw.Draw(im).text((10 - x0, 10 - y0), text, font=f, fill=255)
        im = im.rotate(self.r(5), Image.BICUBIC, expand=True)
        self.ink.paste(255, (int((x + self.r(2.5)) * SS - im.width / 2), int((y + self.r(2.5)) * SS - im.height / 2)), im)

    # ------------------------------------------------------------ a real old print

    def scan(self, path, x, y, width, angle=0.0, black=70, white=175, wipe=True):
        """Place a scanned public-domain engraving as ink. `black`/`white` are the levels cut-offs.

        The page tone is measured and removed first, so yellowed scans work. Record the source of every scan.
        """
        im = Image.open(path).convert("L")
        k = width * SS / im.width
        im = im.resize((int(width * SS), max(1, int(im.height * k))), Image.LANCZOS)
        a = np.asarray(im, np.float32)
        bg = np.asarray(im.resize((max(1, im.width // 16), max(1, im.height // 16)), Image.BOX)
                        .filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(6))
                        .resize(im.size, Image.BILINEAR), np.float32)
        a = np.clip(a / np.maximum(bg, 1) * 235, 0, 255)
        ink = Image.fromarray((255 * (1 - np.clip((a - black) / (white - black), 0, 1))).astype(np.uint8))
        if angle:
            ink = ink.rotate(angle, Image.BICUBIC, expand=True)
        box = (int(x * SS), int(y * SS))
        if wipe:
            self.ink.paste(ink, box)
        else:
            self.ink.paste(255, box, ink)

    # ------------------------------------------------------------ printing

    def _paper(self):
        w, h, R = self.w, self.h, self.R
        g = R.normal(0, 1, (h, w)).astype(np.float32)
        g8 = Image.fromarray((g * 32 + 128).clip(0, 255).astype(np.uint8))
        fine = np.asarray(g8.filter(ImageFilter.GaussianBlur(.8)), np.float32) - 128
        tex = fine * .16
        tex += (self.field(w, h, 19, 2.4) - .5) * 1.7 + (self.field(w, h, 2.4, 23) - .5) * 1.7      # weave
        tex += (self.field(w, h, 7) - .5) * 3 + (self.field(w, h, 420) - .5) * 5
        fib = Image.new("L", (w, h), 128)
        d = ImageDraw.Draw(fib)
        for _ in range(int(w * h / 2600)):
            x, y, a, l = R.uniform(0, w), R.uniform(0, h), R.uniform(0, math.pi), R.uniform(4, 17)
            d.line([x, y, x + l * math.cos(a), y + l * math.sin(a)], fill=int(R.choice([112, 118, 140, 146])))
        tex += (np.asarray(fib.filter(ImageFilter.GaussianBlur(.6)), np.float32) - 128) * .42
        ghost = Image.new("L", (w, h), 0)                                   # print showing through from the back
        d = ImageDraw.Draw(ghost)
        y = R.uniform(10, 50)
        while y < h:
            x = R.uniform(20, 90)
            while x < w - 40:
                l = R.uniform(12, 60)
                d.line([x, y, x + l, y], fill=int(R.uniform(90, 255)), width=9)
                x += l + R.uniform(9, 20)
            y += 33
        ghost = np.asarray(ghost.filter(ImageFilter.GaussianBlur(3)), np.float32) / 255
        tex -= ghost * (self.field(w, h, 300) > .45) * 1.5
        return tex

    def keep_clean(self, x0, y0, x1, y1):
        """No flecks of ink in this box: over a face, or a gap that must be empty."""
        self.clean.append((x0, y0, x1, y1))

    def _specks(self, n):
        now = self.R
        if self.fine:                                             # their own dice: they stay where they are while the drawing changes
            self.R = np.random.default_rng([self.key, 1])
        for _ in range(n):
            x, y, r = self.r(0, self.w), self.r(0, self.h), min(2.6, .45 + self.R.exponential(.42))
            a = self.r(0, math.pi)
            q, v = ellipse(x, y, r * self.r(.8, 2.1), r, a, 9), int(self.r(110, 255))
            if not any(x0 < x < x1 and y0 < y < y1 for x0, y0, x1, y1 in self.clean):
                self._poly(q, v)
        self.R = now

    def _true_colors(self, had, has):
        """Ink that crept over a line between two inks keeps the colour it came with."""
        col, todo = np.array(self.inks), has & ~had
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1), (0, 2), (0, -2), (2, 0), (-2, 0)):
            to = slice(max(0, dy), self.h + min(0, dy)), slice(max(0, dx), self.w + min(0, dx))
            of = slice(max(0, -dy), self.h + min(0, -dy)), slice(max(0, -dx), self.w + min(0, -dx))
            m = todo[to] & had[of]
            col[to][m] = np.asarray(self.inks)[of][m]
            todo[to] &= ~m
        return col

    def render(self, specks=80, wear=1.0):
        """The print. `specks`: how many flecks of ink fell on it; `wear`: how tired the block is, .5 for fine lines."""
        w, h = self.w, self.h
        self._specks(specks)
        W, H = self.ink.size
        a = np.asarray(self.ink)
        had = np.asarray(self.ink.resize((w, h), Image.BOX)) > 6 if self.fine else None
        # The block and the paper do not touch evenly: edges creep, solid areas pick, some lines print faint.
        dx = ((self.field(W, H, 13) - .5) * 2.8 * wear).astype(np.int16)
        dy = ((self.field(W, H, 13) - .5) * 2.8 * wear).astype(np.int16)
        yy, xx = np.ogrid[:H, :W]
        a = a[np.clip(yy + dy, 0, H - 1), np.clip(xx + dx, 0, W - 1)]
        soft = np.asarray(Image.fromarray(a).filter(ImageFilter.GaussianBlur(1.1)), np.float32) / 255
        pick = self.field(W, H, 3.2) * .55 + self.field(W, H, 11) * .45
        load = .42 + (pick - .5) * .62 * wear
        a = smooth(load - .2, load + .24, soft) * (.86 + .14 * self.field(W, H, 160))
        a = Image.fromarray((a * 255).astype(np.uint8)).resize((w, h), Image.BOX)
        ink = np.asarray(a, np.float32)[..., None] / 255 * .97

        g = np.asarray(self.ground, np.float32)
        col = np.asarray(self.inks if had is None else self._true_colors(had, ink[..., 0] > .02), np.float32).copy()
        for m, c, pa, ia in self.over:
            m = np.asarray(m, np.float32)[..., None] / 255
            c = np.array(c, np.float32)
            g += (c - g) * m * pa
            if ia < 0:                                            # opaque: the ink below is covered
                ink = ink * (1 - m * pa)
            else:
                col += (c * .62 - col) * m * ia
        g += self._paper()[..., None] * np.array([1, 1, 1.05], np.float32)
        out = g * (1 - ink) + col * ink
        return Image.fromarray(out.clip(0, 255).astype(np.uint8))

    def save(self, path, **kw):
        """Print to a file. `specks=0` leaves the flecks away, `wear=.5` spares fine lines."""
        im = self.render(**kw)
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        im.save(path, **({"quality": 90, "subsampling": 0} if str(path).lower().endswith((".jpg", ".jpeg")) else {}))
        print(f"{path}  {im.width}x{im.height}")
        return im


def catmull_1d(v, n):
    k = len(v)
    x = np.linspace(1, k - 2.001, n)
    i = x.astype(int)
    f = x - i
    a, b, c, d = v[i - 1], v[i], v[i + 1], v[np.minimum(i + 2, k - 1)]
    return .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (3 * b - a - 3 * c + d) * f ** 3)
