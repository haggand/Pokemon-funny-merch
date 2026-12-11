#!/usr/bin/env python3
"""Build the Meme Critter Mart static site.

Reads data/products.csv, draws an original SVG mock-up for every product
(garment + critter + slogan), and writes site/index.html with the catalog
baked in. Edit the CSV, run `python3 build.py`, and the site updates.

All critters below are original doodles made for this shop.
"""
import csv
import html
import math
import json
from pathlib import Path

ROOT = Path(__file__).parent
SITE = ROOT / "site"
ART = SITE / "assets" / "art"
INK = "#1f1235"

# ---------------------------------------------------------------- critters
# Each critter is drawn in a box from -50..50 on both axes.

CRITTERS = {
    "blorbo": {
        "name": "Blorbo",
        "svg": f"""
<ellipse cx="0" cy="8" rx="46" ry="38" fill="#c084fc" stroke="{INK}" stroke-width="4"/>
<ellipse cx="-14" cy="20" rx="20" ry="10" fill="#e9d5ff" opacity=".7"/>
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
<circle cx="-12" cy="2" r="3" fill="{INK}"/><circle cx="12" cy="2" r="3" fill="{INK}"/>
<circle cx="-22" cy="18" r="6" fill="#ef4444"/><circle cx="22" cy="18" r="6" fill="#ef4444"/>
<ellipse cx="0" cy="22" rx="7" ry="9" fill="{INK}"/>
<path d="M40 -40 l-10 18 h10 l-12 22" fill="none" stroke="#facc15" stroke-width="5" stroke-linejoin="round"/>
<path d="M-44 -30 l-6 10 h6 l-7 12" fill="none" stroke="#facc15" stroke-width="4" stroke-linejoin="round"/>""",
    },
    "duck": {
        "name": "Derp Duck",
        "svg": f"""
<circle cx="0" cy="6" r="40" fill="#fde047" stroke="{INK}" stroke-width="4"/>
<path d="M-6 -34 q4 -14 12 -2 q2 -12 10 0" fill="none" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>
<circle cx="-15" cy="-2" r="11" fill="#fff" stroke="{INK}" stroke-width="3"/><circle cx="15" cy="-2" r="11" fill="#fff" stroke="{INK}" stroke-width="3"/>
<circle cx="-20" cy="-5" r="3.5" fill="{INK}"/><circle cx="19" cy="2" r="3.5" fill="{INK}"/>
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
<circle cx="-14" cy="6" r="4" fill="{INK}"/><circle cx="14" cy="6" r="4" fill="{INK}"/>
<path d="M-14 28 q14 -12 28 0" fill="none" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>
<path d="M30 -44 q8 -8 16 0 q-8 8 -16 0" fill="#60a5fa" opacity=".9"/>""",
    },
    "fish": {
        "name": "Floppy Fish",
        "svg": f"""
<path d="M24 0 L50 -24 L46 0 L50 24 Z" fill="#f97316" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>
<ellipse cx="-6" cy="0" rx="36" ry="26" fill="#fb923c" stroke="{INK}" stroke-width="4"/>
<path d="M-14 -24 q10 -18 26 -4" fill="#fdba74" stroke="{INK}" stroke-width="3"/>
<circle cx="-22" cy="-6" r="11" fill="#fff" stroke="{INK}" stroke-width="3"/><circle cx="-24" cy="-4" r="4" fill="{INK}"/>
<path d="M-40 10 q4 6 10 2" fill="none" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>
<path d="M-4 4 q6 6 0 12 M8 4 q6 6 0 12" fill="none" stroke="#fde68a" stroke-width="3"/>
<path d="M-46 -34 q4 6 0 10 M-36 -42 q4 6 0 10 M40 34 q-6 4 -10 0" fill="none" stroke="#38bdf8" stroke-width="3" stroke-linecap="round"/>""",
    },
    "ghost": {
        "name": "Ghosty",
        "svg": f"""
<path d="M-36 44 V-6 q0 -40 36 -40 q36 0 36 40 V44 l-12 -10 l-12 10 l-12 -10 l-12 10 l-12 -10 Z" fill="#fff" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>
<ellipse cx="-13" cy="-6" rx="6" ry="9" fill="{INK}"/><ellipse cx="13" cy="-6" rx="6" ry="9" fill="{INK}"/>
<circle cx="-11" cy="-9" r="2" fill="#fff"/><circle cx="15" cy="-9" r="2" fill="#fff"/>
<ellipse cx="-24" cy="8" rx="6" ry="4" fill="#f9a8d4"/><ellipse cx="24" cy="8" rx="6" ry="4" fill="#f9a8d4"/>
<path d="M-8 12 q8 8 16 0" fill="{INK}"/><path d="M-3 16 q3 8 6 0" fill="#f472b6"/>""",
    },
}

# ---------------------------------------------------------------- garments
# Garments are drawn in a 300x300 box. `print` = (x, y, scale) of the chest/leg print.

GARMENTS = {
    "tee": {
        "label": "T-Shirt",
        "shape": "M95 42 L122 30 Q150 52 178 30 L205 42 L262 84 L236 122 L212 106 L212 272 L88 272 L88 106 L64 122 L38 84 Z",
        "extra": f'<path d="M122 30 Q150 52 178 30" fill="none" stroke="{INK}" stroke-width="5" opacity=".35"/>',
        "print": (150, 140, 0.7), "text_y": 222, "text_w": 112,
    },
    "hoodie": {
        "label": "Hoodie",
        "shape": "M104 50 Q100 14 150 12 Q200 14 196 50 L214 56 L262 108 L250 262 L222 262 L214 136 L214 274 L86 274 L86 136 L78 262 L50 262 L38 108 L86 56 Z",
        "extra": f'<path d="M118 52 Q150 80 182 52" fill="none" stroke="{INK}" stroke-width="5" opacity=".35"/>'
                 f'<path d="M136 64 v34 M164 64 v34" stroke="{INK}" stroke-width="3" opacity=".45"/>'
                 f'<path d="M108 222 H192 L182 262 H118 Z" fill="none" stroke="{INK}" stroke-width="4" opacity=".35"/>',
        "print": (150, 140, 0.62), "text_y": 208, "text_w": 116,
    },
    "sweatpants": {
        "label": "Sweatpants",
        "shape": "M84 26 H216 L230 268 H166 L150 112 L134 268 H70 Z",
        "extra": f'<path d="M84 26 H216 V48 H84 Z" fill="#000" opacity=".12"/>'
                 f'<path d="M144 48 q6 22 0 30 M156 48 q-6 22 0 30" fill="none" stroke="#fff" stroke-width="3"/>'
                 f'<path d="M72 246 H132 M168 246 H228" stroke="{INK}" stroke-width="4" opacity=".35"/>',
        "print": (110, 120, 0.42), "text_y": 196, "text_x": 108, "text_size": 13, "text_w": 54,
    },
    "shorts": {
        "label": "Shorts",
        "shape": "M70 50 H230 L250 200 H166 L150 120 L134 200 H50 Z",
        "extra": f'<path d="M70 50 H230 V72 H70 Z" fill="#000" opacity=".12"/>'
                 f'<path d="M144 72 q6 18 0 26 M156 72 q-6 18 0 26" fill="none" stroke="#fff" stroke-width="3"/>',
        "print": (104, 128, 0.44), "text_y": 184, "text_x": 104, "text_size": 13, "text_w": 58,
    },
}


def critter_svg(key, size=120):
    """Stand-alone critter icon (used by the hero, mini game, favicon)."""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-55 -55 110 110" width="{size}" height="{size}">'
            f'{CRITTERS[key]["svg"]}</svg>')


# Bold accent that pops against each critter (used for the burst behind it).
ACCENT = {"blorbo": "#ffd23f", "toast": "#3ec5ff", "duck": "#ff5fa2",
          "rock": "#ff8a3d", "fish": "#8b5cf6", "ghost": "#ff5fa2"}


def fit(text, width, cap):
    """Font size so `text` in Arial Black (~0.72em per glyph) fits `width`."""
    return round(min(cap, width / (0.72 * max(len(text), 1))), 1)


def burst(r, color, points=14):
    pts = []
    for i in range(points * 2):
        rad = r if i % 2 == 0 else r * 0.8
        a = math.pi * i / points
        pts.append(f"{rad * math.cos(a):.1f},{rad * math.sin(a):.1f}")
    return f'<polygon points="{" ".join(pts)}" fill="{color}" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>'


def sparkle(x, y, r=7, fill="#fff"):
    return (f'<path d="M{x} {y - r} Q{x} {y} {x + r} {y} Q{x} {y} {x} {y + r} Q{x} {y} {x - r} {y} Q{x} {y} {x} {y - r} Z" '
            f'fill="{fill}" stroke="{INK}" stroke-width="2" stroke-linejoin="round"/>')


def split_lines(text, max_one_line=11):
    """Break a long slogan into two balanced lines."""
    words = text.split()
    if len(text) <= max_one_line or len(words) < 2:
        return [text]
    best = min(range(1, len(words)), key=lambda i: abs(len(" ".join(words[:i])) - len(" ".join(words[i:]))))
    return [" ".join(words[:best]), " ".join(words[best:])]


def ribbon(cx, cy, w, text, tilt=-4, cap=16, max_one_line=11):
    """Ink banner with folded tails and a yellow slogan (one or two lines)."""
    lines = split_lines(text, max_one_line)
    size = fit(max(lines, key=len), w - 12, cap)
    h = size * 1.15 * len(lines) + 10
    hw, hh, t = w / 2, h / 2, 13
    first = -size * 1.15 * (len(lines) - 1) / 2 + size * 0.36
    spans = "".join(f'<tspan x="0" y="{first + i * size * 1.15:.1f}">{html.escape(l)}</tspan>' for i, l in enumerate(lines))
    return f"""<g transform="translate({cx} {cy}) rotate({tilt})">
<path d="M{-hw + 6} {-hh + 7} H{-hw - t} l7 {hh} l-7 {hh} H{-hw + 6} Z M{hw - 6} {-hh + 7} H{hw + t} l-7 {hh} l7 {hh} H{hw - 6} Z" fill="#5b21b6" stroke="{INK}" stroke-width="2.5" stroke-linejoin="round"/>
<rect x="{-hw}" y="{-hh}" width="{w}" height="{h:.1f}" rx="3" fill="{INK}"/>
<text text-anchor="middle" font-family="Arial Black,Arial" font-weight="900" font-size="{size}" fill="#ffd23f">{spans}</text>
</g>"""


def chest_print(p, cx, cy, scale, ribbon_y, ribbon_w):
    accent = ACCENT[p["critterKey"]]
    return f"""<g transform="translate({cx} {cy})">{burst(44, accent)}</g>
{sparkle(cx - 46, cy - 38)}{sparkle(cx + 44, cy - 30, 5, "#ffd23f")}{sparkle(cx + 40, cy + 30, 6)}
<g transform="translate({cx} {cy - 3}) scale({scale})">{CRITTERS[p['critterKey']]['svg']}</g>
{ribbon(cx, ribbon_y, ribbon_w, p['slogan'])}
<text x="{cx}" y="{ribbon_y + 36}" text-anchor="middle" font-family="Arial,sans-serif" font-weight="700" font-size="7" letter-spacing="2" fill="{INK}" opacity=".6">EST. 2026</text>"""


def leg_print(p, cx, cy, scale):
    accent = ACCENT[p["critterKey"]]
    return f"""<g transform="translate({cx} {cy})">{burst(25, accent, 12)}</g>
<g transform="translate({cx} {cy - 1}) scale({scale})">{CRITTERS[p['critterKey']]['svg']}</g>
{sparkle(cx + 22, cy - 24, 5)}"""


def product_svg(p):
    g = GARMENTS[p["type"]]
    kind = p["type"]
    slogan = html.escape(p["slogan"])
    accent = ACCENT[p["critterKey"]]
    if kind == "tee":
        art = chest_print(p, 150, 124, 0.62, 192, 100)
    elif kind == "hoodie":
        art = chest_print(p, 150, 126, 0.56, 186, 104)
    elif kind == "sweatpants":
        size = fit(p["slogan"], 140, 26)
        art = leg_print(p, 112, 96, 0.36) + f"""
<text transform="translate(194 170) rotate(-92)" text-anchor="middle" font-family="Arial Black,Arial" font-weight="900" font-size="{size}"
 fill="{accent}" stroke="{INK}" stroke-width="5" stroke-linejoin="round" paint-order="stroke">{slogan}</text>
{sparkle(186, 92, 5, "#ffd23f")}"""
    else:  # shorts
        art = leg_print(p, 104, 120, 0.36) + ribbon(196, 148, 60, p['slogan'], tilt=-10, cap=14, max_one_line=6)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 300" role="img" aria-label="{html.escape(p['name'])}">
<ellipse cx="150" cy="286" rx="110" ry="9" fill="#000" opacity=".08"/>
<path d="{g['shape']}" fill="{p['color']}" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>
{g['extra']}
{art}
</svg>"""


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
            "sizes": ["S", "M", "L", "XL", "2XL"],
        })
    return products


def main():
    ART.mkdir(parents=True, exist_ok=True)
    products = load_products()
    for p in products:
        (ART / f"{p['id']}.svg").write_text(product_svg(p), encoding="utf-8")
    for key in CRITTERS:
        (ART / f"critter-{key}.svg").write_text(critter_svg(key), encoding="utf-8")
    (SITE / "favicon.svg").write_text(critter_svg("blorbo", 64), encoding="utf-8")

    critters = {k: CRITTERS[k]["svg"] for k in CRITTERS}
    template = (ROOT / "src" / "index.template.html").read_text(encoding="utf-8")
    page = (template
            .replace("/*__PRODUCTS__*/[]", json.dumps(products, indent=1))
            .replace("/*__CRITTERS__*/{}", json.dumps(critters))
            .replace("__PRODUCT_COUNT__", str(len(products))))
    (SITE / "index.html").write_text(page, encoding="utf-8")
    print(f"Built {len(products)} products -> {SITE / 'index.html'}")


if __name__ == "__main__":
    main()
