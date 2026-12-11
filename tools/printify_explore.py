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
