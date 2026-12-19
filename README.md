# Meme Critter Mart 🛒

A colorful, playful static shop for funny critter merch: tees, hoodies, sweatpants and shorts, plus **Critter Catch**, a mini game that unlocks a 10% off code.

All characters (Blorbo, Sparky Toast, Derp Duck, Grumpus, Floppy Fish, Ghosty) and artwork are original and drawn in code, so there's no borrowed artwork, names or logos.

## How it works

- `data/products.csv` is the catalog. Edit it in any spreadsheet app (name, type, critter, color, slogan, price, sale price, badge, description).
- `python3 build.py` draws an SVG mock-up for each product and writes `site/index.html` with the catalog baked in. No dependencies beyond Python 3.
- `src/index.template.html` holds the page layout, styles and JavaScript (cart, quick view, game).
- `print-files/` gets print-ready artwork for each product (transparent SVG, 12 in wide for chest prints, 4 in for leg prints) to upload to a print-on-demand service. The designs follow Printful/Printify/Threadless DTG rules: one bold graphic, solid colors, no gradients or see-through areas, thick lines and big text.
- `site/` is the finished website. Open `site/index.html` in a browser to preview.

Valid `type` values: `tee`, `hoodie`, `sweatpants`, `shorts`. Valid `critter` values: `blorbo`, `toast`, `duck`, `rock`, `fish`, `ghost`.

## Monthly limited drops

Each month gets a themed drop that sells for a set window, then retires to the **Drop Vault** as sold out (print on demand, so there's never leftover stock).

- `data/drops.csv`: one row per drop: `id`, `name`, `tagline`, `starts`, `ends` (ISO dates with time zone, e.g. `2027-01-01T00:00:00-05:00`), `early_hours` (head start for subscribers), `early_code`, `accent` (section color).
- `data/drop-products.csv`: the drop's items: same columns as `products.csv` plus `drop` (the drop's `id`). Drop items are priced about $3–5 above regular.
- The page works out from the dates whether a drop is a sneak peek (countdown to launch), live (countdown to the end) or in the Vault, so it flips on its own without a rebuild.
- Print files land in `print-files/drops/<drop id>/`.

**New month checklist:** add a row to `drops.csv`, add 2–3 designs to `drop-products.csv`, run `python3 build.py`, render PNGs with `node tools/render_print_pngs.js <out-dir> print-files/drops/<drop id>`, upload them to your print provider, and push. Old drops stay in the CSVs so they show in the Vault.

**Early access:** email your subscribers the link `https://memecrittermart.com/?access=<early_code>` a day before launch. It unlocks buying `early_hours` before the public start. (The code lives in the page, so it's a fun perk, not real security.)

**Preview any date:** add `?now=2027-01-15` to the URL to see the site as it will look then.

## Email signups

Both the newsletter ("Critter Club") and the drop's "Get early access" form save emails for free in the checkout worker's KV storage, so no email tool account is needed:

- To see the list, run **Actions → Email signups**. The run's summary shows every email, which form it came from and which app brought the person in, and `subscribers.csv` is attached to the run, ready to import into any email tool later. The emails also show in Cloudflare under **Workers KV** (keys that start with `sub:`).
- The **Traffic report** shows how many new signups came in.
- Keep the repository private, because the run logs show the emails.

To send signups straight to an outside email tool instead, set `signup_action` in `data/settings.json` to its form URL (Kit: `https://app.kit.com/forms/<id>/subscriptions`, field `email_address`; Mailchimp: field `EMAIL`).

## Publishing on GitHub Pages

`.github/workflows/pages.yml` rebuilds and deploys the site on every push to `main`. One-time setup: in the repo go to **Settings → Pages → Build and deployment → Source** and pick **GitHub Actions**.

## Custom domain: memecrittermart.com

Because the site deploys with a GitHub Actions workflow, the domain is set in **Settings → Pages → Custom domain** (a `CNAME` file in the repo is ignored).

DNS records at your registrar:

| Type | Host | Value |
|---|---|---|
| A | @ | 185.199.108.153 |
| A | @ | 185.199.109.153 |
| A | @ | 185.199.110.153 |
| A | @ | 185.199.111.153 |
| AAAA | @ | 2606:50c0:8000::153 |
| AAAA | @ | 2606:50c0:8001::153 |
| AAAA | @ | 2606:50c0:8002::153 |
| AAAA | @ | 2606:50c0:8003::153 |
| CNAME | www | haggand.github.io |

Then enter `memecrittermart.com` as the custom domain, wait for the DNS check to pass, and tick **Enforce HTTPS**.

## Conversion features

- Announcement bar and free-shipping progress bar in the cart (nudges bigger orders)
- One clear primary CTA per section, sticky header with live cart count
- Size picker and add-to-cart right on each product card, plus quick-view modal
- New and Limited badges (only use a strike-through `compare_at` price if the item really sold at that price before)
- Gamified discount (Critter Catch) with copy/apply-to-cart for the code
- Reviews, perks, FAQ and newsletter signup
- Mobile-first layout, respects reduced-motion settings

## Taking real orders (Stripe + Printify)

How an order flows:

1. Shopper clicks **Checkout** → the site sends the cart (product ids, sizes, quantities, promo code) to a small Cloudflare Worker (`worker/`).
2. The worker looks up the real prices in `worker/catalog.json` (built from `data/products.csv`), applies **CRITTER10** (10% off) if the shopper won it, adds shipping ($5.99, free from $60 after discount, same rule as the cart) and opens a **Stripe Checkout** page.
3. Shopper pays on Stripe (cards, Apple Pay, Google Pay). Stripe emails the receipt and sends them back to the shop's "Order placed!" screen.
4. Stripe tells the worker the order is paid (webhook). The worker re-checks the payment with Stripe, picks the matching Printify variant by size, and creates the order in Printify, which prints and ships it with tracking emails.

Stripe **test** payments (keys starting `sk_test_`) only check the Printify product/size match and don't place a real Printify order. Switch to the `sk_live_` key to go live.

### One-time setup (about 30 minutes)

1. **Stripe:** sign up at stripe.com, finish account activation (business details + bank account). Copy the **Secret key** from Developers → API keys (start with the test key).
2. **Cloudflare (free):** sign up at cloudflare.com, open **Workers & Pages** once so it gives you a `workers.dev` subdomain. Create an API token at My Profile → API Tokens → *Edit Cloudflare Workers* template. Copy your **Account ID** from the Workers & Pages overview.
3. **Printify:** add a payment method (Printify bills you per order). Add a store of type **API** (My stores → Add new store → API). Create a token at Account → Connections → Personal access tokens (scopes: shops, products, orders). Your **shop id** is the number in the address bar when you open that store.
4. **GitHub secrets:** in this repo go to Settings → Secrets and variables → Actions → *New repository secret* and add:

   | Name | Value |
   |---|---|
   | `STRIPE_SECRET_KEY` | Stripe secret key (`sk_test_...` first, `sk_live_...` to go live) |
   | `CLOUDFLARE_API_TOKEN` | Cloudflare API token |
   | `CLOUDFLARE_ACCOUNT_ID` | Cloudflare account id |
   | `PRINTIFY_API_TOKEN` | Printify personal access token |
   | `PRINTIFY_SHOP_ID` | Optional: Printify API store id (looked up from the token if left out) |

   Never paste these keys into chat, code or the CSV files.
5. **Product ids:** easiest is **Actions → Create Printify products → Run workflow**. It uploads all designs, creates the products in your Printify API store, fills in `data/printify.csv` and redeploys. Then open each product in Printify to check the print placement. Or create them by hand and put each Printify product id in `data/printify.csv` (not secret). If a product comes in several colors, put the color name in `printify_color`. Products without an id can't be checked out.
6. Run **Actions → Deploy site to GitHub Pages → Run workflow**. It deploys the worker, connects the Stripe webhook, and turns the Checkout button on. Visit `https://meme-critter-checkout.<your-subdomain>.workers.dev/health` to see anything still missing.
7. Buy something with Stripe's test card `4242 4242 4242 4242`, then check the payment in Stripe. Happy? Swap `STRIPE_SECRET_KEY` to the live key and run the workflow again.

Settings such as shipping countries (`SHIP_COUNTRIES`, US only by default), auto-sending orders to production and Stripe Tax live in `worker/wrangler.toml`.

## Before launch

1. **Discount code:** the code lives in the page's JavaScript, so a savvy visitor could find it and skip the game. The worker creates the `CRITTER10` coupon in Stripe automatically.
2. **Sales tax:** turn on Stripe Tax in the Stripe dashboard, then set `STRIPE_AUTOMATIC_TAX = "true"` in `worker/wrangler.toml`.
3. **Reviews:** the three reviews are labelled samples. Replace them with real customer reviews (fake reviews break FTC rules).
4. **Newsletter:** fill in `data/settings.json` with your email tool's form URL (see Email signups).

## Traffic tracking (which app sends shoppers)

The page counts **visits, game plays, game wins, add-to-carts and checkout clicks** per source, with no cookies and no personal data. Source is worked out from the link tag (`?ref=ig`, `?ref=tt`, or `utm_source`), the Instagram/TikTok in-app browser, or the referring site. The first app that brought someone in keeps the credit for 7 days, and Stripe orders are tagged with it too (`metadata.source`).

- Counts are stored by the checkout worker in a Cloudflare KV namespace (`meme-critter-events`), which the deploy workflow creates on its own (`tools/kv_setup.py`). The Cloudflare API token needs **Workers KV Storage: Edit**; without it the deploy shows a warning and checkout still works.
- See the numbers: **Actions → Traffic report → Run workflow**. The table shows on the run's summary page (paid orders come straight from Stripe).
- Best links for bios: `memecrittermart.com/roast/TikTok` and `memecrittermart.com/roast/Instagram` open Roast Daily; `memecrittermart.com/TikTok` and `memecrittermart.com/Instagram` open the main page (no `#roast`). Any capitalization works via `site/404.html`. Each is a tiny page in `site/roast/<app>/index.html` that jumps to `/?utm_source=<app>&utm_medium=bio#roast`, so the visit lands on Roast Daily and counts under that app. `?ref=ig` / `?ref=tt` still work for captions.
