# Legal release checklist

**Status: commercial release blocked.** Items below are unresolved unless evidence is linked and approved by a qualified reviewer.

- [ ] Confirm legal provider identity, its relationship to EggHeadStudio and Company Tools, registered business name/address/country, registration number, VAT status and monitored legal/privacy contact.
- [ ] Decide whether access is business-only, consumer-facing, or both; do not rely on a user checkbox to determine legal status.
- [ ] Obtain review by a qualified professional familiar with Finnish/EU software contracts and privacy law before enabling real subscriptions; assess UK GDPR and each target market as applicable.
- [ ] Review Terms of Service, Privacy Policy, backup/data responsibility, billing/cancellation, cookie/storage, responsible-computing claims and legal notice. Confirm liability and statutory conformity wording.
- [ ] Identify controller(s), processor(s), joint-controller issues, legal bases, recipients, sub-processors and data protection contact for static hosting, support, authentication, payment and any future sync.
- [ ] Confirm GitHub Pages processing role, current terms/DPA applicability, traffic data, locations, international transfer safeguards and retention for this deployment; update the privacy notice accordingly.
- [ ] Define retention periods or defensible retention criteria for provider-side support, billing, account and security records. Do not invent periods.
- [ ] Establish support, rights-request, complaint, access/correction/deletion/export, breach response and supervisory-authority workflows.
- [ ] Determine whether business customers need a data processing agreement for each service configuration; ensure any required DPA is available before processing on their instructions.
- [ ] Configure payment provider roles and contracting seller. Do not assume Stripe is the Merchant of Record. Verify tax/VAT collection, invoicing, refunds, payment failures and chargeback roles.
- [ ] Implement server-verified identities, entitlement checks, signed webhook verification, cancellation, renewal notices and auditable checkout references. Never accept a client-side plan flag as proof of payment.
- [ ] Review EU/UK consumer information requirements, digital-service conformity duties, right of withdrawal, digital-content commencement choices, cancellation route, refund rules and durable confirmation for the actual offer and checkout.
- [ ] Implement and legally verify a clear withdrawal/cancellation route on the interface used to conclude online consumer contracts. Finnish consumer guidance states that an online withdrawal function is required from 19 June 2026; confirm scope and implementation for every target market and sales flow.
- [ ] Confirm accessibility requirements for the service and checkout.
- [ ] Review country-specific invoice fields, numbering, retention, e-invoicing network/structured format obligations, tax settings and current rule changes.
- [ ] Keep payroll functionality explicitly limited to manual templates unless verified country-specific calculations and legal review are added.
- [ ] Verify language of contract, authoritative English source, legally reviewed translations and which text is presented at checkout.
- [ ] Complete company-info placeholders and block release while any mandatory identity information is missing.
- [ ] Substantiate responsible-computing statements; do not publish quantified impact claims without reliable measurements and review.
- [ ] Complete hosted browser tests for actual IndexedDB, backup recovery, GitHub Pages base path, privacy/legal links, keyboard/accessibility, mobile layout, network requests and offline mode.
- [ ] Re-run the data-flow audit after enabling any third-party service or changing hosting.

## Reference material for counsel and implementation

- [EU GDPR, Regulation (EU) 2016/679](https://eur-lex.europa.eu/eli/reg/2016/679/oj/eng) — especially transparency, rights, controller/processor arrangements, security and breach provisions.
- [EU Digital Content and Digital Services Directive (EU) 2019/770](https://eur-lex.europa.eu/eli/dir/2019/770/oj/eng).
- [EU Consumer Rights Directive 2011/83/EU](https://eur-lex.europa.eu/eli/dir/2011/83/oj/eng).
- [Finnish Competition and Consumer Authority: withdrawal in e-commerce](https://www.kkv.fi/en/consumer-affairs/online-stores/right-of-withdrawal-in-e-commerce/).
- [UK ICO: right to be informed](https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/individual-rights/individual-rights/right-to-be-informed/).
- [GitHub General Privacy Statement](https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement).

This list is not legal advice and is not a declaration of compliance.
