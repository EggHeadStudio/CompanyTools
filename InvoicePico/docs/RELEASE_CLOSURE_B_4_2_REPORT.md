# InvoicePico — Release Closure B.4.2

## Professional invoice payment tracking and outstanding balances

**Result: COMPLETE for the scoped local-first implementation and automated acceptance.** No Git commit or push was made.

## Implementation

The invoice payment ledger is stored in each existing workspace as append-only payment and reversal events. Events are linked to a workspace and invoice, and include a unique event ID and operation ID, amount in integer currency minor units, invoice currency, payment date, payment method, optional bank transaction reference and note, timestamps, source, and (for reversals) the original event ID and reason.

Payment entry is available on issued invoices only. Users enter an amount, date, method, and optional reference/note, review the details, and confirm. Supported methods reuse the receipt vocabulary: bank transfer, cash, card, mobile payment and other. The UI clearly identifies the entries as manual and bank-unverified. Overpayments, zero/negative amounts, invalid dates, unsupported methods, currency mismatches and payments on drafts are rejected.

Amounts are parsed with the selected locale's decimal and grouping separators and saved as safe integer minor units. Currency precision is read from `Intl.NumberFormat`, including zero-decimal currencies. The existing invoice calculation remains authoritative and unchanged. Payment tracking rejects invoice totals that cannot be represented in the currency's supported minor-unit precision rather than silently rounding them. There is no currency conversion.

One central resolver calculates invoice total, effective payments, outstanding balance, unpaid/partially-paid/paid state, and overdue state. Overdue is separate from settlement and requires an issued invoice, a valid past due date and a positive outstanding balance. Drafts are excluded from receivables; a fully settled invoice cannot be overdue.

The editor shows original total, paid amount, outstanding balance, settlement and overdue indicators, and payment history with dates, methods, reference/note, timestamps and reversal state. Document list indicators/filters and dashboard receivable summaries use the same resolver. Payment events do not change invoice line items, taxes, invoice total, payment references, barcodes, QR codes or issued PDF snapshots.

Reversals append a separate event with a required reason. The original payment remains visible and unchanged; a payment can be reversed only once. Idempotency keys make a repeated matching operation return the existing event; key reuse with different details is rejected. IndexedDB read/write transactions validate issue state and current outstanding balance at write time, serialize concurrent records and prevent two competing entries from exceeding the balance. Workspace writes preserve concurrent append-only events when stale autosave snapshots are saved.

Encrypted backup export/import preserves the ledger and remaps restored event workspace IDs to the newly imported workspace. New workspaces start with an empty ledger. Demo workspaces include a clearly identified sample payment event. Old imported invoices carrying `paid`/`overdue` status but no payment history are normalized to issued/sent and retain a legacy-status warning; no fictitious payment is created.

Quotes, receipts, credit notes and payslips are not treated as invoices by the ledger. Quote conversion continues to create an unpaid invoice draft. Existing receipt payment method and note remain independent of ledger entries. All three subscription tiers support the same payment tracking workflow.

## Files changed

- `src/model.js` — currency minor-unit parsing/formatting, ledger sanitation, central summaries, payment/reversal creation and demo/legacy handling.
- `src/db.js` — atomic payment/reversal transactions, idempotency and stale-save event merging.
- `src/app.js` and `styles.css` — payment summary/history, record/reversal dialogs, dashboard and document-list integration, responsive styling and safe view-transition cancellation.
- `src/i18n-b4-2.js` and `src/i18n.js` — 62 new localized phrases for all 23 supported locales.
- `sw.js` — app-shell cache advanced to `invoicepico-shell-v0.9.25`; new catalog is precached.
- `package.json` — syntax check includes the B.4.2 catalog.
- `tests/b4_2-payment-ledger.test.mjs`, `tests/browser_b4_2_payments.py` — payment unit and browser acceptance.
- Localization regression scripts updated for document-language preview semantics and the new locale module; the global audit and inventory were refreshed.

## Acceptance matrix

| Area | Result |
|---|---|
| Payment ledger model | PASS |
| Exact monetary calculation | PASS |
| Record payment | PASS |
| Partial payments | PASS |
| Full settlement | PASS |
| Outstanding balance | PASS |
| Overdue indicators | PASS |
| Payment history | PASS |
| Correction/reversal | PASS |
| Duplicate/concurrency prevention | PASS |
| Document list integration | PASS |
| Dashboard integration | PASS |
| Three subscription tiers | PASS |
| 23-locale UI acceptance | PASS |
| Encrypted backup/restore | PASS |
| Offline/PWA | PASS |
| Responsive acceptance | PASS |
| Existing regression tests | PASS |

## Verification results

- `npm test`: **104/104 passed**.
- `npm run check`: passed across application, model, database, localization, PDF, backup, payment-reference, OCR and service-worker JavaScript.
- B.4.2 browser workflow: Simple, Advanced and Entrepreneur passed. For each tier it recorded EUR 500 of a EUR 1,250 invoice, reloaded, rejected EUR 750.01 overpayment, recorded EUR 750 to settle, reversed the first event, and confirmed EUR 500 outstanding. Two concurrent EUR 300 attempts against the remaining EUR 500 resulted in exactly one success. Encrypted backup restore retained the event history and recalculated the same balance. All 23 interface languages and 8 widths (320, 375, 390, 430, 768, 1024, 1440 and 1920 px) were checked; no horizontal page overflow occurred.
- Global browser localization gate: **7,176 route/state/locale/width combinations** (39 route/state groups × 8 widths × 23 locales). All 993 keys exist and are nonempty in every locale; no placeholder mismatch, untranslated application-owned strings/attributes, overflow or page errors. Unsaved drafts and financial values remained stable. Document preview canvas labels correctly remain in the document's own language and are excluded from the interface-language comparison.
- A.3.2 browser localization: 6 routes × 23 locales, with 240 responsive checks, passed.
- A.4 offline/PWA: passed under the mapped `/CompanyTools/InvoicePico/` local deployment path; all 23 locales loaded offline, B.4.2 catalog cached, previous shell cache removed, and IndexedDB retained.
- In-memory browser flow: passed, including localized document editing and PDF generation. The newly bundled B.4.2 module uses a unique internal identifier so it does not collide with existing classic-script module variables.
- B.1, B.2.1, B.2.2, B.3.1, B.3.2, B.3.3.1, B.3.3.2 and B.4.1 focused regressions passed during this implementation run. Existing barcode physical quality and bank-reader acceptance limitations remain as stated in earlier reports.
- `git diff --check`: passed.

## Remaining limitations and follow-up

Payment records are user-entered local information, not verified bank settlements or a certified accounting audit trail. The application does not implement overpayment, customer-credit allocation, refunds, credit-note offsets, bank reconciliation, payment gateways or automatic reminders. A legacy paid/overdue invoice without payment events needs user review. Live GitHub Pages, physical-device behavior and professional legal/accounting review were not established by this automated acceptance.

B.4.3 remains future work for credit application and correction workflows. B.4.3 and B.4.4 were not started.
