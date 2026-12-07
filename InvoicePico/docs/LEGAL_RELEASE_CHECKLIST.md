# Legal release checklist

**Status: commercial release blocked.** Items below are unresolved unless evidence is linked and approved by a qualified reviewer.

See `LEGAL_GAP_ANALYSIS.md`, `PRIVACY_PROCESSING_REGISTER.md`, `THIRD_PARTY_SERVICES_AND_TRANSFERS.md`, `CONSUMER_RIGHTS_AND_WITHDRAWAL.md`, `RESPONSIBILITY_MATRIX.md`, `SECURITY_AND_LICENSE_AUDIT.md` and `COMMERCIAL_RELEASE_BLOCKERS.md`. The app checklist at `#/legal` is a technical risk tracker, not legal certification.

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
- [ ] Store future contract acceptance server-side only after verified authenticated checkout. Minimize to account/customer ID, accepted Terms version and content hash, Privacy notice version displayed, trusted timestamp, selected plan/price/interval, language shown, verified seller identity, checkout/session reference, and any separate statutory declaration that is actually required. Keep historical versions and define restricted access/retention. Terms acceptance is not GDPR consent; optional marketing requires a separate freely given choice.
- [ ] Review EU/UK consumer information requirements, digital-service conformity duties, right of withdrawal, digital-content commencement choices, cancellation route, refund rules and durable confirmation for the actual offer and checkout.
- [ ] Implement and legally verify separate ordinary-renewal cancellation and statutory withdrawal routes. Finnish KKV guidance says the online withdrawal function applies from 19 June 2026 to covered online contracts; an authenticated submission, explicit confirmation and durable acknowledgement do not exist in this demo.
- [ ] Remove or qualify price interval displays until a genuine offer with tax, renewal and plan details is configured. Current public cards must remain demo-only and not look purchasable.
- [ ] Determine whether the withdrawal and cancellation requirements apply to each actual digital service/content contract and any exception; do not assume one from a generic checkbox.
- [ ] Confirm EU and UK representative duties, including any relevant exception, against establishment, targeting, processing scale/risk and actual service.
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
- [Directive (EU) 2023/2673, online withdrawal function](https://eur-lex.europa.eu/eli/dir/2023/2673/oj/eng).
- [Regulation (EU) 2024/3228, discontinuation of EU ODR platform](https://eur-lex.europa.eu/eli/reg/2024/3228/oj/eng).
- [Finnish KKV online-store disclosure guidance](https://www.kkv.fi/en/consumer-affairs/online-stores/obligation-to-provide-information-in-online-stores/).
- [EAA, Directive (EU) 2019/882](https://eur-lex.europa.eu/eli/dir/2019/882/oj/eng), and [environmental claims Directive (EU) 2024/825](https://eur-lex.europa.eu/eli/dir/2024/825/oj/eng).

**References checked:** 7 December 2026. This list is not legal advice and is not a declaration of compliance.

This list is not legal advice and is not a declaration of compliance.
