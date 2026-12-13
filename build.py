#!/usr/bin/env python3
"""Build the Meme Critter Mart static site.

Reads data/products.csv, draws an original SVG mock-up for every product
(garment + critter + slogan), and writes site/index.html with the catalog
baked in. Edit the CSV, run `python3 build.py`, and the site updates.

All critters below are original doodles made for this shop.
"""
import csv
import html
import json
import os
import re
from pathlib import Path

ROOT = Path(__file__).parent
SITE = ROOT / "site"
ART = SITE / "assets" / "art"
INK = "#1f1235"
# Eyes and mouths: looks the same as INK, but stays dark when a design swaps its ink (e.g. cream on black).
PUPIL = "#1f1236"

# Checkout settings (shared by the page and the checkout worker).
PROMO_CODE, PROMO_PERCENT = "CRITTER10", 10
FREE_SHIP_CENTS, SHIP_COST_CENTS = 6000, 599

# Sizes offered per product type. Sticker sizes match Printify's square kiss-cut stickers.
SIZES = {"default": ["S", "M", "L", "XL", "2XL"], "sticker": ["3 in", "4 in"],
         # Phone models, named as in Printify's tough-case catalog (keep in sync with tools/printify_setup.py).
         "phonecase": ["iPhone 16 Pro Max", "iPhone 16 Pro", "iPhone 16", "iPhone 15 Pro", "iPhone 15"]}

# ---------------------------------------------------------------- critters
# Each critter is drawn in a box from -50..50 on both axes.

CRITTERS = {
    "blorbo": {
        "name": "Blorbo",
        "svg": f"""
<ellipse cx="0" cy="8" rx="46" ry="38" fill="#c084fc" stroke="{INK}" stroke-width="4"/>
<ellipse cx="-14" cy="20" rx="20" ry="10" fill="#dcb8fd"/>
<path d="M-24 2 q8 7 16 0 M8 2 q8 7 16 0" fill="none" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>
<ellipse cx="-28" cy="14" rx="6" ry="4" fill="#f472b6"/><ellipse cx="28" cy="14" rx="6" ry="4" fill="#f472b6"/>
<path d="M-6 20 q6 5 12 0" fill="none" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>
<text x="30" y="-30" font-family="Arial Black,Arial" font-weight="900" font-size="18" fill="{INK}">z</text>
<text x="40" y="-42" font-family="Arial Black,Arial" font-weight="900" font-size="13" fill="{INK}">z</text>""",
    },
    "toast": {
        "name": "Sparky Toast",
        "svg": f"""
<path d="M-34 46 V-10 q-12 -4 -12 -18 q0 -22 46 -22 q46 0 46 22 q0 14 -12 18 V46 Z" fill="#b45309" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>
<path d="M-26 40 V-14 q-10 -2 -10 -12 q0 -16 36 -16 q36 0 36 16 q0 10 -10 12 V40 Z" fill="#fcd34d"/>
<circle cx="-12" cy="2" r="9" fill="#fff" stroke="{INK}" stroke-width="3"/><circle cx="12" cy="2" r="9" fill="#fff" stroke="{INK}" stroke-width="3"/>
<circle cx="-12" cy="2" r="3" fill="{PUPIL}"/><circle cx="12" cy="2" r="3" fill="{PUPIL}"/>
<circle cx="-22" cy="18" r="6" fill="#ef4444"/><circle cx="22" cy="18" r="6" fill="#ef4444"/>
<ellipse cx="0" cy="22" rx="7" ry="9" fill="{PUPIL}"/>
<path d="M40 -40 l-10 18 h10 l-12 22" fill="none" stroke="#facc15" stroke-width="5" stroke-linejoin="round"/>
<path d="M-44 -30 l-6 10 h6 l-7 12" fill="none" stroke="#facc15" stroke-width="4" stroke-linejoin="round"/>""",
    },
    "duck": {
        "name": "Derp Duck",
        "svg": f"""
<circle cx="0" cy="6" r="40" fill="#fde047" stroke="{INK}" stroke-width="4"/>
<path d="M-6 -34 q4 -14 12 -2 q2 -12 10 0" fill="none" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>
<circle cx="-15" cy="-2" r="11" fill="#fff" stroke="{INK}" stroke-width="3"/><circle cx="15" cy="-2" r="11" fill="#fff" stroke="{INK}" stroke-width="3"/>
<circle cx="-20" cy="-5" r="3.5" fill="{PUPIL}"/><circle cx="19" cy="2" r="3.5" fill="{PUPIL}"/>
<ellipse cx="0" cy="22" rx="22" ry="9" fill="#fb923c" stroke="{INK}" stroke-width="3"/>
<path d="M-20 22 h40" stroke="{INK}" stroke-width="2"/>
<text x="34" y="-26" font-family="Arial Black,Arial" font-weight="900" font-size="22" fill="#ec4899">?</text>
<text x="-48" y="-22" font-family="Arial Black,Arial" font-weight="900" font-size="16" fill="#3b82f6">?</text>""",
    },
    "rock": {
        "name": "Grumpus",
        "svg": f"""
<path d="M-44 40 L-48 4 L-30 -30 L2 -42 L34 -28 L48 6 L40 40 Z" fill="#a8a29e" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>
<path d="M-30 -14 l8 -4 M24 -18 l6 6 M-36 24 l10 4" stroke="#78716c" stroke-width="3" stroke-linecap="round"/>
<path d="M-24 -6 l16 6 M24 -6 l-16 6" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>
<circle cx="-14" cy="6" r="4" fill="{PUPIL}"/><circle cx="14" cy="6" r="4" fill="{PUPIL}"/>
<path d="M-14 28 q14 -12 28 0" fill="none" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>
<path d="M30 -44 q8 -8 16 0 q-8 8 -16 0" fill="#60a5fa"/>""",
    },
    "fish": {
        "name": "Floppy Fish",
        "svg": f"""
<path d="M24 0 L50 -24 L46 0 L50 24 Z" fill="#f97316" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>
<ellipse cx="-6" cy="0" rx="36" ry="26" fill="#fb923c" stroke="{INK}" stroke-width="4"/>
<path d="M-14 -24 q10 -18 26 -4" fill="#fdba74" stroke="{INK}" stroke-width="3"/>
<circle cx="-22" cy="-6" r="11" fill="#fff" stroke="{INK}" stroke-width="3"/><circle cx="-24" cy="-4" r="4" fill="{PUPIL}"/>
<path d="M-40 10 q4 6 10 2" fill="none" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>
<path d="M-4 4 q6 6 0 12 M8 4 q6 6 0 12" fill="none" stroke="#fde68a" stroke-width="3"/>
<path d="M-46 -34 q4 6 0 10 M-36 -42 q4 6 0 10 M40 34 q-6 4 -10 0" fill="none" stroke="#38bdf8" stroke-width="3" stroke-linecap="round"/>""",
    },
    "ghost": {
        "name": "Ghosty",
        "svg": f"""
<path d="M-36 44 V-6 q0 -40 36 -40 q36 0 36 40 V44 l-12 -10 l-12 10 l-12 -10 l-12 10 l-12 -10 Z" fill="#fff" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>
<ellipse cx="-13" cy="-6" rx="6" ry="9" fill="{PUPIL}"/><ellipse cx="13" cy="-6" rx="6" ry="9" fill="{PUPIL}"/>
<circle cx="-11" cy="-9" r="2" fill="#fff"/><circle cx="15" cy="-9" r="2" fill="#fff"/>
<ellipse cx="-24" cy="8" rx="6" ry="4" fill="#f9a8d4"/><ellipse cx="24" cy="8" rx="6" ry="4" fill="#f9a8d4"/>
<path d="M-8 12 q8 8 16 0" fill="{INK}"/><path d="M-3 16 q3 8 6 0" fill="#f472b6"/>""",
    },
    # Roasty: the smug flame mascot of the Roast Daily videos (original design).
    "flame": {
        "name": "Roasty",
        "svg": f"""
<path id="fl" d="M0 46 C-28 46 -44 30 -42 8 C-41 -2 -38 -9 -33 -14 C-31 -6 -27 -2 -22 0 C-28 -20 -20 -38 -4 -50 C-2 -36 5 -26 12 -18 C16 -25 21 -31 27 -37 C39 -20 44 -2 42 14 C40 34 26 46 0 46 Z" fill="#f05a1c" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>
<path d="M0 44 C-20 44 -33 32 -32 14 C-31 6 -28 0 -24 -4 C-21 2 -18 5 -14 6 C-18 -10 -12 -24 -2 -34 C0 -22 6 -14 12 -8 C15 -13 18 -18 22 -22 C31 -8 34 4 32 16 C30 34 18 44 0 44 Z" fill="#fb923c"/>
<path d="M0 42 C-14 42 -24 34 -23 20 C-22 10 -18 4 -12 -2 C-10 6 -6 10 -2 10 C-4 0 -2 -8 4 -14 C8 -4 14 2 18 6 C22 12 24 18 22 26 C20 36 12 42 0 42 Z" fill="#fcd34d"/>
<path d="M-25 -10 L-5 -9 M5 -14 L25 -18" stroke="{INK}" stroke-width="4.5" stroke-linecap="round"/>
<circle cx="-14" cy="4" r="9" fill="#fff" stroke="{INK}" stroke-width="3"/><circle cx="14" cy="4" r="9" fill="#fff" stroke="{INK}" stroke-width="3"/>
<circle cx="-10" cy="7" r="4" fill="{PUPIL}"/><circle cx="18" cy="7" r="4" fill="{PUPIL}"/>
<path d="M-23 3 a9 9 0 0 1 18 0 Z M5 3 a9 9 0 0 1 18 0 Z" fill="#fb923c" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>
<path d="M-11 24 q11 6 21 -1" fill="none" stroke="{INK}" stroke-width="3.5" stroke-linecap="round"/><circle cx="11" cy="22.5" r="2.6" fill="{INK}"/>""",
    },
}

# ---------------------------------------------------------------- garments
# Garments are drawn in a 300x300 box. `print` = (x, y, scale) of the chest/leg print.

GARMENTS = {
    "tee": {
        "label": "T-Shirt",
        "shape": "M95 42 L122 30 Q150 52 178 30 L205 42 L262 84 L236 122 L212 106 L212 272 L88 272 L88 106 L64 122 L38 84 Z",
        "extra": f'<path d="M122 30 Q150 52 178 30" fill="none" stroke="{INK}" stroke-width="5" opacity=".35"/>',
    },
    "hoodie": {
        "label": "Hoodie",
        "shape": "M104 50 Q100 14 150 12 Q200 14 196 50 L214 56 L262 108 L250 262 L222 262 L214 136 L214 274 L86 274 L86 136 L78 262 L50 262 L38 108 L86 56 Z",
        "extra": f'<path d="M118 52 Q150 80 182 52" fill="none" stroke="{INK}" stroke-width="5" opacity=".35"/>'
                 f'<path d="M136 64 v34 M164 64 v34" stroke="{INK}" stroke-width="3" opacity=".45"/>'
                 f'<path d="M108 222 H192 L182 262 H118 Z" fill="none" stroke="{INK}" stroke-width="4" opacity=".35"/>',
    },
    "sweatpants": {
        "label": "Sweatpants",
        "shape": "M84 26 H216 L230 268 H166 L150 112 L134 268 H70 Z",
        "extra": f'<path d="M84 26 H216 V48 H84 Z" fill="#000" opacity=".12"/>'
                 f'<path d="M144 48 q6 22 0 30 M156 48 q-6 22 0 30" fill="none" stroke="#fff" stroke-width="3"/>'
                 f'<path d="M72 246 H132 M168 246 H228" stroke="{INK}" stroke-width="4" opacity=".35"/>',
    },
    "sticker": {
        "label": "Sticker",  # no garment: the mock-up is the sticker itself (see product_svg)
        "shape": "", "extra": "",
    },
    "phonecase": {"label": "Phone Case", "shape": "", "extra": ""},  # drawn in phonecase_svg
    "shorts": {
        "label": "Shorts",
        "shape": "M70 50 H230 L250 200 H166 L150 120 L134 200 H50 Z",
        "extra": f'<path d="M70 50 H230 V72 H70 Z" fill="#000" opacity=".12"/>'
                 f'<path d="M144 72 q6 18 0 26 M156 72 q-6 18 0 26" fill="none" stroke="#fff" stroke-width="3"/>',
    },
}


def critter_svg(key, size=120):
    """Stand-alone critter icon (used by the hero, mini game, favicon)."""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-55 -55 110 110" width="{size}" height="{size}">'
            f'{CRITTERS[key]["svg"]}</svg>')


# ---------------------------------------------------------------- print designs
# Print-friendly rules (Printful / Printify / Threadless DTG guides):
# one bold graphic, few solid colors, no gradients or transparency,
# lines thicker than ~2pt and text no smaller than ~0.25in at print size.

FONT = 'font-family="Arial Black,Arial" font-weight="900"'


def fit(text, width, cap):
    """Font size so `text` in Arial Black (~0.72em per glyph) fits `width`."""
    return round(min(cap, width / (0.8 * max(len(text), 1))), 1)


def split_lines(text, max_one_line=11):
    """Break a long slogan into two balanced lines."""
    words = text.split()
    if len(text) <= max_one_line or len(words) < 2:
        return [text]
    best = min(range(1, len(words)), key=lambda i: abs(len(" ".join(words[:i])) - len(" ".join(words[i:]))))
    return [" ".join(words[:best]), " ".join(words[best:])]


def chest_design(p):
    """Center-chest artwork in a 200 x 230 box: slogan, big critter, slogan."""
    lines = [html.escape(l) for l in split_lines(p["slogan"])]
    top, bottom = (lines[0], lines[1]) if len(lines) == 2 else ("", lines[0])
    size = min(fit(top, 190, 34) if top else 34, fit(bottom, 190, 34))
    out = []
    if top:
        out.append(f'<text x="100" y="34" text-anchor="middle" {FONT} font-size="{size}" fill="{INK}">{top}</text>')
    cy = 128 if top else 100
    out.append(f'<g transform="translate(100 {cy}) scale(1.45)">{CRITTERS[p["critterKey"]]["svg"]}</g>')
    out.append(f'<text x="100" y="{cy + 98}" text-anchor="middle" {FONT} font-size="{size}" fill="{INK}">{bottom}</text>')
    return "\n".join(out), (200, 230 if top else 210)


def leg_design(p, vertical):
    """Thigh artwork in a 100 x 220 box: critter with the slogan running down the leg."""
    slogan = html.escape(p["slogan"])
    crit = f'<g transform="translate(50 50) scale(0.9)">{CRITTERS[p["critterKey"]]["svg"]}</g>'
    if vertical:
        size = fit(p["slogan"], 190, 40)
        txt = (f'<text transform="translate({50 - size * 0.36:.1f} 205) rotate(90)" text-anchor="middle" {FONT} '
               f'font-size="{size}" fill="{INK}">{slogan}</text>')
        return crit + txt, (100, 310)
    lines = [html.escape(l) for l in split_lines(p["slogan"], 6)]
    size = fit(max(lines, key=len), 96, 24)
    txt = "".join(f'<text x="50" y="{118 + i * size * 1.1:.1f}" text-anchor="middle" {FONT} font-size="{size}" fill="{INK}">{l}</text>'
                  for i, l in enumerate(lines))
    return crit + txt, (100, 150)


def badge_design(p):
    """Left-chest embroidery: just the critter, in a 120 x 105 box (4 x 3.5 in)."""
    return f'<g transform="translate(60 52.5) scale(0.95)">{CRITTERS[p["critterKey"]]["svg"]}</g>', (120, 105)


def back_design(p):
    """Big back print: chunky slogan plus a small drop line, in a 200 x 150 box."""
    lines = [html.escape(l) for l in split_lines(p["slogan"])]
    size = min(fit(l, 196, 60) for l in lines)
    out = [f'<text x="100" y="{size * 0.86 + i * size * 1.02:.1f}" text-anchor="middle" {FONT} font-size="{size}" fill="{INK}">{l}</text>'
           for i, l in enumerate(lines)]
    y = size * 0.86 + (len(lines) - 1) * size * 1.02
    if p.get("backNote"):
        out.append(f'<text x="100" y="{y + 26:.1f}" text-anchor="middle" {FONT} font-size="11" letter-spacing="2" fill="{INK}">'
                   f'{html.escape(p["backNote"])}</text>')
        y += 26
    return "\n".join(out), (200, round(y + 6))


def sleeve_design(text):
    """Embroidered sleeve line running down the arm, in a 105 x 180 box (3.5 x 6 in)."""
    size = fit(text, 170, 30)
    return (f'<text transform="translate({52.5 - size * 0.36:.1f} 90) rotate(90)" text-anchor="middle" {FONT} '
            f'font-size="{size}" letter-spacing="1" fill="{INK}">{html.escape(text)}</text>'), (105, 180)


def wrist_design(text):
    """Embroidered cuff tag, in a 60 x 90 box (2 x 3 in): short stacked words, each at
    least 0.25 in tall (Printify's minimum for stitched lettering), e.g. DROP / 01 / JAN / 2027."""
    words = [html.escape(w) for w in text.replace("·", " ").split()]
    size = min(min(fit(w, 54, 20) for w in words), 84 / (len(words) * 1.15))
    top = 45 - (len(words) - 1) * size * 0.575 + size * 0.36
    return "".join(f'<text x="30" y="{top + i * size * 1.15:.1f}" text-anchor="middle" {FONT} font-size="{size:.1f}" '
                   f'fill="{INK}">{w}</text>' for i, w in enumerate(words)), (60, 90)


# Printify's embroidery threads (help.printify.com: 15 colors, max 6 per design).
# Every color in an embroidered file is swapped for a real thread so the
# stitch-out (and Printify's preview) keeps the intended colors instead of
# guessing, and light highlight tints merge into the main color.
THREADS = {
    "#1f1235": "#333366", "#1f1236": "#000000",  # ink -> Navy, pupils -> Black
    "#f3ead8": "#ffffff", "#fff": "#ffffff", "#ffffff": "#ffffff",  # cream ink / eyes -> White
    "#c084fc": "#6b5294", "#dcb8fd": "#6b5294", "#a5b4fc": "#6b5294",  # Blorbo -> Purple
    "#f472b6": "#cc3366", "#ec4899": "#cc3366", "#f9a8d4": "#cc3366",  # pinks -> Flamingo
    "#fde047": "#ffcc00", "#facc15": "#ffcc00", "#fcd34d": "#ffcc00", "#fde68a": "#ffcc00",  # -> Gold
    "#fb923c": "#e25c27", "#f97316": "#e25c27", "#fdba74": "#e25c27",  # -> Orange
    "#b45309": "#a67843",  # crust -> Old Gold
    "#ef4444": "#cc3333", "#f05a1c": "#cc3333",  # -> Red (incl. Roasty's outer flame)
    "#a8a29e": "#96a1a8", "#78716c": "#96a1a8",  # rock -> Grey
    "#3b82f6": "#3399ff", "#60a5fa": "#3399ff", "#38bdf8": "#3399ff",  # blues -> Aqua
}


def threads(art):
    """Embroidery version of the artwork: only Printify thread colors."""
    return re.sub(r'#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b(?![0-9a-fA-F])',
                  lambda m: THREADS.get(m.group(0).lower(), m.group(0)), art)


def recolor(art, p):
    """Swap the outline/text ink, e.g. cream thread and print on a black garment."""
    return art.replace(INK, p["ink"]) if p.get("ink") else art


def sticker_design(p):
    """Sticker: the chest artwork on a solid rounded backing (no see-through areas), 220 x 250 box."""
    art, (w, h) = chest_design(p)
    # Dark stickers (an `ink` color set): navy backing, and the ink swap turns outlines and text cream.
    back = "#1f1237" if p.get("ink") else "#fff8ee"
    return (f'<rect x="4" y="4" width="{w + 12}" height="{h + 12}" rx="26" fill="{back}" stroke="{INK}" stroke-width="5"/>'
            f'<g transform="translate(10 12)">{art}</g>'), (w + 20, h + 22)


def case_design(p):
    """Full-bleed phone case art, 460 x 740: the 360-wide middle is the case's back, the
    extra 50 on each side wraps round the edges (Printify tough cases: 1152 x 1853 area).
    The top-left is kept calm for the camera cutout.

    style "burst": big critter on sunburst rays with the slogan above and below.
    style "pattern": stripes, sparkles and mini critters, a big critter with a speech
    bubble (back_note) and the slogan on a banner.
    """
    import math
    import random
    crit = CRITTERS[p["critterKey"]]["svg"]
    lines = [html.escape(l) for l in split_lines(p["slogan"])]
    if p.get("style") == "pattern":
        rnd = random.Random(4)
        out = ['<rect x="-50" width="460" height="740" fill="#fff1e6"/>']
        out += [f'<rect x="{x}" y="-200" width="26" height="1200" fill="#ffe2cc" transform="rotate(30 180 370)"/>'
                for x in range(-450, 850, 64)]
        for _ in range(26):
            x, y, k = rnd.randint(10, 350), rnd.randint(200, 730), rnd.uniform(.5, 1.1)
            if 330 < y < 560 and 40 < x < 320:
                continue
            out.append(f'<path transform="translate({x} {y}) scale({k:.2f})" d="M0 -10 L3 -3 L10 0 L3 3 L0 10 L-3 3 L-10 0 L-3 -3 Z" '
                       f'fill="#f59e0b" stroke="{INK}" stroke-width="2"/>')
        out += [f'<g transform="translate({x} {y}) scale(.42) rotate({r})">{crit}</g>'
                for x, y, r in [(255, 70, 10), (320, 170, -8), (40, 690, -10), (320, 690, 8), (40, 250, -12)]]
        out.append(f'<g transform="translate(180 390) scale(2.3)">{crit}</g>')
        if p.get("backNote"):
            out.append(f'<g transform="translate(250 245) rotate(8)"><path d="M-46 -26 H46 Q56 -26 56 -16 V12 Q56 22 46 22 H-6 L-22 40 '
                       f'L-18 22 H-46 Q-56 22 -56 12 V-16 Q-56 -26 -46 -26 Z" fill="#fff" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
                       f'<text x="0" y="8" text-anchor="middle" {FONT} font-size="24" fill="{INK}">{html.escape(p["backNote"])}</text></g>')
        top, bottom = (lines[0], lines[1]) if len(lines) == 2 else ("", lines[0])
        out.append(f'<g transform="rotate(-5 180 570)"><rect x="22" y="505" width="316" height="132" rx="22" fill="#f05a1c" stroke="{INK}" stroke-width="7"/>'
                   + (f'<text x="180" y="556" text-anchor="middle" {FONT} font-size="34" fill="#fcd34d" stroke="{INK}" stroke-width="7" paint-order="stroke">{top}</text>' if top else "")
                   + f'<text x="180" y="{612 if top else 588}" text-anchor="middle" {FONT} font-size="{fit(bottom, 290, 42)}" fill="#fff8ee" stroke="{INK}" '
                   f'stroke-width="8" paint-order="stroke">{bottom}</text></g>')
        return f'<g transform="translate(50 0)">{"".join(out)}</g>', (460, 740)
    rays = "".join(f'<path d="M0 0 L{900 * math.cos(math.radians(a)):.0f} {900 * math.sin(math.radians(a)):.0f} '
                   f'L{900 * math.cos(math.radians(a + 9)):.0f} {900 * math.sin(math.radians(a + 9)):.0f} Z" fill="#b91c1c" opacity=".55"/>'
                   for a in range(0, 360, 18))
    top, bottom = (lines[0], lines[1]) if len(lines) == 2 else ("", lines[0])
    size = min(fit(top, 320, 56) if top else 56, fit(bottom, 320, 56))
    text = lambda t, y: (f'<text x="180" y="{y}" text-anchor="middle" {FONT} font-size="{size}" fill="#fcd34d" stroke="{INK}" '
                         f'stroke-width="10" paint-order="stroke">{t}</text>')
    return ('<g transform="translate(50 0)">'
            f'<rect x="-50" width="460" height="740" fill="#ea580c"/><g transform="translate(180 430)">{rays}</g>'
            f'<g transform="translate(180 440) scale(2.6)">{crit}</g>'
            + (text(top, 262) if top else "") + text(bottom, 660) + '</g>'), (460, 740)


def design(p):
    if p["type"] == "phonecase":
        return case_design(p)
    if p["type"] == "sticker":
        return sticker_design(p)
    if p.get("back") or p.get("sleeves"):
        return badge_design(p)
    if p["type"] in ("tee", "hoodie") or p.get("embroidered"):
        return chest_design(p)
    return leg_design(p, vertical=p["type"] == "sweatpants")


# Where the artwork sits on each garment mock-up: (x, y, scale) of the box's top-left.
PLACEMENT = {"tee": (150, 74, 0.56), "hoodie": (150, 82, 0.52),
             "sweatpants": (112, 62, 0.52), "shorts": (104, 84, 0.52)}


# Embroidered drop pieces: a smaller (~4.5 in) chest/hip stitch-out instead of a 12 in print.
EMBROIDERY_PLACEMENT = {"tee": (150, 70, 0.3), "hoodie": (150, 78, 0.3),
                        "sweatpants": (112, 62, 0.22), "shorts": (104, 84, 0.22)}


def hex_to_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def wash_layer(g, color="#ffffff"):
    """Mottled vintage/stone-wash fade over the garment (mock-up only)."""
    return f"""<defs><clipPath id="gc"><path d="{g['shape']}"/></clipPath>
<filter id="wash" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.022 0.05" numOctaves="3" seed="11"/>
<feColorMatrix values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  2.4 0 0 0 -1.15"/></filter></defs>
<rect x="0" y="0" width="300" height="300" filter="url(#wash)" clip-path="url(#gc)" opacity="{.18 if sum(hex_to_rgb(color)) < 200 else .4}"/>"""


def product_svg(p, side="front"):
    if p["type"] == "phonecase":
        art, _ = design(p)
        lens = "".join(f'<circle cx="{x}" cy="{y}" r="26" fill="#3b3550" stroke="#000" stroke-width="5"/>' for x, y in ((62, 62), (62, 142), (134, 102)))
        return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 300" role="img" aria-label="{html.escape(p['name'])}">
<ellipse cx="150" cy="288" rx="70" ry="7" fill="#000" opacity=".1"/>
<g transform="rotate(-6 150 150) translate(87 20) scale(0.35)">
<clipPath id="cc-{p['id']}"><rect width="360" height="740" rx="58"/></clipPath>
<g clip-path="url(#cc-{p['id']})"><g transform="translate(-50 0)">{art}</g></g>
<rect width="360" height="740" rx="58" fill="none" stroke="{INK}" stroke-width="12"/>
<rect x="22" y="22" width="150" height="160" rx="38" fill="{INK}"/>{lens}<circle cx="134" cy="48" r="7" fill="#fde68a"/>
</g></svg>"""
    if p["type"] == "sticker":
        art, (w, h) = design(p)
        s = 236 / h
        return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 300" role="img" aria-label="{html.escape(p['name'])}">
<ellipse cx="150" cy="286" rx="96" ry="8" fill="#000" opacity=".08"/>
<g transform="rotate(-4 150 150) translate({150 - w * s / 2:.1f} {150 - h * s / 2:.1f}) scale({s:.3f})">{recolor(art, p)}</g>
</svg>"""
    g = GARMENTS[p["type"]]
    if side == "back":
        art, (w, _) = back_design(p)
        cx, y, s = 150, 84, 0.62
        g = {**g, "extra": f'<path d="M110 50 Q150 70 190 50" fill="none" stroke="{INK}" stroke-width="5" opacity=".35"/>'}
    elif p.get("back") or p.get("sleeves"):
        art, (w, _) = badge_design(p)
        cx, y, s = 184, 92, 0.36  # left chest (wearer's left = viewer's right)
    else:
        art, (w, _) = design(p)
        cx, y, s = (EMBROIDERY_PLACEMENT if p.get("embroidered") else PLACEMENT)[p["type"]]
    art_sleeves = ""
    if p.get("wrist") and side == "front":
        # wearer's left cuff = viewer's right, near the bottom of that sleeve
        art_sleeves = f'<g transform="translate(224 214) scale(0.38)">{recolor(wrist_design(p["backNote"])[0], p)}</g>'
    if p.get("sleeves") and side == "front":
        sl = recolor(sleeve_design(p["slogan"])[0], p)
        sr = recolor(sleeve_design(p["backNote"])[0], p)
        # viewer's right = wearer's left sleeve carries the slogan
        art_sleeves = (f'<g transform="translate(205 128) rotate(-3) scale(0.6)">{sl}</g>'
                       f'<g transform="translate(32 128) rotate(3) scale(0.6)">{sr}</g>')
    art = recolor(art, p)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 300" role="img" aria-label="{html.escape(p['name'])}">
<ellipse cx="150" cy="286" rx="110" ry="9" fill="#000" opacity=".08"/>
<path d="{g['shape']}" fill="{p['color']}" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>
{wash_layer(g, p["color"]) if p.get("washed") else ""}
<path d="{g['shape']}" fill="none" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>
{g['extra']}
<g transform="translate({cx - w * s / 2:.1f} {y}) scale({s})">{art}</g>
{art_sleeves}
</svg>"""


def print_file_svg(p, side="front"):
    """Print-ready artwork: transparent background, 12in wide (chest) or 4in wide (leg)."""
    if side == "back":
        art, (w, h) = back_design(p)
        art = recolor(art, p)
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
                f'width="12in" height="{12 * h / w:.2f}in">{art}</svg>')
    art, (w, h) = design(p)
    art = recolor(art, p)
    inches = 12 if p["type"] in ("tee", "hoodie") else 4  # stickers: 4 in = 300 DPI at the biggest size; cases 4 x 8.2 in
    if p.get("embroidered"):
        inches = 4  # embroidery stitch area; 4 in at 300 DPI = 1200 px
        art = threads(art)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
            f'width="{inches}in" height="{inches * h / w:.2f}in">{art}</svg>')


def load_products():
    with open(ROOT / "data" / "products.csv", newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    products = []
    for r in rows:
        if r["type"] not in GARMENTS or r["critter"] not in CRITTERS:
            raise SystemExit(f"Unknown type/critter in row {r['id']}")
        products.append({
            "id": r["id"],
            "name": r["name"],
            "type": r["type"],
            "typeLabel": GARMENTS[r["type"]]["label"],
            "critter": CRITTERS[r["critter"]]["name"],
            "critterKey": r["critter"],
            "color": r["color"],
            "slogan": r["slogan"],
            "price": float(r["price"]),
            "compareAt": float(r["compare_at"]) if r["compare_at"] else None,
            "badge": r["badge"] or None,
            "description": r["description"],
            "image": f"assets/art/{r['id']}.svg",
            "sizes": SIZES.get(r["type"], SIZES["default"]),
            "collection": (r.get("collection") or "").strip() or None,
            "style": (r.get("style") or "").strip(),
            "ink": (r.get("ink") or "").strip(),
            "backNote": (r.get("back_note") or "").strip(),
        })
    return products


def load_drops():
    """Monthly limited drops: data/drops.csv (one row per drop) + data/drop-products.csv.

    The page works out from the dates whether a drop is upcoming, live or in the Vault,
    so a drop starts and ends on its own without a rebuild.
    """
    with open(ROOT / "data" / "drops.csv", newline="", encoding="utf-8") as f:
        drops = [{
            "id": r["id"], "name": r["name"], "tagline": r["tagline"],
            "starts": r["starts"], "ends": r["ends"],
            "earlyHours": float(r["early_hours"] or 0), "earlyCode": r["early_code"].strip().upper(),
            "accent": r["accent"] or "#a5b4fc",
        } for r in csv.DictReader(f)]
    ids = {d["id"] for d in drops}
    with open(ROOT / "data" / "drop-products.csv", newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    products = []
    for r in rows:
        if r["drop"] not in ids:
            raise SystemExit(f"Drop product {r['id']} points at unknown drop {r['drop']}")
        if r["type"] not in GARMENTS or r["critter"] not in CRITTERS:
            raise SystemExit(f"Unknown type/critter in drop row {r['id']}")
        products.append({
            "id": r["id"], "drop": r["drop"], "name": r["name"], "type": r["type"],
            "typeLabel": GARMENTS[r["type"]]["label"],
            "critter": CRITTERS[r["critter"]]["name"], "critterKey": r["critter"],
            "color": r["color"], "slogan": r["slogan"], "price": float(r["price"]),
            "compareAt": None, "badge": "Limited", "description": r["description"],
            "finish": r.get("finish", ""),
            "back": (r.get("back") or "").strip().lower() in ("yes", "true", "1"),
            "sleeves": (r.get("sleeves") or "").strip().lower() in ("yes", "true", "1"),
            "wrist": (r.get("wrist") or "").strip().lower() in ("yes", "true", "1"),
            "backNote": (r.get("back_note") or "").strip(),
            "ink": (r.get("ink") or "").strip(),
            "imageBack": f"assets/art/{r['id']}-back.svg" if (r.get("back") or "").strip().lower() in ("yes", "true", "1") else None,
            "embroidered": "embroider" in r.get("finish", "").lower(),
            "washed": any(w in r.get("finish", "").lower() for w in ("wash", "pigment", "garment-dyed", "vintage")),
            "image": f"assets/art/{r['id']}.svg", "sizes": ["S", "M", "L", "XL", "2XL"],
        })
    return drops, products


def load_printify():
    """data/printify.csv maps each shop product id to its Printify product (optional)."""
    path = ROOT / "data" / "printify.csv"
    if not path.exists():
        return {}
    with open(path, newline="", encoding="utf-8") as f:
        return {r["id"].strip(): r for r in csv.DictReader(f) if r.get("id")}


PHOTOS = ROOT / "photos"
SITE_URL = "https://memecrittermart.com/"


def add_photos(products):
    """Real product previews (Printify mockups) from photos/<id>.jpg, copied into the site."""
    import shutil
    out = SITE / "assets" / "photos"
    out.mkdir(parents=True, exist_ok=True)
    for p in products:
        src = PHOTOS / f"{p['id']}.jpg"
        p["photo"] = None
        if src.exists():
            shutil.copyfile(src, out / src.name)
            p["photo"] = f"assets/photos/{src.name}"


def write_checkout_catalog(products, drops=()):
    """Prices and Printify ids for the checkout worker (worker/catalog.json).

    The worker charges these prices, never what the browser sends.
    Keep shipping and promo in sync with the constants in the page's script.
    """
    mapping = load_printify()
    catalog = {
        "currency": "usd",
        "shipping": {"freeOverCents": FREE_SHIP_CENTS, "costCents": SHIP_COST_CENTS},
        "promo": {"code": PROMO_CODE, "percent": PROMO_PERCENT},
        "products": {
            p["id"]: {
                "id": p["id"],
                "name": p["name"],
                "description": p["description"],
                "priceCents": round(p["price"] * 100),
                "sizes": p["sizes"],
                "printifyProductId": (mapping.get(p["id"], {}).get("printify_product_id") or "").strip(),
                "printifyColor": (mapping.get(p["id"], {}).get("printify_color") or "").strip(),
                **({"imageUrl": SITE_URL + p["photo"]} if p.get("photo") else {}),
                **drop_window(p, drops),
            }
            for p in products
        },
    }
    out = ROOT / "worker" / "catalog.json"
    out.write_text(json.dumps(catalog, indent=1), encoding="utf-8")
    missing = [i for i, p in catalog["products"].items() if not p["printifyProductId"]]
    if missing:
        print(f"Note: no Printify product id yet for {len(missing)} products (data/printify.csv)")


def drop_window(p, drops):
    """Limited drop items can only be bought from early access until the drop ends."""
    d = next((d for d in drops if d["id"] == p.get("drop")), None)
    if not d:
        return {}
    from datetime import datetime, timedelta
    opens = datetime.fromisoformat(d["starts"]) - timedelta(hours=d["earlyHours"])
    return {"drop": d["id"], "saleOpens": opens.isoformat(), "saleEnds": d["ends"]}


def checkout_url():
    """Worker address for the Checkout button. Stays off until products are linked to Printify."""
    url = os.environ.get("CHECKOUT_API_URL", "").rstrip("/")
    linked = any((r.get("printify_product_id") or "").strip() for r in load_printify().values())
    return url if linked else ""


def main():
    ART.mkdir(parents=True, exist_ok=True)
    drops, drop_products = load_drops()
    products = load_products() + drop_products
    add_photos(products)
    settings = json.loads((ROOT / "data" / "settings.json").read_text(encoding="utf-8"))
    prints = ROOT / "print-files"
    prints.mkdir(exist_ok=True)
    for p in products:
        (ART / f"{p['id']}.svg").write_text(product_svg(p), encoding="utf-8")
        folder = prints / "drops" / p["drop"] if p.get("drop") else prints
        folder.mkdir(parents=True, exist_ok=True)
        (folder / f"{p['id']}.svg").write_text(print_file_svg(p), encoding="utf-8")
        if p.get("wrist"):
            art, (w, h) = wrist_design(p["backNote"])
            (folder / f"{p['id']}-wrist.svg").write_text(
                f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="2in" height="3in">{threads(recolor(art, p))}</svg>',
                encoding="utf-8")
        if p.get("sleeves"):
            for suffix, text in (("-sleeve-l", p["slogan"]), ("-sleeve-r", p["backNote"])):
                art, (w, h) = sleeve_design(text)
                (folder / f"{p['id']}{suffix}.svg").write_text(
                    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="3.5in" height="6in">{recolor(art, p)}</svg>',
                    encoding="utf-8")
        if p.get("back"):
            (ART / f"{p['id']}-back.svg").write_text(product_svg(p, "back"), encoding="utf-8")
            (folder / f"{p['id']}-back.svg").write_text(print_file_svg(p, "back"), encoding="utf-8")
    for key in CRITTERS:
        (ART / f"critter-{key}.svg").write_text(critter_svg(key), encoding="utf-8")
    (SITE / "favicon.svg").write_text(critter_svg("blorbo", 64), encoding="utf-8")

    critters = {k: CRITTERS[k]["svg"] for k in CRITTERS}
    template = (ROOT / "src" / "index.template.html").read_text(encoding="utf-8")
    page = (template
            .replace("/*__PRODUCTS__*/[]", json.dumps(products, indent=1))
            .replace("/*__CRITTERS__*/{}", json.dumps(critters))
            .replace("/*__DROPS__*/[]", json.dumps(drops, indent=1))
            .replace("/*__SIGNUP__*/{}", json.dumps({"action": settings.get("signup_action", ""),
                                                      "field": settings.get("signup_field", "email")}))
            .replace("__PRODUCT_COUNT__", str(sum(1 for p in products if not p.get("drop") and not p.get("collection"))))
            .replace("/*__CHECKOUT_URL__*/\"\"", json.dumps(checkout_url())))
    (SITE / "index.html").write_text(page, encoding="utf-8")
    write_checkout_catalog(products, drops)
    print(f"Built {len(products) - len(drop_products)} products + {len(drop_products)} drop items "
          f"in {len(drops)} drop(s) -> {SITE / 'index.html'}")


if __name__ == "__main__":
    main()
