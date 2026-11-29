"""Generate the retro / arcade SVG cards for the GitHub profile README.

Everything is self-contained: text is drawn with a built-in 5x7 pixel font as
SVG paths (no web fonts), the avatar is embedded as a base64 PNG, and all
motion is CSS / SMIL so it plays inside GitHub's <img> sandbox.

    python scripts/build_assets.py
"""
import base64
import io
import os

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets")

# ---------------------------------------------------------------- palette ---
BG = "#0b0907"
PANEL = "#16110c"
PANEL2 = "#1f170f"
ORANGE = "#ff7a00"
AMBER = "#ffb000"
HOT = "#ff4d00"
CREAM = "#ffe9c9"
DIM = "#8a6a48"
DARK = "#3a2a1a"
MS = ["#f25022", "#7fba00", "#00a4ef", "#ffb900"]

# ------------------------------------------------------------- pixel font ---
F = {
    "A": ".###.|#...#|#...#|#####|#...#|#...#|#...#",
    "B": "####.|#...#|#...#|####.|#...#|#...#|####.",
    "C": ".###.|#...#|#....|#....|#....|#...#|.###.",
    "D": "####.|#...#|#...#|#...#|#...#|#...#|####.",
    "E": "#####|#....|#....|####.|#....|#....|#####",
    "F": "#####|#....|#....|####.|#....|#....|#....",
    "G": ".###.|#...#|#....|#.###|#...#|#...#|.####",
    "H": "#...#|#...#|#...#|#####|#...#|#...#|#...#",
    "I": ".###.|..#..|..#..|..#..|..#..|..#..|.###.",
    "J": "..###|...#.|...#.|...#.|...#.|#..#.|.##..",
    "K": "#...#|#..#.|#.#..|##...|#.#..|#..#.|#...#",
    "L": "#....|#....|#....|#....|#....|#....|#####",
    "M": "#...#|##.##|#.#.#|#.#.#|#...#|#...#|#...#",
    "N": "#...#|#...#|##..#|#.#.#|#..##|#...#|#...#",
    "O": ".###.|#...#|#...#|#...#|#...#|#...#|.###.",
    "P": "####.|#...#|#...#|####.|#....|#....|#....",
    "Q": ".###.|#...#|#...#|#...#|#.#.#|#..#.|.##.#",
    "R": "####.|#...#|#...#|####.|#.#..|#..#.|#...#",
    "S": ".####|#....|#....|.###.|....#|....#|####.",
    "T": "#####|..#..|..#..|..#..|..#..|..#..|..#..",
    "U": "#...#|#...#|#...#|#...#|#...#|#...#|.###.",
    "V": "#...#|#...#|#...#|#...#|#...#|.#.#.|..#..",
    "W": "#...#|#...#|#...#|#.#.#|#.#.#|#.#.#|.#.#.",
    "X": "#...#|#...#|.#.#.|..#..|.#.#.|#...#|#...#",
    "Y": "#...#|#...#|.#.#.|..#..|..#..|..#..|..#..",
    "Z": "#####|....#|...#.|..#..|.#...|#....|#####",
    "0": ".###.|#...#|#..##|#.#.#|##..#|#...#|.###.",
    "1": "..#..|.##..|..#..|..#..|..#..|..#..|.###.",
    "2": ".###.|#...#|....#|...#.|..#..|.#...|#####",
    "3": "####.|....#|....#|.###.|....#|....#|####.",
    "4": "...#.|..##.|.#.#.|#..#.|#####|...#.|...#.",
    "5": "#####|#....|####.|....#|....#|#...#|.###.",
    "6": ".###.|#....|#....|####.|#...#|#...#|.###.",
    "7": "#####|....#|...#.|..#..|.#...|.#...|.#...",
    "8": ".###.|#...#|#...#|.###.|#...#|#...#|.###.",
    "9": ".###.|#...#|#...#|.####|....#|....#|.###.",
    " ": ".....|.....|.....|.....|.....|.....|.....",
    ".": ".....|.....|.....|.....|.....|.....|..#..",
    ",": ".....|.....|.....|.....|.....|..#..|.#...",
    "!": "..#..|..#..|..#..|..#..|..#..|.....|..#..",
    "?": ".###.|#...#|....#|...#.|..#..|.....|..#..",
    ":": ".....|..#..|.....|.....|.....|..#..|.....",
    "-": ".....|.....|.....|.###.|.....|.....|.....",
    "_": ".....|.....|.....|.....|.....|.....|#####",
    "/": "....#|....#|...#.|..#..|.#...|#....|#....",
    "@": ".###.|#...#|#.###|#.#.#|#.###|#....|.####",
    "'": "..#..|..#..|.....|.....|.....|.....|.....",
    "(": "...#.|..#..|.#...|.#...|.#...|..#..|...#.",
    ")": ".#...|..#..|...#.|...#.|...#.|..#..|.#...",
    "[": ".###.|.#...|.#...|.#...|.#...|.#...|.###.",
    "]": ".###.|...#.|...#.|...#.|...#.|...#.|.###.",
    "&": ".##..|#..#.|#.#..|.#...|#.#.#|#..#.|.##.#",
    "+": ".....|..#..|..#..|#####|..#..|..#..|.....",
    "=": ".....|.....|#####|.....|#####|.....|.....",
    "%": "##..#|##..#|...#.|..#..|.#...|#..##|#..##",
    "#": ".#.#.|.#.#.|#####|.#.#.|#####|.#.#.|.#.#.",
    "|": "..#..|..#..|..#..|..#..|..#..|..#..|..#..",
    ">": "#....|##...|###..|####.|###..|##...|#....",  # play arrow
    "<": ".....|.#.#.|#####|#####|.###.|..#..|.....",  # heart
    "*": "..#..|..#..|#####|.###.|.#.#.|#...#|.....",  # star
    "~": ".....|.....|#####|.###.|..#..|.....|.....",  # down arrow
    "^": "..#..|.###.|#####|.....|.....|.....|.....",  # up arrow
    "$": ".....|.###.|#####|#####|#####|.###.|.....",  # coin
    "`": "#....|.#...|..#..|.....|.....|.....|.....",
}
F["·"] = ".....|.....|.....|..#..|.....|.....|....."  # middle dot
GLYPHS = {k: [row for row in v.split("|")] for k, v in F.items()}
ADV = 6  # 5 px glyph + 1 px gap


def text_w(s, scale):
    return (len(s) * ADV - 1) * scale


def text_path(s, x, y, scale):
    """Return path data for string s with top-left at (x, y)."""
    d = []
    for i, ch in enumerate(s.upper()):
        g = GLYPHS.get(ch) or GLYPHS["?"]
        ox = x + i * ADV * scale
        for r, row in enumerate(g):
            c = 0
            while c < 5:
                if row[c] == "#":
                    start = c
                    while c < 5 and row[c] == "#":
                        c += 1
                    w = (c - start) * scale
                    d.append(f"M{ox + start * scale},{y + r * scale}h{w}v{scale}h-{w}z")
                else:
                    c += 1
    return "".join(d)


def text(s, x, y, scale, fill, extra="", anchor="start"):
    if anchor == "middle":
        x = x - text_w(s, scale) / 2
    elif anchor == "end":
        x = x - text_w(s, scale)
    return f'<path d="{text_path(s, round(x), round(y), scale)}" fill="{fill}" {extra}/>'


def shadow_text(s, x, y, scale, fill, shadow, off=None, extra="", anchor="start"):
    off = off or scale
    return (text(s, x + off, y + off, scale, shadow, anchor=anchor)
            + text(s, x, y, scale, fill, extra, anchor=anchor))


# ------------------------------------------------------------- primitives ---
SCANLINES = """
<defs>
  <pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse">
    <rect width="4" height="2" fill="#000" opacity="0.28"/>
  </pattern>
</defs>"""


def svg(w, h, body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'width="{w}" height="{h}" viewBox="0 0 {w} {h}" shape-rendering="crispEdges" role="img" '
            f'aria-label="{title}"><title>{title}</title>{body}</svg>\n')


def pixel_box(x, y, w, h, fill, border, b=4, notch=True):
    """Rectangle with stepped (pixel) corners and a thick border."""
    n = b if notch else 0
    out = [
        f'<rect x="{x + n}" y="{y}" width="{w - 2 * n}" height="{h}" fill="{border}"/>',
        f'<rect x="{x}" y="{y + n}" width="{w}" height="{h - 2 * n}" fill="{border}"/>',
        f'<rect x="{x + b}" y="{y + b}" width="{w - 2 * b}" height="{h - 2 * b}" fill="{fill}"/>',
    ]
    return "".join(out)


def ms_logo(x, y, s):
    return (f'<rect x="{x}" y="{y}" width="{s}" height="{s}" fill="{MS[0]}"/>'
            f'<rect x="{x + s + 2}" y="{y}" width="{s}" height="{s}" fill="{MS[1]}"/>'
            f'<rect x="{x}" y="{y + s + 2}" width="{s}" height="{s}" fill="{MS[2]}"/>'
            f'<rect x="{x + s + 2}" y="{y + s + 2}" width="{s}" height="{s}" fill="{MS[3]}"/>')


def stars(w, h, n, seed=7, top=0):
    import random
    rnd = random.Random(seed)
    out = []
    for i in range(n):
        x, y = rnd.randrange(0, w, 2), rnd.randrange(top, h, 2)
        s = rnd.choice([2, 2, 2, 4])
        col = rnd.choice([CREAM, AMBER, DIM, CREAM])
        d = rnd.uniform(0, 3)
        dur = rnd.choice([1.6, 2.2, 3.0])
        out.append(f'<rect class="tw" x="{x}" y="{y}" width="{s}" height="{s}" fill="{col}" '
                   f'style="animation-delay:{d:.2f}s;animation-duration:{dur}s"/>')
    return "".join(out)


# --------------------------------------------------------------- character ---
# assets/character.png is Xander's own pixel-art character, used exactly as-is.
CHAR_B64, CHAR_W, CHAR_H = None, 0, 0


def load_character():
    global CHAR_B64, CHAR_W, CHAR_H
    im = Image.open(os.path.join(OUT, "character.png"))
    CHAR_W, CHAR_H = im.size
    with open(os.path.join(OUT, "character.png"), "rb") as f:
        CHAR_B64 = base64.b64encode(f.read()).decode()


def character(cx, bottom, h):
    """Character scaled to height h, centred on cx, feet on `bottom`."""
    w = CHAR_W * h / CHAR_H
    return (f'<image x="{cx - w / 2:.1f}" y="{bottom - h:.1f}" width="{w:.1f}" height="{h}" '
            f'style="image-rendering:pixelated;image-rendering:crisp-edges" '
            f'xlink:href="data:image/png;base64,{CHAR_B64}"/>')


BASE_CSS = """
.tw{animation:tw 2s steps(2) infinite}
@keyframes tw{50%{opacity:.15}}
.blink{opacity:0;animation:blink 4.2s steps(1) infinite}
@keyframes blink{0%{opacity:0}93%{opacity:1}97%{opacity:0}}
.flash{animation:flash 1.1s steps(1) infinite}
@keyframes flash{50%{opacity:0}}
"""


# ------------------------------------------------------------------- hero ---
def int_height(target):
    """Whole-number scale when the art is small enough, else just fit `target`."""
    n = int(target // CHAR_H)
    return CHAR_H * n if n >= 2 else target


def hero():
    W, H, FY = 1000, 520, 452
    b = [f"<style>{BASE_CSS}"
         ".bob{animation:bob 1.2s steps(1) infinite}"
         "@keyframes bob{50%{transform:translateY(-6px)}}"
         ".grid{animation:grid 1.4s linear infinite}"
         "@keyframes grid{to{transform:translateY(16px)}}"
         ".glow{animation:glow 2.4s ease-in-out infinite alternate}"
         "@keyframes glow{to{opacity:.55}}"
         ".pop{opacity:0;animation:pop .01s steps(1) forwards}"
         "@keyframes pop{to{opacity:1}}"
         "</style>", SCANLINES]
    b.append(f'<defs><radialGradient id="sun" cx="50%" cy="50%" r="50%">'
             f'<stop offset="0" stop-color="{ORANGE}" stop-opacity=".55"/>'
             f'<stop offset=".6" stop-color="{HOT}" stop-opacity=".12"/>'
             f'<stop offset="1" stop-color="{BG}" stop-opacity="0"/></radialGradient>'
             f'<linearGradient id="title" x1="0" y1="0" x2="0" y2="1">'
             f'<stop offset="0" stop-color="{AMBER}"/><stop offset=".5" stop-color="{AMBER}"/>'
             f'<stop offset=".5" stop-color="{ORANGE}"/><stop offset="1" stop-color="{HOT}"/></linearGradient>'
             f'<clipPath id="floor"><rect x="0" y="{FY}" width="{W}" height="{H - FY}"/></clipPath></defs>')
    b.append(f'<rect width="{W}" height="{H}" fill="{BG}"/>')
    b.append(stars(W, FY - 10, 80))
    b.append(f'<circle class="glow" cx="200" cy="300" r="250" fill="url(#sun)"/>')
    # synthwave floor
    floor = [f'<rect x="0" y="{FY}" width="{W}" height="{H - FY}" fill="#120a04"/>']
    lines = "".join(f'<rect x="0" y="{FY + i * 16}" width="{W}" height="2" fill="{ORANGE}" opacity="{0.25 + i * 0.12:.2f}"/>'
                    for i in range(-1, 6))
    floor.append(f'<g clip-path="url(#floor)"><g class="grid">{lines}</g>')
    for i in range(-12, 13):
        x2 = 500 + i * 120
        floor.append(f'<line x1="{500 + i * 22}" y1="{FY}" x2="{x2}" y2="{H}" stroke="{ORANGE}" stroke-width="2" opacity=".35" shape-rendering="auto"/>')
    floor.append("</g>")
    floor.append(f'<rect x="0" y="{FY - 2}" width="{W}" height="4" fill="{AMBER}"/>')
    b.extend(floor)

    # HUD
    b.append(text("1UP", 40, 22, 3, HOT, 'class="flash"'))
    b.append(text("XANDER", 40, 52, 3, CREAM))
    b.append(text("HI-SCORE", 500, 22, 3, HOT, anchor="middle"))
    b.append(text("NO MORE HATE", 500, 52, 3, CREAM, anchor="middle"))
    b.append(text("CREDIT 03", 960, 22, 3, HOT, anchor="end"))
    b.append(text("LVL 03", 960, 52, 3, CREAM, anchor="end"))

    # player character standing on the floor, MMO-style nameplate above
    cx = 200
    ch = int_height(300)
    cw = CHAR_W * ch / CHAR_H
    b.append(f'<rect x="{cx - cw / 2 + 8:.0f}" y="{FY - 6}" width="{cw - 16:.0f}" height="8" fill="#000" opacity=".55"/>')
    top = FY - ch
    plate = [text("XANDER", cx, top - 64, 3, CREAM, anchor="middle"),
             text("LV.3", cx - 74, top - 32, 2, AMBER),
             pixel_box(cx - 22, top - 36, 100, 16, BG, CREAM, 2, notch=False),
             f'<rect class="hp" x="{cx - 18}" y="{top - 32}" width="92" height="8" fill="{ORANGE}"/>']
    b.append(f'<g class="bob">{"".join(plate)}{character(cx, FY + 2, ch)}</g>')
    b.append(text("P1 READY", cx, FY + 26, 2, AMBER, 'class="flash"', anchor="middle"))

    # title
    tx = 392
    b.append(shadow_text("OMAR", tx, 92, 11, "url(#title)", "#5a2300", 6))
    b.append(shadow_text("BARAKAT", tx, 186, 11, "url(#title)", "#5a2300", 6))
    b.append(text("AI STUDENT · YEAR 3 · KAFRELSHEIKH UNIV", tx, 284, 2, CREAM))

    # chips
    def chip(x, y, label, color, icon=None):
        w = text_w(label, 2) + 28 + (26 if icon else 0)
        o = pixel_box(x, y, w, 36, PANEL2, color, 4)
        lx = x + 14
        if icon == "ms":
            o += ms_logo(x + 12, y + 11, 6)
            lx += 26
        o += text(label, lx, y + 11, 2, CREAM)
        return o, w

    cy = 312
    c1, w1 = chip(tx, cy, "FOUNDER @ JIDAR", ORANGE)
    c2, _ = chip(tx + w1 + 12, cy, "SOC ANALYST", ORANGE)
    c3, w3 = chip(tx, cy + 46, "SOFTWARE ENGINEER", ORANGE)
    c4, _ = chip(tx + w3 + 12, cy + 46, "FULL STACK", ORANGE)
    c5, _ = chip(tx, cy + 92, "MICROSOFT STUDENT AMBASSADOR", AMBER, "ms")
    b.extend([c1, c2, c3, c4, c5])

    b.append(text("> PRESS START", 960, FY + 30, 3, AMBER, 'class="flash"', anchor="end"))
    b.append(f'<rect width="{W}" height="{H}" fill="url(#scan)"/>')
    return svg(W, H, "".join(b), "Omar Barakat - retro arcade title screen")


# --------------------------------------------------------------- dialogue ---
PAGES = [
    ["HEY TRAVELER! I'M OMAR BARAKAT.",
     "3RD YEAR AI STUDENT @ KAFRELSHEIKH UNIVERSITY.",
     "SOC ANALYST, SOFTWARE ENGINEER & FULL STACK DEV."],
    ["I BUILD PRACTICAL CYBERSECURITY THAT MAKES",
     "SECURITY OPERATIONS SMARTER, FASTER",
     "AND EASIER TO SCALE."],
    ["FOUNDER @ JIDAR.",
     "INCIDENT RESPONSE INTERN @ DEPI.",
     "TECHNICAL LEAD @ IEEE KFSB."],
    ["MICROSOFT STUDENT AMBASSADOR.",
     "FROM THE SOC TO THE FULL STACK - I SHIP IT.",
     "> CHOOSE YOUR NEXT MOVE BELOW!"],
]


def dialogue():
    W, H = 1000, 220
    SC = 2
    CW = ADV * SC  # px per char
    CH = 0.045  # seconds per char
    HOLD = 2.6
    page_t = [sum(len(r) for r in p) * CH + HOLD for p in PAGES]
    T = sum(page_t)
    b = [f"<style>{BASE_CSS}</style>", SCANLINES]
    b.append(f'<rect width="{W}" height="{H}" fill="{BG}"/>')
    b.append(pixel_box(8, 22, W - 16, H - 30, CREAM, CREAM, 6))
    b.append(pixel_box(14, 28, W - 28, H - 42, PANEL, ORANGE, 6))
    # portrait
    b.append(pixel_box(34, 44, 140, 152, BG, AMBER, 6))
    b.append(character(104, 189, int_height(140)))
    # name tag
    b.append(pixel_box(34, 6, 128, 34, ORANGE, AMBER, 4))
    b.append(text("XANDER", 98, 17, 2, BG, anchor="middle"))
    tx, ty0, lh = 200, 62, 36
    t0 = 0.0
    defs = []
    for pi, page in enumerate(PAGES):
        start, end = t0, t0 + page_t[pi]
        # page visibility (discrete)
        kt = sorted({0, start / T, end / T, 1})
        vals = ["1" if start / T <= k < end / T else "0" for k in kt]
        g = [f'<g opacity="{vals[0]}"><animate attributeName="opacity" dur="{T:.2f}s" repeatCount="indefinite" '
             f'calcMode="discrete" keyTimes="{";".join(f"{k:.4f}" for k in kt)}" values="{";".join(vals)}"/>']
        ct = start
        for ri, row in enumerate(page):
            cid = f"c{pi}{ri}"
            n = len(row)
            keys, vs = [0.0], [0]
            for i in range(1, n + 1):
                keys.append((ct + i * CH) / T)
                vs.append(i * CW)
            keys.append(end / T)
            vs.append(0)
            if keys[-1] < 1:
                keys.append(1.0)
                vs.append(0)
            # dedupe monotonic
            ks, vv = [], []
            for k, v in zip(keys, vs):
                if ks and k <= ks[-1]:
                    k = ks[-1] + 1e-5
                ks.append(min(k, 1.0))
                vv.append(v)
            ks[-1] = 1.0
            defs.append(f'<clipPath id="{cid}"><rect x="{tx}" y="{ty0 + ri * lh - 2}" width="0" height="20">'
                        f'<animate attributeName="width" dur="{T:.2f}s" repeatCount="indefinite" calcMode="discrete" '
                        f'keyTimes="{";".join(f"{k:.5f}" for k in ks)}" values="{";".join(map(str, vv))}"/></rect></clipPath>')
            color = AMBER if row.startswith(">") else CREAM
            g.append(f'<g clip-path="url(#{cid})">{text(row, tx, ty0 + ri * lh, SC, color)}</g>')
            ct += n * CH
        g.append("</g>")
        b.append("".join(g))
        t0 = end
    b.insert(2, f"<defs>{''.join(defs)}</defs>")
    b.append(text("~", 950, 176, 3, AMBER, 'class="flash"'))
    b.append(f'<rect width="{W}" height="{H}" fill="url(#scan)" opacity=".6"/>')
    return svg(W, H, "".join(b), "Dialogue: Hey traveler! I'm Omar Barakat, a 3rd year AI student at Kafrelsheikh University.")


# ------------------------------------------------------------ status sheet ---
STATUS = [
    ("NAME", "OMAR BARAKAT"),
    ("ALIAS", "XANDER"),
    ("CLASS", "SOC ANALYST"),
    ("SUB", "SOFTWARE ENG."),
    ("BUILD", "FULL STACK"),
    ("LEVEL", "03 / 04  AI"),
    ("GUILD", "MICROSOFT SA"),
    ("BASE", "KAFR EL-SHEIKH"),
    ("MOTTO", "NO MORE HATE"),
]
STATS = [  # tweak freely: (label, filled blocks out of 10)
    ("SOC / SECOPS", 9),
    ("INCIDENT RESP.", 8),
    ("FULL STACK", 9),
    ("BACKEND", 8),
    ("FRONTEND", 8),
    ("CLOUD", 7),
    ("LINUX", 9),
    ("AI / ML", 7),
]


def sheet():
    W, H = 1000, 440
    css = (BASE_CSS + ".seg{opacity:0;animation:on .01s steps(1) forwards}"
           "@keyframes on{to{opacity:1}}"
           ".xp{transform-box:fill-box;transform-origin:left;transform:scaleX(0);"
           "animation:xp 1.6s steps(15) .3s forwards}@keyframes xp{to{transform:scaleX(1)}}")
    b = [f"<style>{css}</style>", SCANLINES, f'<rect width="{W}" height="{H}" fill="{BG}"/>']
    # left panel
    b.append(pixel_box(8, 8, 470, H - 16, PANEL, ORANGE, 6))
    b.append(pixel_box(28, 0, 136, 30, ORANGE, AMBER, 4))
    b.append(text("STATUS", 96, 8, 2, BG, anchor="middle"))
    y = 46
    for k, v in STATUS:
        b.append(text(k, 36, y, 2, DIM))
        b.append(text(v, 156, y, 2, CREAM))
        y += 30
    b.append(text("XP TO GRADUATION", 36, y + 10, 2, AMBER))
    bx, by, bw = 36, y + 34, 410
    b.append(pixel_box(bx, by, bw, 26, BG, CREAM, 4))
    b.append(f'<rect class="xp" x="{bx + 6}" y="{by + 6}" width="{(bw - 12) * 0.75:.0f}" height="14" fill="{ORANGE}"/>')
    b.append(text("75%", bx + bw - 6, by - 20, 2, CREAM, anchor="end"))
    # right panel
    rx = 498
    b.append(pixel_box(rx, 8, W - rx - 8, H - 16, PANEL, ORANGE, 6))
    b.append(pixel_box(rx + 20, 0, 112, 30, ORANGE, AMBER, 4))
    b.append(text("STATS", rx + 76, 8, 2, BG, anchor="middle"))
    y = 48
    for i, (k, v) in enumerate(STATS):
        b.append(text(k, rx + 24, y + 4, 2, CREAM))
        sx = rx + 214
        for s in range(10):
            col = (AMBER if s >= 7 else ORANGE) if s < v else DARK
            delay = 0.25 + i * 0.12 + s * 0.06
            cls = f' class="seg" style="animation-delay:{delay:.2f}s"' if s < v else ""
            b.append(f'<rect{cls} x="{sx + s * 24}" y="{y}" width="18" height="18" fill="{col}"/>')
        y += 44
    b.append(f'<rect width="{W}" height="{H}" fill="url(#scan)" opacity=".5"/>')
    return svg(W, H, "".join(b), "Character sheet: status and stats")


# ------------------------------------------------------------- quest log ---
QUESTS = [
    ("MAIN", "FOUNDER", "JIDAR - AI-DRIVEN SECURITY OPERATIONS"),
    ("SIDE", "INCIDENT RESPONSE INTERN", "DEPI - DIGITAL EGYPT PIONEERS"),
    ("GUILD", "TECHNICAL LEAD", "IEEE KAFRELSHEIKH STUDENT BRANCH"),
    ("GUILD", "MICROSOFT STUDENT AMBASSADOR", "MICROSOFT"),
    ("MAIN", "B.SC. ARTIFICIAL INTELLIGENCE", "KAFRELSHEIKH UNIVERSITY - YEAR 3"),
]


def quests():
    W = 1000
    row_h = 64
    H = 56 + len(QUESTS) * row_h + 16
    css = (BASE_CSS + ".q{opacity:0;animation:qin .5s steps(4) forwards}"
           "@keyframes qin{from{opacity:0;transform:translateX(-24px)}to{opacity:1;transform:none}}")
    b = [f"<style>{css}</style>", SCANLINES, f'<rect width="{W}" height="{H}" fill="{BG}"/>']
    b.append(pixel_box(8, 8, W - 16, H - 16, PANEL, ORANGE, 6))
    b.append(pixel_box(28, 0, 196, 30, ORANGE, AMBER, 4))
    b.append(text("QUEST LOG", 126, 8, 2, BG, anchor="middle"))
    b.append(text("ACTIVE: " + str(len(QUESTS)), W - 36, 18, 2, AMBER, 'class="flash"', anchor="end"))
    y = 50
    tag_col = {"MAIN": ORANGE, "SIDE": AMBER, "GUILD": CREAM}
    for i, (tag, title, sub) in enumerate(QUESTS):
        g = []
        g.append(pixel_box(30, y, 96, 30, BG, tag_col[tag], 4))
        g.append(text(tag, 78, y + 9, 2, tag_col[tag], anchor="middle"))
        g.append(text("*", 146, y + 4, 3, AMBER))
        if "MICROSOFT" in title:
            g.append(ms_logo(W - 70, y + 4, 10))
        g.append(text(title, 180, y + 2, 2, CREAM))
        g.append(text(sub, 180, y + 24, 2, DIM))
        b.append(f'<g class="q" style="animation-delay:{0.2 + i * 0.25:.2f}s">{"".join(g)}</g>')
        if i < len(QUESTS) - 1:
            b.append(f'<rect x="30" y="{y + row_h - 12}" width="{W - 60}" height="2" fill="{DARK}"/>')
        y += row_h
    b.append(f'<rect width="{W}" height="{H}" fill="url(#scan)" opacity=".5"/>')
    return svg(W, H, "".join(b), "Quest log: Founder at Jidar, IR intern at DEPI, Technical Lead at IEEE KFSB, Microsoft Student Ambassador, B.Sc. AI year 3")


# ----------------------------------------------------------- achievements ---
BADGES = [  # (issuer, title, detail) - from LinkedIn licenses & certifications
    ("ALX AFRICA", "AI CAREER ESSENTIALS (AICE)", "GRADUATED - DEC 2024"),
    ("UDACITY", "FULL STACK DEVELOPMENT TRACK", "1 MILLION ARAB CODERS"),
    ("ALX AFRICA", "4 WEEKS STREAK", "UNLOCKED - NOV 2024"),
]
TROPHY = "M8,4h24v4h6v10h-6v4h-4v4h-4v4h6v4h-20v-4h6v-4h-4v-4h-4v-4h-6v-10h6zM6,12v2h2v-2zM32,12v2h2v-2z"


def badges():
    W = 1000
    cw, chh, gap = 316, 168, 18
    H = chh + 40
    css = (BASE_CSS + ".bd{opacity:0;animation:bd .6s steps(5) forwards}"
           "@keyframes bd{from{opacity:0;transform:translateY(-30px)}to{opacity:1;transform:none}}"
           ".shine{animation:shine 2.6s steps(1) infinite}@keyframes shine{0%,80%{opacity:0}85%,95%{opacity:1}}")
    b = [f"<style>{css}</style>", SCANLINES, f'<rect width="{W}" height="{H}" fill="{BG}"/>']
    for i, (issuer, title, detail) in enumerate(BADGES):
        x = 8 + i * (cw + gap)
        g = [pixel_box(x, 20, cw, chh, PANEL, AMBER if i == 0 else ORANGE, 6),
             pixel_box(x + 16, 4, 140, 30, ORANGE, AMBER, 4),
             text("UNLOCKED", x + 86, 15, 2, BG, anchor="middle"),
             f'<g transform="translate({x + cw - 64},{36})"><path d="{TROPHY}" fill="{AMBER}"/>'
             f'<rect class="shine" x="12" y="8" width="4" height="8" fill="{CREAM}"/></g>',
             text(issuer, x + 20, 52, 2, DIM)]
        words, lines, cur = title.split(), [], ""
        for w in words:  # wrap title to ~ 22 chars
            if len(cur) + len(w) + (1 if cur else 0) > 22:
                lines.append(cur)
                cur = w
            else:
                cur = f"{cur} {w}".strip()
        lines.append(cur)
        for li, ln in enumerate(lines):
            g.append(text(ln, x + 20, 86 + li * 24, 2, CREAM))
        g.append(f'<rect x="{x + 20}" y="{148}" width="{cw - 40}" height="2" fill="{DARK}"/>')
        g.append(text(detail, x + 20, 160, 2, AMBER))
        b.append(f'<g class="bd" style="animation-delay:{0.2 + i * 0.3:.1f}s">{"".join(g)}</g>')
    b.append(f'<rect width="{W}" height="{H}" fill="url(#scan)" opacity=".5"/>')
    return svg(W, H, "".join(b), "Achievements: ALX AI Career Essentials (Dec 2024), Udacity Full Stack Development Track (1 Million Arab Coders), ALX 4 Weeks Streak (Nov 2024)")


# ------------------------------------------------------- headers & buttons ---
def header(label, stage):
    W, H = 1000, 64
    b = [f"<style>{BASE_CSS}</style>", f'<rect width="{W}" height="{H}" fill="{BG}"/>']
    s = f"STAGE {stage:02d}"
    b.append(text(s, 20, 26, 2, HOT, 'class="flash"'))
    lx = 20 + text_w(s, 2) + 20
    b.append(shadow_text(label, lx, 18, 4, AMBER, "#5a2300", 3))
    ex = lx + text_w(label, 4) + 24
    for i, x in enumerate(range(ex, W - 20, 16)):
        b.append(f'<rect x="{x}" y="30" width="8" height="8" fill="{ORANGE}" opacity="{max(0.15, 1 - i * 0.04):.2f}"/>')
    return svg(W, H, "".join(b), f"Stage {stage}: {label}")


def button(label, color, icon=None):
    W, H = 320, 64
    b = [f"<style>{BASE_CSS}.nudge{{animation:nudge .8s steps(1) infinite}}"
         f"@keyframes nudge{{50%{{transform:translateX(4px)}}}}</style>"]
    b.append(pixel_box(0, 0, W, H, BG, color, 4))
    b.append(pixel_box(4, 4, W - 8, H - 12, PANEL2, PANEL2, 0, notch=False))
    b.append(f'<rect x="8" y="{H - 12}" width="{W - 16}" height="4" fill="{DARK}"/>')
    b.append(f'<g class="nudge">{text(">", 22, 21, 3, color)}</g>')
    tx = 56
    if icon == "ms":
        b.append(ms_logo(tx, 20, 8))
        tx += 28
    b.append(text(label, tx, 23, 3, CREAM))
    return svg(W, H, "".join(b), label)


# ---------------------------------------------------------------- footer ---
def footer():
    W, H = 1000, 200
    b = [f"<style>{BASE_CSS}</style>", SCANLINES, f'<rect width="{W}" height="{H}" fill="{BG}"/>']
    b.append(stars(W, H, 40, seed=3))
    b.append(shadow_text("THANKS FOR PLAYING!", 500, 34, 5, AMBER, "#5a2300", 4, anchor="middle"))
    b.append(text("CONTINUE?", 470, 108, 4, CREAM, anchor="end"))
    digits = "9876543210"
    dur = len(digits)
    kt = ";".join(f"{i / dur:.3f}" for i in range(dur))
    for i, d in enumerate(digits):
        vals = ";".join("1" if j == i else "0" for j in range(dur))
        b.append(f'<g opacity="{1 if i == 0 else 0}">{text(d, 500, 100, 6, HOT)}'
                 f'<animate attributeName="opacity" dur="{dur}s" repeatCount="indefinite" calcMode="discrete" '
                 f'keyTimes="{kt}" values="{vals}"/></g>')
    b.append(text("$ INSERT COIN $", 500, 160, 3, CREAM, 'class="flash"', anchor="middle"))
    b.append(f'<rect width="{W}" height="{H}" fill="url(#scan)" opacity=".6"/>')
    return svg(W, H, "".join(b), "Thanks for playing! Continue?")


def main():
    os.makedirs(OUT, exist_ok=True)
    load_character()
    files = {
        "hero.svg": hero(),
        "dialogue.svg": dialogue(),
        "sheet.svg": sheet(),
        "quests.svg": quests(),
        "badges.svg": badges(),
        "footer.svg": footer(),
        "h-player.svg": header("PLAYER SELECT", 1),
        "h-quests.svg": header("QUEST LOG", 2),
        "h-badges.svg": header("ACHIEVEMENTS", 3),
        "h-inventory.svg": header("INVENTORY", 4),
        "h-boss.svg": header("BOSS FIGHT", 5),
        "btn-linkedin.svg": button("LINKEDIN", ORANGE),
        "btn-email.svg": button("SEND MAIL", AMBER),
        "btn-follow.svg": button("FOLLOW", CREAM),
    }
    for name, content in files.items():
        with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="\n") as f:
            f.write(content)
        print(f"{name:20s} {len(content) / 1024:6.1f} KB")


if __name__ == "__main__":
    main()
