#!/usr/bin/env python3
"""Print every email saved by the site's newsletter and early-access forms.

Usage: STRIPE_SECRET_KEY=sk_... python3 tools/subscribers.py

Asks the checkout worker's /subscribers page (same key as the traffic report)
and prints a table plus a CSV you can import into any email tool. In Actions
it also writes the table to the run's summary page and saves subscribers.csv
as a run artifact. Keep the repository private: run logs show the emails.
"""
import csv
import hashlib
import io
import json
import os
import re
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from traffic_report import SITE, get  # noqa: E402

LIST_NAMES = {"news": "Critter Club", "early": "Drop early access"}


def main():
    worker = os.environ.get("CHECKOUT_API_URL") or re.search(r'const CHECKOUT_URL = "([^"]+)"', get(SITE)).group(1)
    key = hashlib.sha256(("mcm-stats:" + os.environ["STRIPE_SECRET_KEY"]).encode()).hexdigest()[:32]
    subs = json.loads(get(f"{worker}/subscribers?key={key}"))["subscribers"]
    subs.sort(key=lambda s: min(s["joined"].values(), default=""))

    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["email", "lists", "source", "first_signed_up"])
    for s in subs:
        w.writerow([s["email"], " + ".join(LIST_NAMES.get(l, l) for l in sorted(s["joined"])),
                    s["source"], min(s["joined"].values(), default="")[:10]])
    csv_text = buf.getvalue()

    lines = [f"## Email signups: {len(subs)} total", ""]
    for l, name in LIST_NAMES.items():
        lines.append(f"- {name}: {sum(1 for s in subs if l in s['joined'])}")
    lines += ["", "| Email | Lists | Came from | Signed up |", "|---|---|---|---|"]
    for row in list(csv.reader(io.StringIO(csv_text)))[1:]:
        lines.append("| " + " | ".join(row) + " |")
    text = "\n".join(lines)
    print(text)
    with open(os.environ.get("SUBSCRIBERS_CSV", "subscribers.csv"), "w") as f:
        f.write(csv_text)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as f:
            f.write(text + "\n")


if __name__ == "__main__":
    main()
