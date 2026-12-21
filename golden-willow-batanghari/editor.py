from PIL import Image, ImageDraw, ImageFont
from bisect import bisect_right
from random import Random
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
lines = (ROOT / "fireworks.py").read_text(encoding="utf-8").splitlines()
# Original cue points: source line -> time when the line has been typed.
ends = {
    5: 0.54,
    6: 1.03,
    7: 1.55,
    9: 2.47,
    10: 3.19,
    11: 3.99,
    12: 4.80,
    14: 5.50,
    15: 6.04,
    16: 6.78,
    17: 7.51,
    19: 8.47,
    20: 9.30,
    22: 10.20,
    23: 10.98,
    25: 11.79,
    26: 12.56,
    27: 13.45,
    29: 14.21,
    30: 15.21,
    31: 16.05,
    33: 17.11,
}
if len(lines) != max(ends):
    # Give edits with a different line count a proportional typing schedule.
    rows = [n for n, line in enumerate(lines, 1) if n >= 5 and line.strip()]
    ends = {n: 17.11 * i / len(rows) for i, n in enumerate(rows, 1)}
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
    return ImageFont.truetype(str(ROOT / "fonts" / "DMMono_400Regular.ttf"), size)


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
rect(412, 31, 438, 52, 6, "#69b8ff")
rect(405, 39, 415, 58, 4, "#69b8ff")
rect(410, 37, 425, 38.5, 0, header)
rect(416, 47, 442, 68, 6, "#ffda6c", header, 1)
rect(439, 40, 449, 60, 5, "#ffda6c")
rect(430, 60, 444, 61.5, 0, header)
rect(417, 33, 420, 36, 1.5, header)
rect(434, 63, 437, 66, 1.5, header)
d.text((463 * s, 48 * s), "fireworks.py", font=face(29 * s), anchor="lm", fill="#e3ebfa")
rect(907, 36, 938, 62, 4, None, "#a2acbe", 2)
rect(921.5, 36, 923.5, 62, 0, "#a2acbe")
for x in [975, 986, 997]:
    rect(x - 2.6, 46.4, x + 2.6, 51.6, 2.6, "#b4bece")
panel = pic.resize(panel.size, Image.Resampling.LANCZOS)
lh = 49
x0 = 134
y0 = 106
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
        elif token in ["from", "for", "in", "import"]:
            col = pink
        elif token in ["launch", "willow", "peony", "ring", "range", "sparkle", "render"]:
            col = blue
        elif token == "NightSky":
            col = aqua
        elif token in ["rise", "rays", "delay", "seconds", "x"]:
            col = "#c3a9f8"
        elif token in ["*", "+", "=", "/", "-"]:
            col = pink
        elif token in ["gold", "jade", "rose"]:
            col = {"gold": "#ffd18b", "jade": "#65edda", "rose": "#ff91ac"}[token]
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
