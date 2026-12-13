#!/usr/bin/env python3
"""Check (and optionally fix) that every design fits inside its Printify print area.

Usage: PRINTIFY_API_TOKEN=... PRINTIFY_SHOP_ID=... python3 tools/printify_mockups.py OUT_DIR [--fix]

For each product in data/printify.csv:
  - works out where each design sits inside its print area (from the design's
    size, Printify's x/y/scale and the print area's size) and flags any that
    run past an edge, which is what makes Printify cut the design off;
  - with --fix, shrinks/moves those designs so they sit fully inside the print
    area (with a small margin) and saves the product (same Printify id);
  - downloads the product's mockup pictures into OUT_DIR so they can be checked.
"""
import csv
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

API = os.environ.get("PRINTIFY_API_BASE", "https://api.printify.com/v1")
ROOT = Path(__file__).resolve().parent.parent
MARGIN = 0.03


def call(method, path, body=None):
    data = json.dumps(body).encode() if body is not None else None
    for attempt in range(5):
        req = urllib.request.Request(API + path, data=data, method=method)
        req.add_header("Authorization", f"Bearer {os.environ['PRINTIFY_API_TOKEN']}")
        req.add_header("User-Agent", "MemeCritterMart-Setup")
        req.add_header("Content-Type", "application/json;charset=utf-8")
        try:
            with urllib.request.urlopen(req, timeout=120) as res:
                text = res.read().decode()
                return json.loads(text) if text else {}
        except urllib.error.HTTPError as e:
            msg = e.read().decode()[:500]
            if e.code == 429 or e.code >= 500:
                time.sleep(3 * (attempt + 1))
                continue
            raise SystemExit(f"Printify {method} {path} failed: {e.code} {msg}")
    raise SystemExit(f"Printify {method} {path} kept failing")


def box(img, ph_w, ph_h):
    """Design's edges as fractions of the print area (0..1 means inside)."""
    w = img["scale"]
    h = img["scale"] * (img["height"] / img["width"]) * (ph_w / ph_h)
    return img["x"] - w / 2, img["y"] - h / 2, img["x"] + w / 2, img["y"] + h / 2


def fit(img, ph_w, ph_h):
    """Shrink and nudge the design so it sits inside the print area."""
    left, top, right, bottom = box(img, ph_w, ph_h)
    w, h = right - left, bottom - top
    room = 1 - 2 * MARGIN
    shrink = min(1.0, room / w, room / h)
    img["scale"] = round(img["scale"] * shrink, 4)
    w, h = w * shrink, h * shrink
    img["x"] = round(min(max(img["x"], MARGIN + w / 2), 1 - MARGIN - w / 2), 4)
    img["y"] = round(min(max(img["y"], MARGIN + h / 2), 1 - MARGIN - h / 2), 4)


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    fix = "--fix" in sys.argv
    shop = os.environ["PRINTIFY_SHOP_ID"].strip()
    with open(ROOT / "data" / "printify.csv", newline="", encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f) if r["printify_product_id"].strip()]

    areas_cache, blanks = {}, {}
    lines = ["# Printify print-area check", ""]
    changed = []
    for row in rows:
        pid = row["printify_product_id"].strip()
        prod = call("GET", f"/shops/{shop}/products/{pid}.json")
        key = (prod["blueprint_id"], prod["print_provider_id"])
        if key not in areas_cache:
            vs = call("GET", f"/catalog/blueprints/{key[0]}/print_providers/{key[1]}/variants.json")
            areas_cache[key] = {v["id"]: {p["position"]: p for p in v.get("placeholders", [])}
                                for v in vs.get("variants", vs)}
        bad, dpis = [], []
        for area in prod.get("print_areas", []):
            vid = next((v for v in area["variant_ids"] if v in areas_cache[key]), None)
            sizes = areas_cache[key].get(vid, {})
            for ph in area.get("placeholders", []):
                spec = sizes.get(ph["position"])
                if not spec or not spec.get("width") or not spec.get("height"):
                    continue
                for img in ph.get("images", []):
                    if not img.get("width") or not img.get("height"):
                        continue
                    # Print areas are measured in pixels at 300 DPI.
                    dpi = 300 * img["width"] / (img["scale"] * spec["width"]) if img.get("scale") else 0
                    dpis.append((ph["position"], round(dpi)))
                    left, top, right, bottom = box(img, spec["width"], spec["height"])
                    if left < -0.001 or top < -0.001 or right > 1.001 or bottom > 1.001:
                        bad.append(f"{ph['position']}: design spans x {left:.2f}..{right:.2f}, "
                                   f"y {top:.2f}..{bottom:.2f} (print area {spec['width']}x{spec['height']})")
                        if fix:
                            fit(img, spec["width"], spec["height"])
        status = "OK" if not bad else ("FIXED" if fix else "CLIPPED")
        lines.append(f"- **{row['id']}** ({prod['title']}): {status}")
        lines += [f"  - {b}" for b in bad]
        if prod["blueprint_id"] not in blanks:
            bp = call("GET", f"/catalog/blueprints/{prod['blueprint_id']}.json")
            blanks[prod["blueprint_id"]] = bp
            desc = " ".join(str(bp.get("description", "")).replace("<", " <").split())
            lines.append(f"  - BLANK {bp.get('title')} | {bp.get('brand')} {bp.get('model')} | {desc[:700]}")
        lines.append(f"  - blank {prod['blueprint_id']} / provider {prod['print_provider_id']}, "
                     "DPI " + ", ".join(f"{pos} {d}" + (" (LOW)" if d < 150 else "") for pos, d in sorted(set(dpis))))
        on = [v for v in prod.get("variants", []) if v.get("is_enabled")]
        sold = [v for v in on if row["printify_color"].lower() in str(v.get("title", "")).lower()]
        costs = sorted({v.get("cost", 0) for v in sold})
        lines.append(f"  - {len(sold)} enabled {row['printify_color']} variants "
                     f"({', '.join(v['title'].split(' / ')[-1] for v in sold)}); "
                     f"cost ${costs[0]/100:.2f}-${costs[-1]/100:.2f}" if costs else
                     f"  - NO enabled variants in {row['printify_color']} ({len(on)} enabled in total)")
        bad_sizes = [v["title"] for v in sold if not v.get("is_available", True)]
        if bad_sizes:
            lines.append(f"  - out of stock at provider: {', '.join(bad_sizes)}")
        if bad and fix:
            areas = [{
                "variant_ids": a["variant_ids"],
                "placeholders": [{"position": ph["position"], "images": [
                    {k: img[k] for k in ("id", "x", "y", "scale", "angle") if k in img}
                    for img in ph.get("images", [])]} for ph in a.get("placeholders", []) if ph.get("images")],
                **({"background": a["background"]} if a.get("background") else {}),
            } for a in prod["print_areas"]]
            call("PUT", f"/shops/{shop}/products/{pid}.json", {"print_areas": areas})
            changed.append(row["id"])

        # Mockups: the default picture plus one per camera angle, for the garment color we sell.
        color_vids = set()
        for v in prod.get("variants", []):
            if v.get("is_enabled") and row["printify_color"].lower() in str(v.get("title", "")).lower():
                color_vids.add(v["id"])
        seen, n = set(), 0
        for im in prod.get("images", []):
            pos = im.get("position", "")
            if pos in seen or (color_vids and not color_vids & set(im.get("variant_ids", []))):
                continue
            seen.add(pos)
            n += 1
            try:
                req = urllib.request.Request(im["src"], headers={"User-Agent": "MemeCritterMart-Setup"})
                with urllib.request.urlopen(req, timeout=60) as res:
                    (out / f"{row['id']}__{n}_{pos or 'view'}.jpg").write_bytes(res.read())
            except Exception as e:  # a missing picture shouldn't stop the check
                lines.append(f"  - couldn't download mockup {pos}: {e}")
            if n >= 4:
                break

    if fix:
        lines += ["", f"Fixed {len(changed)} products: {', '.join(changed) or 'none'}. "
                  "Printify redraws their mockups in a minute or two."]
    report = "\n".join(lines)
    print(report)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as f:
            f.write(report + "\n")


if __name__ == "__main__":
    main()
