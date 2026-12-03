# Legal and privacy implementation report

## Implemented

- Seven public, hash-routed legal-information pages and a Legal & Privacy index, also available from application Settings. Public routes use the existing static `index.html` entry point and therefore work under the GitHub Pages project subpath.
- English canonical drafts for Terms, Privacy, Data & Backups, Billing & Cancellation, Cookies & Local Storage, Responsible Computing, and Company Information. Pages show a version, update date, draft notice and English-authority notice.
- Provider identity fields are explicit placeholders; no legal identity, address, registration or VAT details were invented.
- Landing-page “Lightweight by Design” section and grouped footer links, limited to claims supported by the source audit.
- Billing preview states no current checkout, charge, trial or renewal. Two unchecked review acknowledgments gate the local test-record button; the payment button remains disabled. The local record is explicitly marked editable and non-tamper-resistant, and contains document versions, timestamp, preview tier, language, and null account/checkout identifiers. No checkout or payment is activated.
- Data-flow audit, legal release checklist, responsible-computing evidence, and this report.
- Backup screen shows the last successful export timestamp when one is available. Imports restore as a separate workspace; deletion remains protected by an explicit confirmation.

## Validation performed

- `npm test`: 31/31 passed. `npm run check`: passed for app modules and service worker.
- In-memory desktop/mobile browser flow: public legal routes, footer, app legal index, acceptance controls, draft receipt metadata, delete confirmation, invoice/PDF/backup/scan and payroll path; no page errors or horizontal overflow.
- Local HTTP deployment-path smoke test at `/InvoicePico/`: legal pages and legacy `#/privacy` alias loaded, real IndexedDB opened with three demo workspaces, service worker controlled the page, an in-app legal page remained available offline, no external requests were observed, and mobile layout had no document-width overflow. This simulates the repository subpath locally; it is not a test of the live GitHub Pages host.
- Desktop and mobile legal page screenshots inspected. The mobile processing table is horizontally scrollable to preserve readable column text.

## Verified against the current source

Workspace records are stored in IndexedDB; active workspace and interface language use localStorage. PDF/OCR/backup operations are client-side. No app analytics, remote fonts, tracking pixels or document-upload flow was found. Stripe adapter code is disabled and no checkout action invokes it. Firebase is not active. GitHub Pages can process visitor technical information, including IP logs according to GitHub's current privacy statement; deployment roles and retention require confirmation.

## Limitations and release blockers

These are implementation drafts, not lawyer-approved or legally certified documents. Commercial launch is blocked until provider identity, hosting roles/terms, legal bases, transfers, retention, support contact, consumer applicability, withdrawal/cancellation/refund handling, payment roles, processor contracts, DPA need, jurisdiction, liability language, target-country invoice/payroll rules and reviewed legal translations are confirmed. The local acceptance record is not proof of contract formation and cannot support live payment entitlement. No Stripe, Firebase or Cloudflare service was activated.

The automated browser harness uses an in-memory IndexedDB substitute. A separate local HTTP smoke test covers real IndexedDB and local service-worker behavior, but neither test verifies the live hosting provider, iOS/Safari storage, PWA installation, or legal compliance.
