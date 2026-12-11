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

Both the newsletter and the "Get early access" form post to the email tool set in `data/settings.json`:

- `signup_action`: the form URL from your email tool. With Kit (free up to 10,000 subscribers): create a form, choose "HTML" embed, and copy the `action="https://app.kit.com/forms/<id>/subscriptions"` URL. Mailchimp's embedded-form URL works too (set `signup_field` to `EMAIL`).
- `signup_field`: the email field name (`email_address` for Kit).

Until `signup_action` is filled in, signups only show a thank-you on screen and aren't saved.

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
- Sale prices with strike-through, Bestseller/New badges
- Gamified discount (Critter Catch) with copy/apply-to-cart for the code
- Reviews, perks, FAQ and newsletter signup
- Mobile-first layout, respects reduced-motion settings

## Before taking real orders

1. **Payments:** the Checkout button shows a placeholder. Easiest options: Stripe Payment Links / Stripe Checkout, a Shopify Buy Button, or move the catalog into Wix Stores.
2. **Printing:** connect a print-on-demand provider (e.g. Printful or Printify) so orders are printed and shipped automatically.
3. **Discount code:** the code lives in the page's JavaScript, so a savvy visitor could find it. Create `CRITTER10` in your payment provider and limit it to one use per customer.
4. **Reviews:** the three reviews are labelled samples. Replace them with real customer reviews (fake reviews break FTC rules).
5. **Newsletter:** fill in `data/settings.json` with your email tool's form URL (see Email signups).
