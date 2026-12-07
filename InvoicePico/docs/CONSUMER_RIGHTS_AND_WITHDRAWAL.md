# Consumer rights, withdrawal and cancellation

**Reviewed:** 7 December 2026. Jurisdictional legal advice is required before sales.

## Current product state

- InvoicePico is a local validation demo with no paid contract, login account, subscription renewal, live checkout, payment or cancellation backend.
- Displayed plan cards now say “Demo preview / not for sale”; no public price or purchase interval is displayed.
- The visible `#/withdrawal` page is an information/status page only. It submits nothing and cannot create an acknowledgement or receipt. This is deliberately candid because a browser-only record would not notify the seller.
- Local “document review” acknowledgement is editable demo data only, distinct from contract formation and GDPR consent.
- No live payment or authentication was enabled for this work.

## Distinguish the customer actions

**Ordinary subscription cancellation** is the contract process that stops future renewal or ends the service under disclosed terms. It must identify effect date, remaining charges, access/entitlement consequences and continued local export access.

**Statutory withdrawal** is a consumer right that may allow withdrawal from an eligible distance contract during a defined period. Scope, start of the period, digital content/service classification, early performance, proportional charges, exceptions and any required consumer declarations depend on the exact contract and national implementation. A checkbox saying “business use” cannot turn a consumer into a business purchaser or waive mandatory rights.

## Online withdrawal function

Directive (EU) 2023/2673 provides for an online withdrawal function for covered consumer distance contracts concluded through an online interface, applying from 19 June 2026 following national transposition. The Finnish Competition and Consumer Authority's current guidance says the same-interface function should be easy to find and use, available throughout the withdrawal period, capture/confirm the consumer name, identify the contract and provide a means to receive acknowledgement, require clear final confirmation, and send an acknowledgement on a durable medium without undue delay.

This repository cannot fulfill that process because it has no seller identity, accounts, contracts, endpoint, mail channel or durable receipt service. No mock/local-only request form has been built. The release validator therefore blocks commercial release.

### Required production contract (not implemented)

1. Authenticated or otherwise verified consumer/session context; do not make a localStorage entry authoritative.
2. Resolve contract/plan and seller from server-side records; allow correction of consumer contact details.
3. Show the specific contract and plain-language consequences before submission.
4. Require a separate, unambiguous final withdrawal confirmation; do not bundle with renewal cancellation.
5. Submit server-side with trusted receipt timestamp, unique reference and idempotent request handling.
6. Deliver acknowledgement promptly on a durable medium with seller identity, request, timestamp and reference.
7. Retain the minimum evidence for the defined legal period with restricted access and deletion controls.
8. Apply contract-specific rules for entitlement, refunds, already-performed service and local document exports.
9. Keep ordinary renewal cancellation accessible in account settings and give a durable confirmation.
10. Provide the required withdrawal instructions/model form and legal entity/support details before checkout.

## Price and payment-obligation gate

Before a real order, show selected plan, billing interval, total price and taxes/currency, renewal and trial conversion, next charge/date, cancellation timing, refund/withdrawal terms, seller identity, processor/MoR roles, support contact and any required early-performance information. The final action must clearly communicate the payment obligation under applicable rules. Current plan names are capability demonstrations only; price/config is intentionally withheld.

## Finland and ODR

Consumers should first contact the actual seller using its verified support channel. Finnish consumers can consult KKV Consumer Advisory Services for guidance/mediation and the Consumer Disputes Board for eligible disputes. Their remit and procedure must be confirmed for each dispute. The EU ODR platform was discontinued under Regulation (EU) 2024/3228; do not copy old ODR links into the checkout or terms.

## Official sources checked 7 December 2026

- Directive (EU) 2023/2673, Art. 11a and application date: https://eur-lex.europa.eu/eli/dir/2023/2673/oj/eng
- Finnish online-store disclosures and withdrawal function: https://www.kkv.fi/en/consumer-affairs/online-stores/obligation-to-provide-information-in-online-stores/
- Finnish right of withdrawal: https://www.kkv.fi/en/consumer-affairs/online-stores/right-of-withdrawal-in-e-commerce/
- KKV consumer advisory services: https://www.kkv.fi/en/consumer-affairs/consumer-advisory-services/
- Consumer Disputes Board: https://www.kuluttajariita.fi/en/
- ODR platform discontinuation, Regulation (EU) 2024/3228: https://eur-lex.europa.eu/eli/reg/2024/3228/oj/eng
