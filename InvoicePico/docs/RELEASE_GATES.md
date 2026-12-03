# Required gates before claiming a global paid production launch

## Current readiness
- [x] Responsive app shell and English marketing landing page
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
- [ ] Selectable, accessible Unicode PDF and certified structured e-invoice formats where required
- [ ] Real OCR for supported mobile devices with private offline models and accuracy evaluation (currently native browser feature only)
- [ ] Immutable issued-document history and credit note audit linking
- [ ] Safe local migrations, huge dataset stress tests and multi-tab conflict policy
- [ ] External/mobile device acceptance (iOS Safari, Android, Edge, Chrome, Firefox)
- [ ] Independent accessibility and usability testing, automatic visual regression screenshots
- [ ] Automated backup reminders and recovery education (preferably optional user-managed folder sync)
- [ ] Validate domain name and trademark (InvoicePico is a working brand, not legally cleared)
- [ ] Real operating company merchant details, tax registrations or Merchant of Record decision

**Do not market it as "legal in almost every country", "certified payroll" or "fully protected cloud sync" until the corresponding gates are demonstrably met.**
