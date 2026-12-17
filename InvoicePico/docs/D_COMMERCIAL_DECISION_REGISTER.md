# Commercial decision register

**As of 17 December 2026.** This is a public, non-sensitive decision index, not evidence that a legal seller, approved name, market or service exists. Commercial release remains **BLOCKED**. Approval documents and personal identification belong in access-controlled storage; publish only verified mandatory business disclosures after review.

States: **CONFIRMED_BY_OWNER** records an explicit choice; **TECHNICALLY_VERIFIED** records code/test evidence; **EXTERNALLY_REVIEWED** requires a named qualified review and its scope; **PENDING_OWNER_DECISION**, **PENDING_EXTERNAL_REVIEW**, **BLOCKED**, **NOT_APPLICABLE** are distinct. An N/A requires documented applicability reasoning, not omission. No unapproved item is inferred approved from this document or a browser flag.

The public machine declaration is `src/release-readiness.js: COMMERCIAL_STATE`. Its gate evidence fields are null. Future `approval:reference` values would only be references, not signatures or trusted approval. The D.1 checker deliberately cannot approve production even if someone fills every field. LEGAL_CONFIGURATION remains an empty public legal-display projection; it is not a second activation mechanism.

A workspace's organization profile identifies the user's document issuer. Sample company names, tax IDs, addresses, bank fields and logos in demo invoices do not identify the software's legal seller. Neither GitHub ownership nor an EggHeadStudio/InvoicePico logo proves a registered merchant.

| Decision | Current value / status | Source / known date | Impact | Next action | Responsible decision owner |
|---|---|---|---|---|---|
| Parent brand relationship | EggHeadStudio umbrella / TECHNICALLY_VERIFIED | Existing source and owner project context; checked 2026-12-17 | Branding only; no merchant inference | Owner approve commercial relationship wording | Owner |
| Product working name | InvoicePico / TECHNICALLY_VERIFIED | app-config.js; 2026-12-17 | Existing display retained | Keep provisional until clearance | Owner |
| Final product name | Unconfirmed / PENDING_OWNER_DECISION | No approved shortlist in current docs; 2026-12-17 | Blocks final brand | Supply candidate shortlist and selection criteria | Owner |
| Logo decision | Existing logo retained / PENDING_OWNER_DECISION | assets/logo.svg; 2026-12-17 | Current demo only; rights unverified | Review rights and final identity | Owner + rights adviser |
| Trademark clearance | None / PENDING_EXTERNAL_REVIEW | No candidate-specific clearance evidence | Blocks approved name | Execute candidate framework and professional review | Owner + trademark adviser |
| Domain preference | Unconfirmed / PENDING_OWNER_DECISION | No final domain approved | No registration or DNS action | Choose after name review | Owner |
| Branding migration | Plan documented / TECHNICALLY_VERIFIED | Production foundation; 2026-12-17 | Persisted identities stay frozen | Review future display/domain migration separately | Engineering + owner |
| Legal seller name | Unconfirmed / PENDING_OWNER_DECISION | LEGAL_CONFIGURATION empty | No merchant established | Privately supply eligible seller; verify | Owner + counsel |
| Establishment / tax residence | Unconfirmed / PENDING_OWNER_DECISION | No registry evidence | Controls legal/tax scope | Confirm actual facts; no Finland inference | Owner + tax adviser |
| Registration details | Unconfirmed / PENDING_OWNER_DECISION | No verified registration | Disclosure applicability unknown | Verify IDs or reviewed N/A privately | Owner + counsel |
| VAT / tax identification | Unconfirmed / PENDING_OWNER_DECISION | No verified tax status | Taxes cannot be represented approved | Determine applicability and verify | Owner + tax adviser |
| Business address | Unconfirmed / PENDING_OWNER_DECISION | No approved public address | Blocks seller disclosures | Supply reviewed serviceable address privately | Owner |
| Support contact | Unconfirmed / PENDING_OWNER_DECISION | No monitored channel configured | No support operation | Choose, staff and test channel | Owner / support lead unassigned |
| Privacy contact | Unconfirmed / PENDING_OWNER_DECISION | No monitored rights channel | Privacy operations blocked | Assign and test DSR process | Owner / privacy lead unassigned |
| Consumer contact channels | Unconfirmed / PENDING_OWNER_DECISION | No merchant/customer model | Remedies cannot operate | Confirm channels and durable response process | Owner + counsel |
| B2B / B2C / both | Undecided / PENDING_OWNER_DECISION | markets.customerTypes=null | No customer category approved | Select and obtain applicability review | Owner + counsel |
| Free/trial policy | Undecided / PENDING_OWNER_DECISION | Demo is not a trial offer | No automatic conversion | Decide duration, limits and consent/disclosures | Owner |
| Subscription tiers | Existing three demo tiers / TECHNICALLY_VERIFIED | model.js PLANS; 2026-12-17 | No production entitlement | Approve commercial feature policy separately | Owner |
| Prices | No sale prices / PENDING_OWNER_DECISION | Current plan UI/source | No payment obligation | Approve prices/taxes/currencies; no D.1 change | Owner + tax adviser |
| Billing interval | Undecided / PENDING_OWNER_DECISION | No live subscription | No renewal schedule | Define interval and disclosures | Owner |
| Renewal / cancellation | Undecided / PENDING_OWNER_DECISION | No operational backend | Blocks paid contracts | Decide timing, durable notices and expiry/export | Owner + counsel |
| Refund / withdrawal policy | Unreviewed / PENDING_EXTERNAL_REVIEW | Consumer-rights draft/checklist | Rights scope depends on offer | Obtain review and operational requirements | Counsel + owner |
| Payment provider | Undecided / PENDING_OWNER_DECISION | Stripe disabled scaffold only | No provider engaged by app | Compare providers after merchant model | Owner |
| Merchant of Record / direct seller | Undecided / PENDING_OWNER_DECISION | No contracting entity | Tax/refund/legal roles unresolved | Decide and align contract/checkout | Owner + counsel |
| Initial sales countries | None approved / PENDING_OWNER_DECISION | markets.salesCountries=[] | Commercial launch blocked everywhere | Supply explicit first-market list | Owner |
| Supported document seller countries | None approved / PENDING_OWNER_DECISION | Five layouts are visual presets | No fiscal claim | Define narrow document scope and exclusions | Owner + tax adviser |
| Supported document buyer countries | None approved / PENDING_OWNER_DECISION | No reviewed scope | Cross-border claims blocked | Review B2B/B2C and export requirements | Owner + tax adviser |
| Unsupported jurisdictions | All commercially unauthorized until approval / BLOCKED | No reviewed countries | No worldwide launch inference | Define deny/default and later explicit allowlist | Owner + counsel |
| UI versus approved market languages | 23 UI/document languages; none independently approved / TECHNICALLY_VERIFIED + PENDING_EXTERNAL_REVIEW | 1,166 keys/locale; C.4 | Translation is not legal clearance | Native/contract-language review for launch scope | Language reviewer + counsel |
| Country invoicing claims | None certified / PENDING_EXTERNAL_REVIEW | Country matrix and UI limitations | Presets cannot certify compliance | Validate per jurisdiction/use case | Tax/legal specialists |
| Tax calculation limitations | Existing manually configured calculations / TECHNICALLY_VERIFIED | B/C tests; no national tax engine | No automatic legal/tax determination | Review rates, rounding and use restrictions | Tax adviser |
| E-invoicing / fiscal clearance | No official integrations / BLOCKED | No government/network adapter | Local PDF is not cleared e-invoice | Identify mandates and unsupported flows | Owner + tax adviser |
| Staging hostname | Unconfirmed / PENDING_OWNER_DECISION | None configured | No external staging | Select origin and access policy | Owner + engineering |
| Production hostname | Unconfirmed / PENDING_OWNER_DECISION | GitHub URL is demo | No final origin | Approve domain and migration plan | Owner |
| Hosting provider | GitHub Pages demo; future unapproved / TECHNICALLY_VERIFIED + PENDING_OWNER_DECISION | deploy.yml; 2026-12-17 | Cloudflare intention not deployment | Review host terms, headers, cost, DPA | Owner + privacy/security leads |
| Authentication provider | None active / PENDING_OWNER_DECISION | services.authentication=NOT_IMPLEMENTED | Local profiles not accounts | Compare security options; no activation in D.1 | Owner + security lead |
| Email / support service | None selected / PENDING_OWNER_DECISION | No email backend | No verification/confirmation delivery | Decide provider, retention and monitoring | Owner |
| Analytics policy | No current tracker / TECHNICALLY_VERIFIED; future policy PENDING_OWNER_DECISION | Shell/source; 2026-12-17 | Host metadata remains separate | Decide whether any is needed before adding | Owner + privacy lead |
| Error reporting | Local only; no remote collector / TECHNICALLY_VERIFIED; future policy PENDING_OWNER_DECISION | Source; 2026-12-17 | No financial text in remote logs | Approve minimal redacted telemetry/retention | Owner + security/privacy leads |
| Data retention | Provider-side periods undecided / PENDING_OWNER_DECISION | Privacy register | Cannot promise deletion/retention | Set purpose-specific schedule and exceptions | Owner + counsel |
| Account deletion | Not implemented / BLOCKED | No production accounts | Not equivalent to local workspace deletion | Define remote deletion versus local records | Owner + privacy/security leads |
| Incident response ownership | Unassigned / PENDING_OWNER_DECISION | No operational team/channel | Commercial operations blocked | Assign people, severity, on-call and notices | Owner |
| Legal / privacy / security / deployment acceptance | No external production approvals / PENDING_EXTERNAL_REVIEW | Existing C-final external gates | Local tests are not certification | Commission scoped reviews and live/device evidence | Owner + independent reviewers |

All pending records were inventoried on 2026-12-17; that date is not a decision or approval date. See [owner groups](D_OWNER_DECISIONS_REQUIRED.md), [market matrix](D_MARKET_SCOPE_AND_CLAIMS_MATRIX.md) and [D.2 handoff](D_2_STAGING_IMPLEMENTATION_HANDOFF.md).
