#!/usr/bin/env python3
"""Create the shop's products in Printify and save their ids in data/printify.csv.

Run by the "Create Printify products" GitHub workflow (Actions tab), which
renders the print PNGs first. Needs PRINTIFY_API_TOKEN and PRINTIFY_SHOP_ID.

Usage: python3 tools/printify_setup.py <png-folder> [--dry-run]

For every product in data/products.csv and data/drop-products.csv that has no Printify id yet it:
  1. picks a garment (blueprint) and a US print provider from Printify's catalog,
  2. picks the garment color closest to the product's color on the site,
  3. uploads the print PNG and creates the product (sizes S-2XL, shop price).
Products are created as drafts in your Printify API store. Open each one in
Printify to check the placement before taking orders. Safe to re-run: products
that already have an id are skipped.
"""
import base64
import csv
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from printify_mockups import fit  # same folder: keeps every design inside its print area

ROOT = Path(__file__).resolve().parent.parent
API = os.environ.get("PRINTIFY_API_BASE", "https://api.printify.com/v1")
SIZES = ["S", "M", "L", "XL", "2XL"]
SIZE_ALIASES = {"XXL": "2XL", "2X": "2XL"}

# Preferred garments, best first. Matched against Printify catalog titles.
BLUEPRINTS = {
    "tee": ["Unisex Jersey Short Sleeve Tee", "Unisex Softstyle T-Shirt", "Unisex Heavy Cotton Tee"],
    "hoodie": ["Unisex Heavy Blend™ Hooded Sweatshirt", "Unisex Heavy Blend Hooded Sweatshirt", "Hooded Sweatshirt"],
    "sweatpants": ["Unisex Garment-Dyed Fleece Sweatpants", "Unisex Heavy Blend™ Sweatpants", "Unisex Fleece Joggers", "Sweatpants", "Joggers"],
    "phonecase": ["Tough Cases", "Tough Phone Cases", "Slim Phone Cases", "Snap Cases"],
    "sticker": ["Kiss-Cut Stickers", "Die-Cut Stickers", "Kiss-Cut Sticker"],
    "shorts": ["Unisex Garment-Dyed Lightweight Fleece Sweat Shorts", "Unisex Fleece Shorts", "Unisex Sweatshorts", "Fleece Shorts", "Sweatshorts", "Shorts"],
}
SKIP_WORDS = ("AOP", "Kids", "Youth", "Toddler", "Women", "Baby", "Infant", "Dog", "Pet")
PROVIDERS = ["Monster Digital", "SwiftPOD", "Printify Choice", "Sensaria", "Printgeek", "District Photo", "Duplium"]

# Common Printify color names -> hex, used to find the closest garment color.
COLORS = {
    "White": "#ffffff", "Natural": "#f3ead8", "Soft Cream": "#f4ecd9", "Cream": "#f5efe0", "Ivory": "#efe6d2",
    "Light Pink": "#f7d4dc", "Pink": "#f6bfd0", "Soft Pink": "#f8cfdc", "Pale Pink": "#f6d9e1", "Azalea": "#f5a9c4",
    "Yellow": "#f8e36a", "Daisy": "#f7dc5a", "Light Yellow": "#fbefa3", "Banana Cream": "#f9eaa0", "Lemon": "#f6ec7a",
    "Light Blue": "#c6dcef", "Baby Blue": "#b7d2ea", "Carolina Blue": "#86b4dc", "Aqua": "#5fc3d6", "Sky": "#9fd2ec",
    "Mint": "#bfe8d0", "Mint Green": "#bfe8d0", "Heather Mint": "#b5dcc6", "Lime": "#b9df73", "Kiwi": "#a2c95a",
    "Lavender": "#cbbde8", "Orchid": "#d6b4e0", "Heather Prism Lilac": "#cdbfe0", "Light Purple": "#c7b6e6",
    "Sand": "#e8dcc4", "Oatmeal Heather": "#e2d9c8", "Bone": "#ece4d4", "Light Grey": "#d6d6d6", "Heather Gray": "#c5c5c5",
    "Grey Heather": "#c5c5c5", "Light Steel": "#cfd6dc", "Heather Dust": "#e6dccd", "Sport Gray": "#c3c3c3", "Ash Grey": "#e3e3e3",
    "Ash": "#e3e3e3",
    # Dark blanks (designs with cream ink, `ink` column in products.csv)
    "Black": "#1a1a1a", "Black Heather": "#2b2b2b", "Dark Grey Heather": "#4a4a4c", "Dark Grey": "#4a4a4c", "Charcoal": "#45464a",
    "Asphalt": "#4b4b4d", "Navy": "#22294a", "Heather Navy": "#2e3550",
    # Comfort Colors garment-dyed pastels (sweatpants and shorts)
    "Peachy": "#f6c7a9", "Hydrangea": "#aab9dd", "Neon Violet": "#c8a8e6", "Blue Jean": "#8aa0bd", "Sport Grey": "#c3c3c3", "Athletic Heather": "#c9c9c9", "Heather Grey": "#c5c5c5", "Silver": "#cfcfcf",
}


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def dist(a, b):
    return sum((x - y) ** 2 for x, y in zip(hex_rgb(a), hex_rgb(b)))


def call(method, path, body=None, retries=4):
    data = json.dumps(body).encode() if body is not None else None
    for attempt in range(retries):
        req = urllib.request.Request(API + path, data=data, method=method)
        req.add_header("Authorization", f"Bearer {os.environ['PRINTIFY_API_TOKEN']}")
        req.add_header("User-Agent", "MemeCritterMart-Setup")
        req.add_header("Content-Type", "application/json;charset=utf-8")
        try:
            with urllib.request.urlopen(req, timeout=120) as res:
                text = res.read().decode()
                return json.loads(text) if text else {}
        except urllib.error.HTTPError as e:
            msg = e.read().decode()[:600]
            if e.code == 429 or e.code >= 500:
                time.sleep(2 ** attempt * 3)
                continue
            raise SystemExit(f"Printify {method} {path} failed: {e.code} {msg}")
    raise SystemExit(f"Printify {method} {path} kept failing, try again later")


def blueprint_candidates(catalog, kind):
    """Matching garments, best first: exact preferred titles, then titles containing them."""
    usable = [b for b in catalog if not any(w.lower() in b["title"].lower() for w in SKIP_WORDS)]
    out = []
    for want in BLUEPRINTS[kind]:
        out += [b for b in usable if b["title"].lower() == want.lower() and b not in out]
    for want in BLUEPRINTS[kind]:
        out += [b for b in usable if want.lower() in b["title"].lower() and b not in out]
    if not out:
        raise SystemExit(f"No Printify garment found for {kind}")
    return out


def norm_size(s):
    s = s.strip().upper()
    return SIZE_ALIASES.get(s, s)


def pick_provider_and_variants(blueprint_id, product_color, avoid_white):
    providers = call("GET", f"/catalog/blueprints/{blueprint_id}/print_providers.json")
    ranked = sorted(providers, key=lambda p: next((i for i, n in enumerate(PROVIDERS) if n.lower() in p["title"].lower()), 99))
    best = None
    for prov in ranked[:6]:
        variants = call("GET", f"/catalog/blueprints/{blueprint_id}/print_providers/{prov['id']}/variants.json")
        variants = variants.get("variants", variants)
        by_color = {}
        for v in variants:
            opts = v.get("options", {})
            size = norm_size(opts.get("size", ""))
            if size in SIZES:
                by_color.setdefault(opts.get("color", "Default"), {})[size] = v
        full = {c: s for c, s in by_color.items() if len(s) == len(SIZES)} or by_color
        choices = [c for c in full if c in COLORS and not (avoid_white and c == "White")]
        if not choices:
            choices = [c for c in full if not (avoid_white and c == "White")] or list(full)
        color = min(choices, key=lambda c: dist(COLORS.get(c, "#ffffff"), product_color))
        score = (color in COLORS, len(full[color]), -dist(COLORS.get(color, "#ffffff"), product_color), -ranked.index(prov))
        if best is None or score > best[0]:
            best = (score, prov, color, full[color])
        if len(full[color]) == len(SIZES) and color in COLORS and dist(COLORS[color], product_color) < 1500:
            break
    if best is None:
        return None
    _, prov, color, sized = best
    if color not in COLORS:
        return None  # only dark garments here; the dark-ink designs wouldn't show
    return prov, color, [sized[s] for s in SIZES if s in sized]


STICKER_SIZES = ["3 in", "4 in"]  # keep in sync with SIZES["sticker"] in build.py


def sticker_inches(size_option):
    """Leading number of a sticker size such as 3" × 3" or 3x3 (None if it isn't one)."""
    m = re.match(r'\s*(\d+(?:\.\d+)?)\s*(?:["″]|in\b|[x×]\s*\d)', size_option or "", re.I)
    return float(m.group(1)) if m else None


def pick_sticker_variants(blueprint_id):
    """White square stickers in the shop's sizes (3 and 4 inches) from the first provider that has both."""
    want = [float(s.split()[0]) for s in STICKER_SIZES]
    providers = call("GET", f"/catalog/blueprints/{blueprint_id}/print_providers.json")
    for prov in providers[:6]:
        variants = call("GET", f"/catalog/blueprints/{blueprint_id}/print_providers/{prov['id']}/variants.json")
        variants = variants.get("variants", variants)
        by_color = {}
        for v in variants:
            opts = v.get("options", {})
            inch = sticker_inches(opts.get("size") or v.get("title", "").split("/")[0])
            if inch in want:
                by_color.setdefault(opts.get("color") or opts.get("type") or "White", {}).setdefault(inch, v)
        full = {c: s for c, s in by_color.items() if len(s) == len(want)}
        if full:
            color = "White" if "White" in full else next(iter(full))
            return prov, color, [full[color][i] for i in want]
    return None


PHONE_MODELS = ["iPhone 16 Pro Max", "iPhone 16 Pro", "iPhone 16", "iPhone 15 Pro", "iPhone 15"]  # = SIZES["phonecase"] in build.py


def pick_case_variants(blueprint_id):
    """One glossy (or only) variant per phone model in PHONE_MODELS, from the first provider that has them all."""
    norm = lambda t: " ".join(t.lower().replace(" ", " ").split())
    for prov in call("GET", f"/catalog/blueprints/{blueprint_id}/print_providers.json")[:6]:
        variants = call("GET", f"/catalog/blueprints/{blueprint_id}/print_providers/{prov['id']}/variants.json")
        variants = variants.get("variants", variants)
        found = {}
        for v in variants:
            parts = [norm(x) for x in v.get("title", "").split("/")]
            for model in PHONE_MODELS:
                if norm(model) in parts:
                    if model not in found or "gloss" in v.get("title", "").lower():
                        found[model] = v
        if len(found) == len(PHONE_MODELS):
            finish = "Glossy" if all("gloss" in v.get("title", "").lower() for v in found.values()) else ""
            return prov, finish, [found[m] for m in PHONE_MODELS]
        print(f"{prov['title']}: missing {sorted(set(PHONE_MODELS) - set(found))}")
    return None


def placement(kind, variant):
    positions = [p["position"] for p in variant.get("placeholders", [])]
    if kind in ("sticker", "phonecase"):
        pos = "front" if "front" in positions else positions[0]
        return pos, {"x": 0.5, "y": 0.5, "scale": 1, "angle": 0}
    if kind in ("tee", "hoodie"):
        pos = "front" if "front" in positions else positions[0]
        return pos, {"x": 0.5, "y": 0.42, "scale": 0.9, "angle": 0}
    leg = [p for p in positions if "left" in p and ("leg" in p or "thigh" in p)]
    if leg:
        return leg[0], {"x": 0.5, "y": 0.3, "scale": 0.8, "angle": 0}
    pos = "front" if "front" in positions else positions[0]
    return pos, {"x": 0.72, "y": 0.3, "scale": 0.22, "angle": 0}


def png_size(path):
    """Width and height from a PNG header."""
    head = Path(path).read_bytes()[16:24]
    return int.from_bytes(head[:4], "big"), int.from_bytes(head[4:], "big")


def pinned_choice(p):
    """A product row can pin its exact blank: blank_id, provider_id, garment_color, position
    (used by premium drops, e.g. stone-wash tees with embroidery)."""
    bp_id, prov_id = int(p["blank_id"]), int(p["provider_id"])
    provs = call("GET", f"/catalog/blueprints/{bp_id}/print_providers.json")
    prov = next((x for x in provs if x["id"] == prov_id), None)
    if not prov:
        raise SystemExit(f"{p['name']}: provider {prov_id} doesn't make blank {bp_id}")
    variants = call("GET", f"/catalog/blueprints/{bp_id}/print_providers/{prov_id}/variants.json")
    variants = variants.get("variants", variants)
    want = p["garment_color"].strip().lower()
    sized = {norm_size(v["options"].get("size", "")): v for v in variants
             if v.get("options", {}).get("color", "").lower() == want}
    picked = [sized[s] for s in SIZES if s in sized]
    if not picked:
        colors = sorted({v.get("options", {}).get("color", "") for v in variants})
        raise SystemExit(f"{p['name']}: color {p['garment_color']} not found. Options: {colors}")
    positions = {ph["position"] for ph in picked[0].get("placeholders", [])}
    wanted = [x.strip() for x in p["position"].split("|") if x.strip()]  # e.g. left_chest_embroidery|back_dtf
    for pos in wanted:
        if pos not in positions:
            raise SystemExit(f"{p['name']}: position {pos} not offered. Options: {sorted(positions)}")
    return {"id": bp_id, "title": f"blank {bp_id}"}, prov, picked[0]["options"]["color"], picked, wanted


def main():
    png_dir = Path(sys.argv[1])
    dry = "--dry-run" in sys.argv
    shop = os.environ["PRINTIFY_SHOP_ID"].strip()

    products = []
    for name in ("products.csv", "drop-products.csv"):  # regular catalog + monthly limited drops
        path = ROOT / "data" / name
        if path.exists():
            with open(path, newline="", encoding="utf-8") as f:
                products += list(csv.DictReader(f))
    map_path = ROOT / "data" / "printify.csv"
    rows = {}
    if map_path.exists():
        with open(map_path, newline="", encoding="utf-8") as f:
            rows = {r["id"]: r for r in csv.DictReader(f)}

    # Products to recreate: the old Printify product is deleted only after
    # its replacement was created, so a failure never leaves a gap.
    replacing = {}
    for pid in [x.strip() for x in os.environ.get("REDO_PRODUCTS", "").split(",") if x.strip()]:
        row = rows.get(pid)
        if row and row.get("printify_product_id", "").strip():
            replacing[pid] = row["printify_product_id"].strip()
            row["printify_product_id"], row["printify_color"] = "", ""

    catalog = call("GET", "/catalog/blueprints.json")
    summary = []
    for p in products:
        row = rows.setdefault(p["id"], {"id": p["id"], "printify_product_id": "", "printify_color": ""})
        if row["printify_product_id"].strip():
            summary.append(f"- {p['name']}: already linked ({row['printify_product_id']})")
            continue
        if (p.get("blank_id") or "").strip():
            bp, prov, color, variants, wanted = pinned_choice(p)
            bp["title"] = next((b["title"] for b in catalog if b["id"] == bp["id"]), bp["title"])
            # First position gets <id>.png; others <id>-back.png / -sleeve-l.png / -sleeve-r.png / -wrist.png.
            def suffix(i, pos):
                if i == 0:
                    return ""
                return "-back" if "back" in pos else "-sleeve-l" if "left_sleeve" in pos else "-sleeve-r" if "right_sleeve" in pos else "-wrist" if "wrist" in pos else "-" + pos
            areas = [(pos, suffix(i, pos),
                      {"x": 0.5, "y": 0.3, "scale": 0.9, "angle": 0} if "back" in pos else {"x": 0.5, "y": 0.5, "scale": 1, "angle": 0})
                     for i, pos in enumerate(wanted)]
            pos = " + ".join(wanted)
        else:
            choice = None
            for bp in blueprint_candidates(catalog, p["type"])[:8]:
                if p["type"] == "sticker":
                    choice = pick_sticker_variants(bp["id"])
                elif p["type"] == "phonecase":
                    choice = pick_case_variants(bp["id"])
                else:
                    choice = pick_provider_and_variants(bp["id"], p["color"], avoid_white=p["critter"] == "ghost")
                if choice:
                    break
            if not choice:
                raise SystemExit(f"No light-colored {p['type']} found in Printify's catalog for {p['name']}")
            prov, color, variants = choice
            pos, spot = placement(p["type"], variants[0])
            areas = [(pos, "", spot)]
        line = f"- {p['name']}: {bp['title']} by {prov['title']}, color {color}, sizes {len(variants)}, print on {pos}"
        if dry:
            summary.append(line + " (dry run)")
            if p["id"] in replacing:
                row["printify_product_id"] = replacing.pop(p["id"])
            continue
        placeholders = []
        boxes = {ph["position"]: (ph.get("width"), ph.get("height")) for ph in variants[0].get("placeholders", [])}
        for area, suffix, where in areas:
            png = png_dir / f"{p['id']}{suffix}.png"
            # Printify's scale is relative to the area's width: shrink tall art so it fits the height too.
            aw, ah = boxes.get(area, (None, None))
            if aw and ah:
                # Shrink/nudge so the whole design sits inside the print area (else Printify cuts it off).
                iw, ih = png_size(png)
                img = {**where, "width": iw, "height": ih}
                if p["type"] == "phonecase":
                    # Edge-to-edge: cover the whole case (scale is relative to the area's width).
                    img["scale"] = round(max(1.0, (ah * iw) / (aw * ih)), 4)
                else:
                    fit(img, aw, ah)
                where = {k: img[k] for k in where}
            upload = call("POST", "/uploads/images.json",
                          {"file_name": png.name, "contents": base64.b64encode(png.read_bytes()).decode()})
            placeholders.append({"position": area, "images": [{"id": upload["id"], **where}]})
        price = round(float(p["price"]) * 100)
        created = call("POST", f"/shops/{shop}/products.json", {
            "title": p["name"],
            "description": p["description"],
            "blueprint_id": bp["id"],
            "print_provider_id": prov["id"],
            "variants": [{"id": v["id"], "price": price, "is_enabled": True} for v in variants],
            "print_areas": [{
                "variant_ids": [v["id"] for v in variants],
                "placeholders": placeholders,
            }],
        })
        costs = [v["cost"] for v in created.get("variants", []) if v.get("is_enabled") and v.get("cost")]
        if costs:
            print(f"{p['name']}: Printify cost ${min(costs) / 100:.2f}-{max(costs) / 100:.2f}, price ${price / 100:.2f}")
        row["printify_product_id"] = created["id"]
        row["printify_color"] = color
        costs = [v.get("cost") for v in created.get("variants", []) if v.get("is_enabled") and v.get("cost")]
        cost = f", Printify cost ${min(costs) / 100:.2f}-{max(costs) / 100:.2f} vs price ${price / 100:.2f}" if costs else ""
        summary.append(line + f"{cost} -> {created['id']}")
        if p["id"] in replacing:
            call("DELETE", f"/shops/{shop}/products/{replacing.pop(p['id'])}.json")
            summary.append(f"  (removed the old {p['name']} from Printify)")
        # Save after each product so a failure halfway keeps what worked.
        write_map(map_path, products, rows)

    write_map(map_path, products, rows)
    report = "\n".join(summary)
    print(report)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as f:
            f.write("### Printify products\n" + report + "\n\nOpen each product in Printify to check the print placement.\n")


def write_map(path, products, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["id", "printify_product_id", "printify_color"])
        w.writeheader()
        for p in products:
            r = rows[p["id"]] if p["id"] in rows else {"id": p["id"], "printify_product_id": "", "printify_color": ""}
            w.writerow({k: r.get(k, "") for k in ("id", "printify_product_id", "printify_color")})


if __name__ == "__main__":
    main()
