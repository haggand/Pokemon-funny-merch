#!/usr/bin/env python3
"""Make sure Stripe sends "checkout completed" events to the checkout worker.

Usage: STRIPE_SECRET_KEY=sk_... python3 tools/stripe_webhook.py https://<worker>/stripe-webhook

Safe to run on every deploy: it only creates the webhook if it's missing.
The worker double-checks every event with Stripe's API, so no signing
secret has to be copied anywhere.
"""
import json
import os
import sys
import urllib.parse
import urllib.request

EVENTS = ["checkout.session.completed", "checkout.session.async_payment_succeeded"]


def call(method, path, data=None):
    body = urllib.parse.urlencode(data).encode() if data else None
    req = urllib.request.Request(f"https://api.stripe.com/v1{path}", data=body, method=method)
    req.add_header("Authorization", f"Bearer {os.environ['STRIPE_SECRET_KEY']}")
    with urllib.request.urlopen(req) as res:
        return json.load(res)


def main():
    url = sys.argv[1]
    existing = call("GET", "/webhook_endpoints?limit=100")["data"]
    for ep in existing:
        if ep["url"] == url:
            if ep["status"] != "enabled" or not set(EVENTS) <= set(ep["enabled_events"]):
                call("POST", f"/webhook_endpoints/{ep['id']}",
                     [("disabled", "false")] + [("enabled_events[]", e) for e in EVENTS])
                print(f"Updated Stripe webhook {ep['id']} -> {url}")
            else:
                print(f"Stripe webhook already set up -> {url}")
            return
    ep = call("POST", "/webhook_endpoints",
              [("url", url), ("description", "Meme Critter Mart: send paid orders to Printify")]
              + [("enabled_events[]", e) for e in EVENTS])
    print(f"Created Stripe webhook {ep['id']} -> {url}")


if __name__ == "__main__":
    main()
