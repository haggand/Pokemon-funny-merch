#!/usr/bin/env python3
"""Print the Printify shop id to use, looked up with PRINTIFY_API_TOKEN.

Used by the workflows when the PRINTIFY_SHOP_ID secret isn't set. Picks the
API / custom-integration store; with several stores, prefers one named like
the shop. The list of stores goes to stderr so it shows in the Actions log.
"""
import json
import os
import sys
import urllib.request

API = os.environ.get("PRINTIFY_API_BASE", "https://api.printify.com/v1")


def main():
    req = urllib.request.Request(f"{API}/shops.json")
    req.add_header("Authorization", f"Bearer {os.environ['PRINTIFY_API_TOKEN']}")
    req.add_header("User-Agent", "MemeCritterMart-Setup")
    with urllib.request.urlopen(req, timeout=60) as res:
        shops = json.load(res)
    for s in shops:
        print(f"Printify store: {s.get('title')} (id {s.get('id')}, channel {s.get('sales_channel')})", file=sys.stderr)
    if not shops:
        raise SystemExit("No Printify stores yet. In Printify: My stores -> Add new store -> API -> Create.")

    def score(s):
        channel = str(s.get("sales_channel", "")).lower()
        title = str(s.get("title", "")).lower()
        return (("api" in channel or "custom" in channel), ("critter" in title or "meme" in title))

    print(max(shops, key=score)["id"])


if __name__ == "__main__":
    main()
