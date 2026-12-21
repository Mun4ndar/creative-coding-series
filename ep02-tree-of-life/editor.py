"""Animate the actual source of tree_of_life.py in the lower panel."""

from PIL import Image, ImageDraw, ImageFont
from bisect import bisect_right
from random import Random
import re
from pathlib import Path

root = Path(__file__).resolve().parent
lines = (root / "tree_of_life.py").read_text(encoding="utf-8").splitlines()
# Keys are line numbers in tree_of_life.py, values are finish times in seconds.
ends = {
    5: 0.72,
    6: 1.35,
    8: 2.37,
    9: 3.33,
    11: 4.48,
    12: 5.34,
    13: 6.82,
    15: 7.97,
    16: 9.24,
    18: 10.56,
    19: 11.91,
    21: 12.47,
    22: 13.17,
    23: 14.18,
    24: 15.04,
    25: 15.53,
    26: 15.66,
    28: 16.61,
    29: 17.63,
}
keytimes = [(-1, 4, len(lines[3]))]
rand = Random(299)
for row, end in ends.items():
    txt = lines[row - 1]
    indent = len(txt) - len(txt.lstrip())
    t = keytimes[-1][0] if row != 5 else 0
    if not lines[row - 2]:
        keytimes.append((t + 0.05, row - 1, 0))
        t += 0.076
    t += 0.058
    keytimes.append((t, row, indent))
    delays = [rand.uniform(0.54, 1.42) * (1.26 if k in "(. =," else 1) for k in txt[indent:]]
    for j, dt in enumerate(delays):
        keytimes.append(
            (t + (end - t) * sum(delays[: j + 1]) / sum(delays), row, indent + j + 1)
        )


def clock(t):
    return bisect_right(keytimes, (t, 100, 100)) - 1


def face(size):
    return ImageFont.truetype(str(root / "fonts/DMMono_400Regular.ttf"), size)


bg = "#05080f"
body = "#11151e"
dim = "#738098"
ink = "#e4eafa"
header = "#202633"
stroke = "#384150"
pink = "#ff87b6"
blue = "#8bbfff"
orange = "#ffbf78"
green = "#a8e5ac"
aqua = "#75dfd6"
panel = Image.new("RGB", (1080, 808), bg)
s = 3
pic = panel.resize((1080 * s, 808 * s))
d = ImageDraw.Draw(pic)


def rect(x, y, u, v, r, fill, outline=None, width=1):
    d.rounded_rectangle(
        (x * s, y * s, u * s, v * s), r * s, fill=fill, outline=outline, width=width * s
    )


rect(39, 8, 1041, 755, 33, body)
rect(39, 8, 1041, 89, 33, header)
rect(39, 57, 1041, 89, 0, header)
rect(39, 8, 1041, 755, 33, None, stroke, 2)
rect(41, 88, 1039, 89, 0, stroke)
for i, color in enumerate(["#ff625d", "#ffc14f", "#35d681"]):
    x = 85 + i * 39
    rect(x - 11, 38, x + 11, 60, 11, color)
# file glyph
rect(369, 31, 395.0, 52, 6, "#69b8ff")
rect(362, 39, 372.0, 58, 4, "#69b8ff")
rect(367, 37, 382.0, 38.5, 0, header)
rect(373, 47, 399.0, 68, 6, "#ffda6c", header, 1)
rect(396, 40, 406.0, 60, 5, "#ffda6c")
rect(387, 60, 401.0, 61.5, 0, header)
rect(374, 33, 377.0, 36, 1.5, header)
rect(391, 63, 394.0, 66, 1.5, header)
d.text((421 * s, 48 * s), "tree_of_life.py", font=face(31 * s), anchor="lm", fill="#e3ebfa")
d.text((997 * s, 48 * s), "EP 02", font=face(26 * s), anchor="rm", fill="#c3d1e3")
panel = pic.resize(panel.size, Image.Resampling.LANCZOS)
lh = 49
x0 = 134
y0 = 95
cw = 22
font = face(36)
nums = face(26)


def renderline(n, active=False):
    txt = lines[n - 1]
    color = "#1e2736" if active else body
    l = Image.new("RGB", (996, lh), color)
    d = ImageDraw.Draw(l)
    d.text((69, 24), str(n), font=nums, fill=("#dce6fa" if active else dim), anchor="rm")
    if active:
        d.rectangle((0, 0, 3, lh - 1), "#75c0ff")
    if txt.startswith("    "):
        d.line((x0 - 42, 0, x0 - 42, lh), fill="#303948", width=2)
    patt = r'""".*?"""|"[^"]*"|\d+(?:\.\d+)?|\w+|.'
    for match in re.finditer(patt, txt):
        token = match.group()
        col = ink
        if token.startswith('"'):
            col = green
        elif token[0].isnumeric():
            col = orange
        elif token in ["from", "for", "in", "import", "if"]:
            col = pink
        elif token in [
            "snow",
            "seed",
            "plant",
            "roots",
            "grow",
            "decorate",
            "lights",
            "star",
            "greet",
            "render",
        ]:
            col = blue
        elif token == "WinterNight":
            col = aqua
        elif token in [
            "at",
            "levels",
            "color",
            "until",
            "fps",
            "seconds",
            "turns",
            "fall",
            "count",
            "start",
            "flakes",
            "x",
            "y",
        ]:
            col = "#c3a9f8"
        elif token in ["*", "+", "=", "/", "-"]:
            col = pink
        elif token in ["gold", "jade", "ruby"]:
            col = {"gold": "#ffd18b", "jade": "#65edda", "ruby": "#ff91ac"}[token]
        for k, char in enumerate(token):
            d.text(
                (x0 - 42 + cw * (match.start() + k), 36),
                char,
                font=font,
                anchor="ls",
                fill=col,
                stroke_width=0,
            )
    return l


regular = [renderline(i + 1) for i in range(len(lines))]
active = [renderline(i + 1, True) for i in range(len(lines))]
moving = [(t, n) for i, (t, n, k) in enumerate(keytimes) if n >= 12 and keytimes[i - 1][1] != n]


def draw(t):
    pos = clock(t)
    kt, n, k = keytimes[pos]
    a = panel.copy()

    def smooth(v):
        return v * v * (3 - 2 * v)

    scroll = round(sum(smooth(max(0, min(1, (t - z + 0.05) / 0.21))) for z, row in moving) * lh)
    code = Image.new("RGB", (996, 646), body)
    for j in range(max(0, scroll // lh - 1), n):
        y = y0 - 90 + j * lh - scroll
        row = regular[j] if j != n - 1 else active[j].copy()
        if j == n - 1:
            d = ImageDraw.Draw(row)
            cx = x0 - 42 + cw * k
            d.rectangle((cx, 0, 996, lh), "#1e2736")
            if t - kt < 0.35 or int(3 * (t - kt)) % 2 == 0:
                d.rectangle((cx, 5, cx + 3, 43), "#ffcb83")
        code.paste(row, (0, y))
    a.paste(code, (42, 90))
    return a
