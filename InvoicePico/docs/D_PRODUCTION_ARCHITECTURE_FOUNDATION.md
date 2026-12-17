# Production architecture foundation

**17 December 2026. Design/decision boundary only. No D.2 implementation or external deployment. Commercial release BLOCKED.** Current source: static native JavaScript modules, CompanyToolsCore 1.0.0, GitHub Pages demo, hash routing, on-device IndexedDB/PDF/OCR, manual encrypted v1/v2 portability and offline/PWA shell. Three local demo tiers are capability previews, not identities or subscriptions.

## Current and future boundaries

| Boundary | Current | Required future responsibility / unresolved decision |
|---|---|---|
| A. Frontend hosting | GitHub Pages static tree; no account API | Reviewed HTTPS host, immutable release artifact, headers/CSP, environment separation, rollback and domain ownership |
| B. Authentication | Not implemented; local demo selection only | Selected provider and server-verified session/token, recovery, verification, revocation, deletion and abuse controls |
| C. Entitlements | Local plan permits demo capabilities only | Trusted server owns account/subscription/plan state and independently enforces sensitive service access; no browser flag proof |
| D. Payments | Stripe adapter disabled; Worker/D1 scaffold not deployed | Selected processor/MoR, server-owned price mapping, signed webhooks, idempotency/reconciliation, refunds/cancellation/withdrawal and durable confirmations |
| E. Remote metadata | No app account/billing database | Minimum necessary account ID/contact, provider references, entitlement state and reviewed contract/audit metadata; restricted operations and retention |
| F. Business records | Local organization, customers/catalog, invoices, quotes, payroll templates, payment/credit histories, reminders, recurring schedules, notes and generated PDF | Remain local by default. No silent uploads, customer-data sharing or cloud synchronization. Remote support must not gain default document access |
| G. Privacy/security operations | Draft registers; no staffed channel | Monitored support/DSR/incident channels, minimized/redacted logs, provider contracts/transfer assessment and deletion/retention procedures |

Proposed future flow: browser → static host (asset requests/technical host metadata); browser → chosen auth service (identity information); browser → trusted backend with verified session (minimal account/billing operations); backend ↔ provider (subscription metadata); provider → signed webhook → backend entitlement record. Browser-local business records → local PDF or explicit encrypted file only. This describes boundaries, not configured endpoints.

## Threat and data-flow register

| Risk / boundary | Required decision or mitigation before activation |
|---|---|
| Cross-origin IndexedDB isolation | New domain cannot read old domain storage. Keep old demo reachable during explicit encrypted export → verify → review → restore → inspect migration. Redirects alone do not migrate |
| Same-origin scripts / XSS | Auth login does not protect same-origin IndexedDB. Minimize scripts, escape user text, review CSP/Trusted Types feasibility and dependencies, isolate origins where warranted. No account or app namespace is a security sandbox |
| Local workspace ownership / shared profile | Define whether workspaces are unbound or explicitly bound to an account; prevent accidental account switching from implying confidential isolation. Do not silently relabel existing ownership |
| Logout | Server revocation and UI signout are separate from deleting financial documents. Explain retained local records; any explicit deletion needs confirmation and backup guidance |
| Device/profile loss and password loss | Committed local transactions are not permanent storage. Independent encrypted files/password custody remain essential; no server backdoor or key recovery promise |
| Service-worker supply chain/update | Test old/new cache, interrupted update, offline imports and rollback; refresh shell bytes. Current runtime GET caching excludes /api/ but is broader than an immutable allowlist: tighten before any same-origin account/auth endpoints |
| Third-party scripts / compromised dependency | Local financial records are exposed to same-origin code capabilities. No new external SDK in D.1; pin/license/hash reviewed assets and disallow secrets/source maps in release |
| Stolen auth session | Server verification, short/revocable sessions, recovery, least privilege and sensitive-operation reauthentication; no document encryption claim from login |
| Forged local subscription | Reject browser-supplied payment success, price/customer/account IDs and plan claims; server maps verified identity and records. Client-side paid-feature gating alone is bypassable |
| Webhook replay / out of order | Verify raw-body signatures/time window, deduplicate event IDs transactionally, reconcile provider canonical state, test retries/delays and account mapping |
| Provider downtime | Defined fail-closed server behavior, bounded cache/grace policy, retries/cost limits and continued local export access; never invent successful payments |
| Secrets / logs | Runtime server secret manager, rotation and least privilege; no secret in static files/build variables/client logs/source maps. D.1 pattern scanning is not a history scan/certification |
| Support access | No default local document access. User-directed minimal redacted diagnostics; explicit consent/process for any submitted file, access controls and defined deletion |

## Display branding versus persisted compatibility

| Use of InvoicePico | Treatment in a future separately approved rebrand |
|---|---|
| Display name, wordmark, logo, page titles, SEO/manifest labels | May change after rights/owner approval; update all 23 UI languages and truthful legal product references through reviewed change |
| Config id `invoicepico`, namespace, IndexedDB `invoicepico-local-v1`, schema 1 / workspaces | Remain stable. No rename, reset, auto-migration or financial rewrite just for marketing |
| Container `invoicepico.encrypted-backup`, payload `invoicepico.workspace`, v1/v2 profiles and ordered AES-GCM header AAD | Remain byte-compatible; historical files and frozen fixtures readable. Visible download filename may change separately without changing format identity |
| Financial IDs, document numbers, issued seller/branding/regulatory snapshots, workspace ownership and financial histories | Preserve originals. New display brand must not rewrite authoritative historical documents |
| SW cache release, manifest ID/start/scope and URL path | Coordinate separately; test installation/update and explicit origin portability. Cache version is not a database schema |
| Legal drafts | Product references require reviewed versioning/archive, never a silent canonical rewrite |

Do not globally replace the string InvoicePico. Inventory display/technical/legal uses, change only approved display surfaces, run frozen backup and protected-source tests, build old/new-path artifacts and verify offline/installed PWA + manual domain migration. Technical legacy names may remain forever.

## Staging reuse and prerequisites

`node scripts/build-static.mjs EMPTY_DIRECTORY` preserves sibling `InvoicePico/` and `CompanyToolsCore/src/v1/`, relative imports and hash routes. The assembler validates imports, symlinks, public file boundaries, static credential patterns and exact artifact/source bytes. GitHub CI explicitly runs `--demo --artifact publish`; this only authorizes demo artifact safety, never paid activation. Private decisions, docs, tests, fixtures, Worker examples, envs and source maps are excluded.

A future Cloudflare trial can serve this tree at an explicitly chosen prefix (current /CompanyTools/InvoicePico/, local /InvoicePico/). Do not flatten away sibling Core. Before changing the base path, audit manifest start/scope, SW scope/cache, links/SEO/asset paths and return URLs, then run both fresh and update/offline acceptance. No root-path compatibility is assumed.

[Cloudflare Static HTML guidance](https://developers.cloudflare.com/pages/framework-guides/deploy-anything/) and [Workers Static Assets](https://developers.cloudflare.com/workers/static-assets/) were checked 2026-12-17: existing static output can be hosted without a framework rewrite; provider choice/account terms remain unapproved. Plan host-supported security headers, auth/API no-store exclusions, separate staging secrets/accounts, release checksum/rollback, interrupted cache update and old-origin export access. No Cloudflare configuration or deploy is included here.
