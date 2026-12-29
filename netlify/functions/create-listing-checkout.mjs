// These Stripe prices are £9.99 a month and £99 a year, for food and drink only.
// Accommodation is £19.99 a month or £199 a year and pays through listing-pages.js.
// Every other business type is £4.99 a month or £49.99 a year and needs its own
// Stripe prices before checkout can take payment for it.
const PRICE_IDS = Object.freeze({
  monthly: "price_1Un24TEwBAVN92hMbp9FlmqT",
  yearly: "price_1Un25REwBAVN92hMSivAsmtn"
});

// Keys match the business_type value on each listing form; values are the page to return to.
const LISTING_PAGES = new Map([
  ["food-drink", "/list-your-business/food-and-drink/"]
]);

const ALLOWED_ORIGINS = new Set([
  "https://surfbooker.com",
  "https://www.surfbooker.com",
  "https://preview.surfbooker.com"
]);

export async function handler(event) {
  if (event.httpMethod !== "POST") return json(405, { error: "Method not allowed" });

  // The public listing launch is enquiry-only. Setting a key alone must not enable checkout.
  if (process.env.SURFBOOKER_STRIPE_CHECKOUT_ENABLED !== "true") {
    return json(503, { error: "Online payments are paused." });
  }

  const secret = process.env.STRIPE_SECRET_KEY || "";
  if (!secret.startsWith("sk_")) {
    return json(503, { error: "Stripe checkout is not configured yet." });
  }

  let body;
  try { body = event.body ? JSON.parse(event.body) : {}; }
  catch { return json(400, { error: "Invalid request." }); }

  const billing = body?.billing === "yearly" ? "yearly" : body?.billing === "monthly" ? "monthly" : "";
  if (!billing) return json(400, { error: "Choose monthly or yearly billing." });

  const listingPage = LISTING_PAGES.get(body?.businessType);
  if (!listingPage) {
    return json(503, { error: "Online payment is not set up for this business type yet." });
  }

  const email = typeof body?.email === "string" ? body.email.trim().slice(0, 254) : "";
  const businessName = typeof body?.businessName === "string" ? body.businessName.trim().slice(0, 120) : "";
  if (!email || !businessName) return json(400, { error: "Business name and email are required." });

  const requestedOrigin = event.headers?.origin || "";
  const origin = ALLOWED_ORIGINS.has(requestedOrigin) ? requestedOrigin : "https://surfbooker.com";

  const params = new URLSearchParams();
  params.set("mode", "subscription");
  params.set("line_items[0][price]", PRICE_IDS[billing]);
  params.set("line_items[0][quantity]", "1");
  params.set("customer_email", email);
  params.set("success_url", origin + listingPage + "?payment=success&session_id={CHECKOUT_SESSION_ID}");
  params.set("cancel_url", origin + listingPage + "?payment=cancelled");
  params.set("allow_promotion_codes", "true");
  params.set("subscription_data[metadata][surfbooker_plan]", "featured");
  params.set("subscription_data[metadata][billing_frequency]", billing);
  params.set("subscription_data[metadata][business_name]", businessName);
  params.set("metadata[surfbooker_plan]", "featured");
  params.set("metadata[billing_frequency]", billing);
  params.set("metadata[business_name]", businessName);

  const response = await fetch("https://api.stripe.com/v1/checkout/sessions", {
    method: "POST",
    headers: {
      Authorization: "Bearer " + secret,
      "Content-Type": "application/x-www-form-urlencoded"
    },
    body: params.toString()
  });

  const session = await response.json();
  if (!response.ok || !session?.url) {
    console.error("Stripe Checkout error", session?.error?.type || response.status);
    return json(502, { error: "Checkout could not be started. Please try again." });
  }

  return json(200, { url: session.url });
}

function json(statusCode, body) {
  return {
    statusCode,
    headers: {
      "Content-Type": "application/json; charset=utf-8",
      "Cache-Control": "no-store"
    },
    body: JSON.stringify(body)
  };
}
