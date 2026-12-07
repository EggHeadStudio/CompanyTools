# InvoicePico Batch 004.1 — implementation and verification report

**Reviewed:** 7 December 2026  
**Result:** **Incomplete; not production-ready.** No commit or push was made.

## Baseline and scope

Reviewed the InvoicePico app, existing Batch 004 reports, model/i18n/OCR/PDF/backup/database/demo-tier code, service worker, hero implementation and automated checks. The responsive hero correction was already present and was preserved. The local-first static app and legal/release safeguards remain in place; Stripe and Firebase are disabled.

## Implemented

### OCR-to-open-document

The editor saves its draft before opening Scan & Autofill and carries the document ID across the scan route. The user can choose business-card or existing-invoice source. Invoice roles require explicit customer/Bill to or supplier/From selection. Suggested contact fields are individually approved. A user can apply reviewed fields to the open document, save a new client, or update a selected client after confirmation. Populated-field conflicts offer fill-empty, replace-reviewed or cancel. Unrelated document and financial fields are not imported.

A flow-order issue was corrected so the invoice can be parsed first, then the intended party selected and reviewed before applying. Browser coverage verifies that a populated customer name is retained and invoice total does not change.

### Entrepreneur signature mark

New documents default to signature disabled. Entrepreneur invoice, quote, receipt and credit-note editors support pointer drawing, undo, clear, size, fixed placement and preview. Normalized bounded vector strokes persist with the document and backup. PDF rendering excludes payslips and non-Entrepreneur snapshots; the mark is drawn once in the concluding section/page. UI text describes it as a visual mark, not identity verification.

### Compact layout

Entrepreneur Compact has separate title/party/metadata/table geometry, tighter readable row spacing and greater page capacity. A generated 34-row invoice rendered to 6 pages in Compact versus 10 in Classic. This validates a distinct output path, not every content profile.

### Persistence and cache refresh

Imported signature strokes are sanitized, missing signatures default off, and encrypted backup round-trip tests preserve signature and branding. Service-worker cache key advanced from `invoicepico-shell-v0.9.4` to `invoicepico-shell-v0.9.5` so clients fetch updated shell files on the next service-worker lifecycle.

### Localization additions

All 23 dictionaries have values for the 113 keys in the shared catalog, including new scan/signature/Compact labels. This is catalog coverage only. Many application interface strings remain English. There was no complete rendered-view translation audit or linguistic review, so the 23-language completeness requirement is unmet. Catalog counts (not whole-UI coverage): `en 113/113`, `fi 113/113`, `et 113/113`, `sv 113/113`, `nb 113/113`, `da 113/113`, `de 113/113`, `es 113/113`, `tr 113/113`, `fr 113/113`, `it 113/113`, `nl 113/113`, `pl 113/113`, `pt-PT 113/113`, `pt-BR 113/113`, `uk 113/113`, `cs 113/113`, `sk 113/113`, `hu 113/113`, `ro 113/113`, `el 113/113`, `lt 113/113`, `lv 113/113`.

## Plan capability matrix

| Feature | Simple | Advanced | Entrepreneur |
|---|---:|---:|---:|
| Company logo and accent | No | Yes | Yes |
| Logo size / placement | No | No | Yes |
| Classic / Modern / Compact choices | No | No | Yes |
| Signature on supported non-payroll documents | No | No | Yes |
| Signature on payroll slips | No | No | No |

These are local demo preview capabilities, not production access controls.

## Verification results

- `npm.cmd test`: **40/40 passed**.
- `npm.cmd run check`: passed.
- `python tests/browser_batch_004_1.py`: existing-invoice party selection, reviewed field application, preservation of existing customer data and financial total, signature draw/undo/reload persistence, no page errors, and no horizontal overflow at 320, 375, 390, 430, 768, 1024 and 1440 CSS pixels.
- Encrypted backup unit tests preserve language, branding and signature. A separate browser export/restore run with hand-drawn strokes was not performed.
- One local generated signed invoice PDF was visually inspected. A separate 34-row mixed-tax/discount/note sample yielded 10 Classic pages and 6 Compact pages; representative first/final page images were inspected.
- Earlier local OCR test recognized one synthetic English business-card image. No broad OCR corpus was tested.

## Remaining requirements and technical limits

1. **Full 23-language UI:** incomplete. Only 113 catalog keys have entries in all dictionaries; many UI strings are hardcoded English. Editors for quotes, receipts, credit notes and payroll, dialogs, validation, accessibility and dynamic states have no complete rendered audit or native-speaker review.
2. **PDF visual QA:** representative only. Brand/logo/layout/document-kind/language/page-size/long-content combinations are not exhaustive. Canvas/system-font raster PDFs are not selectable/searchable and need further print-quality review.
3. **Device QA:** no physical iPhone/Android camera, safe-area, Safari, installed-PWA, offline-install or storage-retention verification.
4. **Deployment QA:** local project-subpath code was reviewed, but live GitHub Pages and actual service-worker update lifecycle were not verified.
5. **OCR accuracy:** heuristic role/field extraction can be wrong; there is no field confidence or diverse quality corpus.
6. **Commercial release:** remains blocked by open seller, legal, privacy, payment, authentication, entitlement, support and jurisdiction items in the existing blocker documents.

## Files changed for this batch

`src/app.js`, `src/i18n.js`, `src/model.js`, `src/pdf.js`, `styles.css`, `sw.js`, `tests/core.test.mjs`, new `tests/browser_batch_004_1.py`, and Batch 004.1/localization/scan/branding/PDF/data-flow documentation. The completed landing hero was not reverted.

## Reproduction

```sh
npm.cmd test
npm.cmd run check
python tests/browser_batch_004_1.py
```

The browser test expects a local server on port 8766 (or `INVOICEPICO_TEST_URL`) and uses Edge/Playwright when available. Hardware, live hosting and cross-browser behavior remain outside these results.
