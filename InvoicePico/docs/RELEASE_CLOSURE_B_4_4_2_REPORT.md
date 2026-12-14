# Release Closure B.4.4.2 — PDF pagination and print-quality acceptance

**Local engineering result: PASS.** The short-description pagination defect is materially corrected. The invoice preview and PDF export still use the same `renderDocumentPages()` renderer and therefore share page-break decisions. No financial model, barcode encoder, QR payload, OCR, subscription rule, storage schema, or encrypted-backup format was changed.

## Root cause and changes

The prior renderer repeated the complete seller/customer header on every continuation page. That pushed the table down to roughly y=600–725 in the 1,754 px canvas, while a normal one-line row was assigned approximately 74–100 px. The accumulated row space and repeated content left only about six rows on many continuation pages. Fixed total/payment reservations and truncated party text also made layout estimates inaccurate for long content.

The renderer now:

- Measures wrapped description rows and reserves only their actual line height; a normal row is 50 px (about 9.6 pt at the existing A4 output scale), with height added for wrapping and discounts.
- Uses a compact continuation header with company/document identity and page number instead of repeating the full party block. The repeated table heading remains visible.
- Reserves the first-page payment-code area from the active QR and Finnish code geometry. Codes are drawn only on page one; later pages reclaim that space.
- Balances rows over the available pages instead of greedily filling early pages and leaving a nearly empty last page.
- Moves long notes/additional information to measured continuation text pages when they cannot safely share the totals area. Long seller/customer values and descriptions wrap instead of being clipped.
- Measures the totals, payment instructions, optional fields and signature against the final row position. The A4 footer remains on the page and totals are not reserved on every intermediate table page.
- Preserves the selectable Unicode text layer and raster/vector split used by the current PDF architecture.

The local-first shell cache advanced from v0.9.28 to **v0.9.32** so deployed browsers request the updated renderer and responsive styles. The service-worker offline workflow retains IndexedDB records while replacing the previous shell.

## Controlled pagination results

| Rows | Prior pages, no payment codes | Current pages, no payment codes | Current rows per page |
|---:|---:|---:|---|
| 1 | 1 | 1 | 1 |
| 10 | 3 | 1 | 10 |
| 28 | 6 | 2 | 14 / 14 |
| 30 | 6 | 2 | 15 / 15 |
| 100 | 18 | 5 | 17 / 21 / 21 / 21 / 20 |

| Rows | Current pages with Finnish barcode + virtual code + EPC QR | Current rows per page |
|---:|---:|---|
| 10 | 2 | 5 / 5 |
| 30 | 2 | 12 / 18 |
| 100 | 5 | 12 / 23 / 23 / 22 / 20 |

All target page limits pass. The 10-row payment-code fixture uses two pages because the first-page code zone and final totals must both remain clear. Code labels/graphics occur on page one only. The 100-row cases have no sparse two-row tail page.

The independent PDF test checked A4 dimensions, page order, footer page indicators, every line identifier exactly once, every expected formatted line amount and invoice total, party names, searchable content, and text word boxes inside the page. It found no missing or duplicated rows and no out-of-page text.

## Long content and visual inspection

A four-page stress fixture combined a long customer address, three multi-line descriptions and long notes. All start/end markers appeared once, the notes continued cleanly, and the total stayed with the final table page. The full-page contact sheet was visually inspected; no row, amount, description or note was clipped or covered. Evidence: [`long-content-contact-sheet.jpg`](evidence/b4_4_2_pdf/long-content-contact-sheet.jpg).

The controlled short-line contact sheet was also visually inspected: [`pagination-contact-sheet.jpg`](evidence/b4_4_2_pdf/pagination-contact-sheet.jpg). Fixture-by-fixture page counts, row density, PDF sizes, warmed local export timings, style/country cases and code measurements are recorded in [`pagination-metrics.json`](evidence/b4_4_2_pdf/pagination-metrics.json).

## Payment-code and searchable-PDF integrity

- The exported EPC QR from the actual PDF was rasterized and independently decoded. It retained EPC payload prefix `BCD / 002 / 1 / SCT` and the normalized Finnish IBAN `FI2112345600000785`.
- Code 128 vector bars measured **92.8 × 11.5 mm** from the exported PDF. The established quiet-zone and encoder implementation were not changed. This engineering check is not a calibrated print-quality or bank-reader certification.
- The payment-code labels were present on page one and absent from continuation pages. First-page barcode, virtual code and QR graphics were not moved or duplicated.
- Searchable Unicode behavior passed the B.3.3.1 acceptance across invoice, quote, receipt, credit note and payslip documents, all three tiers, and multiple scripts/diacritics. B.4.4.2 also verified selectable identifiers, amounts, totals and long text from the exported PDFs.

## Styles, countries, plans and document workflows

The production renderer passed 30-row and content-completeness cases for:

| Plan | Layout | Country preset |
|---|---|---|
| Simple | Classic | Standard |
| Advanced | Classic | Finland |
| Entrepreneur | Modern | Germany |
| Entrepreneur | Modern | Netherlands |
| Entrepreneur | Compact | Sweden |
| Entrepreneur | Classic | Estonia |

All six rendered two pages with all 30 row markers. Existing B.3.3.1 browser acceptance also passed all five document types across Simple, Advanced and Entrepreneur. Payment-reminder PDF generation passed in all three tiers. The B.4.4.1 recurring workflow generated a new invoice draft and searchable PDF only after user confirmation, and retained its links through encrypted backup restore.

## PDF size and timing

The warmed dedicated fixtures produced searchable PDFs of 49,999 B (1 row), 60,858 B (10 rows), 107,577 B (28 rows), 110,870 B (30 rows), and 275,406 B (100 rows), without payment codes. With all codes, sizes were 121,679 B (10 rows), 145,832 B (30 rows), and 312,335 B (100 rows). Export duration varied from roughly 120–385 ms in local Chromium for these individual fixtures; see the JSON for the actual run values.

The A.4 comparison reported a 53,593 B average and 115.1 ms average for its new searchable-PDF fixture set, versus 117,028 B and 57.8 ms for the legacy raster-only output; visual mean difference was 2.66/255. That comparison measures searchable-text overhead and is not a like-for-like pre/post pagination benchmark. The historical pagination report recorded page counts, not comparable PDF sizes or export timings, so no old byte/time values are inferred.

## Browser, localization, backup and offline results

- `npm test`: **130/130 passed**; `npm run check` and `git diff --check` passed.
- The current localization/responsive browser matrix executed **7,544 combinations**: 41 screens/states × 23 locales × 8 widths (320, 375, 390, 430, 768, 1024, 1440, 1920 px). It included the recurring-template route and create-template dialog. There were zero untranslated visible candidates, zero untranslated attribute candidates, zero horizontal overflow cases and zero browser page errors. All locales contain 1,085 source keys with no missing values or placeholder mismatch.
- A.4 generated and checked 60 searchable PDFs across 12 document languages, five document types and three invoice layouts. The separate five-type tests covered all three plans.
- The complete targeted browser regression set passed: A.1, A.2, A.3.1, A.3.2, A.4 PDF, B.1, B.2.1, B.2.2, B.3.1, B.3.2, B.3.3.1, B.3.3.2, B.4.1, B.4.1 pagination, B.4.2, B.4.3.1, B.4.3.2, B.4.4.1, B.4.4.2, Batch 004.1, in-memory workflow and browser smoke.
- Encrypted backup/import and document/payment/credit/reminder/recurring relationships passed their existing browser and unit regressions.
- Offline/PWA acceptance passed under `/CompanyTools/InvoicePico/`: all 23 locales were available offline, the prior shell cache was removed, IndexedDB was retained, and offline PDF/code workflows passed. OCR engine binaries remain intentionally un-precached.
- A mobile Greek recurring screen overflow at 320 px found during the expanded matrix was corrected by allowing long translated page-header and empty-state action labels to wrap. The full matrix then passed with zero overflow.

## Acceptance matrix

| Area | Result |
|---|---|
| Root cause identified | PASS |
| Dynamic page-height and measured row decisions | PASS |
| No-code 10 / 30 / 100 row targets | PASS — 1 / 2 / 5 pages |
| Code-enabled 10 / 30 / 100 row targets | PASS — 2 / 2 / 5 pages |
| Long descriptions, party values and notes | PASS |
| First-page barcode, virtual code and QR | PASS |
| Code 128 vector dimensions | PASS — 92.8 × 11.5 mm |
| EPC QR independently decoded from PDF | PASS |
| Searchable Unicode text and all row amounts | PASS |
| Missing, duplicated or out-of-page rows/text | PASS — none found |
| Continuation pages, totals and footers | PASS |
| Five document types and reminders | PASS |
| Classic/Modern/Compact and five country presets | PASS |
| Three subscription tiers | PASS |
| 23-locale responsive matrix | PASS — 7,544/7,544 |
| Quote, payment, credit, reminder and recurring flows | PASS |
| Backup, offline/PWA and IndexedDB retention | PASS |
| Physical barcode print/bank-reader verification | BLOCKED — physical/calibrated testing not performed |
| Real banking-app QR acceptance | NOT TESTED |
| Live GitHub Pages and real iOS/Android devices | NOT TESTED |
| Country-law, PDF/A, PDF/UA, EN 16931 certification | NOT CLAIMED |

## Remaining limits

Country presets remain visual layouts; they do not implement authority integrations or certify statutory invoices. Finnish bank print quality has not been measured with calibrated ISO/IEC 15416 equipment, and no bank-reader claim is made. Real bank-app QR acceptance, native-speaker/legal review, live production deployment and real iOS/Android acceptance remain pending. PDF/A, PDF/UA, EN 16931, certified electronic invoicing and universal legal compliance are not claimed. Company identity and commercial terms remain release inputs.

No Git commit or push was performed.
