# D.1.4 — Commercial product experience handoff

17-18 December 2026. **Proposal, not commercial activation.** The current build remains a local evaluation product. D.1's immutable DEMO declaration, disabled billing, absent production authentication and commercial BLOCKED gate remain authoritative. Do not select a merchant, jurisdiction, provider, price, final name or logo from this document.

## Payment details: consolidate explanations, preserve independent facts

Current Settings exposes organization country, IBAN/account, Bankgiro number, payment-profile default, Bankgirot OCR agreement, currency, document language, tax jurisdiction, visual country layout and code-visibility defaults. The editor adds independent overrides, reference scheme/value/generation, SEPA message and eligibility feedback. The controls work within the tested constraints, but Swedish agreement settings and fiscal evidence are visible even for ordinary Finnish use. Five different country concepts are easy to confuse.

| Fact | Current meaning | Proposed presentation |
|---|---|---|
| Seller/organization country | User-entered issuer profile | Company identity, independently editable |
| Bank/account country | Derived where supported from account details | Show next to bank account, with reason/source |
| Customer country | Customer address | Never use as implicit seller jurisdiction or payment-profile authority |
| Currency | Financial denomination | Show with totals; language switch must never change it |
| Interface Language | Shared public/app preference | One persistent selector; does not translate saved user content |
| Document Language | Default plus individual document override | Show near document identity; preserved in issued/saved PDFs |
| Payment profile | FI/EE/DE/NL/SE/OTHER conventions for selectable references | “Payment details” default in Settings and “This document” override; display resolved choice and provenance |
| Reference scheme/value | Payment matching information | Name scheme clearly; validate/generate explicitly; keep unsupported imported values visible for review |
| Document country layout | Five visual presets plus Standard | Under Appearance; explicit statement that visual layout is not tax clearance |
| Tax jurisdiction/evidence | User-declared, unverified metadata | Advanced section; no certified authority integration implied |

### Existing implemented mechanisms, not country-compliance promises

- Finnish domestic and Estonian domestic references: existing generation/validation and profile restrictions.
- ISO 11649 RF: structured creditor reference, subject to existing length/content/checksum rules.
- Swedish Bankgirot OCR1–OCR4: agreement mode, permitted fixed lengths where required and check-digit behavior remain independent from UI/document language. Bankgiro ownership is not verified.
- Finnish bank barcode v4/v5 and 54-digit virtual representation: existing Finnish account/EUR/reference/date/amount eligibility, vector rendering and copy behavior. No encoder changes in D.1.1.
- EPC SEPA payment QR: existing positive EUR amount, beneficiary/account/destination and structured/unstructured remittance validation. Actual bank-app acceptance is not established by a browser/PDF decoder.
- No reference / unstructured manual reference: preserve explicit choice and warning semantics.
- FI/EE/DE/NL/SE visual presets: typography/layout choices, not electronic-invoicing networks, fiscal authority clearance or approved countries of sale.

[Implemented registry/plan snapshot](evidence/d1_1/implemented-capabilities.json), existing B suites, and the D.1.1 international/financial UI journeys provide implementation evidence. Prior standards research is in the B-phase specifications; any new claims or standards changes require current primary-source and specialist review.

### Proposed interaction

1. Keep account, resolved payment profile and reference choice together.
2. Expand Swedish agreement settings only for Swedish profile/reference, or on explicit request. Preserve hidden data.
3. Show barcode/QR eligibility beside each toggle, with actionable reasons; do not silently substitute another reference or currency.
4. On issue, block genuinely invalid required data; retain the existing explicit OCR1 soft-check review exception and immutable issue snapshots.
5. Summarize issued payment details read-only; corrections create the appropriate documented workflow rather than regenerating historical references.
6. Clearly separate optional visual style from bank eligibility and legal jurisdiction.

## Current versus proposed tier differentiation

**Current implementation** comes from `src/model.js` and actual three-tier browser runs. “Common” means currently available to all three local tiers. No current capability was removed in D.1.1.

| Capability | Current Simple | Current Advanced | Current Entrepreneur | Future positioning (PROPOSED only) |
|---|---|---|---|---|
| Invoice / receipt / searchable PDF | IMPLEMENTED | IMPLEMENTED | IMPLEMENTED | Essential in all tiers |
| Interface and per-document languages | IMPLEMENTED | IMPLEMENTED | IMPLEMENTED | Keep essential document comprehension/export in all tiers |
| Payment profiles/references/codes | IMPLEMENTED | IMPLEMENTED | IMPLEMENTED | Safe valid payment details in all tiers; advanced presets/setup assistance can differentiate later |
| Quotes / credit notes | IMPLEMENTED | IMPLEMENTED | IMPLEMENTED | Keep legally necessary corrections accessible; define new-quote packaging after owner decision |
| Manual payments / history / reversals | IMPLEMENTED | IMPLEMENTED | IMPLEMENTED | Do not trap payment history or corrections after downgrade |
| Manual reminders | IMPLEMENTED | IMPLEMENTED | IMPLEMENTED | Basic manual reminder remains usable; future automation is NOT IMPLEMENTED |
| Recurring templates/manual draft generation | IMPLEMENTED | IMPLEMENTED | IMPLEMENTED | Candidate Entrepreneur differentiator for new templates; preserve existing generated invoices/history |
| Custom logo / document accent | Not enabled | IMPLEMENTED | IMPLEMENTED | Advanced professional appearance |
| Logo sizing/placement, layout presets, signature | Not enabled | Not enabled | IMPLEMENTED | Entrepreneur customization |
| Workspace accent/button styling | Not enabled | Not enabled | IMPLEMENTED | Entrepreneur studio experience |
| Profile-count metadata | 1 | 2 | 10 | Current declarations, not secured subscription enforcement; do not claim purchased quota |
| Encrypted export/verification/restore/privacy | IMPLEMENTED | IMPLEMENTED | IMPLEMENTED | Unconditional access to owned data |
| Dashboard overview | IMPLEMENTED | IMPLEMENTED | IMPLEMENTED | Existing overview only; new reports/accounting analytics NOT IMPLEMENTED |
| Shared paid account/checkout/entitlements | NOT IMPLEMENTED | NOT IMPLEMENTED | NOT IMPLEMENTED | Requires approved backend and commercial gates |

Pricing copy currently positions quotes/credits/discounts as Advanced benefits although Simple already exposes them. Record this as a capability/copy mismatch, not a reason to silently revoke access. No sale prices, trial length or paid contract exist. The future target is affordable basic invoicing, professional international customization in Advanced and complete existing business workflows in Entrepreneur. The owner must approve actual packaging before implementation.

**Downgrade policy requirement:** browsing, export, backup/restore, issued snapshots, payment/credit/reminder history, corrections/reversals and privacy actions remain available. Historical capability snapshots and existing invoices cannot be rewritten to enforce a new plan. Client `isDemo`/plan values are not authorization. Any future new-operation restriction requires server-owned entitlements, offline behavior and explicit migration/compatibility tests.

## Demo-copy migration

[Catalog inventory](evidence/d1_1/demo-copy-catalog-inventory.json) indexes every matching source phrase across all 23 catalogs. [Source occurrences](evidence/d1_1/demo-copy-source-inventory.json) retain file/line/context and initial A/B/D/E classification. Class C candidates are the repeated adjacent disclosures and repeated CTAs described in D.1.2; none justify removing the only accurate disclosure from a surface.

| Class | Meaning | Treatment |
|---|---|---|
| A | Necessary evaluation/staging disclosure | Keep in public entry, billing and capability switching until truthful environment-specific replacement exists |
| B | Technical/internal demo state or action | Preserve identifiers and guards; do not make a client string activate payment/auth |
| C | Repeated presentation | Consolidate per screen after checking neighboring copy still states the actual limitation |
| D | Sample workspace/name/document data | Treat as synthetic/user-like data, not merchant identity or product-wide copy |
| E | Real merchant, contract, hosting or entitlement disclosure | Requires verified owner facts and qualified review; protected contract bodies unchanged |

Future content configuration should declare environment and reviewed display strings separately from immutable launch state. Public production text must come from verified seller/model decisions; technical/demo errors remain truthful. Do not run a global “demo” replacement. Keep unsupported banking, manual-settlement and local-data-loss warnings. The current manifest and static metadata have display branding but do not establish commercial approval. No outbound email template/provider exists to approve; current reminder sending is a local declaration only.

## Branding boundary and replacement plan

[Branding occurrence inventory](evidence/d1_1/branding-source-inventory.json) covers runtime source, shell, manifest, metadata and embedded identifiers. Classify each exact occurrence before replacement; a matching substring is not permission to rename a storage identity.

1. Introduce a future **display-only brand configuration** for product display name, parent brand, wordmark/logo assets, accessible logo text, document/software attribution, support labels and marketing metadata. Reuse it in landing/nav/sign-in/settings/billing/help and a build-time metadata generator.
2. Regenerate title/description/Open Graph, manifest name/short name/apple title, favicon, SVG/PNG install icons and optional social image from approved assets. Review all locales and meaningful accessible names.
3. Keep document issuer branding distinct from the software merchant and parent company; a workspace logo/name is user content.
4. Preserve app ID, IndexedDB `invoicepico-local-v1`/schema, store names, backup `invoicepico.encrypted-backup` and payload IDs, AES-GCM header semantics, event/document IDs, issued snapshots, SW migration compatibility and Core API identity. A display-name change is not a storage migration.
5. Review `/InvoicePico/` and `/CompanyTools/InvoicePico/` hosting paths separately. A new domain needs explicit encrypted export → file verification → new-origin restore; redirects cannot access old-origin IndexedDB.

No replacement name/logo was selected in D.1.1. Approval, trademark/name clearance, merchant identity and domain decisions remain in the D.1 registers.

## CompanyTools shared portal

The current assembled repository-root page is a small **redirect to InvoicePico**, generated from `PUBLIC_ROOT_DOCUMENT` in `scripts/commercial-readiness.mjs`. It is not a product catalog or shared account portal.

| CompanyTools portal owns (future) | InvoicePico owns |
|---|---|
| Product catalog, product descriptions and reviewed pricing | Local business workspaces, organization profiles and customer/catalog records |
| Shared sign-in/account/profile/recovery/deletion | Invoices, quotes, receipts, credits, payroll templates and PDFs |
| Purchased software and server-owned entitlement status | Existing document rendering, document preferences and financial histories |
| Subscription management, verified billing portal, payment history for software purchases | Manual customer-invoice payment records and reminders; not software-subscription billing |
| Central support, merchant/legal/privacy and consumer request flows | Product-specific help, local storage health and encrypted portability |

Proposed navigation: CompanyTools → Products → InvoicePico product page; Account → Purchased software → Open InvoicePico; Account → Subscriptions/Billing; Support/Legal. InvoicePico shows a concise entitlement/account link and product settings separately. Share display/config/i18n utilities through reviewed Core contracts only when truly generic; Core currently supplies no identity or entitlement server.

Dependencies: verified seller/markets/model, approved hosting/domain/provider processing/security, actual production identity and recovery/deletion flows, independently authorizing backend, payment provider/webhook replay/order verification, durable contract/withdrawal/cancellation records where applicable, privacy/security operations and explicit commercial promotion. Do not build fake password forms or convert a local demo plan into paid authorization. Do not upload business documents or add hidden synchronization.
