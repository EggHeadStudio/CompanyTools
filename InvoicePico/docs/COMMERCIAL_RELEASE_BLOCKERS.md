# Commercial release blockers

**As of 7 December 2026: BLOCKED.** The status is not a legal-compliance certification. Demo use remains available.

**D.1 update, 17 December 2026:** commercial launch remains BLOCKED. Current identity/market/service decisions and their owners are indexed in [decision register](D_COMMERCIAL_DECISION_REGISTER.md); [market/claims matrix](D_MARKET_SCOPE_AND_CLAIMS_MATRIX.md) supersedes any implication that historical priority markets are approved. Run `node scripts/check-commercial-readiness.mjs --commercial` from the repository root (expected exit 2). The separate `--demo` gate permits safe inactive demo publication; neither is server authorization. See [production security decisions](D_PRODUCTION_SECURITY_DECISIONS.md). No legal review, brand clearance, merchant or market approval has been supplied.

## Must be resolved before accepting payment

1. Verified seller identity, business/trading-name relationship, establishment, registered address, registration/VAT details as applicable, and monitored legal/support/privacy contacts.
2. Decision whether sales are B2B, B2C or both; do not treat a checkbox as legal classification. Select launch territories and restrict sales outside verified scope.
3. Decide whether EggHeadStudio is seller using Stripe as processor, or a Merchant of Record contracts with customer. Align terms, seller shown at checkout, tax invoices, refunds, support, retention, privacy and rights with that choice.
4. Configure real feature matrix, prices, currencies, tax display, billing interval, trial, renewal, failed payments, cancellation, refunds and plan-change disclosures. Present payment obligation clearly in final action.
5. Implement authenticated server-side checkout and entitlement verification; secure webhook validation; versioned server-side acceptance and durable contract confirmation. Do not rely on browser state.
6. Implement ordinary subscription cancellation and statutory withdrawal separately. Where required, support the online withdrawal function, explicit confirmation and durable acknowledgement. Make local document export available after entitlement ends where applicable.
7. Verify GitHub Pages technical processing facts and other actual providers: roles, logs, location, retention, transfers, support, DPA/other terms. Configure privacy notices, rights/incident channels and retention.
8. Complete privacy operations: Article 30 records where required, lawful basis, security controls, breach process, controller/processor terms, data subject request channel, deletion and legally required retention; assess EU/UK representatives and exceptions.
9. Obtain legal review of Terms, Privacy, Company Information, checkout, consumer rights, international sales, liability, governing law, complaints and language. No draft should be treated as approved for paid launch.
10. Resolve market-specific invoice, VAT, tax rounding, numbering, retention, e-invoicing, payroll and data protection coverage; remove unsupported country badges/claims.
11. Review production security: CSP/headers, secret scanning/history, cache allowlist and API exclusions, authentication/payment, backup recovery, dependency/license inventory, accessibility and independent security testing.
12. Decide licensing/ownership and validate the EggHeadStudio/Company Tools/InvoicePico name relationship and rights.

## Jurisdiction expansion matrix

| Market | Current status | Main verification before opening sales |
|---|---|---|
| Finland | Priority only; no seller identity or sales configured | Finnish seller disclosure, Consumer Protection Act, withdrawal/cancellation, KKV/ADR instructions, VAT, bookkeeping, invoicing/e-invoice and accessibility scope. |
| EU/EEA | Not cleared | Country transposition of consumer and withdrawal rules, GDPR roles/representative, VAT/OSS, EAA transposition/exemption, local invoice/e-invoice/payroll requirements, language and transfer rules. |
| United Kingdom | Not cleared | UK GDPR/PECR, possible UK representative and transfer rules, consumer terms/subscription/withdrawal, VAT and local invoice/payroll rules. |
| United States | Not cleared | Federal/state privacy, auto-renewal/cancellation, sales tax, accessibility, consumer/business classification, contract law, records and payroll/tax exposure. |
| Canada | Not cleared | Federal/provincial privacy and transfers, provincial consumer/renewal rules, GST/HST/PST, accessibility and local records/payroll. |
| Australia | Not cleared | Australian Consumer Law digital services/remedies, privacy, GST, subscription cancellation, accessibility and payroll/tax. |
| New Zealand | Not cleared | Consumer Guarantees/Fair Trading, privacy/overseas disclosure, GST, cancellation, accessibility and tax/payroll. |
| Other English-speaking markets | Not cleared | Identify country/state first; review consumer, privacy, tax, invoice, employment/payroll, accessibility and transfer rules individually. |

## Human review categories

- **Owner information:** legal entity/seller, addresses, identifiers, contacts, customer model, markets, prices and payment model.
- **Provider verification:** current GitHub and chosen payment/auth/support provider terms, configuration, locations, transfers and retention.
- **Legal review:** actual product classification, withdrawal scope/exceptions, consumer terms, liability, governing law, local claims, UK/EU representation, privacy obligations and EAA scope.
- **Technical review:** production headers, cache behavior, authentication and entitlements, payment/webhooks, durable receipts, deployment, backup recovery, accessibility and security.

Use the central app checklist at `#/legal` and `src/release-readiness.js` to track known items. A PASS only describes an explicitly verified technical check; it does not mean legal approval.
