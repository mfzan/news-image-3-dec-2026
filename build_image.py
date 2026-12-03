#!/usr/bin/env python3
"""Draw the front page of THE WORLD for Thursday 3 December 2026.

A single 1024x1024 newspaper front page: masthead, one lead story, a world
map marking each story's continent, and 36 real stories -- six per continent.
Pure Pillow, no network, no clock, no randomness: the same bytes every run.

Run:  python3 build_image.py            # writes entry.png beside this file
      python3 build_image.py --out DIR  # writes DIR/entry.png
"""

import argparse
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "fonts")

# ---------------------------------------------------------------- palette
PAPER = (246, 241, 229)      # newsprint cream
INK = (20, 20, 20)           # near-black type
RED = (163, 18, 18)          # banner red
NAVY = (28, 47, 74)          # column header bars
LAND = (216, 205, 180)       # map land fill
LAND_LINE = (90, 80, 60)     # map outlines
GRID = (221, 213, 192)       # map graticule
RULE = (120, 110, 90)        # thin rules
MUTED = (90, 84, 70)         # small grey-brown type

W, H = 1024, 1024

# ---------------------------------------------------------------- the news
# 36 stories, six per continent, all reported on 2-3 December 2026.
LEAD = {
    "kicker": "THE DAY'S LEAD  ·  AFRICA",
    "headline": "220 DEAD OFF MAURITANIA",
    "deck": "Migrant boat capsizes in the Atlantic — the day's deadliest story",
    "also": "KYIV HIT AS 24 KILLED  ·  KIM IN BEIJING  ·  ESTONIA SHUTS RUSSIA BORDER",
}

COLUMNS = [
    ("AFRICA", [
        "220+ migrants die as boat capsizes off Mauritania",
        "122 bodies found in Cape Town funeral parlour probe",
        "Kenya stadium stampede kills seven in Nairobi",
        "Thousands flee to Burundi as rebels advance in Congo",
        "Uganda music legend Jose Chameleone dies aged 47",
        "Ghana to change new banknote over wrong sister",
    ]),
    ("ASIA", [
        "Kim in Beijing: China, N. Korea pledge closer ties",
        "China tested new space-based weapon, Pentagon says",
        "India's parliament clears bills to expand Lok Sabha",
        "Gukesh draws Game 7, trails in World Chess title fight",
        "Man charged after pushing woman onto Tokyo train tracks",
        "Duterte team calls death-squad claims 'folklore'",
    ]),
    ("EUROPE", [
        "Russian strikes kill 24 in Ukraine; German embassy hit",
        "Estonia closes border with Russia indefinitely",
        "EU force boards suspected Russian 'shadow fleet' ship",
        "UK to sanction 'Russia's answer to Starlink'",
        "Spain's vote-winner vows to govern, not cling to power",
        "NATO: Russia struggling on front lines, hitting cities",
    ]),
    ("N. AMERICA", [
        "Epstein files bill heads to Trump's desk after Senate vote",
        "US Supreme Court divided over assault-rifle bans",
        "Storm threatens southern California with floods",
        "El Salvador opens mass trial of 560+ alleged gang members",
        "Haiti forces raid notorious gang stronghold",
        "US air system 'is failing', transport chief warns Senate",
    ]),
    ("S. AMERICA", [
        "Paraguay ex-first lady charged in Ueno bank collapse",
        "Chile judge frees French athletes over geoglyph photos",
        "Brazil GDP fell 0.4% in Q3 as stocks drop",
        "Mercosur summit opens in Montevideo; chair to Argentina",
        "Magnitude 5.3 quake near Panama–Colombia border",
        "Neymar passes 500 career goals",
    ]),
    ("OCEANIA", [
        "Labor 'on notice' after Victorian vote, Chalmers warns",
        "Heatwave to push all Australian states to 40°C",
        "Australia's GDP grows 0.3% in Q3 as wages slow",
        "Bunnings to roll out facial recognition in stores",
        "Australia imposes $1,500 fee on onshore visa bids",
        "Air New Zealand stays in the red despite bookings",
    ]),
]

# Simplified continent silhouettes, drawn straight in map-box pixels.
# (label centre x, y, label size) per shape.
MAP = [
    ("N. AMERICA", 172, 284, 15, [
        (70, 262), (150, 256), (232, 260), (292, 272), (300, 290),
        (272, 300), (252, 318), (238, 332), (222, 324), (202, 306),
        (172, 300), (140, 306), (110, 300), (80, 286), (62, 272),
    ]),
    ("S. AMERICA", 284, 366, 13, [
        (250, 330), (295, 328), (315, 340), (318, 362),
        (300, 390), (278, 396), (260, 372), (248, 348),
    ]),
    ("EUROPE", 512, 272, 13, [
        (478, 262), (520, 256), (548, 262), (552, 278),
        (535, 292), (505, 292), (488, 282), (472, 272),
    ]),
    ("AFRICA", 530, 334, 14, [
        (480, 296), (540, 292), (575, 300), (585, 318),
        (570, 345), (545, 372), (520, 378), (505, 355),
        (490, 330), (478, 312),
    ]),
    ("ASIA", 722, 284, 15, [
        (555, 258), (650, 252), (760, 254), (860, 262), (885, 280),
        (860, 305), (800, 318), (720, 322), (640, 318), (585, 300),
        (560, 278),
    ]),
    ("OCEANIA", 862, 362, 12, [
        (820, 352), (880, 348), (905, 358), (900, 378),
        (860, 386), (830, 378), (818, 364),
    ]),
]

MAP_BOX = (36, 272, 988, 402)   # left, top, right, bottom
# The continent polygons above were sketched in an older map box
# (top 252, height 146); scale them into the current box.
MAP_OLD_TOP, MAP_OLD_H = 252, 146


def map_y(y):
    return MAP_BOX[1] + (y - MAP_OLD_TOP) * (MAP_BOX[3] - MAP_BOX[1]) // MAP_OLD_H


# ---------------------------------------------------------------- helpers
def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), size)


def text_w(draw, s, f):
    return draw.textlength(s, font=f)


def centre(draw, cx, y, s, f, fill=INK):
    draw.text((cx - text_w(draw, s, f) / 2, y), s, font=f, fill=fill)


def halo_centre(draw, cx, y, s, f, fill=INK):
    """Centred text with a paper halo, so it stays readable on a shape edge."""
    x = cx - text_w(draw, s, f) / 2
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, -1), (-1, 1), (1, 1)):
        draw.text((x + dx, y + dy), s, font=f, fill=PAPER)
    draw.text((x, y), s, font=f, fill=fill)


def wrap(draw, s, f, width):
    """Greedy word wrap; returns lines that fit `width` pixels."""
    words = s.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if text_w(draw, trial, f) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def rule(draw, x0, x1, y, fill=RULE, width=1):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


# ---------------------------------------------------------------- drawing
def draw_masthead(d):
    serif = font("DejaVuSerif-Bold.ttf", 86)
    centre(d, W // 2, 6, "THE WORLD", serif)
    rule(d, 24, W - 24, 98, fill=INK, width=2)
    rule(d, 24, W - 24, 102, fill=INK, width=1)
    small = font("DejaVuSans-Bold.ttf", 15)
    d.text((24, 110), "THURSDAY 3 DECEMBER 2026", font=small, fill=INK)
    right = "36 STORIES  ·  6 CONTINENTS"
    d.text((W - 24 - text_w(d, right, small), 110),
           right, font=small, fill=INK)
    centre(d, W // 2, 110, "ONE FRONT PAGE", small, fill=RED)


def draw_banner(d):
    kick = font("DejaVuSans-Bold.ttf", 15)
    centre(d, W // 2, 132, LEAD["kicker"], kick, fill=RED)
    head = font("DejaVuSans-Bold.ttf", 54)
    centre(d, W // 2, 150, LEAD["headline"], head)
    deck = font("DejaVuSans.ttf", 19)
    centre(d, W // 2, 206, LEAD["deck"], deck)
    also = font("DejaVuSans-Bold.ttf", 15)
    centre(d, W // 2, 228, LEAD["also"], also, fill=MUTED)


def draw_map(d):
    x0, y0, x1, y1 = MAP_BOX
    label = font("DejaVuSans-Bold.ttf", 13)
    centre(d, W // 2, y0 - 22, "THE WORLD AT A GLANCE — EVERY STORY MARKED BY CONTINENT",
           label, fill=MUTED)
    rule(d, x0, x1, y0 - 4, fill=RULE, width=1)
    # graticule
    for gx in range(x0 + 119, x1, 119):
        d.line([(gx, y0), (gx, y1)], fill=GRID, width=1)
    for gy in (y0 + 48, y0 + 96):
        d.line([(x0, gy), (x1, gy)], fill=GRID, width=1)
    # land (polygons sketched in the old box: scale their y into this one)
    for name, cx, cy, size, pts in MAP:
        scaled = [(x, map_y(y)) for x, y in pts]
        d.polygon(scaled, fill=LAND, outline=LAND_LINE, width=2)
    # New Zealand dots, east of Australia
    d.ellipse([934, map_y(366), 940, map_y(372)], fill=LAND, outline=LAND_LINE, width=1)
    d.ellipse([940, map_y(374), 946, map_y(380)], fill=LAND, outline=LAND_LINE, width=1)
    # labels + story counts (haloed: several sit on a shape's edge)
    for name, cx, cy, size, _pts in MAP:
        cy = map_y(cy)
        f = font("DejaVuSans-Bold.ttf", size)
        halo_centre(d, cx, cy - size // 2, name, f)
        small = font("DejaVuSans-Bold.ttf", 11)
        halo_centre(d, cx, cy + size // 2 + 2, "6 STORIES", small, fill=RED)
    rule(d, x0, x1, y1 + 6, fill=RULE, width=1)


def draw_columns(d):
    top = 418
    margin = 24
    gutter = 10
    cols = len(COLUMNS)
    col_w = (W - 2 * margin - (cols - 1) * gutter) // cols
    head_f = font("DejaVuSans-Bold.ttf", 14)
    body_f = font("DejaVuSans-Bold.ttf", 13)
    num_f = font("DejaVuSans-Bold.ttf", 13)
    line_h = 17
    slot_h = 88

    for i, (name, stories) in enumerate(COLUMNS):
        x = margin + i * (col_w + gutter)
        # header bar
        d.rectangle([x, top, x + col_w, top + 26], fill=NAVY)
        centre(d, x + col_w // 2, top + 5, name, head_f, fill=(255, 255, 255))
        # stories
        y = top + 36
        for n, story in enumerate(stories, 1):
            d.text((x, y), "%d." % n, font=num_f, fill=RED)
            lines = wrap(d, story, body_f, col_w - 22)
            ly = y
            for ln in lines:
                d.text((x + 22, ly), ln, font=body_f, fill=INK)
                ly += line_h
            y += slot_h
        if i < cols - 1:
            d.line([(x + col_w + gutter // 2, top),
                    (x + col_w + gutter // 2, y - 8)], fill=RULE, width=1)


def draw_footer(d):
    rule(d, 24, W - 24, 992, fill=INK, width=2)
    small = font("DejaVuSans.ttf", 13)
    centre(d, W // 2, 1000,
           "All 36 stories reported on Thursday 3 December 2026  ·  Sources: BBC, Reuters, AP, AFP, ABC, RNZ",
           small, fill=MUTED)


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    draw_masthead(d)
    draw_banner(d)
    draw_map(d)
    draw_columns(d)
    draw_footer(d)
    return img


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default=None,
                    help="directory to write entry.png into (default: this folder)")
    args = ap.parse_args(argv)
    out_dir = args.out or HERE
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    img = build()
    img.save(path, format="PNG", optimize=True)
    os.chmod(path, 0o644)
    size = os.path.getsize(path)
    print("wrote %s (%dx%d, %d bytes)" % (path, W, H, size))
    if size > 1048576:
        print("WARNING: over the 1 MiB gate", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
