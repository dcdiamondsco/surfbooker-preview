// Deliberately separate from LADFOX and from browser code. Enable only on the Surfbooker Netlify project.
export const PRICES = Object.freeze({
  monthly: { id: "price_1Un24TEwBAVN92hMbp9FlmqT", amount: 999, interval: "month" },
  yearly: { id: "price_1Un25REwBAVN92hMSivAsmtn", amount: 9900, interval: "year" },
});
const PRODUCT = "prod_VofPgJqj0boxMz";
const origins = new Set(["https://surfbooker.com", "https://www.surfbooker.com", "https://preview.surfbooker.com"]);
const clean = (s, max) => typeof s === "string" ? s.trim().slice(0, max) : "";
function reply(code, body, origin) {
  return { statusCode: code, headers: {
    "Content-Type": "application/json; charset=utf-8",
    "Cache-Control": "no-store",
    "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type",
    Vary: "Origin",
    ...(origins.has(origin) ? { "Access-Control-Allow-Origin": origin } : {})
  }, body: body == null ? "" : JSON.stringify(body) };
}

export function makeHandler({ env = process.env, stripeFetch = fetch } = {}) {
  return async function(event) {
    const method = event.httpMethod;
    const headers = Object.fromEntries(Object.entries(event.headers || {}).map(([k, v]) => [k.toLowerCase(), v]));
    const origin = headers.origin || (method === "GET" && /^surfbooker\.com$/i.test(headers.host || "") ? "https://surfbooker.com" : "");
    if (!origins.has(origin)) return reply(403, { error: "This site cannot open Surfbooker checkout." }, origin);
    if (method === "OPTIONS") return reply(204, null, origin);
    if (method !== "POST" && method !== "GET") return reply(405, { error: "Method not allowed." }, origin);
    const key = env.SURFBOOKER_STRIPE_SECRET_KEY || "";
    const enabled = env.SURFBOOKER_STRIPE_CHECKOUT_ENABLED === "true" && /^(sk|rk)_live_/.test(key);
    if (method === "GET") return reply(200, { available: enabled }, origin);
    if (!enabled) return reply(503, { error: "Online checkout isn’t available yet. Please use the listing enquiry form." }, origin);
    if (!/^application\/json(?:;|$)/i.test(headers["content-type"] || "") || event.isBase64Encoded || !event.body || event.body.length > 7000) {
      return reply(400, { error: "Invalid checkout request." }, origin);
    }
    let data;
    try { data = JSON.parse(event.body); } catch { return reply(400, { error: "Invalid checkout request." }, origin); }
    if (!data || !Object.hasOwn(PRICES, data.billing)) return reply(400, { error: "Choose monthly or yearly billing." }, origin);
    const selected = PRICES[data.billing];
    if (data.priceId !== selected.id || !/^[a-z0-9-]{16,64}$/i.test(data.attemptId || "")) {
      return reply(400, { error: "Invalid checkout selection." }, origin);
    }
    const email = clean(data.email, 254), name = clean(data.name, 100), business = clean(data.business, 160);
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email) || !business || !name || data.honeypot) {
      return reply(400, { error: "Please check the business name, your name and your email address." }, origin);
    }

    const stripe = (path, opts = {}) => stripeFetch("https://api.stripe.com/v1" + path, {
      ...opts, headers: { Authorization: "Bearer " + key, ...opts.headers }, signal: AbortSignal.timeout(7000),
    });
    try {
      // Do not accept a browser-supplied amount, currency, cadence, product, or redirect.
      const lookup = await stripe("/prices/" + selected.id);
      const price = lookup.ok ? await lookup.json() : null;
      if (!price || price.id !== selected.id || price.product !== PRODUCT || !price.livemode || !price.active ||
          price.currency !== "gbp" || price.unit_amount !== selected.amount || price.type !== "recurring" ||
          price.recurring?.interval !== selected.interval || price.recurring?.interval_count !== 1 ||
          price.recurring?.usage_type !== "licensed") {
        return reply(503, { error: "This Featured price could not be verified. Please email hello@surfbooker.com." }, origin);
      }
      const params = new URLSearchParams({
        mode: "subscription",
        "line_items[0][price]": selected.id, "line_items[0][quantity]": "1",
        success_url: origin + "/list-your-school/?checkout=returned",
        cancel_url: origin + "/list-your-school/?checkout=cancelled",
        customer_email: email,
      });
      const metadata = {
        business, contact_name: name, region: clean(data.region, 120), location: clean(data.location, 120),
        business_type: clean(data.businessType, 80), website: clean(data.website, 220),
        contact_phone: clean(data.phone, 35), listing_note: clean(data.message, 480),
        listing_source: "surfbooker", billing: data.billing,
      };
      // Stripe retains the details needed to match the purchase to the listing intake; no payment data is handled here.
      for (const [k, v] of Object.entries(metadata)) {
        if (v) { params.set("metadata[" + k + "]", v); params.set("subscription_data[metadata][" + k + "]", v); }
      }
      const result = await stripe("/checkout/sessions", {
        method: "POST", headers: {
          "Content-Type": "application/x-www-form-urlencoded",
          "Idempotency-Key": "surfbooker-listing-" + data.attemptId,
        }, body: params.toString(),
      });
      const resultData = result.ok ? await result.json() : null;
      if (typeof resultData?.url !== "string" || new URL(resultData.url).origin !== "https://checkout.stripe.com") {
        return reply(502, { error: "Stripe Checkout could not open. Please try again or email hello@surfbooker.com." }, origin);
      }
      return reply(200, { url: resultData.url }, origin);
    } catch {
      return reply(502, { error: "Stripe Checkout could not open. Please try again or email hello@surfbooker.com." }, origin);
    }
  };
}

export const handler = makeHandler();
