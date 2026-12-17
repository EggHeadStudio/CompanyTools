# Production security decisions

**17 December 2026. Proposed requirements, not a security certification or implemented account system.** All provider choices PENDING_OWNER_DECISION; operational/legal review PENDING_EXTERNAL_REVIEW. D.1 keeps auth NOT_IMPLEMENTED, billing DISABLED, commercial launch BLOCKED.

## Authentication options and recommendation

| Option | Benefits | Tradeoffs / evidence needed | Decision |
|---|---|---|---|
| Managed consumer identity with server-side verification, including Firebase as one candidate | Recovery/verification/session tooling; existing scaffold illustrates a token boundary | Review region/data flows, service-specific terms, DPA, cost/abuse limits, supported methods, revocation and deletion; existing hand-written verifier is not security approval | Unselected |
| Another managed OIDC provider with backend session/BFF | Standard issuer/audience/key boundary; provider choice can follow market/privacy constraints | Evaluate actual supported flows, pricing, regions, contracts, recovery, logout and account portability | Unselected |
| Self-hosted OIDC/session service | Operational/data control | Owner bears patching, credential/recovery, availability, incident, key and abuse obligations; high maintenance | Unselected |
| Cloudflare Access for restricted staging/admin | May protect a staging site through approved identity policies | Organizational access control is not automatically a consumer SaaS identity/merchant system; requires account/policy/terms review | Candidate for staging only, unselected |

Engineering recommendation: first compare managed identity + independently verifying backend against another OIDC option using approved markets, privacy, cost and operational capacity. Avoid a custom password system without a justified security/operations team. Do not choose Firebase merely because the scaffold exists or assume Cloudflare hosting supplies application identity.

Verified starting points, 2026-12-17: [Firebase server ID-token verification](https://firebase.google.com/docs/auth/admin/verify-id-tokens), [Firebase processing terms](https://firebase.google.com/terms/data-processing-terms), [Cloudflare identity-provider integration](https://developers.cloudflare.com/cloudflare-one/integrations/identity-providers/), [Cloudflare current DPA](https://www.cloudflare.com/cloudflare-customer-dpa/). These describe provider capabilities/terms, not this owner's account eligibility, chosen location, accepted contract, costs or compliance. Recheck service-specific terms and actual configuration before selecting. No provider account was inspected or created.

## Required decisions and acceptance before activation

| Area | Required contract / tests |
|---|---|
| Server verification | Verify issuer, audience, signature/algorithm, key rotation, subject, expiry and relevant verification/revocation state on every privileged operation. Never trust client-decoded claims. Choose cookie/BFF versus bearer model and its CSRF/CORS/storage protections |
| Sessions | Define idle/absolute expiry, refresh/revocation, device/session listing, concurrent login and lost-device policy; reject expired/revoked/cross-environment credentials |
| Email / recovery | Define verified email requirements, anti-enumeration recovery, rate limits, delivery reliability and secure email-change/recovery audit; do not make support a bypass |
| Abuse / logout / deletion | Bound requests, identity attempts and costs. Logout revokes applicable sessions but does not silently delete local books. Account deletion removes eligible remote metadata with legal-retention exceptions, not inaccessible local records/backups |
| Server-owned authorization | Bind account to provider/customer mapping and entitlement state. Enforce server-side tiers/trial/grace/downgrade/payment failures and export access. Unknown/stale/replayed states cannot grant purchases |
| Workspace boundary | Explicit owner-approved policy for shared profiles and account switching; existing local records remain locally owned, no automatic cloud/account reassignment |
| Checkout/webhooks | Server-selected price/provider IDs; raw-body signature verification; timestamp/replay handling; transactional idempotency; out-of-order reconciliation; retries, disputes, cancellation/refunds and downtime. [Stripe official guidance](https://docs.stripe.com/webhooks) is a starting point, not validation of the scaffold |
| Hosting | HTTPS, reviewed CSP, frame restrictions, MIME protection, referrer policy and permissions policy; test inline styles, local workers/fonts/PDF/OCR without broad unjustified CSP exceptions. Do not claim a meta tag substitutes for all response headers |
| Dependency integrity | Pinned local assets, provenance/licenses/SBOM, reviewed source changes and static scans. Avoid remote SDK/CDN scripts with access to local records; disallow credentials, private fixtures, maps and personal decisions in artifacts |
| Logs / source maps | No business text, PDF, passwords, bearer tokens or secret keys in telemetry. Define minimum event fields, access and purpose-based retention; debug source maps must not be public by default |
| Cache / rollback | Before any sensitive API, replace broad runtime GET caching with reviewed static-only policy and auth/API no-store handling; test update, offline, refresh/revocation and rollback without records loss |
| Environments / secrets | Separate demo/staging/production origins, provider accounts/projects and server secrets. Explicit promotion approval; least-privilege CI and secret manager/rotation. No production secret in frontend build inputs |
| Local-first privacy | Keep documents/customers/payment/credit histories/notes/PDF in IndexedDB/local downloads. Remote data limited to necessary account/billing/legal/security metadata. Inform users of actual flows and host metadata; no hidden sync |
| Deletion / recovery | Account deletion, local workspace deletion, downloaded PDF copies and encrypted backup retention are different. Backup passwords remain user-held and independent of login/provider lifecycle; frozen v1/v2 files stay readable |
| Independent acceptance | Threat model, security review, target browser/device/PWA, keyboard/screen-reader/contrast and native-language tests; production headers/provider configuration require actual evidence |

[OWASP browser storage guidance](https://cheatsheetseries.owasp.org/cheatsheets/HTML5_Security_Cheat_Sheet.html) supports the same-origin/XSS boundary: login alone does not encrypt or isolate IndexedDB against an executing same-origin script. A fully downloadable offline application's client-only features cannot become trustworthy paid authorization merely by adding login. Define what the server actually controls before promising paid enforcement.

The D.1 readiness checker is a preflight: immutable public status, strict unknown-key rejection, expected BLOCKED exit code, separate demo-safety pass, artifact/source equality and pattern scan. It has **no commercial PASS path**, even with forged externally-reviewed strings. Future activation requires a reviewed implementation and evidence contract; removing the deliberate block is a separately reviewed change, not an owner boolean flip.
