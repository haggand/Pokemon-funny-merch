#!/usr/bin/env python3
"""List premium Printify garments (garment-dyed, washed, embroidery) with providers,
colors and print positions. Read-only. Needs PRINTIFY_API_TOKEN.
Usage: python3 tools/printify_explore.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from printify_setup import call  # noqa: E402

WORDS = ("garment-dyed", "garment dyed", "vintage", "wash", "stone", "acid", "embroider", "pigment", "heavyweight")
KINDS = ("tee", "t-shirt", "hoodie", "hooded", "sweatpant", "jogger", "crewneck", "sweatshirt")

# EXPLORE_BLUEPRINTS="12882:217" prints full details (sizes, print area pixel sizes) for those blanks.
for spec in [x for x in os.environ.get("EXPLORE_BLUEPRINTS", "").split(",") if x.strip()]:
    bp, prov = (int(v) for v in spec.split(":"))
    v = call("GET", f"/catalog/blueprints/{bp}/print_providers/{prov}/variants.json")
    v = v.get("variants", v)
    print(f"\n## detail {bp} by {prov}: {len(v)} variants")
    for x in v:
        print("  ", x["id"], x.get("options"), [(ph["position"], ph.get("width"), ph.get("height")) for ph in x.get("placeholders", [])])
    try:
        ship = call("GET", f"/catalog/blueprints/{bp}/print_providers/{prov}/shipping.json")
        print("  shipping:", str(ship)[:600])
    except SystemExit as e:
        print("  shipping lookup failed", e)
# PRICE_PROBE="1908:99:Pigment Light Blue:front_center_chest|left_wrist;..." creates a throwaway draft
# product to read Printify's real cost for that blank + decoration combo, then deletes it.
import base64
from pathlib import Path
probes = [x for x in os.environ.get("PRICE_PROBE", "").split(";") if x.strip()]
if probes:
    shop = os.environ["PRINTIFY_SHOP_ID"].strip()
    png = next(Path(os.environ.get("PNG_DIR", ".")).glob("*.png"))
    img = call("POST", "/uploads/images.json", {"file_name": png.name, "contents": base64.b64encode(png.read_bytes()).decode()})
    for spec in probes:
        bp, prov, color, positions = spec.split(":")
        v = call("GET", f"/catalog/blueprints/{bp}/print_providers/{prov}/variants.json")
        v = [x for x in v.get("variants", v) if x["options"].get("color") == color][:5]
        made = call("POST", f"/shops/{shop}/products.json", {
            "title": "cost probe (auto-deleted)", "description": "probe", "blueprint_id": int(bp), "print_provider_id": int(prov),
            "variants": [{"id": x["id"], "price": 9999, "is_enabled": True} for x in v],
            "print_areas": [{"variant_ids": [x["id"] for x in v], "placeholders": [
                {"position": pos, "images": [{"id": img["id"], "x": 0.5, "y": 0.5, "scale": 0.6, "angle": 0}]} for pos in positions.split("|")]}]})
        costs = [x["cost"] for x in made.get("variants", []) if x.get("is_enabled") and x.get("cost")]
        print(f"PROBE {spec}: cost ${min(costs) / 100:.2f}-{max(costs) / 100:.2f}" if costs else f"PROBE {spec}: no cost returned")
        call("DELETE", f"/shops/{shop}/products/{made['id']}.json")
if os.environ.get("EXPLORE_BLUEPRINTS") or probes:
    sys.exit(0)

catalog = call("GET", "/catalog/blueprints.json")
hits = [b for b in catalog if any(w in b["title"].lower() for w in WORDS)
        and any(k in b["title"].lower() for k in KINDS)
        and not any(x in b["title"] for x in ("Kids", "Youth", "Toddler", "Baby", "AOP"))]
print(f"{len(hits)} premium-looking garments")
for b in hits:
    print(f"  {b['id']} {b['title']} | {b.get('brand')} {b.get('model')}")
detail = [b for b in hits if "embroider" in b["title"].lower()
          or any(w in b["title"].lower() for w in ("wash", "vintage", "pigment", "stone"))]
for b in detail[:45]:
    print(f"\n## {b['id']} {b['title']} | {b.get('brand')} {b.get('model')}")
    try:
        provs = call("GET", f"/catalog/blueprints/{b['id']}/print_providers.json")
    except SystemExit as e:
        print("  providers failed", e); continue
    for p in provs[:4]:
        try:
            v = call("GET", f"/catalog/blueprints/{b['id']}/print_providers/{p['id']}/variants.json")
        except SystemExit as e:
            print("  ", p["title"], "variants failed"); continue
        v = v.get("variants", v)
        colors = sorted({x.get("options", {}).get("color", "") for x in v})
        pos = sorted({ph["position"] for x in v[:3] for ph in x.get("placeholders", [])})
        print(f"  - {p['id']} {p['title']}: {len(v)} variants; positions {pos}; colors {colors[:25]}")
