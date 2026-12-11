#!/usr/bin/env python3
"""List Printify garments of a kind and the pastel colors each print provider offers.

Usage: PRINTIFY_API_TOKEN=... python3 tools/printify_catalog_search.py sweatpants shorts

Writes a Markdown report to stdout (and the Actions job summary). All-over-print
(AOP) garments are listed separately: their fabric is printed, so any color works.
"""
import json
import os
import sys
import time
import urllib.error
import urllib.request

API = os.environ.get("PRINTIFY_API_BASE", "https://api.printify.com/v1")
KINDS = {
    "sweatpants": ["sweatpant", "jogger"],
    "shorts": ["short"],
}
SKIP = ("kids", "youth", "toddler", "baby", "infant", "dog", "pet", "board short", "swim", "bike short", "biker")
PASTEL = ("pink", "yellow", "lavender", "lilac", "mint", "orchid", "peach", "lemon", "butter", "banana", "daisy",
          "baby blue", "light blue", "sky", "aqua", "seafoam", "purple", "violet", "blush", "rose", "coral",
          "cream", "melon", "pistachio", "sage", "powder", "periwinkle", "cotton candy", "bubblegum", "lime")


def call(path):
    for attempt in range(5):
        req = urllib.request.Request(API + path)
        req.add_header("Authorization", f"Bearer {os.environ['PRINTIFY_API_TOKEN']}")
        req.add_header("User-Agent", "MemeCritterMart-Setup")
        try:
            with urllib.request.urlopen(req, timeout=60) as res:
                return json.load(res)
        except urllib.error.HTTPError as e:
            if e.code == 429 or e.code >= 500:
                time.sleep(3 * (attempt + 1))
                continue
            return None
    return None


def main():
    kinds = sys.argv[1:] or list(KINDS)
    catalog = call("/catalog/blueprints.json") or []
    lines = ["# Pastel options in the Printify catalog", ""]
    for kind in kinds:
        words = KINDS[kind]
        matches = [b for b in catalog
                   if any(w in b["title"].lower() for w in words)
                   and not any(s in b["title"].lower() for s in SKIP)]
        lines += [f"## {kind.title()} ({len(matches)} garments)", ""]
        aop = [b for b in matches if "aop" in b["title"].lower() or "all-over" in b["title"].lower()]
        regular = [b for b in matches if b not in aop]
        for b in regular:
            providers = call(f"/catalog/blueprints/{b['id']}/print_providers.json") or []
            found = []
            for prov in providers:
                data = call(f"/catalog/blueprints/{b['id']}/print_providers/{prov['id']}/variants.json") or {}
                colors = sorted({v.get("options", {}).get("color", "") for v in data.get("variants", [])})
                pastel = [c for c in colors if any(p in c.lower() for p in PASTEL)]
                if pastel:
                    found.append(f"  - **{prov['title']}** (provider {prov['id']}): {', '.join(pastel)}")
            if found:
                lines.append(f"- **{b['title']}** by {b.get('brand', '?')} {b.get('model', '')} (blueprint {b['id']})")
                lines += found
        if aop:
            lines += ["", f"All-over-print {kind} (fabric printed in ANY color, e.g. exact pastels):"]
            for b in aop:
                lines.append(f"- **{b['title']}** (blueprint {b['id']})")
        lines.append("")
    report = "\n".join(lines)
    print(report)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as f:
            f.write(report + "\n")


if __name__ == "__main__":
    main()
