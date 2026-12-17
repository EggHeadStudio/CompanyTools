# Required gates before claiming a global paid production launch

Current local engineering evidence: [C.4](RELEASE_CLOSURE_C_4_REPORT.md) and [C-phase closure](RELEASE_CLOSURE_C_FINAL_ACCEPTANCE.md). Production work/order and external blockers are detailed in the [D-phase handoff](D_PHASE_READINESS_HANDOFF.md). Checked local features below do not authorize a paid launch.

**D.1, 17 December 2026:** [commercial decision register](D_COMMERCIAL_DECISION_REGISTER.md) and [D.2 prerequisites](D_2_STAGING_IMPLEMENTATION_HANDOFF.md) now structure the next phase. The centralized release state remains DEMO, commercial approval false, authentication not implemented and billing disabled. `node scripts/check-commercial-readiness.mjs --commercial` intentionally exits 2 / BLOCKED; `--demo --artifact DIRECTORY` separately validates safe inactive demo publication. There is no commercial PASS path in D.1 and none of the unchecked external gates below has been approved.

## Current readiness
- [x] Responsive app shell and 23-language public/application interface, with automated catalog/browser coverage; independent linguistic review remains required
- [x] Local 3-tier demo profiles and create-blank-workspace
- [x] Draft invoices, quotes, receipts and credit notes
- [x] Simple manual payroll statement preview, explicitly not a payroll engine
- [x] Local browser PDF generation, A4, with validation
- [x] Clients, item catalog, discounts, VAT entry, status, numbering
- [x] IndexedDB local storage and encrypted import/export
- [x] PWA manifest + same-origin service worker
- [x] Stripe/Cloudflare worker *unactivated* integration scaffold

## Must be completed before billing real customers
- [ ] Verified real identity and server-side entitlements (Firebase/Auth equivalent)
- [ ] Stripe sandbox end-to-end including subscription upgrades/downgrades, tax, receipts and refunds
- [ ] Independent security audit of production authentication, webhook validation and storage
- [ ] Country-specific legal review of invoice fields, invoice issuance and retention; country pack versioning
- [ ] GDPR privacy notice, business terms, cookie declaration as appropriate, security and incident response
- [ ] Correct currency minor units (e.g. JPY) and tax-rounding vectors for target countries
- [x] Locally generated selectable/searchable Unicode PDF with scoped layout/pagination tests
- [ ] Independent PDF accessibility/PDF-standard certification and structured e-invoice formats where required
- [ ] Physical-device OCR accuracy and complete offline-model acceptance (same-origin Tesseract is implemented; optional engine binaries are not precached)
- [x] Scoped issued snapshots, linked credit notes and append-only financial history with restore tests; not fiscal certification
- [x] Local save/conflict/failure/10,000-record acceptance and unchanged schema 1; future migrations need separate tests
- [ ] External/mobile device acceptance (iOS Safari, Android, Edge, Chrome, Firefox)
- [ ] Independent accessibility and usability testing, automatic visual regression screenshots
- [x] Manual encrypted export, file verification, reviewed atomic restore and recovery/migration guidance
- [ ] Validate domain name and trademark (InvoicePico is a working brand, not legally cleared)
- [ ] Real operating company merchant details, tax registrations or Merchant of Record decision

**Do not market it as "legal in almost every country", "certified payroll" or "fully protected cloud sync" until the corresponding gates are demonstrably met.**
