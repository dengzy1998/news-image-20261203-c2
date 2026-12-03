#!/usr/bin/env python3
"""Route C2 renderer for news-image-20261203 (hero-led).

Draws entry.png (1024x1024) from the story ledger in stories.py.
Layout: masthead -> hero band (story #1) -> 12 grid cards (3x4) ->
day-in-numbers strip -> 27 one-liners (3x9) -> date-check / watch box
-> footer. No wall-clock calls anywhere: the image must be byte-identical
across runs, so the footer carries a fixed build window, never a timestamp.

Run: python3 render.py   (writes entry.png next to this file)
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stories import HERO, CARDS, ONELINERS, DATE_CHECK, WATCH_TONIGHT

W, H = 1024, 1024
M = 16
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
HERO_TEXT = (232, 238, 245)
HERO_DIM = (185, 200, 220)

FDIR = "/usr/share/fonts/truetype/liberation/"


def load(name, size):
    return ImageFont.truetype(FDIR + name, int(size))


def reg(size):
    return load("LiberationSans-Regular.ttf", size)


def bold(size):
    return load("LiberationSans-Bold.ttf", size)


def ital(size):
    return load("LiberationSans-Italic.ttf", size)


def measure(draw, text, font):
    return draw.textlength(text, font=font)


def shrink(draw, text, font, width, floor):
    """Shrink the font until the text fits on one line; return (font, text).

    If the text still does not fit at the floor size, it is truncated with
    an ellipsis (callers report that as a shrink note).
    """
    path = getattr(font, "path", "")
    is_bold = "Bold" in path
    is_italic = "Italic" in path

    def mk(size):
        if is_bold and is_italic:
            return load("LiberationSans-BoldItalic.ttf", size)
        if is_bold:
            return load("LiberationSans-Bold.ttf", size)
        if is_italic:
            return load("LiberationSans-Italic.ttf", size)
        return load("LiberationSans-Regular.ttf", size)

    size = font.size
    while size > floor:
        f = mk(size)
        if measure(draw, text, f) <= width:
            return f, text
        size -= 1
    f = mk(floor)
    if measure(draw, text, f) > width:
        while text and measure(draw, text + "\u2026", f) > width:
            text = text[:-1]
        return f, text + "\u2026"
    return f, text


def wrap_to(draw, text, font, width, max_lines):
    """Greedy wrap to at most max_lines lines; shrink one step if needed."""
    words = text.split(" ")
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if measure(draw, trial, font) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines[:max_lines]


def chip(draw, x, y, label):
    """Small rounded source-label chip; returns its width."""
    colours = {"OFFICIAL": TEAL, "REPORTED": NAVY, "CLAIM": (150, 60, 20),
               "SOURCES": (110, 90, 20)}
    colour = colours.get(label, NAVY)
    f = bold(8)
    w = measure(draw, label, f) + 9
    draw.rounded_rectangle([x, y, x + w, y + 13], radius=6, fill=colour)
    draw.text((x + 4.5, y + 2), label, font=f, fill=(255, 255, 255))
    return w


def counts():
    regions = {HERO["region"]}
    fields = {HERO["field"]}
    labels = {}
    for c in CARDS:
        regions.add(c["region"])
        fields.add(c["field"])
        labels[c["label"]] = labels.get(c["label"], 0) + 1
    for o in ONELINERS:
        regions.add(o["region"])
        fields.add(o["field"])
        labels[o["label"]] = labels.get(o["label"], 0) + 1
    labels[HERO["label"]] = labels.get(HERO["label"], 0) + 1
    return len(regions), len(fields), labels


def main():
    n_regions, n_fields, labels = counts()
    n_stories = 1 + len(CARDS) + len(ONELINERS)
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    y = M
    shrink_notes = []

    # ---------- masthead ----------
    d.text((M, y), "THE WORLD IN ONE PICTURE  \u00b7  MAKE.FUN NEWS-IMAGE",
           font=bold(11), fill=MUTED)
    right = f"{n_stories} STORIES  \u00b7  {n_regions} REGIONS  \u00b7  {n_fields} FIELDS"
    d.text((W - M - measure(d, right, bold(11)), y), right,
           font=bold(11), fill=RED)
    y += 18
    d.text((M, y), "THURSDAY 3 DECEMBER 2026", font=bold(30), fill=NAVY)
    y += 38
    d.text((M, y), "The news of the day, verified against named sources \u2014 "
           "one hero story, the 12 biggest, then 27 more in one line each.",
           font=reg(11), fill=INK)
    y += 17
    d.line([(M, y), (W - M, y)], fill=NAVY, width=2)
    y += 8

    # ---------- hero band ----------
    hero_h = 138
    d.rounded_rectangle([M, y, W - M, y + hero_h], radius=6, fill=NAVY)
    hx = M + 14
    # big number block
    d.text((hx, y + 8), HERO["bignum"], font=bold(46), fill=(255, 210, 90))
    d.text((hx, y + 58), HERO["bigcap"], font=bold(12), fill=(255, 255, 255))
    d.text((hx, y + 76), HERO["bigsub"], font=reg(9), fill=HERO_DIM)
    d.line([(hx + 92, y + 12), (hx + 92, y + hero_h - 12)], fill=NAVY_SOFT, width=1)
    tx = hx + 108
    tw_hero = W - M - tx - 14
    chip(d, W - M - 82, y + 10, HERO["label"])
    hf, headline = shrink(d, HERO["headline"], bold(22), tw_hero - 90, 15)
    d.text((tx, y + 8), headline, font=hf, fill=(255, 255, 255))
    sub_lines = wrap_to(d, HERO["subline"], reg(12), tw_hero, 2)
    sy = y + 40
    for ln in sub_lines:
        d.text((tx, sy), ln, font=reg(12), fill=HERO_TEXT)
        sy += 16
    meta_lines = wrap_to(d, HERO["meta"], reg(9), tw_hero, 2)
    my = sy + 4
    for ln in meta_lines:
        d.text((tx, my), ln, font=reg(9), fill=HERO_DIM)
        my += 13
    # hero note: what is still open on this story
    note = HERO["note"]
    nf, note = shrink(d, note, ital(9.5), tw_hero, 8)
    d.text((tx, my + 4), note, font=nf, fill=(255, 210, 90))
    y += hero_h + 8

    # ---------- 12 grid cards (3 cols x 4 rows) ----------
    d.text((M, y), "THE 12 BIG STORIES \u2014 ONE LINE EACH", font=bold(11), fill=NAVY)
    y += 16
    col_w = (CW - 2 * 10) // 3
    card_h, card_gap = 88, 8
    for idx, c in enumerate(CARDS):
        col, row = idx % 3, idx // 3
        x0 = M + col * (col_w + 10)
        cy = y + row * (card_h + card_gap)
        d.rounded_rectangle([x0, cy, x0 + col_w, cy + card_h], radius=5,
                            fill=CARD_BG, outline=RULE)
        # pin number
        d.ellipse([x0 + 7, cy + 7, x0 + 25, cy + 25], fill=RED)
        num = str(c["n"])
        d.text((x0 + 16 - measure(d, num, bold(11)) / 2, cy + 10), num,
               font=bold(11), fill=(255, 255, 255))
        # label chip top-right
        chip_w = chip(d, x0 + col_w - 64, cy + 7, c["label"])
        # headline, one line, shrink to fit
        hl_x = x0 + 30
        hl_w = col_w - 30 - 70
        hf, headline = shrink(d, c["headline"], bold(12), hl_w, 9)
        if hf.size < 11:
            shrink_notes.append(f"card {c['n']} headline at {hf.size}pt")
        d.text((hl_x, cy + 8), headline, font=hf, fill=INK)
        # region / field / place microline
        micro = (f"{c['region'].upper()}  \u00b7  {c['field'].upper()}  "
                 f"\u00b7  {c['place'].upper()}")
        mf, micro = shrink(d, micro, reg(8), col_w - 14, 7)
        d.text((x0 + 7, cy + 28), micro, font=mf, fill=MUTED)
        # one-line summary
        sf, summary = shrink(d, c["summary"], reg(10.5), col_w - 14, 8)
        if sf.size < 9.5:
            shrink_notes.append(f"card {c['n']} summary at {sf.size}pt")
        if summary.endswith("\u2026"):
            shrink_notes.append(f"card {c['n']} summary TRUNCATED")
        d.text((x0 + 7, cy + 42), summary, font=sf, fill=INK)
        # source line
        src = c["source"]
        sf2, src = shrink(d, src, ital(8), col_w - 14, 7)
        d.text((x0 + 7, cy + 60), src, font=sf2, fill=MUTED)
    y += 4 * card_h + 3 * card_gap + 8

    # ---------- day in numbers ----------
    nums = [("44", "YEARS SINCE THE LAST STATE VISIT"),
            ("100+", "FEARED DEAD OFF MAURITANIA"),
            ("122", "BODIES IN FUNERAL FRAUD PROBE"),
            ("850", "SEATS IN INDIA'S BIGGER HOUSE")]
    nb_h = 46
    d.rounded_rectangle([M, y, W - M, y + nb_h], radius=5, fill=NAVY)
    d.text((M + 10, y + 4), "THE DAY IN NUMBERS", font=bold(10),
           fill=(255, 210, 90))
    seg_w = (CW - 20) / len(nums)
    for i, (big, small) in enumerate(nums):
        cx = M + 10 + seg_w * i
        bf = bold(15)
        d.text((cx + (seg_w - measure(d, big, bf)) / 2, y + 16), big,
               font=bf, fill=(255, 255, 255))
        sf = reg(8)
        d.text((cx + (seg_w - measure(d, small, sf)) / 2, y + 31), small,
               font=sf, fill=(190, 205, 225))
    y += nb_h + 8

    # ---------- 27 one-liners (3 cols x 9 rows) ----------
    d.text((M, y), "THE REST OF THE DAY \u2014 27 MORE STORIES IN ONE LINE EACH",
           font=bold(11), fill=NAVY)
    y += 16
    rows, row_h = 9, 20
    col_w2 = (CW - 2 * 10) // 3
    for ci in range(3):
        x0 = M + ci * (col_w2 + 10)
        for ri in range(rows):
            s = ONELINERS[ci * rows + ri]
            yy = y + ri * row_h
            d.text((x0, yy), str(s["n"]), font=bold(9), fill=RED)
            lw = measure(d, s["label"], bold(7))
            avail = col_w2 - 20 - lw - 6
            f, txt = shrink(d, s["text"], reg(10), avail, 8)
            if f.size < 9:
                shrink_notes.append(f"one-liner {s['n']} at {f.size}pt")
            if txt.endswith("\u2026"):
                shrink_notes.append(f"one-liner {s['n']} TRUNCATED")
            d.text((x0 + 18, yy), txt, font=f, fill=INK)
            d.text((x0 + col_w2 - lw, yy + 1), s["label"], font=bold(7),
                   fill=MUTED)
    y += rows * row_h + 6

    # ---------- date check + watch tonight ----------
    box_h = 68
    d.rounded_rectangle([M, y, W - M, y + box_h], radius=5, outline=GOLD,
                        width=2, fill=GOLD_SOFT)
    half = CW // 2
    d.text((M + 8, y + 4), "DATE CHECK \u2014 LEFT OUT ON PURPOSE",
           font=bold(10), fill=GOLD)
    dc = "  \u00b7  ".join(DATE_CHECK)
    dc_lines = wrap_to(d, dc, reg(9), half - 16, 2)
    ly = y + 19
    for ln in dc_lines:
        d.text((M + 8, ly), ln, font=reg(9), fill=INK)
        ly += 12
    d.line([(M + half, y + 6), (M + half, y + box_h - 6)], fill=GOLD, width=1)
    d.text((M + half + 8, y + 4), "WATCH TONIGHT \u2014 EVENING REFRESH",
           font=bold(10), fill=GOLD)
    wt = "  \u00b7  ".join(WATCH_TONIGHT)
    wt_lines = wrap_to(d, wt, reg(9), half - 16, 2)
    ly = y + 19
    for ln in wt_lines:
        d.text((M + half + 8, ly), ln, font=reg(9), fill=INK)
        ly += 12
    y += box_h + 6

    # ---------- footer ----------
    d.line([(M, y), (W - M, y)], fill=RULE, width=1)
    y += 4
    f1 = ("CLAIM = asserted but disputed or single-source  \u00b7  OFFICIAL = "
          "government, company or UN statement  \u00b7  REPORTED = wire reporting  "
          "\u00b7  SOURCES = via 3 Dec news roundups.")
    d.text((M, y), f1, font=reg(8), fill=MUTED)
    y += 11
    f2 = ("Sources: Reuters, AP, BBC, Xinhua, Berkshire Hathaway, Pentagon, "
          "EUNAVFOR, OHCHR, SAPS, USGS, OUP, IOM, WHO.  Built 3 Dec 2026 "
          "(UTC morning) \u2014 the day is still young; watch for the evening refresh.")
    d.text((M, y), f2, font=reg(8), fill=MUTED)
    y += 11
    d.text((M, y), "ROUTE C2 \u00b7 HERO-LED  \u00b7  news-image-20261203  \u00b7  make.fun",
           font=bold(8), fill=MUTED)

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, optimize=True)
    print("wrote", out, img.size, os.path.getsize(out), "bytes")
    print(f"counts: {n_stories} stories, {n_regions} regions, "
          f"{n_fields} fields, labels {labels}")
    if shrink_notes:
        print("SHRINK NOTES:")
        for note in shrink_notes:
            print(" -", note)
    if y > H - 4:
        print("WARNING: content overflow, last y =", y)
    else:
        print("final y =", y, "(bottom margin", H - y, "px)")


if __name__ == "__main__":
    main()
