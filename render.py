#!/usr/bin/env python3
"""Route C2 renderer (visual rebuild) for news-image-20261203.

Draws entry.png (1024x1024) from the story ledger in stories.py.
Layout: masthead -> illustrated hero (Kim in Beijing) -> two rows of
three illustrated story panels -> numbered world map with legend ->
day-in-numbers strip -> ten-line brief ticker -> date-check / watch
box -> footer. Every fact comes from stories.py; the drawing code here
is original flat-vector illustration with PIL primitives only.

Run: python3 render.py   (writes entry.png next to this file)
No wall-clock or random calls: output must be byte-identical per run.
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stories import HERO, CARDS, ONELINERS, DATE_CHECK, WATCH_TONIGHT

W, H = 1024, 1024
M = 14
CW = W - 2 * M

INK = (26, 32, 44)
NAVY = (13, 42, 84)
NAVY_SOFT = (28, 64, 112)
RED = (178, 34, 34)
PAPER = (250, 247, 240)
CARD_BG = (255, 255, 255)
MUTED = (90, 96, 108)
GOLD = (176, 132, 24)
GOLD_SOFT = (255, 251, 235)
TEAL = (14, 110, 110)
RULE = (200, 204, 212)
SEA = (178, 214, 226)
LAND = (232, 222, 196)
LAND_EDGE = (160, 148, 120)

FDIR = "/usr/share/fonts/truetype/liberation/"


def load(name, size):
    return ImageFont.truetype(FDIR + name, int(size))


def reg(size):
    return load("LiberationSans-Regular.ttf", size)


def bold(size):
    return load("LiberationSans-Bold.ttf", size)


def ital(size):
    return load("LiberationSans-Italic.ttf", size)


def measure(d, text, font):
    return d.textlength(text, font=font)


def fit_font(d, text, font, width, floor):
    """Shrink font until text fits one line; truncate with ellipsis if
    it still does not fit at the floor size. Returns (font, text)."""
    path = getattr(font, "path", "")
    is_bold = "Bold" in path
    is_ital = "Italic" in path

    def mk(size):
        if is_bold and is_ital:
            return load("LiberationSans-BoldItalic.ttf", size)
        if is_bold:
            return load("LiberationSans-Bold.ttf", size)
        if is_ital:
            return load("LiberationSans-Italic.ttf", size)
        return load("LiberationSans-Regular.ttf", size)

    size = font.size
    while size > floor:
        f = mk(size)
        if measure(d, text, f) <= width:
            return f, text
        size -= 1
    f = mk(floor)
    if measure(d, text, f) > width:
        while text and measure(d, text + "\u2026", f) > width:
            text = text[:-1]
        return f, text + "\u2026"
    return f, text


def wrap(d, text, font, width, max_lines):
    words = text.split(" ")
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if measure(d, trial, font) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines[:max_lines]


def chip(d, x, y, label):
    colours = {"OFFICIAL": TEAL, "REPORTED": NAVY, "CLAIM": (150, 60, 20),
               "SOURCES": (110, 90, 20)}
    colour = colours.get(label, NAVY)
    f = bold(8)
    w = measure(d, label, f) + 10
    d.rounded_rectangle([x, y, x + w, y + 13], radius=6, fill=colour)
    d.text((x + 5, y + 2), label, font=f, fill=(255, 255, 255))
    return w


def pin_disc(d, x, y, n, r=11, fill=RED):
    d.ellipse([x - r, y - r, x + r, y + r], fill=fill, outline=(255, 255, 255), width=2)
    t = str(n)
    f = bold(11)
    d.text((x - measure(d, t, f) / 2, y - 8), t, font=f, fill=(255, 255, 255))


def by_n(n):
    if n == HERO["n"]:
        return HERO
    for c in CARDS:
        if c["n"] == n:
            return c
    for o in ONELINERS:
        if o["n"] == n:
            return o
    raise KeyError(n)


# ---------------------------------------------------------------- scenes
# Each scene draws a simple flat illustration inside box (x, y, w, h).

def scene_hero(d, x, y, w, h):
    """Great Hall in Beijing: gold-roofed hall, red carpet, two flags,
    two suited figures shaking hands."""
    d.rectangle([x, y, x + w, y + h], fill=(122, 20, 26))
    d.rectangle([x, y, x + w, y + 26], fill=(90, 14, 20))
    # hall: base + columns + roof
    bx, bw = x + 34, w - 68
    d.rectangle([bx, y + 58, bx + bw, y + h - 26], fill=(240, 224, 178))
    d.polygon([(bx - 12, y + 58), (bx + bw + 12, y + 58),
               (bx + bw - 26, y + 36), (bx + 26, y + 36)], fill=(212, 160, 40))
    d.rectangle([bx + 22, y + 30, bx + bw - 22, y + 38], fill=(212, 160, 40))
    for i in range(5):
        cx = bx + 14 + i * ((bw - 28) / 4)
        d.rectangle([cx - 4, y + 62, cx + 4, y + h - 30], fill=(178, 132, 24))
    d.rectangle([bx + bw / 2 - 12, y + 88, bx + bw / 2 + 12, y + h - 26],
                fill=(90, 14, 20))
    # red carpet
    d.polygon([(x + w / 2 - 26, y + h), (x + w / 2 + 26, y + h),
               (x + w / 2 + 52, y + h - 26), (x + w / 2 - 52, y + h - 26)],
              fill=(200, 40, 44))
    # flags: China (red, yellow stars) lower-left so it clears the pin,
    # North Korea (stripes) upper-right
    fx = x + 12
    d.line([(fx + 8, y + 34), (fx + 8, y + 78)], fill=(255, 255, 255), width=2)
    d.rectangle([fx + 8, y + 34, fx + 30, y + 52], fill=(222, 30, 30))
    d.ellipse([fx + 11, y + 37, fx + 17, y + 43], fill=(255, 220, 60))
    fx = x + w - 30
    d.line([(fx + 8, y + 8), (fx + 8, y + 52)], fill=(255, 255, 255), width=2)
    d.rectangle([fx + 8, y + 8, fx + 30, y + 26], fill=(255, 255, 255))
    d.rectangle([fx + 8, y + 12, fx + 30, y + 15], fill=(30, 60, 160))
    d.rectangle([fx + 8, y + 20, fx + 30, y + 23], fill=(222, 30, 30))
    # two figures
    for fx in (x + w / 2 - 34, x + w / 2 + 10):
        d.ellipse([fx, y + h - 62, fx + 22, y + h - 40], fill=(232, 200, 170))
        d.polygon([(fx - 2, y + h - 40), (fx + 24, y + h - 40),
                   (fx + 30, y + h - 2), (fx - 8, y + h - 2)], fill=(26, 32, 44))
        d.rectangle([fx + 9, y + h - 40, fx + 13, y + h - 22], fill=(255, 255, 255))


def scene_boat(d, x, y, w, h):
    """Capsized migrant boat on waves, big 100+ toll."""
    d.rectangle([x, y, x + w, y + h], fill=(186, 222, 232))
    d.rectangle([x, y, x + w, y + 34], fill=(214, 236, 242))
    d.ellipse([x + w - 74, y + 6, x + w - 34, y + 30], fill=(255, 236, 160))
    # sea
    d.rectangle([x, y + 34, x + w, y + h], fill=(24, 110, 138))
    for wy in (y + 44, y + 62, y + 78):
        for wx in range(0, w, 46):
            d.arc([x + wx - 8, wy - 8, x + wx + 22, wy + 10], 180, 360,
                  fill=(255, 255, 255), width=3)
    # capsized hull (upturned) + mast
    d.polygon([(x + 40, y + 62), (x + 190, y + 62), (x + 168, y + 40),
               (x + 62, y + 40)], fill=(122, 72, 32))
    d.rectangle([x + 40, y + 58, x + 190, y + 64], fill=(90, 52, 22))
    d.line([(x + 118, y + 40), (x + 118, y + 12)], fill=(90, 52, 22), width=3)
    # life ring, bottom-left clear of the toll text
    d.ellipse([x + 14, y + 64, x + 38, y + 86], outline=(255, 255, 255), width=5)
    d.ellipse([x + 22, y + 72, x + 30, y + 80], outline=(255, 120, 40), width=3)
    # big toll on a solid badge so the waves never cross the glyphs
    d.rounded_rectangle([x + w - 118, y + 38, x + w - 6, y + 82], radius=6,
                        fill=(16, 80, 100))
    f = bold(30)
    d.text((x + w - 110, y + 42), "100+", font=f, fill=(255, 255, 255))
    d.text((x + w - 108, y + 72), "FEARED DEAD", font=bold(9), fill=(255, 236, 160))


def scene_kyiv(d, x, y, w, h):
    """Damaged building with smoke and a small German flag."""
    d.rectangle([x, y, x + w, y + h], fill=(196, 206, 216))
    # smoke
    for sx, sy, sr in ((x + 70, y + 12, 16), (x + 96, y + 6, 20),
                       (x + 126, y + 14, 14), (x + 150, y + 8, 12)):
        d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(120, 128, 138))
    # building with broken top
    bx, bw = x + 44, 150
    d.polygon([(bx, y + h), (bx, y + 34), (bx + 40, y + 22), (bx + 70, y + 34),
               (bx + 110, y + 26), (bx + 150, y + 38), (bx + 150, y + h)],
              fill=(88, 96, 110))
    for r in range(2):
        for c in range(4):
            wx = bx + 14 + c * 36
            wy = y + 46 + r * 18
            lit = (r == 1 and c == 1)
            d.rectangle([wx, wy, wx + 20, wy + 12],
                        fill=(255, 170, 60) if lit else (52, 60, 74))
    # flames at the break
    d.polygon([(bx + 52, y + 34), (bx + 62, y + 16), (bx + 72, y + 34)],
              fill=(255, 140, 30))
    d.polygon([(bx + 92, y + 30), (bx + 100, y + 14), (bx + 110, y + 30)],
              fill=(255, 180, 60))
    # German flag on a pole
    d.line([(x + w - 34, y + 14), (x + w - 34, y + 52)], fill=(255, 255, 255), width=2)
    d.rectangle([x + w - 34, y + 14, x + w - 12, y + 20], fill=(20, 20, 20))
    d.rectangle([x + w - 34, y + 20, x + w - 12, y + 26], fill=(222, 30, 30))
    d.rectangle([x + w - 34, y + 26, x + w - 12, y + 32], fill=(255, 210, 60))


def scene_tanker(d, x, y, w, h):
    """Shadow-fleet tanker boarded: hull, containers, helicopter."""
    d.rectangle([x, y, x + w, y + h], fill=(186, 216, 232))
    d.rectangle([x, y + 52, x + w, y + h], fill=(18, 80, 118))
    for wy in (y + 62, y + 76):
        for wx in range(0, w, 52):
            d.arc([x + wx - 8, wy - 7, x + wx + 22, wy + 9], 180, 360,
                  fill=(255, 255, 255), width=3)
    # hull
    d.polygon([(x + 30, y + 44), (x + 290, y + 44), (x + 268, y + 72),
               (x + 52, y + 72)], fill=(24, 28, 36))
    d.rectangle([x + 30, y + 44, x + 290, y + 50], fill=(178, 34, 34))
    # containers + bridge tower
    cols = [(200, 60, 40), (40, 120, 90), (220, 160, 40), (60, 90, 160)]
    for i, col in enumerate(cols):
        d.rectangle([x + 52 + i * 34, y + 26, x + 82 + i * 34, y + 44], fill=col)
    d.rectangle([x + 238, y + 14, x + 268, y + 44], fill=(240, 240, 240))
    for r in range(2):
        d.rectangle([x + 242, y + 18 + r * 10, x + 264, y + 24 + r * 10],
                    fill=(30, 60, 90))
    # helicopter
    hx, hy = x + 130, y + 8
    d.ellipse([hx, hy, hx + 34, hy + 14], fill=(90, 96, 104))
    d.rectangle([hx + 30, hy + 4, hx + 58, hy + 9], fill=(90, 96, 104))
    d.line([(hx - 6, hy - 2), (hx + 42, hy - 2)], fill=(40, 44, 52), width=3)
    d.line([(hx + 16, hy + 14), (hx + 12, hy + 22)], fill=(40, 44, 52), width=2)
    d.line([(hx + 22, hy + 14), (hx + 26, hy + 22)], fill=(40, 44, 52), width=2)


def scene_portrait(d, x, y, w, h, age, bg, accent, glasses=True):
    """Obituary panel: bust silhouette, glasses, big age number."""
    d.rectangle([x, y, x + w, y + h], fill=bg)
    # film-strip band for Caine, plain band for Buffett handled by caller bg
    d.ellipse([x + 52, y + 12, x + 122, y + 82], fill=(232, 200, 170))
    # hair: white crescent on top
    d.pieslice([x + 52, y + 12, x + 122, y + 62], 180, 360, fill=(245, 245, 245))
    d.polygon([(x + 30, y + h), (x + 44, y + 82), (x + 130, y + 82),
               (x + 144, y + h)], fill=(26, 32, 44))
    d.polygon([(x + 80, y + 82), (x + 94, y + 82), (x + 100, y + h),
               (x + 74, y + h)], fill=(255, 255, 255))
    if glasses:
        for gx in (x + 66, x + 96):
            d.ellipse([gx, y + 44, gx + 20, y + 62], outline=(30, 30, 30), width=3)
        d.line([(x + 86, y + 52), (x + 96, y + 52)], fill=(30, 30, 30), width=3)
    f = bold(40)
    d.text((x + w - 118, y + 18), age, font=f, fill=accent)
    d.text((x + w - 116, y + 62), "YEARS OLD", font=bold(10), fill=(255, 255, 255))


def scene_ebola(d, x, y, w, h):
    """Clinic cross, test tubes, virus motif, big 6,000 toll."""
    d.rectangle([x, y, x + w, y + h], fill=(206, 232, 214))
    # clinic cross sign
    d.rectangle([x + 16, y + 12, x + 64, y + 60], fill=(255, 255, 255))
    d.rectangle([x + 34, y + 20, x + 46, y + 52], fill=(200, 40, 40))
    d.rectangle([x + 24, y + 30, x + 56, y + 42], fill=(200, 40, 40))
    # test tubes
    for i, col in enumerate(((40, 140, 90), (200, 40, 40), (40, 90, 160))):
        tx = x + 92 + i * 26
        d.rectangle([tx, y + 22, tx + 18, y + 62], outline=(60, 60, 60), width=2)
        d.rectangle([tx + 2, y + 44, tx + 16, y + 60], fill=col)
    # virus: spiked circles, top-right clear of the toll number
    for vx, vy, vr in ((x + 252, y + 20, 12), (x + 284, y + 42, 9),
                       (x + 222, y + 40, 8)):
        for k in range(8):
            import math
            a = k * math.pi / 4
            d.line([(vx + int(vr * 0.9 * math.cos(a)), vy + int(vr * 0.9 * math.sin(a))),
                    (vx + int((vr + 7) * math.cos(a)), vy + int((vr + 7) * math.sin(a)))],
                   fill=(160, 40, 40), width=2)
        d.ellipse([vx - vr, vy - vr, vx + vr, vy + vr], fill=(200, 60, 60))
    f = bold(28)
    d.text((x + 168, y + 52), "6,000+", font=f, fill=(140, 20, 20))


# ------------------------------------------------------------- world map
# Own simplified continent outlines in (lon, lat); drawn equirectangular.
CONTINENTS = [
    [(-168, 66), (-150, 70), (-130, 71), (-115, 73), (-100, 73), (-90, 74),
     (-82, 70), (-76, 62), (-65, 60), (-55, 47), (-65, 44), (-70, 42),
     (-76, 35), (-81, 26), (-87, 21), (-94, 18), (-97, 16), (-104, 20),
     (-112, 26), (-120, 34), (-125, 42), (-132, 54), (-150, 60), (-162, 58)],
    [(-79, 9), (-70, 11), (-60, 8), (-51, 4), (-44, -3), (-35, -8),
     (-39, -16), (-41, -23), (-48, -28), (-54, -34), (-62, -41), (-68, -50),
     (-70, -54), (-73, -44), (-73, -32), (-71, -20), (-77, -12), (-81, -4)],
    [(-10, 36), (-9, 43), (-2, 48), (-4, 50), (2, 51), (5, 53), (8, 57),
     (10, 59), (18, 56), (21, 55), (24, 58), (28, 60), (30, 66), (32, 70),
     (40, 68), (44, 62), (40, 55), (36, 50), (30, 46), (28, 44), (23, 40),
     (19, 42), (15, 44), (8, 44), (3, 43)],
    [(-17, 15), (-16, 21), (-10, 29), (-5, 35), (3, 37), (10, 37), (19, 33),
     (25, 32), (32, 31), (35, 28), (39, 21), (43, 12), (48, 11), (51, 11),
     (48, 2), (41, -4), (40, -12), (36, -20), (32, -28), (27, -33), (19, -35),
     (16, -28), (13, -18), (12, -8), (9, -1), (9, 4), (-8, 5), (-13, 8)],
    [(42, 66), (52, 68), (62, 69), (72, 72), (85, 73), (100, 76), (115, 73),
     (130, 72), (145, 72), (158, 69), (170, 66), (178, 65), (170, 60),
     (162, 58), (158, 52), (150, 45), (142, 50), (138, 46), (132, 43),
     (127, 39), (126, 35), (122, 31), (120, 26), (114, 22), (109, 18),
     (105, 9), (101, 7), (97, 9), (94, 16), (91, 22), (88, 21), (82, 16),
     (80, 13), (77, 8), (74, 14), (71, 20), (67, 24), (62, 25), (57, 26),
     (52, 28), (48, 30), (44, 33), (42, 38)],
    [(114, -22), (114, -30), (118, -34), (126, -32), (132, -32), (137, -35),
     (142, -38), (147, -39), (150, -37), (153, -31), (153, -27), (150, -23),
     (146, -19), (142, -15), (142, -11), (137, -12), (132, -12), (128, -14),
     (124, -16), (120, -20)],
]

PINS = [
    (1, 116, 40, "BEIJING", "Kim Jong Un in Beijing"),
    (2, 30, 50, "KYIV", "Embassy damaged in drone strike"),
    (3, -17, 21, "NOUADHIBOU", "100+ dead off Mauritania"),
    (4, -96, 41, "OMAHA", "Buffett dies at 96"),
    (5, 0, 51, "LONDON", "Michael Caine dies at 93"),
    (6, 62, 15, "ARABIAN SEA", "EU boards shadow-fleet tanker"),
    (7, 25, -2, "EASTERN DRC", "Ebola deaths pass 6,000"),
]


def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SEA)
    lon0, lon1, lat0, lat1 = -180, 180, 75, -60
    def px(lon, lat):
        return (x + (lon - lon0) / (lon1 - lon0) * w,
                y + (lat0 - lat) / (lat0 - lat1) * h)
    # faint graticule
    for lon in range(-150, 181, 30):
        gx, _ = px(lon, 0)
        d.line([(gx, y), (gx, y + h)], fill=(200, 224, 232), width=1)
    for lat in (60, 30, 0, -30):
        _, gy = px(0, lat)
        d.line([(x, gy), (x + w, gy)], fill=(200, 224, 232), width=1)
    for poly in CONTINENTS:
        d.polygon([px(lon, lat) for lon, lat in poly], fill=LAND,
                  outline=LAND_EDGE)
    for n, lon, lat, _place, _txt in PINS:
        cx, cy = px(lon, lat)
        pin_disc(d, cx, cy, n, r=11)


def main():
    # ---- what is shown (honest counts) ----
    hero = HERO
    panel_ns = [3, 2, 7, 4, 5, 35]          # boat, Kyiv, tanker, Buffett, Caine, Ebola
    number_ns = [8, 10]                      # India 850, funeral 122
    ticker_ns = [14, 16, 18, 21, 23, 28, 33, 36, 38, 40]
    shown = [hero] + [by_n(n) for n in panel_ns] + [by_n(n) for n in number_ns] \
        + [by_n(n) for n in ticker_ns]
    regions = sorted({s["region"] for s in shown})
    fields = sorted({s["field"] for s in shown})
    labels = {}
    for s in shown:
        labels[s["label"]] = labels.get(s["label"], 0) + 1
    n_stories = len(shown)
    shrink_notes = []

    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    y = M

    # ---------- masthead ----------
    d.text((M, y), "THE WORLD IN ONE PICTURE  \u00b7  MAKE.FUN NEWS-IMAGE",
           font=bold(11), fill=MUTED)
    right = f"{n_stories} STORIES  \u00b7  {len(regions)} REGIONS  \u00b7  {len(fields)} FIELDS"
    d.text((W - M - measure(d, right, bold(11)), y), right, font=bold(11), fill=RED)
    y += 18
    d.text((M, y), "THURSDAY 3 DECEMBER 2026", font=bold(30), fill=NAVY)
    y += 38
    d.text((M, y), "The news of the day, verified against named sources \u2014 "
           "seven stories drawn, the day in numbers, ten more in brief.",
           font=reg(11), fill=INK)
    y += 17
    d.line([(M, y), (W - M, y)], fill=NAVY, width=2)
    y += 8

    # ---------- hero: illustrated Kim panel ----------
    hero_h = 168
    d.rounded_rectangle([M, y, W - M, y + hero_h], radius=6, fill=NAVY)
    scene_hero(d, M + 2, y + 2, 296, hero_h - 4)
    pin_disc(d, M + 18, y + 18, 1, r=12)
    tx = M + 312
    tw = W - M - tx - 14
    chip(d, W - M - 82, y + 10, hero["label"])
    hf, headline = fit_font(d, hero["headline"], bold(26), tw - 92, 18)
    d.text((tx, y + 8), headline, font=hf, fill=(255, 255, 255))
    sub_lines = wrap(d, hero["subline"], reg(13), tw, 2)
    sy = y + 44
    for ln in sub_lines:
        d.text((tx, sy), ln, font=reg(13), fill=(232, 238, 245))
        sy += 18
    meta = "BEIJING \u00b7 EAST ASIA \u00b7 DIPLOMACY \u2014 OFFICIAL \u00b7 Xinhua / CCTV / KCNA, via Reuters & CNN"
    mf, meta = fit_font(d, meta, reg(9.5), tw, 8)
    d.text((tx, sy + 4), meta, font=mf, fill=(185, 200, 220))
    note = "Summit was Tue 1 Dec. No signed deal reported. Kim due home Thu 3 Dec (Seoul intel)."
    nf, note = fit_font(d, note, ital(10), tw, 8)
    if note.endswith("\u2026"):
        shrink_notes.append("hero note TRUNCATED")
    d.text((tx, sy + 22), note, font=nf, fill=(255, 210, 90))
    # explained bignum, bottom-right of the hero text block
    big = "44 YEARS \u2014 since the last state visit by a North Korean leader"
    bf, big = fit_font(d, big, bold(11), tw, 9)
    d.text((tx, y + hero_h - 22), big, font=bf, fill=(255, 210, 90))
    y += hero_h + 8

    # ---------- illustrated panels, two rows of three ----------
    # panels: (story ledger no., map pin no., display headline, explainer, scene)
    # story no. and pin no. differ for the tanker (story 7, pin 6) and Ebola
    # (story 35, pin 7) — the badge must show the PIN, the lookup the STORY.
    panels = [
        (3, 3, "100+ DEAD OFF MAURITANIA",
         "Boat capsizes off Nouadhibou; a local official reports 224 dead.",
         scene_boat),
        (2, 2, "KYIV HIT AGAIN",
         "Drones hit central Kyiv, 2 Dec: 8 killed; German embassy damaged.",
         scene_kyiv),
        (7, 6, "EU BOARDS SHADOW-FLEET TANKER",
         "Atalanta boards sanctioned tanker Soufia 1, 1 Dec.",
         scene_tanker),
        (4, 4, "BUFFETT DIES AT 96",
         "Berkshire chairman emeritus dies peacefully, 1 Dec.",
         None),
        (5, 5, "MICHAEL CAINE DIES AT 93",
         "Oscar winner dies at home in London, 1 Dec.",
         None),
        (35, 7, "EBOLA: DRC DEATHS PASS 6,000",
         "Death toll passes 6,000; Congo's deadliest outbreak ever.",
         scene_ebola),
    ]
    col_w = (CW - 2 * 12) // 3
    card_h = 178
    for idx, (n, pn, disp_head, expl, scene_fn) in enumerate(panels):
        s = by_n(n)
        col, row = idx % 3, idx // 3
        x0 = M + col * (col_w + 12)
        cy = y + row * (card_h + 8)
        d.rounded_rectangle([x0, cy, x0 + col_w, cy + card_h], radius=5,
                            fill=CARD_BG, outline=RULE)
        sh = 86
        if scene_fn is not None:
            scene_fn(d, x0 + 1, cy + 1, col_w - 2, sh)
        else:
            bg = (52, 44, 66) if n == 4 else (16, 74, 84)
            scene_portrait(d, x0 + 1, cy + 1, col_w - 2, sh,
                           "96" if n == 4 else "93", bg,
                           (255, 210, 90) if n == 4 else (255, 255, 255))
        pin_disc(d, x0 + 16, cy + 16, pn, r=11)
        # headline
        hf, headline = fit_font(d, disp_head, bold(19), col_w - 16, 14)
        if hf.size < 17:
            shrink_notes.append(f"panel pin {pn} headline at {hf.size}pt")
        if headline.endswith("\u2026"):
            shrink_notes.append(f"panel pin {pn} headline TRUNCATED")
        d.text((x0 + 8, cy + sh + 6), headline, font=hf, fill=INK)
        # explainer, two lines
        ex_lines = wrap(d, expl, reg(12), col_w - 16, 2)
        ey = cy + sh + 30
        for ln in ex_lines:
            d.text((x0 + 8, ey), ln, font=reg(12), fill=INK)
            ey += 15
        # place / field microline + label chip
        micro = f"{s.get('place', 'EASTERN DRC').upper()}  \u00b7  {s['field'].upper()}"
        mf, micro = fit_font(d, micro, reg(8.5), col_w - 84, 7.5)
        d.text((x0 + 8, cy + card_h - 28), micro, font=mf, fill=MUTED)
        chip(d, x0 + col_w - 72, cy + card_h - 30, s["label"])
        src = s["source"]
        sf, src = fit_font(d, src, ital(8.5), col_w - 16, 7.5)
        if src.endswith("\u2026"):
            shrink_notes.append(f"panel pin {pn} source TRUNCATED")
        d.text((x0 + 8, cy + card_h - 14), src, font=sf, fill=MUTED)
    y += 2 * card_h + 8 + 8

    # ---------- numbered world map + legend ----------
    d.text((M, y), "WHERE IT HAPPENED \u2014 THE DAY ON THE MAP",
           font=bold(11), fill=NAVY)
    y += 16
    map_h = 132
    map_w = 600
    draw_map(d, M, y, map_w, map_h)
    d.rectangle([M, y, M + map_w, y + map_h], outline=RULE, width=1)
    lx = M + map_w + 14
    lw = W - M - lx
    for i, (n, _lon, _lat, place, txt) in enumerate(PINS):
        ly = y + 4 + i * 18
        pin_disc(d, lx + 11, ly + 7, n, r=10)
        line = f"{place} \u2014 {txt}"
        lf, line = fit_font(d, line, reg(11), lw - 28, 9)
        if line.endswith("\u2026"):
            shrink_notes.append(f"map legend {n} TRUNCATED")
        d.text((lx + 26, ly), line, font=lf, fill=INK)
    y += map_h + 8

    # ---------- day in numbers ----------
    nums = [("44", "YEARS SINCE THE LAST STATE VISIT"),
            ("100+", "FEARED DEAD OFF MAURITANIA"),
            ("122", "BODIES IN FUNERAL FRAUD PROBE"),
            ("850", "SEATS IN INDIA'S BIGGER HOUSE")]
    nb_h = 40
    d.rounded_rectangle([M, y, W - M, y + nb_h], radius=5, fill=NAVY)
    d.text((M + 10, y + 12), "THE DAY IN NUMBERS", font=bold(10),
           fill=(255, 210, 90))
    seg_w = (CW - 150) / len(nums)
    for i, (big, small) in enumerate(nums):
        cx = M + 150 + seg_w * i
        bf = bold(15)
        d.text((cx + (seg_w - measure(d, big, bf)) / 2, y + 4), big,
               font=bf, fill=(255, 255, 255))
        sf = reg(8)
        d.text((cx + (seg_w - measure(d, small, sf)) / 2, y + 23), small,
               font=sf, fill=(190, 205, 225))
    y += nb_h + 8

    # ---------- ten more stories, in brief ----------
    d.text((M, y), "TEN MORE STORIES \u2014 IN BRIEF", font=bold(11), fill=NAVY)
    y += 15
    tick_w = (CW - 20) // 2
    for i, n in enumerate(ticker_ns):
        s = by_n(n)
        col, row = i % 2, i // 2
        x0 = M + col * (tick_w + 20)
        yy = y + row * 13
        d.text((x0, yy), "\u2022", font=bold(11), fill=RED)
        lw = measure(d, s["label"], bold(7.5))
        avail = tick_w - 14 - lw - 6
        f, txt = fit_font(d, s["text"], reg(11), avail, 9)
        if txt.endswith("\u2026"):
            shrink_notes.append(f"ticker {n} TRUNCATED")
        if f.size < 10:
            shrink_notes.append(f"ticker {n} at {f.size}pt")
        d.text((x0 + 12, yy), txt, font=f, fill=INK)
        d.text((x0 + tick_w - lw, yy + 1), s["label"], font=bold(7.5), fill=MUTED)
    y += 5 * 13 + 6

    # ---------- date check + watch tonight ----------
    box_h = 36
    d.rounded_rectangle([M, y, W - M, y + box_h], radius=5, outline=GOLD,
                        width=2, fill=GOLD_SOFT)
    half = CW // 2
    d.text((M + 8, y + 4), "DATE CHECK \u2014 LEFT OUT ON PURPOSE",
           font=bold(9.5), fill=GOLD)
    dc = "LA quake M5.0, 28 Nov \u2014 older news  \u00b7  G20 Miami, 14\u201315 Dec \u2014 still to come"
    df, dc = fit_font(d, dc, reg(9), half - 16, 8)
    d.text((M + 8, y + 19), dc, font=df, fill=INK)
    d.line([(M + half, y + 5), (M + half, y + box_h - 5)], fill=GOLD, width=1)
    d.text((M + half + 8, y + 4), "WATCH TONIGHT", font=bold(9.5), fill=GOLD)
    wt = "Kim due home Thu 3 Dec  \u00b7  Rajya Sabha votes on India bills  \u00b7  Epstein bill II: will Trump sign?"
    wf, wt = fit_font(d, wt, reg(9), half - 16, 8)
    d.text((M + half + 8, y + 19), wt, font=wf, fill=INK)
    y += box_h + 6

    # ---------- footer ----------
    d.line([(M, y), (W - M, y)], fill=RULE, width=1)
    y += 4
    f1 = ("OFFICIAL = government, company or UN statement  \u00b7  REPORTED = wire reporting  "
          "\u00b7  CLAIM = asserted but disputed  \u00b7  SOURCES = via 3 Dec news roundups.")
    d.text((M, y), f1, font=reg(8), fill=MUTED)
    y += 11
    f2 = ("Sources: Reuters, AP, BBC, Xinhua, Berkshire Hathaway, Pentagon, "
          "EUNAVFOR, OHCHR, SAPS, USGS, OUP, IOM, WHO.  Built 3 Dec 2026 "
          "(UTC morning).")
    d.text((M, y), f2, font=reg(8), fill=MUTED)
    y += 11
    d.text((M, y), "ROUTE C2 \u00b7 VISUAL REBUILD  \u00b7  news-image-20261203  \u00b7  make.fun",
           font=bold(8), fill=MUTED)

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, optimize=True)
    print("wrote", out, img.size, os.path.getsize(out), "bytes")
    print(f"counts: {n_stories} stories, {len(regions)} regions, "
          f"{len(fields)} fields, labels {labels}")
    print("regions:", ", ".join(regions))
    print("fields:", ", ".join(fields))
    if shrink_notes:
        print("SHRINK NOTES:")
        for note in shrink_notes:
            print(" -", note)
    else:
        print("SHRINK NOTES: none")
    if y > H - 4:
        print("WARNING: content overflow, last y =", y)
    else:
        print("final y =", y, "(bottom margin", H - y, "px)")


if __name__ == "__main__":
    main()
