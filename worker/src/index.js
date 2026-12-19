/**
 * Meme Critter Mart checkout worker (Cloudflare Workers, no dependencies).
 *
 *   POST /checkout        cart from the site -> Stripe Checkout Session URL
 *   POST /stripe-webhook  Stripe "checkout completed" -> Printify order
 *   GET  /health          shows which settings are missing (no secrets)
 *   POST /t               counts a visit / game play / checkout from the site (no personal data)
 *   GET  /stats?key=..    daily counts by source (Instagram, TikTok, ...) + paid orders
 *   POST /signup          saves an email from the newsletter / early-access forms
 *   GET  /subscribers?key=..  every saved email (same key as /stats)
 *
 * Prices, names and Printify product ids come from catalog.json, which
 * build.py writes from data/products.csv and data/printify.csv. The browser
 * only sends product ids, sizes and quantities, so nobody can change a price.
 *
 * Secrets (set by the GitHub workflow): STRIPE_SECRET_KEY, PRINTIFY_API_TOKEN,
 * PRINTIFY_SHOP_ID. Plain settings live in wrangler.toml [vars].
 */
import CATALOG from "../catalog.json";

const STRIPE = "https://api.stripe.com/v1";
const PRINTIFY = "https://api.printify.com/v1";
const STRIPE_VERSION = "2024-06-20";
const MAX_QTY = 10;

export default {
  // Every 10 minutes: send any of our paid orders still waiting in Printify to production.
  async scheduled(event, env, ctx) {
    ctx.waitUntil(releaseHeldOrders(env));
  },

  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    const cors = corsHeaders(request, env);
    if (request.method === "OPTIONS") return new Response(null, { status: 204, headers: cors });
    try {
      if (url.pathname === "/checkout" && request.method === "POST") return await checkout(request, env, cors);
      if (url.pathname === "/stripe-webhook" && request.method === "POST") return await webhook(request, env, ctx);
      if (url.pathname === "/health") return json(health(env), 200, cors);
      if (url.pathname === "/t" && request.method === "POST") return await trackEvent(request, env, cors);
      if (url.pathname === "/stats") return await stats(url, env);
      if (url.pathname === "/signup" && request.method === "POST") return await signup(request, env, cors);
      if (url.pathname === "/subscribers") return await subscribers(url, env);
      return json({ error: "Not found" }, 404, cors);
    } catch (err) {
      console.error(err && err.stack || err);
      return json({ error: err.publicMessage || "Something went wrong. Please try again." }, err.status || 500, cors);
    }
  },
};

/* ------------------------------------------------------------------ helpers */

function fail(message, status = 400) {
  const e = new Error(message);
  e.publicMessage = message;
  e.status = status;
  return e;
}

function json(body, status = 200, headers = {}) {
  return new Response(JSON.stringify(body), { status, headers: { "content-type": "application/json", ...headers } });
}

function allowedOrigins(env) {
  return (env.ALLOWED_ORIGINS || "").split(",").map(s => s.trim()).filter(Boolean);
}

function corsHeaders(request, env) {
  const origin = request.headers.get("origin");
  if (!origin || !allowedOrigins(env).includes(origin)) return {};
  return {
    "access-control-allow-origin": origin,
    "access-control-allow-methods": "POST, GET, OPTIONS",
    "access-control-allow-headers": "content-type",
    "vary": "origin",
  };
}

function health(env) {
  const missing = ["STRIPE_SECRET_KEY", "PRINTIFY_API_TOKEN", "PRINTIFY_SHOP_ID"].filter(k => !env[k]);
  const unmapped = Object.values(CATALOG.products).filter(p => !p.printifyProductId).map(p => p.id);
  return {
    ok: missing.length === 0 && unmapped.length === 0,
    stripeMode: (env.STRIPE_SECRET_KEY || "").startsWith("sk_live_") ? "live" : "test",
    missingSettings: missing,
    productsWithoutPrintifyId: unmapped,
  };
}

/** Flatten {a: {b: 1}, c: [x]} into Stripe's form encoding: a[b]=1&c[0]=x */
function form(obj, prefix = "", out = new URLSearchParams()) {
  for (const [k, v] of Object.entries(obj)) {
    if (v === undefined || v === null) continue;
    const key = prefix ? `${prefix}[${k}]` : k;
    if (typeof v === "object") form(v, key, out);
    else out.append(key, String(v));
  }
  return out;
}

async function stripe(env, method, path, body) {
  const res = await fetch(STRIPE + path, {
    method,
    headers: {
      authorization: `Bearer ${env.STRIPE_SECRET_KEY}`,
      "stripe-version": STRIPE_VERSION,
      ...(body ? { "content-type": "application/x-www-form-urlencoded" } : {}),
    },
    body: body ? form(body).toString() : undefined,
  });
  const data = await res.json();
  if (!res.ok) {
    const e = new Error(`Stripe ${method} ${path}: ${res.status} ${data.error && data.error.message}`);
    e.stripeStatus = res.status;
    throw e;
  }
  return data;
}

async function printify(env, method, path, body) {
  const res = await fetch(PRINTIFY + path, {
    method,
    headers: {
      authorization: `Bearer ${env.PRINTIFY_API_TOKEN}`,
      "content-type": "application/json;charset=utf-8",
      "user-agent": "MemeCritterMart-Checkout",
    },
    body: body ? JSON.stringify(body) : undefined,
  });
  const text = await res.text();
  if (!res.ok) throw new Error(`Printify ${method} ${path}: ${res.status} ${text.slice(0, 500)}`);
  return text ? JSON.parse(text) : {};
}

async function sendToProduction(env, orderId, delays) {
  for (let i = 0; i <= delays.length; i++) {
    try {
      await printify(env, "POST", `/shops/${env.PRINTIFY_SHOP_ID}/orders/${orderId}/send_to_production.json`);
      console.log("Printify order sent to production:", orderId);
      return true;
    } catch (e) {
      console.warn(`send_to_production try ${i + 1} failed for ${orderId}:`, e.message);
      if (i < delays.length) await new Promise(r => setTimeout(r, delays[i]));
    }
  }
  return false;
}

/** Our orders (label MCM-..., from a live Stripe checkout) that sit "on hold" go to production. */
function isOurOrder(o) {
  const m = o.metadata || {};
  return String(m.shop_order_label || o.label || "").startsWith("MCM-")
    || String(m.shop_order_id || o.external_id || "").startsWith("cs_live_");
}

async function releaseHeldOrders(env) {
  if (env.SEND_TO_PRODUCTION === "false" || !env.PRINTIFY_API_TOKEN || !env.PRINTIFY_SHOP_ID) return;
  const list = await printify(env, "GET", `/shops/${env.PRINTIFY_SHOP_ID}/orders.json?limit=10&page=1`);
  const minAge = 3 * 60 * 1000;
  for (const o of list.data || []) {
    const age = Date.now() - Date.parse(String(o.created_at || "").replace(" ", "T"));
    if (o.status === "on-hold" && isOurOrder(o) && age > minAge) {
      await sendToProduction(env, o.id, []);
    }
  }
}

/* ------------------------------------------------------------------ checkout */

async function ensureCoupon(env, code, percent) {
  try {
    await stripe(env, "GET", `/coupons/${encodeURIComponent(code)}`);
  } catch (e) {
    if (e.stripeStatus !== 404) throw e;
    await stripe(env, "POST", "/coupons", { id: code, name: `${code} (${percent}% off)`, percent_off: percent, duration: "once" });
  }
}

function returnBase(body, env) {
  // The site tells us its own address so the shopper lands back on the same page.
  // Only accept addresses on our own domains.
  try {
    const u = new URL(body.returnUrl);
    if (allowedOrigins(env).includes(u.origin)) return u.origin + u.pathname;
  } catch (_) { /* fall through */ }
  return env.SITE_URL;
}

async function checkout(request, env, cors) {
  if (!env.STRIPE_SECRET_KEY) throw fail("Checkout isn't switched on yet.", 503);
  const body = await request.json().catch(() => ({}));
  const items = Array.isArray(body.items) ? body.items.slice(0, 30) : [];

  const lines = [];
  let subtotal = 0;
  for (const it of items) {
    const p = CATALOG.products[it && it.id];
    const qty = Math.floor(Number(it && it.qty));
    if (!p || !p.sizes.includes(it.size) || !(qty >= 1)) throw fail("Your cart has an item we don't sell anymore. Please remove it and try again.");
    if (!p.printifyProductId) throw fail(`${p.name} isn't available to order yet. Please remove it and try again.`);
    const now = Date.now();
    if (p.saleEnds && now >= Date.parse(p.saleEnds)) throw fail(`${p.name} was a limited drop and it's sold out now. Please remove it and try again.`);
    if (p.saleOpens && now < Date.parse(p.saleOpens)) throw fail(`${p.name} isn't out yet. It drops soon!`);
    const q = Math.min(qty, MAX_QTY);
    subtotal += p.priceCents * q;
    lines.push({
      quantity: q,
      price_data: {
        currency: CATALOG.currency,
        unit_amount: p.priceCents,
        product_data: {
          name: `${p.name} (${it.size})`,
          description: p.description.slice(0, 300),
          ...(p.imageUrl ? { images: [p.imageUrl] } : {}),
          metadata: { product_id: p.id, size: it.size },
        },
      },
    });
  }
  if (!lines.length) throw fail("Your cart is empty.");

  const promo = String(body.promo || "").trim().toUpperCase();
  const discount = CATALOG.promo && promo === CATALOG.promo.code ? CATALOG.promo : null;
  if (discount) await ensureCoupon(env, discount.code, discount.percent);

  const afterDiscount = discount ? Math.round(subtotal * (100 - discount.percent) / 100) : subtotal;
  const freeShip = afterDiscount >= CATALOG.shipping.freeOverCents;
  const base = returnBase(body, env);
  const join = base.includes("?") ? "&" : "?";

  const session = await stripe(env, "POST", "/checkout/sessions", {
    mode: "payment",
    line_items: lines,
    discounts: discount ? [{ coupon: discount.code }] : undefined,
    shipping_address_collection: { allowed_countries: (env.SHIP_COUNTRIES || "US").split(",").map(s => s.trim()) },
    shipping_options: [{
      shipping_rate_data: {
        type: "fixed_amount",
        display_name: freeShip ? "Free shipping" : "Standard shipping",
        fixed_amount: { amount: freeShip ? 0 : CATALOG.shipping.costCents, currency: CATALOG.currency },
        delivery_estimate: { minimum: { unit: "business_day", value: 5 }, maximum: { unit: "business_day", value: 12 } },
      },
    }],
    phone_number_collection: { enabled: true },
    billing_address_collection: "auto",
    automatic_tax: env.STRIPE_AUTOMATIC_TAX === "true" ? { enabled: true } : undefined,
    metadata: { shop: "meme-critter-mart", source: cleanSource(body.source) || "unknown" },
    success_url: `${base}${join}order=success&session_id={CHECKOUT_SESSION_ID}`,
    cancel_url: `${base}${join}order=cancelled`,
  });
  return json({ url: session.url }, 200, cors);
}

/* ------------------------------------------------------------------ webhook */

/**
 * We don't trust the webhook body. We take the event id from it and fetch that
 * event straight from Stripe with our secret key, so a faked request can't
 * create orders. (This is why no webhook signing secret is needed.)
 */
async function webhook(request, env, ctx) {
  const posted = await request.json().catch(() => ({}));
  if (!posted.id || !String(posted.id).startsWith("evt_")) return json({ error: "bad event" }, 400);
  const event = await stripe(env, "GET", `/events/${encodeURIComponent(posted.id)}`);

  const wanted = ["checkout.session.completed", "checkout.session.async_payment_succeeded"];
  if (!wanted.includes(event.type)) return json({ ignored: event.type });
  const session = event.data.object;
  if (session.metadata && session.metadata.shop && session.metadata.shop !== "meme-critter-mart") return json({ ignored: "other shop" });
  if (session.payment_status !== "paid") return json({ waiting: session.payment_status });

  const result = await fulfil(env, session.id, event.livemode, ctx);
  return json(result);
}

function sizeMatches(part, size) {
  const norm = s => s.trim().toUpperCase().replace(/^XXL$/, "2XL").replace(/^XXXL$/, "3XL");
  // Stickers: the shop's "3 in" matches Printify's square sizes such as 3" × 3" or 3x3.
  const inches = String(size).trim().match(/^(\d+(?:\.\d+)?) ?in$/i);
  if (inches) {
    const m = part.trim().match(/^(\d+(?:\.\d+)?)\s*(?:["″]|in\b|[x×]\s*\d)/i);
    return !!m && Number(m[1]) === Number(inches[1]);
  }
  return norm(part) === norm(size);
}

async function findVariant(env, p, size, cache) {
  if (!cache[p.printifyProductId]) {
    cache[p.printifyProductId] = await printify(env, "GET", `/shops/${env.PRINTIFY_SHOP_ID}/products/${p.printifyProductId}.json`);
  }
  const variants = (cache[p.printifyProductId].variants || []).filter(v => v.is_enabled !== false);
  const matches = variants.filter(v => String(v.title || "").split("/").some(part => sizeMatches(part, size)));
  const color = (p.printifyColor || "").toLowerCase();
  const pick = (color && matches.find(v => v.title.toLowerCase().includes(color))) || matches[0];
  if (!pick) throw new Error(`No enabled Printify variant for ${p.id} size ${size} (product ${p.printifyProductId})`);
  return pick.id;
}

async function fulfil(env, sessionId, livemode, ctx) {
  const session = await stripe(env, "GET", `/checkout/sessions/${sessionId}?expand[]=payment_intent`);
  const pi = session.payment_intent;
  if (pi && pi.metadata && pi.metadata.printify_order_id) {
    return { alreadyFulfilled: pi.metadata.printify_order_id }; // Stripe retried; don't double-order
  }

  const items = await stripe(env, "GET", `/checkout/sessions/${sessionId}/line_items?limit=100&expand[]=data.price.product`);
  const cache = {};
  const lineItems = [];
  for (const li of items.data) {
    const meta = li.price.product.metadata || {};
    const p = CATALOG.products[meta.product_id];
    if (!p || !p.printifyProductId) throw new Error(`Paid item ${meta.product_id} has no Printify product id`);
    lineItems.push({
      product_id: p.printifyProductId,
      variant_id: await findVariant(env, p, meta.size, cache),
      quantity: li.quantity,
    });
  }

  const ship = (session.collected_information && session.collected_information.shipping_details) || session.shipping_details || {};
  const addr = ship.address || {};
  const nameParts = String(ship.name || (session.customer_details && session.customer_details.name) || "Customer").trim().split(/\s+/);
  const order = {
    external_id: session.id,
    label: `MCM-${session.id.slice(-8)}`,
    line_items: lineItems,
    shipping_method: 1,
    send_shipping_notification: true,
    address_to: {
      first_name: nameParts[0],
      last_name: nameParts.slice(1).join(" ") || "-",
      email: session.customer_details && session.customer_details.email,
      phone: (session.customer_details && session.customer_details.phone) || "",
      country: addr.country,
      region: addr.state || "",
      address1: addr.line1,
      address2: addr.line2 || "",
      city: addr.city,
      zip: addr.postal_code,
    },
  };

  if (!livemode && env.PRINTIFY_ORDERS_IN_TEST_MODE !== "true") {
    // Stripe test payment: check the products and sizes match Printify, but
    // don't place a real (billed) Printify order.
    console.log("TEST MODE dry run, Printify order not placed:", JSON.stringify(order));
    return { testMode: true, wouldOrder: order.line_items };
  }

  const created = await printify(env, "POST", `/shops/${env.PRINTIFY_SHOP_ID}/orders.json`, order);
  if (env.SEND_TO_PRODUCTION !== "false") {
    // Printify needs a few seconds to price a new order before it can go to
    // production, so retry in the background. The 10-minute cron catches the rest.
    const sending = sendToProduction(env, created.id, [3000, 6000, 12000]);
    if (ctx && ctx.waitUntil) ctx.waitUntil(sending); else await sending;
  }
  if (pi && pi.id) await stripe(env, "POST", `/payment_intents/${pi.id}`, { metadata: { printify_order_id: created.id } });
  return { printifyOrderId: created.id };
}

/* ------------------------------------------------------------------ visit counter */

// Counts live in the EVENTS KV namespace (set up by the deploy workflow).
// One key per event, so two visits at once never overwrite each other:
//   e:<day>:<source>:<event>:<random>   kept 120 days, value empty.
const EVENTS = ["visit", "game", "win", "cart", "checkout"];
const KEEP_SECONDS = 120 * 86400;

function cleanSource(s) {
  const v = String(s || "").toLowerCase().replace(/[^a-z0-9_-]/g, "").slice(0, 20);
  return v || "";
}

/** Shop day in New York time, e.g. 2026-12-13. */
function shopDay(ms) {
  return new Intl.DateTimeFormat("en-CA", { timeZone: "America/New_York", year: "numeric", month: "2-digit", day: "2-digit" }).format(new Date(ms));
}

async function trackEvent(request, env, cors) {
  const origin = request.headers.get("origin");
  if (!env.EVENTS || !origin || !allowedOrigins(env).includes(origin)) return new Response(null, { status: 204, headers: cors });
  const body = await request.json().catch(() => ({}));
  const event = EVENTS.includes(body.e) ? body.e : null;
  const source = cleanSource(body.s) || "direct";
  if (!event) return new Response(null, { status: 204, headers: cors });
  const key = `e:${shopDay(Date.now())}:${source}:${event}:${crypto.randomUUID().slice(0, 8)}`;
  try { await env.EVENTS.put(key, "", { expirationTtl: KEEP_SECONDS }); } catch (e) { console.warn("count failed:", e.message); }
  return new Response(null, { status: 204, headers: cors });
}

/** The stats key is derived from the Stripe key, so no extra secret is needed. */
async function statsKey(env) {
  const data = new TextEncoder().encode("mcm-stats:" + (env.STRIPE_SECRET_KEY || ""));
  const hash = await crypto.subtle.digest("SHA-256", data);
  return [...new Uint8Array(hash)].map(b => b.toString(16).padStart(2, "0")).join("").slice(0, 32);
}

async function stats(url, env) {
  if (!env.STRIPE_SECRET_KEY || url.searchParams.get("key") !== await statsKey(env)) return json({ error: "Not found" }, 404);
  const days = Math.min(Math.max(parseInt(url.searchParams.get("days") || "2", 10) || 2, 1), 31);
  const now = Date.now();
  const dayList = [];
  for (let i = days - 1; i >= 0; i--) {
    const d = shopDay(now - i * 86400000);
    if (!dayList.includes(d)) dayList.push(d);
  }

  const counts = {}; // day -> source -> event -> n
  if (env.EVENTS) {
    for (const day of dayList) {
      let cursor;
      do {
        const page = await env.EVENTS.list({ prefix: `e:${day}:`, cursor, limit: 1000 });
        for (const k of page.keys) {
          const [, d, source, event] = k.name.split(":");
          const bySource = (counts[d] = counts[d] || {});
          const byEvent = (bySource[source] = bySource[source] || {});
          byEvent[event] = (byEvent[event] || 0) + 1;
        }
        cursor = page.list_complete ? null : page.cursor;
      } while (cursor);
    }
  }

  // Paid orders from Stripe in the same window, grouped by where the shopper came from.
  const orders = {};
  const since = Math.floor((now - days * 86400000) / 1000);
  let startingAfter = "";
  for (let i = 0; i < 10; i++) {
    const page = await stripe(env, "GET", `/checkout/sessions?limit=100&status=complete&created[gte]=${since}${startingAfter ? `&starting_after=${startingAfter}` : ""}`);
    for (const s of page.data) {
      if (s.payment_status !== "paid" || (s.metadata && s.metadata.shop && s.metadata.shop !== "meme-critter-mart")) continue;
      const day = shopDay(s.created * 1000);
      const source = (s.metadata && s.metadata.source) || "unknown";
      const byDay = (orders[day] = orders[day] || {});
      const o = (byDay[source] = byDay[source] || { orders: 0, revenue: 0 });
      o.orders += 1;
      o.revenue += (s.amount_total || 0) / 100;
    }
    if (!page.has_more || !page.data.length) break;
    startingAfter = page.data[page.data.length - 1].id;
  }

  // Email signups in the same window (from the KV metadata, so no extra reads).
  const signups = {}; // day -> list -> n
  let subscriberTotal = 0;
  if (env.EVENTS) {
    for (const s of await allSubscribers(env)) {
      subscriberTotal += 1;
      for (const [list, at] of Object.entries(s.joined)) {
        const d = shopDay(Date.parse(at));
        if (!dayList.includes(d)) continue;
        const byList = (signups[d] = signups[d] || {});
        byList[list] = (byList[list] || 0) + 1;
      }
    }
  }

  return json({ timeZone: "America/New_York", days: dayList, tracking: Boolean(env.EVENTS), counts, orders, signups, subscriberTotal, stripeMode: env.STRIPE_SECRET_KEY.startsWith("sk_live_") ? "live" : "test" });
}

/* ------------------------------------------------------------------ email signups */

// Emails from the site's forms live in the EVENTS KV namespace, one key each,
// kept until deleted (Cloudflare dashboard > Workers KV shows them too):
//   sub:<email>   metadata {source, joined: {news|early: ISO time}}
const LISTS = ["news", "early"];
const EMAIL_RE = /^[^\s@<>",;]+@[^\s@<>",;]+\.[a-z]{2,}$/i;

async function signup(request, env, cors) {
  const origin = request.headers.get("origin");
  if (!origin || !allowedOrigins(env).includes(origin)) throw fail("Not allowed.", 403);
  if (!env.EVENTS) throw fail("Signups aren't switched on yet. Please try again later.", 503);
  const body = await request.json().catch(() => ({}));
  const email = String(body.email || "").trim().toLowerCase();
  if (email.length > 254 || !EMAIL_RE.test(email)) throw fail("That email doesn't look right. Mind checking it?");
  const list = LISTS.includes(body.list) ? body.list : "news";
  const key = "sub:" + email;
  const old = await env.EVENTS.getWithMetadata(key);
  const meta = (old && old.metadata) || { source: cleanSource(body.s) || "direct", joined: {} };
  if (!meta.joined[list]) meta.joined[list] = new Date().toISOString();
  await env.EVENTS.put(key, "", { metadata: meta });
  return json({ ok: true }, 200, cors);
}

async function allSubscribers(env) {
  const out = [];
  let cursor;
  do {
    const page = await env.EVENTS.list({ prefix: "sub:", cursor, limit: 1000 });
    for (const k of page.keys) {
      const m = k.metadata || {};
      out.push({ email: k.name.slice(4), source: m.source || "direct", joined: m.joined || {} });
    }
    cursor = page.list_complete ? null : page.cursor;
  } while (cursor);
  return out;
}

async function subscribers(url, env) {
  if (!env.STRIPE_SECRET_KEY || url.searchParams.get("key") !== await statsKey(env)) return json({ error: "Not found" }, 404);
  return json({ subscribers: env.EVENTS ? await allSubscribers(env) : [] });
}
