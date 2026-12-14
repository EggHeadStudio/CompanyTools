# InvoicePico — B-phase final engineering acceptance

**B-phase local engineering acceptance: COMPLETE.** This is scoped to the existing local-first application features and the automated/browser workflows recorded below. It does **not** authorize a commercial launch or establish legal, banking, print-quality, PDF-standard or country-compliance certification.

## Milestone status

| Milestone | Local engineering status | Verified scope |
|---|---|---|
| B.1 | PASS | Invoice field visibility, references, saved/issued snapshots and settings defaults |
| B.2.1 | PASS | Finnish and Estonian domestic references, ISO 11649 RF, validation and issuance locks |
| B.2.2 | PASS | Swedish OCR1–OCR4, agreement-aware allocation and backup persistence |
| B.3.1 | PASS | Finnish v4/v5 barcode, 54-digit virtual code, Code 128 vector drawing and visibility rules |
| B.3.2 | PASS | EPC/SEPA validation, local QR generation and independent exported-PDF decoding |
| B.3.3.1 | PASS | Searchable Unicode A4 PDF architecture and all five document types |
| B.3.3.2 | PASS | Five visual country presets, first-page payment codes and explicit unverified regulatory evidence |
| B.4.1 | PASS | Quote lifecycle and quote-to-invoice conversion with fresh identity/payment state |
| B.4.2 | PASS | Manual append-only payment events, partial/full balances, reversals and stale/concurrent-save protection |
| B.4.3.1 | PASS | Linked credit notes, partial allocations, reversal and source-document preservation |
| B.4.3.2 | PASS | Fee-free manual payment reminders from the authoritative open balance, saved snapshots and searchable PDFs |
| B.4.4.1 | PASS | Versioned recurring templates and explicitly confirmed invoice-draft generation |
| B.4.4.2 | PASS | Dynamic PDF pagination, continuation layout, long content and payment-code reservation; see [detailed report](RELEASE_CLOSURE_B_4_4_2_REPORT.md) |

## Implemented B-phase feature inventory

- Invoice and document field visibility, references and saved/issued-document snapshots.
- Finnish and Estonian domestic references, ISO 11649 RF references, and Swedish OCR references.
- Finnish printable Code 128 barcode, virtual barcode, and EPC/SEPA payment QR.
- Searchable Unicode PDFs for invoices, quotes, receipts, credit notes, payslips and payment reminders, using locally bundled libraries and fonts.
- Five country-specific visual layout presets with the regulatory-evidence content marked unverified.
- Quote lifecycle, fresh quote-to-invoice conversion and linked references.
- Manual invoice payment history, balance resolution, correction/reversal events, linked credit notes and applied credits.
- Manual payment-reminder snapshots and recurring templates that generate ordinary drafts only after explicit user action.
- Local IndexedDB storage, encrypted backup/restore and offline/PWA shell refresh behavior.
- Three independent workspace demonstration tiers and 23 supported interface languages.

No background invoice issuance, automatic delivery, payment collection, bank reconciliation, refund processing, accounting ledger, authority connection or production authentication/payment integration was added.

## Integrity and end-to-end evidence

- Exact minor-unit and tax calculations passed existing model tests. Payment entries and credit allocations are separate histories; corrections are append-only/reversed rather than silently rewriting past events. Reminders use the same authoritative balance calculation.
- Quote conversion and recurring generation create fresh document identities and preserve required source links. Editing recurring schedules does not rewrite generated invoice snapshots.
- Issued invoice/credit snapshots, payment events, reminder records and recurring template links survived encrypted backup export/import tests. The backup format and IndexedDB schema were not changed in B.4.4.2.
- The updated PDF renderer produced every expected controlled line exactly once, retained formatted line totals and invoice totals, maintained A4 page dimensions, kept text within page bounds and retained searchable Unicode output.
- Finnish barcode and EPC QR remained on the first invoice page; the QR decoded independently from the exported PDF. The Code 128 vector bars measured 92.8 × 11.5 mm. Calibrated printing and financial-institution reader acceptance were not performed.
- The recurring workflow was exercised in all three tiers, including explicit review, draft generation, duplicate-request protection, edit/history, pause/resume/archive, searchable PDF and backup relationships.

## Executed automated acceptance

| Check | Result |
|---|---|
| Node unit tests | PASS — 130/130 |
| Syntax/source check | PASS — `npm run check` |
| Whitespace/error check | PASS — `git diff --check` |
| Global localization/responsive browser matrix | PASS — 7,544 cases (41 screens/states × 23 locales × 8 widths); zero untranslated candidates, overflow or page errors |
| A.4 searchable PDF matrix | PASS — 60 PDFs, 12 document languages, five document types and three invoice layouts |
| B.1–B.4.4.2 browser regressions | PASS — all listed milestone workflows |
| In-memory and browser smoke workflows | PASS — PDF download, encrypted backup restore, OCR flow, mobile navigation and no reported console/page errors |
| Offline/PWA under `/CompanyTools/InvoicePico/` | PASS — 23 locales available offline, prior shell removed, IndexedDB retained, offline PDF/code workflow passed |
| B.4.4.2 1/10/28/30/100 short-row pagination | PASS — 1/1/2/2/5 pages without codes |
| B.4.4.2 10/30/100 rows with all payment codes | PASS — 2/2/5 pages, codes only on page one |
| Long descriptions, party data and multi-page notes | PASS — four-page PDF visually inspected |
| Five document types and reminder PDF | PASS — existing searchable-PDF and reminder regressions |
| Classic/Modern/Compact, five presets, three plans | PASS — representative renderer matrix and milestone regressions |
| Encrypted backup/restore and financial relationships | PASS — model and browser acceptance |

The expanded responsive matrix added the recurring-template route and its create dialog. Its Greek 320 px run exposed a long action label causing horizontal overflow; mobile page-header and empty-state action labels now wrap, and the complete 7,544-case matrix passes.

Detailed current pagination counts, line density, PDF sizes, export timings and visual evidence are in [`RELEASE_CLOSURE_B_4_4_2_REPORT.md`](RELEASE_CLOSURE_B_4_4_2_REPORT.md) and [`evidence/b4_4_2_pdf/`](evidence/b4_4_2_pdf/). The shell cache is `invoicepico-shell-v0.9.32`.

## Final acceptance matrix

| Area | Result |
|---|---|
| B.1–B.4.4.2 scoped local implementation | PASS |
| Dynamic page-height and row measurement | PASS |
| Short-description page-density targets | PASS |
| Long descriptions/notes and continuation pages | PASS |
| First-page Finnish barcode, virtual code and EPC QR | PASS |
| Code 128 vector geometry | PASS — 92.8 × 11.5 mm |
| EPC QR decoded from actual PDF | PASS |
| Searchable Unicode text | PASS |
| Missing/duplicated rows or incorrect line/total amounts | PASS — none found in controlled fixtures |
| A4 geometry, page indicators and in-page text bounds | PASS |
| Five document types and reminder PDFs | PASS |
| Three subscription tiers | PASS |
| 23-locale interface coverage | PASS |
| Responsive acceptance at 320–1920 px | PASS |
| Quote conversion | PASS |
| Payment ledger and reversal | PASS |
| Credit allocation and reversal | PASS |
| Manual payment reminders | PASS |
| Recurring templates and draft generation | PASS |
| IndexedDB/encrypted backup relationships | PASS |
| Offline/PWA shell update and local PDF generation | PASS |
| Physical barcode print-quality verification | BLOCKED — calibrated ISO/IEC 15416/reader testing remains outstanding |
| Real banking-app/PSP QR acceptance | NOT TESTED |
| Live GitHub Pages deployment | NOT TESTED |
| Physical iOS/Android acceptance | NOT TESTED |
| Country-specific statutory compliance/authority approval | BLOCKED where applicable; not implemented or independently reviewed |
| PDF/A, PDF/UA, EN 16931 or certified structured e-invoicing | NOT CLAIMED |

## Release blockers and remaining limits

The legal release checklist remains **commercial release blocked**. Qualified legal/tax review, verified company identity and commercial terms, consumer/cancellation workflows, privacy/controller and hosting review, accessibility review and jurisdiction-specific requirements still require evidence and approval. Native-speaker review of every locale is also pending.

Country presets are visual only. No government authorization, certified software, fiscal-device, structured e-invoice or authority-specific QR/XML integration is present. Finnish print geometry is a software measurement only: no calibrated ISO/IEC 15416 grade or bank-reader acceptance is claimed. EPC QR decoding does not establish compatibility with every bank app or payment provider.

Live deployment and real iOS/Android device acceptance remain untested. Cloudflare, authentication and Stripe integration remain future D-phase work. OCR binaries are not precached for offline use. PDF/A, PDF/UA, EN 16931 and universal legal compliance are not claimed.

The work is ready for a separately scoped **C-phase data-reliability** plan. C-phase implementation was not started. **Commercial launch is not authorized.**

No Git commit or push was performed.
