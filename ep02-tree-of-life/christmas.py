"""Python / NumPy / Pillow • deterministic Christmas particle animation."""

from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops, ImageColor
from math import pi, sin, cos, sqrt, exp, atan2, hypot
from pathlib import Path
from random import Random
from functools import lru_cache
import numpy as np
import os
import subprocess
import shutil
import multiprocessing as mp
import editor

HERE = Path(__file__).resolve().parent
W, H = 1080, 1112
SIZE = (W, H)
tau = pi * 2


def ease(a, b, x):
    v = min(1, max(0, (x - a) / (b - a)))
    return v * v * (3 - 2 * v)


def fade(a, b, c, d, t):
    return ease(a, b, t) * (1 - ease(c, d, t))


def mix(a, b, f):
    return a + (b - a) * f


def tint(c, f):
    return tuple(min(255, max(0, int(v * f))) for v in c)


def blend(a, b, f):
    return tuple(round(mix(x, y, f)) for x, y in zip(a, b))


def rgb(name):
    return ImageColor.getrgb(name)


def canvas():
    return Image.new("RGB", SIZE)


def font(name, sz):
    return ImageFont.truetype(str(HERE / "fonts" / name), sz)


def alpha(c, amount):
    return c.point([round(v * min(1, max(0, amount))) for v in range(256)] * len(c.getbands()))


def add(a, b):
    return ImageChops.add(a, b)


def soft(im, r, scale=4):
    return (
        im.resize((im.width // scale, im.height // scale), Image.Resampling.BILINEAR)
        .filter(ImageFilter.GaussianBlur(r / scale))
        .resize(im.size, Image.Resampling.BILINEAR)
    )


@lru_cache(65)
def gaussian(r):
    a = np.arange(-r, r + 1, dtype="f") / r
    return Image.fromarray((np.exp(-4.8 * (a[:, None] ** 2 + a**2)) * 255).astype("uint8"))


def halo(im, x, y, r, c, f=1):
    r = int(r)
    if r <= 0 or f <= 0.002:
        return
    m = gaussian(r)
    x, y = round(x) - r, round(y) - r
    area = im.crop((x, y, x + m.width, y + m.height))
    layer = Image.new("RGB", m.size)
    layer.paste(tint(c, f), (0, 0, *m.size), m)
    im.paste(add(area, layer), (x, y))


def starburst(im, x, y, s, c, k=1):
    if k < 0.03:
        return
    s = max(1, s)
    r = round(s * 1.48) + 1
    x, y = round(x), round(y)
    tile = Image.new("RGB", (2 * r + 1, 2 * r + 1))
    d = ImageDraw.Draw(tile)
    for angle, L in ((0, 1), (pi / 2, 1.36), (pi / 4, 0.38), (-pi / 4, 0.38)):
        for j in range(10, 0, -1):
            a = s * j * L * 0.1
            u, v = cos(angle) * a, sin(angle) * a
            d.line((r - u, r - v, r + u, r + v), tint(c, k * (1 - j / 11) ** 2.4), width=1)
    z = max(1, s * 0.07)
    d.ellipse((r - z, r - z, r + z, r + z), tint((255, 252, 231), k))
    halo(tile, r, r, max(4, int(s * 0.58)), c, 0.54 * k)
    im.paste(add(im.crop((x - r, y - r, x + r + 1, y + r + 1)), tile), (x - r, y - r))


def winter_landscape():
    rng = Random(801)
    y, x = np.ogrid[0:H, 0:W]
    a = x / 1080
    b = y / 910
    sky = np.zeros((H, W, 3), "f")
    f = (0.47 + 0.53 * np.sin(pi * a)) * np.clip(b, 0, 1) ** 1.65
    sky[:] = [4, 9, 25]
    sky += f[:, :, None] * [15, 66, 87]
    fog = (0.3 + 0.7 * np.sin(2 * a + 1.8 * b) ** 2) * np.exp(-(((b - 0.87) / 0.2) ** 2))
    sky += fog[:, :, None] * [74, 53, 36]
    for j in range(6):
        r = b - 0.37 - 0.22 * np.cos(3 * a + 0.4 * j) - 0.03 * j
        wave = (
            np.exp(-(((r + 0.06) / 0.155) ** 2))
            * (0.6 + 0.4 * np.cos(54 * a + 12 * b + j))
            * (0.18 + 0.82 * (a - 0.5) ** 2 * 4)
        )
        sky += wave[:, :, None] * [0.37, 3.4, 2.7]
    sky += np.random.default_rng(41).normal(0, 0.65, (H, W, 1))
    im = Image.fromarray(np.uint8(np.clip(sky, 0, 255)))
    d = ImageDraw.Draw(im)
    for i in range(1260):
        u, v = rng.uniform(0, W), rng.uniform(10, 780)
        r = rng.random() ** 6
        c = tint((166, 212, 255), 0.26 + r * 0.7)
        if r > 0.93:
            halo(im, u, v, 6, c, 0.38)
        if i % 96 == 0:
            starburst(im, u, v, 8, (194, 219, 255), 0.86)
        else:
            d.ellipse((u, v, u + 1.45 * r, v + 1.45 * r), c)
    # Small crescent behind the hills.
    halo(im, 890, 352, 161, (109, 188, 255), 0.27)
    moon = im.crop((840, 302, 940, 402))
    md = ImageDraw.Draw(moon)
    orig = moon.copy()
    md.ellipse((10, 10, 90, 90), (253, 245, 205))
    m = Image.new("L", (100, 100))
    ImageDraw.Draw(m).ellipse((26, -3, 103, 74), 255)
    moon.paste(orig, (0, 0), m)
    im.paste(moon, (840, 302))
    halo(im, 881, 365, 80, (235, 211, 145), 0.13)
    # Snow caps on two ranges of distant mountains.
    for j, (base, amp, col, cap) in enumerate(
        [(635, 160, (31, 62, 94), (74, 121, 150)), (743, 140, (18, 48, 76), (44, 88, 113))]
    ):
        u = np.arange(W)
        xs = np.arange(-100, W + 190, 112)
        h = np.interp(u, xs, [rng.uniform(-amp, amp * 0.19) for _ in xs])
        h += (
            23 * np.sin(u * 0.016 + j)
            + 6 * np.cos(u * 0.09)
            + 3 * np.sin(0.18 * u)
            + rng.random()
        )
        h += np.sin(pi * u / W) * 105
        for i, v in enumerate(h):
            top = base + v
            d.line((i, top, i, 945), col)
            height = max(0, 15 - 0.13 * v + 9 * sin(i * 0.062) + 4 * sin(i * 0.13))
            d.line((i, top, i, top + height), blend(col, cap, 0.52 + 0.36 * sin(i * 0.045)))

    def pine(x, y, h, shade, ice):
        w = h * rng.uniform(0.135, 0.244)
        d.line((x, y, x, y - h), shade, width=max(1, int(h * 0.029)))
        for i in range(12):
            t = (i + 1) / 13
            v = y - h + h * t * 0.91
            u = w * t**0.78 * rng.uniform(0.8, 1.09)
            for side in (-1, 1):
                p = (x + side * u, v + u * 0.35)
                d.polygon([(x, v - h * 0.17), p, (x, v + h * 0.052)], shade)
                d.line(
                    [
                        (x, v - h * 0.115),
                        (x + side * u * 0.57, v),
                        (x + side * u * 0.91, v + u * 0.23),
                    ],
                    ice,
                    width=max(1, int(h * 0.011)),
                )
        d.line((x, y - h, x, y - h * 0.91), ice, 1)

    for j in range(3):
        for i in range(180):
            xx = rng.randint(-10, 1090)
            yy = 760 + j * 43 + 70 * sin(xx * 0.004 + 1.9 * j) + rng.uniform(0, 22)
            hh = rng.uniform(27, 105)
            pine(
                xx,
                yy,
                hh,
                [(23, 48, 77), (11, 35, 62), (8, 27, 44)][j],
                [(55, 94, 118), (26, 59, 87), (24, 54, 79)][j],
            )

    # Rolling snowbanks, village with an illuminated chapel.
    def hill(y0, amp, col, bottom, ph):
        edge = y0 + amp * np.cos(np.arange(W) * 0.005 + ph) + np.sin(np.arange(W) * 0.016) * 5
        p = np.clip((y - edge) / 65, 0, 1)
        fill = np.uint8(np.array(col) + (np.array(bottom) - col) * p[:, :, None])
        im.paste(Image.fromarray(fill), (0, 0), Image.fromarray(np.uint8((y > edge) * 255)))

    hill(790, 50, (64, 112, 152), (17, 47, 83), 1.5)

    def house(x, y, z, chapel=False):
        w = int(39 * z)
        h = int(41 * z)
        roof = int(31 * z)
        d.rectangle((x - w, y - h, x + w, y), (47, 32, 39))
        d.polygon([(x - w - 5, y - h), (x, y - h - roof), (x + w + 5, y - h)], (42, 38, 48))
        d.rectangle((x + w * 0.52, y - h - roof * 0.87, x + w * 0.72, y - h), (34, 33, 40))
        d.line(
            [(x - w - 6, y - h + 2), (x, y - h - roof), (x + w + 6, y - h + 2)],
            (154, 190, 215),
            max(3, int(z * 7)),
            joint="curve",
        )
        for side in (-1, 0, 1):
            a = x + side * w * 0.56
            b = y - h * 0.57
            d.rectangle((a - 4 * z, b - 7 * z, a + 4 * z, b + 7 * z), (255, 198, 90))
            d.line((a, b - 7 * z, a, b + 7 * z), (106, 54, 19))
            d.line((a - 4 * z, b, a + 4 * z, b), (106, 54, 19))
            halo(im, a, b, int(25 * z), (255, 111, 24), 0.49)
        if chapel:
            a = x - 24
            b = y - h
            d.rectangle((a - 12, b - 55, a + 12, b + 8), (70, 67, 69))
            d.polygon([(a - 17, b - 54), (a, b - 105), (a + 17, b - 54)], (8, 20, 39))
            d.line((a - 16, b - 54, a, b - 105), (171, 205, 234), 3)
            d.line((a, b - 102, a, b - 125), (255, 226, 159), 2)
            d.line((a - 7, b - 118, a + 7, b - 118), (255, 226, 159), 2)
            d.ellipse((a - 4, b - 40, a + 4, b - 30), (255, 229, 154))
            d.rectangle((a - 4, b - 35, a + 4, b - 21), (255, 211, 109))
            halo(im, a, b - 30, 26, (248, 145, 45), 0.63)
            halo(im, a, b - 118, 16, (255, 207, 101), 0.45)

    for args in [
        (239, 789, 0.55),
        (153, 806, 1.04, True),
        (66, 806, 0.72),
        (958, 796, 0.95),
        (1037, 812, 0.73),
        (859, 810, 0.63),
    ]:
        house(*args)
    hill(824, 33, (88, 134, 167), (23, 57, 96), 1.55)
    for x0 in range(0, 1080, 5):
        if rng.random() < 0.34:
            xx = x0 + rng.randint(-5, 5)
            yy = rng.randint(789, 831)
            halo(im, xx, yy, 9, (255, 139, 36), 0.54)
            d.ellipse((xx - 1, yy - 1, xx + 1, yy + 1), (255, 217, 128))
    for i in range(46):
        x0 = rng.randrange(0, 300)
        x0 = 1080 - x0 if i % 2 else x0
        pine(x0, rng.randrange(847, 910), rng.uniform(35, 130), (6, 22, 38), (46, 81, 111))
    for x0, ht in [(15, 385), (88, 200), (1030, 280), (1071, 421), (982, 181), (62, 150)]:
        pine(x0, 925, ht, (4, 16, 28), (56, 92, 122))
    hill(905, 27, (111, 158, 191), (30, 64, 100), 1.26)
    hill(958, 22, (64, 111, 150), (5, 15, 35), 0.23)
    for i in range(1550):
        xx = rng.randrange(W)
        yy = rng.randrange(918, H)
        d.point((xx, yy), tint((156, 199, 243), rng.uniform(0.2, 0.86)))
    for i in range(150):
        xx = rng.randrange(W)
        yy = rng.randrange(977, 1111)
        halo(
            im,
            xx,
            yy,
            rng.randint(4, 30),
            rng.choice([(66, 138, 210), (243, 185, 76)]),
            rng.uniform(0.04, 0.35),
        )
    return im


class Tree:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.ornaments = []

    def roots(self, at):
        self.root_at = at

    def grow(self, levels, until):
        self.levels, self.until = levels, until

    def decorate(self, color, count):
        self.ornaments.extend([rgb(color)] * count)

    def lights(self, turns, start):
        self.turns, self.start = turns, start

    def star(self, at, color):
        self.star_at, self.gold = at, rgb(color)

    def build(self):
        # Each needle stores a sprouting time in its alpha channel.
        r = Random(2409)
        art = Image.new("RGBA", SIZE)
        d = ImageDraw.Draw(art)
        X, Y = self.x, self.y
        for j in range(612):
            w = 1 + round(19 * (1 - j / 612) ** 0.84)
            birth = int(1 + 161 * j / 612)
            d.line((X - w, Y - j, X + w, Y - j), (62, 31, 24, birth))
            d.line((X - w * 0.54, Y - j, X + w * 0.15, Y - j), (142, 82, 42, birth))
            d.point((X - w * 0.73, Y - j), (223, 154, 70, birth))
        self.tips = []
        for j in range(self.levels):
            u = j / (self.levels - 1)
            y0 = Y - 119 - 470 * u
            rad = (1 - u) ** 0.91 * 310 + 14
            length = rad * (1.06 if j % 3 == 0 else 0.96)
            count = int(19 - u * 10)
            layers = [
                (tau * (i + r.uniform(-0.17, 0.17)) / count + j * 0.65, r.uniform(0.84, 1.08))
                for i in range(count)
            ]
            layers.sort(key=lambda q: sin(q[0]))
            for a, f in layers:
                z = sin(a)
                xx = cos(a)
                L = length * f
                base = int(33 + u * 166)
                light = 0.48 + 0.48 * (z + 1) * 0.5 + r.uniform(-0.11, 0.12)
                deep = blend((5, 30, 33), (3, 77, 55), r.random())
                bright = blend((12, 139, 96), (58, 176, 142), r.random())

                def project(v):
                    return (
                        X + L * v * xx,
                        y0 + L * (0.22 * v + 0.10 * z * v - 0.16 * v**5) - v * (17 + 13 * u),
                    )

                previous = project(0)
                for it in range(1, 34):
                    v = it / 33
                    ax, ay = project(v)
                    time = base + int(33 * v)
                    col = tint(deep, light)
                    d.line([previous, (ax, ay)], col + (time,), width=max(1, int((1 - v) * 9)))
                    previous = (ax, ay)
                    for side in [-1, 1]:
                        m = (1 - 0.67 * v) * (1 - 0.56 * u)
                        sig = 1 if xx >= 0 else -1
                        leaf = r.uniform(24, 58) * m
                        tx = (xx * r.uniform(0.08, 0.74) + side * z * 0.86) * leaf
                        ty = (side * 0.56 - 0.36 + z * 0.29) * leaf
                        if abs(xx) < 0.2:
                            ty += side * 10
                        color = blend(deep, bright, 0.18 + 0.24 * v + 0.15 * r.random())
                        c = tint(color, light)
                        d.line((ax, ay, ax + tx, ay + ty), c + (time + 2,), width=2)
                        for k in range(8):
                            v2 = (k + r.random()) / 8
                            px = ax + v2 * tx
                            py = ay + v2 * ty
                            hair = (2.8 + r.random() * 9.8) * (1 - 0.39 * u) * (1 - v2 * 0.35)
                            l = hair * (r.random() * 2 - 1)
                            ton = r.uniform(0.3, 1.1) * (0.4 + 0.28 * v + 0.32 * v2) * light
                            hue = tint(blend(deep, bright, r.uniform(0.28, 1)), ton)
                            d.line(
                                (px, py, px + l + tx * 0.25, py - hair + ty * 0.2),
                                hue + (time + int(v2 * 5) + 1,),
                                width=1,
                            )
                        if side < 0 and z > -0.75 and r.random() < 0.56:
                            for k in range(4):
                                vx = ax + tx * (0.76 + k * 0.08)
                                vy = ay + ty * (0.76 + k * 0.08)
                                d.line(
                                    (vx - 2, vy, vx + 1, vy - 3),
                                    tint((173, 218, 208), r.uniform(0.33, 0.99) * light)
                                    + (time + 6,),
                                    width=2,
                                )
                    if it % 4 == 0 and z > -0.46:
                        self.tips.append((ax, ay - 6, time + 3, r.random(), r.random()))
        self.tile = art.convert("RGB")
        self.birth = art.getchannel("A")
        self.balls = []
        items = self.ornaments.copy()
        r.shuffle(items)
        for idx, c in enumerate(items):
            for tries in range(200):
                u = r.uniform(0.03, 0.91)
                x0 = X + (1 - u) * 266 * r.uniform(-0.96, 0.96)
                y0 = Y - 84 - u * 499
                if all(hypot(x0 - x, y0 - y) > 37 for x, y, *_ in self.balls):
                    break
            self.balls.append(
                (round(x0), round(y0), r.randint(6, 13), c, 6.15 + u * 3 + r.random() * 0.95)
            )
        self.bulbs = []
        for i in range(146):
            u = i / 145
            a = u * tau * self.turns + 0.44
            x = X + (295 * (1 - u) ** 0.96 + 9) * cos(a)
            y = Y - 111 - 476 * u + sin(a) * (1 - u) * 28
            self.bulbs.append((x, y, sin(a), u))
        # Fractal roots emerging from a golden seed.
        self.veins = []

        def root(x, y, a, length, depth, t):
            for k in range(9):
                b = a + r.uniform(-0.51, 0.51)
                xx = x + length * cos(b) / 9
                yy = y + length * sin(b) / 18
                self.veins.append((x, y, xx, yy, t, depth))
                x, y = xx, yy
                t += 0.035
                if depth > 0 and k in (2, 6):
                    root(
                        x,
                        y,
                        a + r.choice([-1, 1]) * r.uniform(0.33, 1.1),
                        length * 0.48,
                        depth - 1,
                        t,
                    )

        for a in (0.29, 0.73, 1.13, 1.94, 2.43, 2.99):
            root(X, Y, a, 181, 3, self.root_at)
        self.sparkles = [
            (r.uniform(0, 1), r.uniform(0, tau), r.uniform(0.2, 1), r.uniform(0, 1))
            for i in range(615)
        ]
        self.baubles = {}
        for _, _, radius, c, _ in self.balls:
            self.baubles[radius, c] = ornament(radius, c)
        self.topper = make_star()

    def draw(self, im, t):
        if t < self.root_at:
            return im
        x, y = self.x, self.y
        growth = (t - self.root_at) / (self.until - self.root_at)
        magic = canvas()
        d = ImageDraw.Draw(magic)
        q = fade(3.19, 3.53, 4.57, 6, t)
        if q > 0:
            for x1, y1, x2, y2, time, depth in self.veins:
                if t > time:
                    d.line(
                        (x1, y1, x2, y2),
                        tint((255, 179, 48), q * (0.55 + 0.13 * depth)),
                        max(1, depth),
                    )
                    if t - time < 0.075:
                        d.ellipse((x2 - 2, y2 - 2, x2 + 2, y2 + 2), tint((255, 237, 166), q))
        if growth > 0:
            p = growth * 243
            mask = self.birth.point(
                [0] + [int(ease(-4, 8, p - i) * 255) for i in range(1, 256)]
            )
            im.paste(self.tile, (0, 0), mask)
            r = fade(self.root_at, self.root_at + 0.3, self.until - 0.48, self.until + 0.3, t)
            if r > 0.02:
                yy = y - 607 * min(1, p / 165)
                d.line((x, y, x, yy), tint((236, 145, 65), r), 3)
                starburst(magic, x, yy, 24, self.gold, r)
            for xx, yy, tick, w, a in self.tips:
                age = p - tick
                if age < 0:
                    continue
                f = max(0, 1 - age / 24)
                glint = ease(6.5, 9.8, t) * (0.47 + 0.53 * sin(t * 3.3 + a * 141)) ** 3
                power = f + glint * (0.81 if w > 0.61 else 0.24)
                if power < 0.05:
                    continue
                radius = (0.6 + 1.45 * w) * min(1, power + 0.2)
                col = (
                    blend((46, 232, 169), (255, 199, 83), a)
                    if age < 30
                    else (255, 199, 83) if w > 0.82 else (60, 250, 161)
                )
                d.ellipse(
                    (xx - radius, yy - radius, xx + radius, yy + radius), tint(col, power)
                )
                if power > 0.83 and a > 0.77:
                    starburst(magic, xx, yy, 9, col, power)
        for xx, yy, sz, c, start in self.balls:
            if t < start:
                continue
            f = ease(start, start + 0.38, t)
            b = self.baubles[sz, c]
            if f < 1:
                b = b.resize(
                    (max(1, round(f * b.width)), max(1, round(f * b.height))),
                    Image.Resampling.LANCZOS,
                )
            im.paste(b, (xx - b.width // 2, yy - b.height // 2), b)
            if t < start + 0.69:
                starburst(
                    magic, xx, yy - 2, 13, self.gold, fade(0, 0.16, 0.23, 0.69, t - start)
                )
        if t > self.start - 0.02:
            u0 = (t - self.start) / (self.star_at - self.start)
            prev = None
            for j, (xx, yy, z, u) in enumerate(self.bulbs):
                if u > u0:
                    break
                k = 0.8 + 0.2 * sin(193 * u + 5 * t)
                if prev and z > -0.12:
                    d.line([prev, (xx, yy)], tint((241, 158, 63), k * 0.8), 2)
                prev = (xx, yy)
                if z < -0.16:
                    continue
                rr = 2.65 + k * 1.5
                d.ellipse((xx - rr, yy - rr, xx + rr, yy + rr), (255, 203, 91))
                d.ellipse((xx - 2, yy - 2, xx + 2, yy + 2), (255, 255, 229))
                halo(magic, xx, yy, 19, (255, 148, 31), 0.46 * k)
                if j % 5 == 0:
                    starburst(magic, xx, yy, 13, self.gold, k)
            if 0 <= u0 < 1:
                a = tau * self.turns * u0 + 0.44
                xx = x + cos(a) * (295 * (1 - u0) ** 0.96 + 9)
                yy = y - 111 - 476 * u0 + sin(a) * (1 - u0) * 28
                starburst(magic, xx, yy, 46, self.gold, 1)
                halo(magic, xx, yy, 77, (253, 151, 39), 0.57)
                for i in range(165):
                    delay = i / 790
                    u = u0 - delay
                    if u < 0:
                        continue
                    angle = tau * self.turns * u + 0.44
                    rx = x + (295 * (1 - u) ** 0.96 + 9) * cos(angle) + 31 * delay * sin(i * 41)
                    ry = (
                        y - 111 - 476 * u + sin(angle) * (1 - u) * 28 + 65 * delay * cos(i * 73)
                    )
                    d.ellipse(
                        (rx - 1.5, ry - 1, rx + 1.5, ry + 1), tint(self.gold, 1 - 4.6 * delay)
                    )
        age = t - self.star_at
        if age > -0.19:
            x0, y0 = x, 319
            size = ease(-0.18, 0.41, age) * (1 + 0.25 * exp(-(((age - 0.32) / 0.29) ** 2)))
            rad = max(2, round(141 * size))
            st = self.topper.resize((rad, rad), Image.Resampling.LANCZOS)
            im.paste(st, (x0 - rad // 2, y0 - rad // 2), st)
            halo(magic, x0, y0, 158, (255, 162, 32), size * (0.39 + 0.13 * sin(t * 3)))
            starburst(
                magic,
                x0,
                y0,
                48 + 69 * exp(-age * age * 4.5),
                self.gold,
                0.5 + exp(-age * age * 7),
            )
            if 0 < age < 2.47:
                for a, b, z, r in self.sparkles:
                    t1 = age - r * 0.25
                    if t1 < 0:
                        continue
                    span = z * 498 * (1 - exp(-t1 * 2.15))
                    u = x0 + span * cos(b)
                    v = y0 + span * sin(b) + 86 * t1 * t1
                    k = (
                        fade(0, 0.12, 0.45, 1.96, t1)
                        * (0.43 + 0.57 * sin(6 * age + 73 * a) ** 2)
                        * ease(208, 327, v)
                    )
                    if v < 228 or k < 0.03:
                        continue
                    d.ellipse((u - 1, v - 1, u + 1, v + 1), tint(self.gold, k))
                    if a > 0.9:
                        starburst(magic, u, v, 9, (254, 232, 178), k)
        # Multiple radii of soft light over the fir.
        glow = add(alpha(soft(magic, 5, 3), 0.82), alpha(soft(magic, 19, 7), 0.92))
        return add(im, add(magic, glow))


def ornament(r, col):
    s = r * 2 + 6
    a = Image.new("RGBA", (s, s))
    d = ImageDraw.Draw(a)
    m = s // 2
    d.line((m, 0, m, 6), (255, 212, 120), 3)
    for y in range(-r, r + 1):
        for x in range(-r, r + 1):
            if x * x + y * y > r * r:
                continue
            u = x / r
            v = y / r
            k = sqrt(max(0, 1 - u * u - v * v))
            f = 0.23 + 0.65 * k - 0.22 * u - 0.25 * v + 0.34 * exp(-(((v - 0.75) / 0.13) ** 2))
            c = tint(col, f)
            hi = 0.95 * exp(-((u + 0.31) ** 2 + (v + 0.41) ** 2) * 18) + 0.4 * exp(
                -(((k - 0.15) / 0.18) ** 2)
            )
            d.point((m + x, m + y), blend(c, (255, 232, 173), min(1, hi)))
    return a


def make_star():
    im = Image.new("RGBA", (480, 480))
    d = ImageDraw.Draw(im)
    pts = [
        (240 + sin(i * pi / 5) * r, 240 - cos(i * pi / 5) * r)
        for i, r in enumerate([208, 91] * 5)
    ]
    for i in range(10):
        d.polygon(
            [pts[i - 1], pts[i], (240, 240)],
            [(255, 170, 32), (255, 239, 141), (225, 115, 17), (255, 221, 98)][i % 4],
        )
    d.line(pts + [pts[0]], (255, 248, 183), width=7, joint="curve")
    return im


def parcels(im, t):
    for i, (cx, y, w, h, col, ribbon) in enumerate(
        [
            (433, 935, 92, 69, (128, 16, 36), (247, 189, 80)),
            (640, 935, 105, 75, (134, 16, 28), (254, 192, 57)),
            (722, 943, 77, 46, (1, 78, 66), (255, 221, 131)),
            (355, 946, 75, 51, (176, 104, 23), (252, 211, 101)),
            (491, 948, 53, 42, (15, 68, 72), (250, 198, 75)),
            (589, 957, 59, 54, (188, 128, 42), (174, 14, 38)),
            (404, 959, 61, 40, (157, 12, 33), (255, 237, 164)),
        ]
    ):
        f = ease(8.25 + i * 0.14, 8.72 + i * 0.14, t)
        if f <= 0:
            continue
        d = ImageDraw.Draw(im)
        w *= f
        h *= f
        if h < 4:
            continue
        ink = (16, 31, 49)
        x = cx - w / 2
        v = y - h
        d.ellipse((x - 9, y - 4, x + w + 12, y + 6), fill=(38, 59, 77))
        d.polygon([(x, v), (x + w * 0.8, v + 2), (x + w * 0.8, y), (x, y - 1)], col)
        d.polygon(
            [(x + w * 0.8, v + 2), (x + w, v - 4), (x + w, y - 5), (x + w * 0.8, y)],
            tint(col, 0.6),
        )
        d.polygon(
            [(x - 2, v), (x + w * 0.2, v - 5), (x + w + 1, v - 4), (x + w * 0.8, v + 2)],
            tint(col, 1.55),
        )
        d.line((x, v + 4, x + w * 0.8, v + 6), tint(col, 1.25), width=max(1, int(h * 0.115)))
        d.line((x + w * 0.8, v + 6, x + w, v), tint(col, 0.81), width=max(1, int(h * 0.115)))
        d.line((x + 0.4 * w, v + 1, x + 0.4 * w, y), ribbon, width=max(2, int(w * 0.114)))
        d.line(
            (x + 0.4 * w, v + 1, cx, v - 5), tint(ribbon, 1.25), width=max(2, int(w * 0.115))
        )
        for a in (-1, 1):
            d.line(
                [
                    (cx, v - 3),
                    (cx + a * w * 0.16, v - w * 0.16),
                    (cx + a * w * 0.22, v - w * 0.081),
                    (cx, v - 2),
                ],
                ribbon,
                width=max(1, int(w * 0.038)),
                joint="curve",
            )
        halo(im, cx, v - 5, 23, (244, 132, 25), 0.28)
        if t - 8.25 - i * 0.14 < 0.78:
            starburst(im, cx, v - 5, 16, (255, 229, 142), 0.95)


class WinterNight:
    def __init__(self):
        self.tree = None

    def snow(self, flakes):
        r = Random(911)
        self.flakes = [
            (r.random() * W, r.random() * H, r.random(), r.random() * tau)
            for i in range(flakes)
        ]

    def seed(self, color, fall):
        self.seedcolor, self.fall = rgb(color), fall

    def plant(self, x, y):
        self.tree = Tree(x, y)
        return self.tree

    def greet(self, title, message, at):
        self.title = title
        self.message = message
        self.at = at

    def prepare(self):
        self.tree.build()
        self.sky = winter_landscape()
        self.seedbits = [(i / 500, i * 17.37, (i * 0.754877666) % 1) for i in range(501)]
        self.words = Image.new("L", (W, 231))
        d = ImageDraw.Draw(self.words)
        f = font("CormorantGaramond_700Bold_Italic.ttf", 137)
        while f.getlength(self.title) > 945:
            f = font("CormorantGaramond_700Bold_Italic.ttf", f.size - 1)
        d.text((540, 127), self.title, font=f, anchor="mm", fill=255, stroke_width=1)
        self.sub = Image.new("L", (W, 260))
        d = ImageDraw.Draw(self.sub)
        f = font("DMSans_400Regular.ttf", 43)
        while f.getlength(self.message) > 930:
            f = font("DMSans_400Regular.ttf", f.size - 1)
        d.text((540, 214), self.message, font=f, anchor="mm", fill=255)
        a = np.array(self.words)
        y, x = np.where(a > 100)
        rng = np.random.default_rng(2712)
        inds = rng.choice(len(y), min(2850, len(y)), replace=False)
        self.dust = list(
            zip(
                x[inds].tolist(),
                y[inds].tolist(),
                rng.random(len(inds)).tolist(),
                rng.random(len(inds)).tolist(),
            )
        )
        self.title_light = self.words.filter(ImageFilter.GaussianBlur(10))

    def sprout(self, im, t):
        if t > self.fall + 1.27:
            return im
        m = canvas()
        d = ImageDraw.Draw(m)

        def center(v):
            a = unit(v / self.fall)
            return (
                540 + 153 * sin(a * 2.3 * pi) * sin(pi * a),
                142 + 790 * (0.5 - 0.5 * cos(pi * a)),
            )

        xx, yy = center(t)
        for p, a, r in self.seedbits:
            u = t - p * 1.12
            if u < 0:
                continue
            x, y = center(u)
            delta = 7 + 44 * p
            x += delta * sin(u * 8 + p * 4 + a * 0.003) * r
            y += delta * cos(a) * r
            k = (1 - p) ** 1.6 * (0.7 + 0.3 * sin(a + t * 4.6))
            d.ellipse((x - 1.3, y - 1.2, x + 1.3, y + 1.2), tint((255, 204, 91), k))
            if r > 0.97:
                starburst(m, x, y, 13, self.seedcolor, k)
        arrive = exp(-(((t - self.fall) / 0.24) ** 2))
        k = 1 - ease(self.fall, self.fall + 0.81, t)
        halo(m, xx, yy, 173, (247, 135, 25), 0.26 * k + 0.58 * arrive)
        halo(m, xx, yy, 46, (255, 196, 65), k)
        starburst(m, xx, yy, 46 + arrive * 112, self.seedcolor, k * 1.9)
        for j in range(3):
            for i in range(171):
                v = t * (3.2 + 0.3 * j) - i * 0.021 + j * tau / 3
                a = 1 - i / 171
                radius = (42 + j * 21) * k * (1 + 0.21 * sin(t * 3))
                x = xx + radius * cos(v)
                y = yy + radius * (sin(v) * 0.43 + cos(v) * (0.5 - j * 0.47))

                if a > 0.2 and k > 0.07:
                    d.ellipse((x - 1, y - 1, x + 1, y + 1), tint(self.seedcolor, k * a * a))
                if i == 0:
                    starburst(m, x, y, 9, self.seedcolor, k)
        return add(im, add(m, soft(m, 7, 3)))

    def greeting(self, im, t):
        u = t - self.at
        if u < 0:
            return
        top = im.crop((0, 0, W, 260))
        m = Image.new("RGB", top.size)
        d = ImageDraw.Draw(m)
        # Reveal the calligraphy from left to right under a wave of sparks.
        pct = ease(0.01, 1.52, u)
        x0 = -50 + pct * 1250
        strip = Image.fromarray(
            np.uint8(255 * np.clip((x0 - np.arange(W)[None, :]) / 90, 0, 1))
        ).resize((W, 231))
        ink = ImageChops.multiply(self.words, strip)
        bloom = ImageChops.multiply(self.title_light, strip)
        m.paste((198, 108, 24), (0, 0, W, 231), bloom)
        top = add(top, m)
        top.paste((255, 226, 150), (0, 0, W, 231), ink)
        m = Image.new("RGB", top.size)
        d = ImageDraw.Draw(m)
        for x, y, a, b in self.dust:
            v = u - x / 1150 - (b * 0.38 - 0.25)
            if v < 0:
                continue
            f = ease(0, 0.63, v)
            k = fade(0, 0.09, 0.66, 1.35, v)
            if k > 0:
                xx = x + sin(a * 127 + v * 6) * 76 * (1 - f)
                yy = y + (36 + 94 * b) * (1 - f)
                d.ellipse((xx - 1, yy - 1, xx + 1, yy + 1), tint((255, 213, 113), k))
            elif a > 0.985:
                starburst(m, x, y, 13, (255, 236, 165), max(0, sin(3 * t + b * 37)) ** 7)
        top = add(top, m)
        strength = ease(1.08, 1.98, u)
        if strength > 0:
            top.paste((255, 248, 226), (0, 0), alpha(self.sub, strength))
        im.paste(top)

    def frame(self, t):
        im = self.sky.copy()
        d = ImageDraw.Draw(im)
        for x, y, z, a in self.flakes:
            xx = int((x + t * (7 + z * 15) + 22 * sin(0.9 * t + a)) % (W + 14) - 7)
            yy = int((y + t * (19 + 68 * z * z)) % (H + 14) - 7)
            k = (0.46 + 0.54 * abs(cos(a + 1.6 * t))) * (0.47 + 0.53 * z)
            if yy < 252 and t > 12.5:
                k *= 0.32
            if (xx - 890) ** 2 + (yy - 352) ** 2 < 1700:
                continue
            if z > 0.966:
                halo(im, xx, yy, 9, (203, 239, 255), k * 0.6)
            else:
                s = int(2.75 * z)
                (
                    d.ellipse(
                        (xx - s, yy - s, xx + s + 1, yy + s + 1),
                        blend(im.getpixel((xx, yy)), (217, 236, 255), k),
                    )
                    if 0 <= xx < W and 0 <= yy < H
                    else None
                )
        halo(im, 540, 927, 280, (248, 146, 41), 0.51 * ease(2.6, 6, t))
        im = self.sprout(im, t)
        im = self.tree.draw(im, t)
        parcels(im, t)
        self.greeting(im, t)
        im.paste((5, 8, 15), (0, 986, W, H), BOTTOM)
        f = Image.new("RGB", (W, 1920))
        f.paste(im)
        f.paste(editor.draw(t), (0, H))
        return f

    def render(self, seconds=18, fps=60):
        tool = shutil.which("ffmpeg")
        if not tool:
            raise SystemExit("Pasang FFmpeg dan pastikan tersedia di PATH.")
        dest = HERE / "Tree_of_Life_Ep02.mp4"
        # The public project runs silently unless a local soundtrack is present.
        music = HERE / "music.m4a"
        audio_input = ["-i", str(music)] if music.is_file() else []
        audio_output = (
            ["-map", "1:a:0", "-c:a", "aac", "-b:a", "192k", "-t", str(seconds)]
            if audio_input
            else ["-an"]
        )
        args = [
            tool,
            "-hide_banner",
            "-loglevel",
            "error",
            "-y",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-s",
            "1080x1920",
            "-r",
            str(fps),
            "-i",
            "pipe:0",
            *audio_input,
            "-map",
            "0:v",
            *audio_output,
            "-vf",
            "scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p",
            "-colorspace",
            "bt709",
            "-color_trc",
            "bt709",
            "-color_primaries",
            "bt709",
            "-c:v",
            "libx264",
            "-crf",
            "15",
            "-preset",
            "veryfast",
            "-threads",
            "4",
            "-g",
            str(2 * fps),
            "-movflags",
            "+faststart",
            "-metadata",
            "title=Tree of Life | Selamat Natal • Python EP 02",
            str(dest),
        ]
        workers = max(1, min(7, (os.cpu_count() or 2) - 1))
        # Prepare the scene once per worker instead of once per frame.
        with mp.Pool(workers, initializer=init, initargs=(self, fps)) as pool:
            encoder = subprocess.Popen(args, stdin=subprocess.PIPE)
            try:
                for i, data in enumerate(
                    pool.imap(render_frame, range(int(seconds * fps)), chunksize=1)
                ):
                    encoder.stdin.write(data)
                    if (i + 1) % fps == 0:
                        print((i + 1) // fps, "/", seconds, flush=True)
            finally:
                encoder.stdin.close()
                if encoder.wait():
                    raise RuntimeError("FFmpeg gagal menyimpan video.")
        print(dest)


def unit(x):
    return min(1, max(0, x))


BOTTOM = Image.fromarray(np.uint8([255 * ease(0, 125, j) for j in range(126)])[:, None]).resize(
    (W, 126)
)


def init(scene, rate):
    global night, fps
    night = scene
    fps = rate
    night.prepare()


def render_frame(i):
    return night.frame(i / fps).tobytes()
