export async function handler(event) {
  if (event.httpMethod !== "GET") return json(405, { error: "Method not allowed" });

  const secret = process.env.STRIPE_SECRET_KEY || "";
  if (!secret.startsWith("sk_")) return json(503, { error: "Stripe is not configured." });

  const sessionId = event.queryStringParameters?.session_id || "";
  if (!/^cs_(test_|live_)?[A-Za-z0-9]+$/.test(sessionId)) return json(400, { error: "Invalid session." });

  const response = await fetch("https://api.stripe.com/v1/checkout/sessions/" + encodeURIComponent(sessionId), {
    headers: { Authorization: "Bearer " + secret }
  });
  const session = await response.json();
  if (!response.ok) return json(502, { error: "Unable to verify checkout." });

  const valid = session.status === "complete" && session.mode === "subscription" && session.metadata?.surfbooker_plan === "featured";
  return json(200, {
    verified: valid,
    billing: valid ? session.metadata?.billing_frequency || "" : ""
  });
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
