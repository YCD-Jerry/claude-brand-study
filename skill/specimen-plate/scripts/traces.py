"""traces: marks people leave behind, on purpose or not. A thumb, a bare foot, a hand on a wall, a child's outline.

    thumbprint(p, 1700, 980, size=190)                                  # whoever made this picture
    spray(p, hand("open"), 330, 900, size=720)                          # the oldest picture known is one of these
    traced(p, hand("open", young=.6), 1660, 900, size=700, color=SCARLET)
    for sole_or_toe in footprint(400, 700, 210, angle=8): p.cut(sole_or_toe, OCHRE, cover=False)
"""
from __future__ import annotations

import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from carve import View, place, silhouette
from plate import SCARLET, SEPIA, SS, catmull, closed, normals

OCHRE_RED = (150, 62, 38)


def thumbprint(p, x, y, size=190, angle=None, color=None, press=.75, kind=None):
    """The print of a thumb, `size` pixels high and centred on x, y. Every seed is another person.

    `press` 0..1: how much of the thumb touched. kind: "loop", "whorl" or "arch". Below about 130 pixels the ridges close up.
    """
    H, W, R = 210, 160, p.R
    kind = kind or R.choice(["loop", "loop", "whorl", "arch"])
    X, Y = np.meshgrid(np.arange(W) - W / 2, np.arange(H) - H / 2)
    turn = lambda cx, cy: np.arctan2(Y - cy, X - cx)
    s, q = R.choice([-1, 1]), R.uniform(-6, 6, 4)
    if kind == "whorl":
        th = .5 * (turn(q[0], -14) + turn(q[1], 4) - turn(-62, 60 + q[2]) - turn(62, 60 + q[3]))
    elif kind == "loop":
        th = .5 * (turn(q[0], -8 + q[1]) - turn(-52 * s, 62 + q[2])) + (math.pi / 2 if s > 0 else 0)
    else:
        th = -np.arctan(1.1 * np.sin(X / W * 2 * math.pi * .9) * np.exp(-((Y - 18) / 46) ** 2)) * -1
    period, n = 7.4, 16                                                        # ridges grow out of noise along the flow
    k = np.arange(-14, 15)
    kx, ky = np.meshgrid(k, k)
    pad = (H + 28, W + 28)
    bank = []
    for a in np.arange(n) * math.pi / n:
        v = -kx * math.sin(a) + ky * math.cos(a)
        g = np.exp(-(kx ** 2 + ky ** 2) / 26) * np.cos(2 * math.pi * v / period)
        bank.append(np.fft.rfft2(g - g.mean(), pad))
    pick = np.round((th % math.pi) / math.pi * n).astype(int) % n
    im = R.normal(0, 1, (H, W))
    for _ in range(9):
        f = np.fft.rfft2(im, pad)
        out = np.zeros((H, W))
        for i in range(n):
            m = pick == i
            if m.any():
                out[m] = np.fft.irfft2(f * bank[i], pad)[14:14 + H, 14:14 + W][m]
        im = np.clip(out / (out.std() + 1e-9) * 1.4, -1, 1)
    r = np.hypot(X / (W * .5), (Y - 4) / (H * .5)) + (p.field(W, H, 34) - .5) * .17
    touch = np.clip((.62 + .36 * press - r) * 5, 0, 1) * (.55 + .75 * p.field(W, H, 26))
    a = np.clip((im * .8 + touch * 1.5 - .95) * 2, 0, 1)
    scale = size * SS / H
    a = Image.fromarray((a * 255).astype(np.uint8)).resize((int(W * scale), int(H * scale)), Image.BICUBIC)
    a = a.rotate(p.r(24) if angle is None else -angle, Image.BICUBIC, expand=True)
    box = int(x * SS - a.width / 2), int(y * SS - a.height / 2)
    if color:
        with p.colored(color):
            p.ink.paste(255, box, a)
    else:
        p.ink.paste(255, box, a)


def footprint(x, y, length=200, angle=0, side="right"):
    """A bare foot seen from above, toes up: six outlines, the sole first. For `cut`, `wash`, `crayon` or `engrave`."""
    sole = closed([(-.02, .5), (.115, .46), (.15, .34), (.115, .18), (.10, .02), (.155, -.14), (.15, -.25), (.04, -.30), (-.10, -.285),
                   (-.185, -.215), (-.18, -.08), (-.10, .06), (-.075, .2), (-.13, .36), (-.10, .46)], .02)
    toes = [ellipse_(-.135, -.385, .062, .082, .05), ellipse_(-.03, -.425, .036, .056, 0), ellipse_(.045, -.405, .033, .05, .1),
            ellipse_(.107, -.367, .03, .045, .2), ellipse_(.158, -.31, .028, .04, .3)]
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    k = 1 if side == "right" else -1
    return [np.stack([x + (P[:, 0] * k * c - P[:, 1] * s) * length, y + (P[:, 0] * k * s + P[:, 1] * c) * length], 1) for P in (sole, *toes)]


def ellipse_(cx, cy, rx, ry, rot):
    a = np.linspace(0, 2 * math.pi, 28, endpoint=False)
    c, s = math.cos(rot), math.sin(rot)
    return np.stack([cx + rx * np.cos(a) * c - ry * np.sin(a) * s, cy + rx * np.cos(a) * s + ry * np.sin(a) * c], 1)


def spray(p, F, x, y, size, turn=0, nod=0, lean=0, color=OCHRE_RED, reach=.16, alpha=.9, grain=1., inside=None):
    """The shape left bare in blown pigment, as in a cave: put a hand on the wall, blow ochre round it, take it away.

    `inside` is the box in pixels, such as the one that `tile` returns, that the pigment must not leave.
    """
    G, _ = place(p, F, x, y, size, turn, nod, lean)
    far = size * reach
    box = tuple(int(v) for v in (max(0, G.lo[0] - far * 3), max(0, G.lo[1] - far * 3), min(p.w, G.hi[0] + far * 3), min(p.h, G.hi[1] + far * 3)))
    W, H = box[2] - box[0], box[3] - box[1]
    m = Image.fromarray((View(G, box, .5, shade=False).hit * 255).astype(np.uint8))
    near = sum(np.asarray(m.filter(ImageFilter.GaussianBlur(far * .5 * k)), np.float32) / 255 * f for k, f in ((.35, .5), (1., .9), (1.9, .8)))
    near = np.asarray(Image.fromarray(near).resize((W, H), Image.BILINEAR))
    edge = np.asarray(m.resize((W, H), Image.BILINEAR).filter(ImageFilter.GaussianBlur(1.6)), np.float32) / 255
    cloud = near * (.55 + .9 * p.field(W, H, far * .8)) * (.75 + .5 * p.field(W, H, 24))
    fine = p.R.random((H, W), np.float32) * .6 + p.field(W, H, 2.2) * .4
    a = np.clip(cloud * 1.5 - .12 - (fine - .5) * .95 * grain, 0, 1) * np.clip(1.15 - edge * 1.5, 0, 1)
    a = np.array(Image.fromarray((a * 255 * alpha).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.7)))
    x0, y0, x1, y1 = (int(v) for v in inside or box)                                # keep it on its own sheet
    a[:max(0, y0 - box[1])], a[max(0, y1 - box[1]):], a[:, :max(0, x0 - box[0])], a[:, max(0, x1 - box[0]):] = 0, 0, 0, 0
    p.ground.paste(color, box[:2], Image.fromarray(a))
    return G


def traced(p, F, x, y, size, turn=0, nod=0, lean=0, color=SCARLET, w=10, shake=5, stop=None):
    """What a child does with a crayon and a hand: a line round it that slips, hurries and does not quite meet.

    `stop` is the height in pixels below which the line is not drawn, so that the wrist stays open.
    """
    P = silhouette(p, F, x, y, size, turn, nod, lean, smooth=4)[0]
    stop = p.h if stop is None else stop
    i = int(np.argmax(np.where(P[:, 1] >= stop - 2, 1e6, P[:, 1])))
    P = np.roll(P, -i, 0)
    P = P[P[:, 1] < stop]
    jump = np.flatnonzero(np.hypot(*np.diff(P, axis=0).T) > size * .06)          # start behind the gap at the wrist
    if len(jump):
        P = np.roll(P, -(jump[0] + 1), 0)
    out = P + normals(P) * (np.sign(np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1])) * -w * .6)
    n = len(out)
    out = out + np.stack([p.wave(n, 26), p.wave(n, 26)], 1) * shake + np.stack([p.wave(n, 7), p.wave(n, 7)], 1) * shake * .22
    with p.colored(color):
        p.stroke(out, w, taper=.01, wob=.6, press=.35, smooth_path=False, grain=.42)
    return out


def wall(p, x0, y0, x1, y1, color=(206, 184, 152), stain=(168, 128, 92), light=(232, 219, 196)):
    """Bare rock in place of paper: mottled, with seeps and hairline cracks."""
    x0, y0, x1, y1 = (int(round(v)) for v in (x0, y0, x1, y1))
    W, H = x1 - x0, y1 - y0
    n = sum(p.field(W, H, c) * k for c, k in ((420, .4), (150, .26), (52, .18), (17, .1), (5, .06)))
    m = np.clip((n - .5) * 3.2, -1, 1)[..., None]
    base, dark, pale = (np.array(c, np.float32) for c in (color, stain, light))
    im = base + np.maximum(-m, 0) * (dark - base) * .55 + np.maximum(m, 0) * (pale - base) * .8
    p.ground.paste(Image.fromarray(im.clip(0, 255).astype(np.uint8)), (x0, y0))
    cracks = []
    for _ in range(int(W * H / 160000) + 1):
        a, q = p.r(0, math.pi), np.array([p.r(x0, x1), p.r(y0, y1)])
        path = [q]
        for _ in range(int(p.r(4, 11))):
            a += p.r(.55)
            q = q + np.array([math.cos(a), math.sin(a)]) * p.r(16, 60)
            if not (x0 + 3 < q[0] < x1 - 4 and y0 + 3 < q[1] < y1 - 4):
                break
            path.append(q)
        if len(path) > 2:
            cracks.append(path)
    p.pencil(cracks, 1.2, (110, 80, 58), .55)
