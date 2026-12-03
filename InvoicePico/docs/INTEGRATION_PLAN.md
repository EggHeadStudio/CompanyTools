# Stripe / Firebase / Cloudflare -- safe staged integration

**Not deployed. Not activated. No real subscriptions or email/password accounts exist in v0.9.**

## Phase 1 — private local test (now)
- `src/stripe.js` has `BILLING_CONFIG.enabled=false`; all pricing is informational and demo profile switching remains local only.
- GitHub Pages serves a static application; no payment credentials appear in JS.
- Validate PDF, backup, mobile and document model before enabling payments.

## Phase 2 — verified identity
1. Create a Firebase Authentication project with Email Link or email/password + email verification. Disable unused auth providers.
2. Add front-end Firebase Auth only after selecting the desired consent/privacy and identity approach. Firebase auth data is stored at Firebase; invoice content remains local.
3. Add a real `getIdToken()` flow to the app's auth session, remove demo plan authorization from production, and check Firebase ID tokens on the Worker.
4. The Worker scaffold checks RSA-SHA256 signature and claims (`aud`, `iss`, `sub`, `iat`, `exp`, `auth_time`) against Google's published keys. Review security, revocation behavior, `email_verified`, and caching before launch.

## Phase 3 — Stripe Billing
1. Create prices for Simple (€2.99), Advanced (€4.99), Entrepreneur (€9.99), including annual versions if desired.
2. Use Stripe TEST mode first. Create a separate Cloudflare Worker and D1 database (not used by GitHub Pages itself).
3. Copy `integrations/cloudflare-worker/wrangler.example.jsonc` to `wrangler.jsonc`; fill frontend origin and full site return URL, Firebase project ID, D1 database ID and Stripe **price IDs**.
4. Store `STRIPE_SECRET_KEY` and `STRIPE_WEBHOOK_SECRET` as encrypted Cloudflare secrets, NEVER in the GitHub Pages source. Execute `schema.sql` on D1.
5. Configure a Stripe webhook URL `https://YOUR_WORKER_DOMAIN/api/stripe/webhook` with `checkout.session.completed`, `customer.subscription.created`, `customer.subscription.updated` and `customer.subscription.deleted` events.
6. Test failed payments, plan changes, duplicate deliveries, cancellations, refunds, webhook retries, subscription lifecycle, customer portal and browser retries.
7. Only then change `src/stripe.js` configuration and wire real Firebase-authenticated tokens into checkout/portal UI. **Do not trust client-side plan names or demo workspaces as proof of payment.**
8. Use `/api/entitlement` from the worker on real identity to gate paid capabilities; no invoice contents need to be sent for entitlement checks.
9. Enable sufficient logs, cost alerts, backup, D1 rate limits, privacy policies, taxes and legal review before taking any real payments.

## Checkout security
- The Worker selects Stripe prices on the server from an allowed list; browser never sends a trusted price or customer ID.
- The Worker verifies Firebase ID token before checkout, portal and entitlement endpoints.
- Stripe webhook signature is HMAC-SHA256 verified on the raw request body with an age window.
- Events are deduplicated by Stripe event ID in D1.
- The portal uses the server-side customer record matched to the authenticated user.
- The frontend remains free of Stripe secret keys, Firebase service account keys and D1 credentials.

## Cost safety
- GitHub Pages usage is subject to GitHub's published limits and terms; plan for Cloudflare Pages/Workers Static Assets if GitHub Pages constraints require it.
- Cloudflare's free Workers/D1 limits should be tested. Set appropriate limits and fail closed instead of silently turning on an unbounded pay-as-you-go plan.
- D1 holds only IDs/subscription status, not invoices, contacts or payroll statements.
- Begin with no automatic cloud backup and no server-side PDF generation.

## Source references
- Stripe Checkout: https://docs.stripe.com/api/checkout/sessions/create
- Stripe webhooks: https://docs.stripe.com/webhooks/signature
- Firebase ID token verification: https://firebase.google.com/docs/auth/admin/verify-id-tokens
- Cloudflare D1: https://developers.cloudflare.com/d1/
- GitHub Pages: https://docs.github.com/en/pages
