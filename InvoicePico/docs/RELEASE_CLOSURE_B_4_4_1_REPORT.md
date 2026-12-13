# Release Closure B.4.4.1 — Recurring Invoice Templates

**Local implementation and acceptance: PASS.** This milestone adds local-first, versioned recurring invoice templates. A user can create a template from a blank setup or an existing invoice and then explicitly review each due period before generating a new invoice draft. There is no background schedule, automatic issue, delivery or payment collection.

## Implementation

- `src/recurring-invoices.js`: schema v1, date-only recurrence rules, month-end anchoring, leap-day policy, period discovery, due-date calculation and fresh draft construction.
- `src/db.js`: IndexedDB template persistence, revision checks, lifecycle operations and atomic/idempotent draft generation with stable template-period identity.
- `src/model.js`: workspace defaults and safe import/backup sanitation with workspace remapping and preserved document-template links.
- `src/app.js` and `styles.css`: recurring-template page, form, explicit period review, draft generation, dashboard/documents entry points, history, editing, pause/resume and archive.
- `src/i18n-b4-4-1.js` and `src/i18n.js`: 31 new source phrases in all 23 supported interface languages; 1,085 catalog keys per locale.
- `sw.js`: shell cache v0.9.28 includes the recurring modules and locale catalog for offline use.
- `tests/b4_4_1_recurring_templates.test.mjs` and `tests/browser_b4_4_1_recurring.py`: unit, IndexedDB browser and three-tier acceptance coverage.

Templates contain reusable customer, line, price, tax, currency, document-language and presentation data. They do not reserve invoice numbers. Generated documents receive a new identity and ordinary invoice number, fresh dates and a fresh/unverified payment-reference state. Source payment, credit, reminder, authorization and delivery histories are not copied. Edits preserve previously generated document snapshots.

Weekly, monthly, quarterly and yearly periods use UTC date-only arithmetic and the original anchor. Month-end schedules preserve end-of-month intent (January 31 → February 28 → March 31). February 29 yearly schedules use an explicit Feb 28 or Mar 1 policy. Due dates are N calendar days after the chosen issue date. Missed periods remain individually reviewable. The user must confirm generation; duplicate requests return the existing linked invoice, and stale or paused reviews are rejected.

## Acceptance matrix

| Area | Result |
|---|---|
| Create templates, including from invoices | PASS |
| Weekly/monthly/quarterly/yearly recurrence | PASS |
| Month-end, leap-year, timezone and due-date rules | PASS |
| Explicit draft generation and fresh identity | PASS |
| Payment-reference and historical-event safety | PASS |
| Duplicate and concurrent generation protection | PASS |
| Missed periods, pause/resume/archive and history | PASS |
| Historical invoice snapshots preserved on edits | PASS |
| Dashboard/Documents entry points | PASS |
| Simple, Advanced and Entrepreneur | PASS |
| 23-locale interface catalog and rendered recurring title | PASS |
| Encrypted backup restore and template/document links | PASS |
| Offline/PWA regression under `/CompanyTools/InvoicePico/` | PASS |
| Responsive recurring page at 320–1920 px | PASS |
| Searchable generated invoice PDF | PASS |
| Existing B.1–B.4.3.2 and A.4 regressions | PASS |

## Verification

- `npm test`: **130/130 passed** (baseline was 119).
- `npm run check`: passed.
- Recurring browser acceptance: passed for all three tiers; monthly month-end dates, 14-day due dates, fresh draft status, searchable PDF text, simultaneous duplicate requests, template editing, pause/resume/archive history, invoice-to-template creation, all 23 interface languages and eight viewport widths.
- Encrypted backup roundtrip: template and generated-invoice links restored into a remapped workspace without creating another invoice.
- `git diff --check`: passed.
- B.1, B.2.1, B.2.2, B.3.1, B.3.2, B.3.3.1, B.3.3.2, B.4.1, B.4.2, B.4.3.1 and B.4.3.2 browser regressions: passed. This includes quote conversion, references, OCR, Finnish barcode, EPC QR, searchable PDFs, five country layouts, payment/credit/reminder ledgers, backups and responsive layouts.
- A.4 PDF regression: 60 searchable PDFs passed across 12 document languages, five document types and three invoice layouts. A.4 offline/PWA regression passed at the GitHub Pages base path: all 23 locales were available offline, the v0.9.28 shell removed the old cache and retained IndexedDB data.
- In-memory browser workflow passed with no browser errors or mobile overflow. Its source harness now includes the recurring locale and model modules.
- Existing PDF pagination regression passed correctness checks: 10 short rows → 3 pages, 30 → 6 pages and 100 → 18 pages. The high whitespace/page count remains the dedicated B.4.4.2 issue.

This work does not revise the existing PDF pagination density. The dedicated B.4.4.2 PDF row-density and whitespace work remains outstanding; B.4.4 is not claimed complete. Live GitHub Pages and physical-device acceptance were not performed. No Git commit or push was made.
