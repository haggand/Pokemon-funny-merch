#!/usr/bin/env python3
"""Give the checkout worker somewhere to keep its visit counts.

Usage (deploy workflow): CLOUDFLARE_API_TOKEN=... CLOUDFLARE_ACCOUNT_ID=... python3 tools/kv_setup.py

Finds (or creates once) the Cloudflare KV namespace "meme-critter-events" and
adds it to worker/wrangler.toml as the EVENTS binding. Never fails the deploy:
if the Cloudflare token can't manage KV, it prints a warning and checkout
keeps working, just without visit counts.
"""
import json
import os
import urllib.request

TITLE = "meme-critter-events"
TOML = os.path.join(os.path.dirname(__file__), "..", "worker", "wrangler.toml")


def call(method, path, data=None):
    acct = os.environ["CLOUDFLARE_ACCOUNT_ID"]
    req = urllib.request.Request(
        f"https://api.cloudflare.com/client/v4/accounts/{acct}/storage/kv/namespaces{path}",
        data=json.dumps(data).encode() if data else None, method=method)
    req.add_header("Authorization", f"Bearer {os.environ['CLOUDFLARE_API_TOKEN']}")
    req.add_header("Content-Type", "application/json")
    with urllib.request.urlopen(req) as res:
        return json.load(res)


def main():
    try:
        found = None
        page = 1
        while not found:
            res = call("GET", f"?per_page=100&page={page}")
            found = next((n for n in res["result"] if n["title"] == TITLE), None)
            info = res.get("result_info") or {}
            if found or page >= (info.get("total_pages") or 1):
                break
            page += 1
        if not found:
            found = call("POST", "", {"title": TITLE})["result"]
            print(f"Created KV namespace {TITLE} ({found['id']})")
        else:
            print(f"Using KV namespace {TITLE} ({found['id']})")
    except Exception as e:  # noqa: BLE001 - never block the deploy
        detail = getattr(e, "read", lambda: b"")().decode(errors="replace")[:300]
        print(f"::warning::Visit counter is off: couldn't set up Cloudflare KV ({e} {detail}). "
              "Give the Cloudflare API token 'Workers KV Storage: Edit' to turn it on.")
        return
    with open(TOML, "a") as f:
        f.write(f'\n# Visit counter (added by tools/kv_setup.py at deploy time)\n'
                f'[[kv_namespaces]]\nbinding = "EVENTS"\nid = "{found["id"]}"\n')


if __name__ == "__main__":
    main()
