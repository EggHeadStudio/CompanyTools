# InvoicePico — Release Closure B.4.3.2

**Result: COMPLETE for the scoped local-first manual reminder workflow.** No Git commit or push was made.

## Implementation

- Added a standalone payment-reminder record in `workspace.paymentReminders`. Reminder IDs and per-invoice sequences are independent from invoice numbers. Reminder records are not documents, receivables, revenue, payments, credits, or tax events.
- Added one eligibility resolver using the existing B.4.2/B.4.3.1 financial summary. A reminder can be prepared only for an issued invoice with a valid past due date, a positive outstanding balance, and no legacy payment ambiguity or financial integrity error. Drafts, not-yet-due invoices and settled balances are unavailable for ordinary overdue reminders.
- The review screen shows the source invoice identity, dates, currency, customer, original total, effective payments, applied credits, current balance, payment destination and payment reference. The user can choose Document Language independently and edit an optional message. The proposed polite request is shown before saving.
- Saving is performed in a single IndexedDB read/write transaction. It re-reads the workspace and authoritative ledger, verifies the reviewed outstanding amount, and rejects stale balances. Refreshing after a conflict reloads current data and keeps the user's edited message. Repeated submissions using the same operation ID return the same reminder; an ID reused for different content is rejected.
- Reminder snapshots retain the seller, customer, invoice, currency, payment destination/reference, payment and applied-credit amounts, balance, date, message, language and formatting locale. Later payments, credit allocations or reversals affect new reminders only. A sent reminder's snapshot and declared-send metadata cannot be edited.
- The sent state is set only by an explicit confirmation form recording the user's declared date, channel and optional note. Export does not change the state. The transaction rechecks the current balance before marking a prepared reminder sent and rejects a stale snapshot. The interface says that marking a reminder sent records the user's statement only; it does not transmit the reminder or confirm delivery.
- Added a searchable Unicode A4 reminder PDF. Long custom text flows onto further pages rather than being silently truncated. The letter identifies the source invoice, issue and due dates, original total, payments, applied credits, amount outstanding, recipient, seller and available payment details, with a polite request and a “disregard if paid” message. No fee, interest, deadline, barcode or QR code is invented.
- Added reminder actions to eligible invoice rows in Documents and the invoice editor, plus reminder history and PDF reopen/export actions. The dashboard has a compact overdue-invoice shortcut using the same existing financial resolver. Reminders do not enter dashboard income or invoice totals. Invoice deletion is blocked while reminder history is linked.
- The workflow is available in Simple, Advanced and Entrepreneur. All **30 new interface phrases** have translations in all **23 supported locales**. Document Language stays separate from Interface Language.
- Added reminder persistence to normal workspace saves and import sanitation. Existing encrypted backup format required no encryption change; reminder snapshots are preserved and workspace IDs are remapped safely during restore. The offline shell now includes the new modules as `invoicepico-shell-v0.9.27`.

## Financial and legal boundaries

The reminder amount is the central resolver's integer-minor-unit balance: issued invoice total less effective recorded payments and effective applied credits. Reversed events and unapplied credits are excluded. Example A verifies EUR 1,250.00 − EUR 500.00 − EUR 300.00 = **EUR 450.00**. A later EUR 200.00 payment produces a new EUR 250.00 reminder while the old EUR 450.00 snapshot remains unchanged. Reversing the EUR 300.00 allocation produces EUR 750.00 for a new reminder without rewriting the earlier snapshot.

This is a fee-free, manually prepared notice. The app does not decide whether a buyer is a consumer or business, calculate legal charges, set collection deadlines, or claim jurisdiction-wide compliance. Official guidance reviewed: [KKV: how debt collection proceeds](https://www.kkv.fi/kuluttaja-asiat/perinta-ja-maksujarjestelyt/nain-perinta-etenee/), [KKV: good practice in consumer debt collection](https://www.kkv.fi/kuluttaja-asiat/tietoa-ja-ohjeita-yrityksille/kuluttaja-asiamiehen-linjaukset/hyva-perintatapa-kuluttajaperinnassa/), [Finlex: Debt Collection Act 513/1999](https://www.finlex.fi/fi/lainsaadanto/1999/513), and [Your Europe: late payments between businesses](https://europa.eu/youreurope/business/finance-and-tax/making-receiving-payments/late-payment/index_en.htm). The legal framework depends on the transaction and parties; generated letters should be reviewed for the user's circumstances.

## Acceptance matrix

| Area | Result |
|---|---|
| Reminder eligibility | PASS |
| Correct outstanding amount | PASS |
| Partial payments accounted for | PASS |
| Applied credits accounted for | PASS |
| Reversal handling | PASS |
| Create/review reminder | PASS |
| Searchable PDF output | PASS |
| Historical snapshots | PASS |
| Manual sent-status history | PASS |
| Multiple reminders | PASS |
| Duplicate/concurrency prevention | PASS |
| Stale-balance protection | PASS |
| Dashboard/documents integration | PASS |
| Three subscription tiers | PASS |
| 23-locale UI acceptance | PASS |
| Encrypted backup/restore | PASS |
| Offline/PWA | PASS |
| Responsive browser acceptance | PASS |
| Existing regression tests | PASS |

## Verification

- **119/119 Node tests passed**, including six new B.4.3.2 tests for effective-balance calculation, settled/not-due/draft/legacy eligibility, old snapshot preservation after payment and credit reversal, encrypted backup restore, and all 23 translations.
- `npm run check` and `git diff --check` passed.
- `tests/browser_b4_3_2_reminders.py` passed on all three plans and widths **320, 375, 390, 430, 768, 1024, 1440 and 1920 px**. It covered dashboard filtering, Documents-row and invoice-editor actions, EUR 450.00 reminder creation, Finnish-language searchable PDF extraction, a long multi-page message, duplicate submissions, manual send declaration, a concurrent payment during review, preserved message on refresh, rejection of a stale prepared reminder at send-finalization, EUR 200.00 follow-up snapshot and unchanged invoice total.
- Browser localization coverage passed for **23 locales and 20 audited routes**: 1,054 catalog keys per locale, zero untranslated screens, zero horizontal-overflow findings, zero page errors, and preservation of unsaved draft and financial data while switching language.
- Existing browser regressions passed: B.1, B.2.1, B.2.2, B.3.1, B.3.2, B.3.3.1, B.3.3.2, B.4.1, B.4.2 and B.4.3.1. A.4 PDF acceptance (60 PDFs) and the A.4 offline/PWA GitHub Pages path check passed. The in-memory browser workflow passed with no page errors or mobile overflow.
- Encrypted reminder backup round-trip, workspace-ID remapping, searchable PDF text, three-plan behavior, local cache module inclusion and offline localization were verified. No live GitHub deployment or physical-device acceptance is claimed.

## Known limitations and next work

- Reminder sending is manual only. There is no email/SMS delivery, scheduling, legal-proof-of-service record, interest or reminder fee calculation.
- Legacy invoice paid/overdue flags without ledger events remain ineligible until reviewed through the existing workflow.
- B.4.4 was not started.
- No Git commit or push was performed.
