# Surfbooker Featured Stripe Checkout

This is a standalone backend patch staged for the real Surfbooker Netlify project. **Do not merge this branch into GitHub Pages preview expecting it to run the function.** Copy or cherry-pick the three patch files into the source repository and branch actually deployed to surfbooker.com. The integration currently cannot write to SurfbookerUK/Surfbooker. Keep LADFOX separate.

- Product: `prod_VofPgJqj0boxMz`
- £9.99 monthly: `price_1Un24TEwBAVN92hMbp9FlmqT`
- £99 yearly: `price_1Un25REwBAVN92hMSivAsmtn`

Before accepting payments, verify the production Netlify project and source branch, and deploy the endpoint. In Netlify's Functions runtime, set secret `SURFBOOKER_STRIPE_SECRET_KEY` to the Surfbooker live Stripe key using the hosting interface. Do not copy that key into git or chat. It needs permission to read Prices and write Checkout Sessions. Set `SURFBOOKER_STRIPE_CHECKOUT_ENABLED=true` only once ready to accept money, and deploy. The endpoint is disabled by default.

From either approved Surfbooker domain, GET `/.netlify/functions/surfbooker-listing-checkout` reports availability. GitHub Pages preview points to that production endpoint and does not send live enquiries. When enabled it can open real Stripe Checkout; check the product, prices and recurring intervals on Stripe without entering payment details. The live listing page remains separate from the static preview until deliberately released.

Run the no-network regression tests with `node tests/surfbooker-listing-checkout.test.mjs`. Use the Stripe dashboard to review completed payments before publishing business listings. Stripe stores identifying intake details on the session/subscription. Checkout does not automatically publish or trigger a portal, cancellation workflow, or fulfilment. Unset the enable flag to stop new checkouts (existing subscriptions aren’t cancelled).
