# Stripe / Firebase / Cloudflare -- safe staged integration

**Not deployed. Not activated. No real subscriptions or email/password accounts exist in v0.9.**

**D.1 decision boundary, 17 December 2026:** the sequence below is a historical scaffold proposal, not an approved provider selection or activation instruction. Use [production architecture](D_PRODUCTION_ARCHITECTURE_FOUNDATION.md), [security decisions](D_PRODUCTION_SECURITY_DECISIONS.md) and [D.2 handoff](D_2_STAGING_IMPLEMENTATION_HANDOFF.md) for the current prerequisites. Firebase, Stripe and Cloudflare services remain unselected/inactive. `COMMERCIAL_STATE` is the authoritative inactive release declaration; `BILLING_CONFIG` is derived and frozen. Changing a client flag cannot activate a reviewed production contract or grant entitlements. A separately reviewed server architecture, service implementation and approval process must precede any future activation.

## Phase 1 — private local test (now)
- `src/stripe.js` has `BILLING_CONFIG.enabled=false`; no commercial price is selected or offered and demo profile switching remains local only.
- GitHub Pages serves a static application; no payment credentials appear in JS.
- Validate PDF, backup, mobile and document model before enabling payments.

## Phase 2 — verified identity
1. Create a Firebase Authentication project with Email Link or email/password + email verification. Disable unused auth providers.
2. Add front-end Firebase Auth only after selecting and documenting the identity, privacy notice, lawful basis and data minimization approach. Authentication is not itself a GDPR consent mechanism. Firebase auth data would be processed by that provider; invoice content should remain local unless a separately reviewed feature changes this.
3. Add a real `getIdToken()` flow to the app's auth session, remove demo plan authorization from production, and check Firebase ID tokens on the Worker.
4. The Worker scaffold checks RSA-SHA256 signature and claims (`aud`, `iss`, `sub`, `iat`, `exp`, `auth_time`) against Google's published keys. Review security, revocation behavior, `email_verified`, and caching before launch.

## Phase 3 — Stripe Billing
1. Do not create live prices yet. First approve the seller/Merchant-of-Record, customer type, sales territories, feature matrix, tax display, billing interval, renewal, cancellation, refund and withdrawal terms. No launch price is selected in this repository.
2. Use Stripe TEST mode first. Create a separate Cloudflare Worker and D1 database (not used by GitHub Pages itself).
3. Copy `integrations/cloudflare-worker/wrangler.example.jsonc` to `wrangler.jsonc`; fill frontend origin and full site return URL, Firebase project ID, D1 database ID and Stripe **price IDs**.
4. Store `STRIPE_SECRET_KEY` and `STRIPE_WEBHOOK_SECRET` as encrypted Cloudflare secrets, NEVER in the GitHub Pages source. Execute `schema.sql` on D1.
5. Configure a Stripe webhook URL `https://YOUR_WORKER_DOMAIN/api/stripe/webhook` with `checkout.session.completed`, `customer.subscription.created`, `customer.subscription.updated` and `customer.subscription.deleted` events.
6. Test failed payments, plan changes, duplicate deliveries, cancellations, refunds, webhook retries, subscription lifecycle, customer portal and browser retries.
7. Only after separately approved implementation and evidence review, replace the deliberately inactive D.1 production-adapter contract and wire the chosen server-verified identity into sandbox checkout/portal UI. There is no supported boolean-only activation. **Do not trust client-side plan names or demo workspaces as proof of payment.**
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
