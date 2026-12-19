#!/usr/bin/env python3
"""Print visits, game plays, add-to-carts, checkouts and paid orders by source.

Usage: STRIPE_SECRET_KEY=sk_... python3 tools/traffic_report.py [days]

Asks the checkout worker's /stats page (its address is read from the live
site) and prints a table. Also writes it to $GITHUB_STEP_SUMMARY in Actions.
"""
import hashlib
import json
import os
import re
import sys
import urllib.request

SITE = os.environ.get("SITE_URL", "https://memecrittermart.com/")
EVENTS = [("visit", "Visits"), ("game", "Game plays"), ("win", "Game wins"), ("cart", "Add to cart"), ("checkout", "Checkout clicks")]


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "MemeCritterMart-Report"})
    with urllib.request.urlopen(req, timeout=30) as res:
        return res.read().decode()


def main():
    days = int(sys.argv[1]) if len(sys.argv) > 1 else 2
    worker = os.environ.get("CHECKOUT_API_URL") or re.search(r'const CHECKOUT_URL = "([^"]+)"', get(SITE)).group(1)
    key = hashlib.sha256(("mcm-stats:" + os.environ["STRIPE_SECRET_KEY"]).encode()).hexdigest()[:32]
    data = json.loads(get(f"{worker}/stats?days={days}&key={key}"))
    print("RAW_STATS " + json.dumps(data))

    lines = [f"## Shop traffic, last {days} day(s) (New York time)", ""]
    if not data["tracking"]:
        lines += ["⚠️ Visit counter isn't on yet (no KV storage). Orders below still come from Stripe.", ""]
    sources = sorted({s for d in data["days"] for s in list(data["counts"].get(d, {})) + list(data["orders"].get(d, {}))})
    header = "| Day | Source | " + " | ".join(n for _, n in EVENTS) + " | Paid orders | Revenue |"
    lines += [header, "|" + "---|" * (len(EVENTS) + 4)]
    rows = 0
    for d in data["days"]:
        for s in sources:
            c = data["counts"].get(d, {}).get(s, {})
            o = data["orders"].get(d, {}).get(s, {"orders": 0, "revenue": 0})
            if not c and not o["orders"]:
                continue
            lines.append(f"| {d} | {s} | " + " | ".join(str(c.get(e, 0)) for e, _ in EVENTS)
                         + f" | {o['orders']} | ${o['revenue']:.2f} |")
            rows += 1
    if not rows:
        lines.append("| | (nothing yet) | " + " | ".join("0" for _ in EVENTS) + " | 0 | $0.00 |")
    signups = data.get("signups", {})
    if "subscriberTotal" in data:
        new = {l: sum(signups.get(d, {}).get(l, 0) for d in data["days"]) for l in ("news", "early")}
        lines += ["", f"**Email signups:** {new['news']} new Critter Club, {new['early']} new early access "
                  f"in this window; {data['subscriberTotal']} saved in total (run the Email signups workflow for the list)."]
    text = "\n".join(lines)
    print(text)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as f:
            f.write(text + "\n")


if __name__ == "__main__":
    main()
