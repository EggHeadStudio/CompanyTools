# InvoicePico — Release Closure B.3.3.1

## Status

**Searchable PDF engineering acceptance: PASS.** Exports now contain visible PDF text objects with embedded, subsetted Unicode fonts. Independent extraction and text search passed for the five existing document types. No financial model, IndexedDB record format, or encrypted-backup format was changed.

This is engineering verification. It does not certify PDF/A, PDF/UA, EN 16931, a country-specific e-invoice format, or payment-code acceptance by a bank.

## Existing architecture and implementation

The previous renderer drew document text and graphics into A4 HTML canvases, then wrote each complete canvas as a JPEG image in the PDF. That preserved appearance but left no selectable text. The application preview still uses the shared canvas renderer. For PDF export, its central text helper instead records the same strings, baselines, sizes, weights, colors and alignments, and does not paint those strings into the page image. The PDF writer embeds a graphics-only JPEG page background, draws each recorded string as a positioned PDF text object, and retains the barcode and QR as vector rectangles above the background.

PDF text uses locally bundled Noto Sans 2.015 Regular and Bold. `pdf-lib` 1.17.1 and `@pdf-lib/fontkit` 1.1.1 embed only glyph subsets needed by the document. Font coverage is checked before export; an unsupported glyph produces an explicit error instead of a question mark or missing-glyph box. Noto Sans is licensed under SIL OFL 1.1; the PDF libraries and their bundled support packages are covered by the license notices under `src/vendor/` and `docs/THIRD_PARTY_NOTICES.md`. All dependencies are local, included in the service-worker shell, and do not require a CDN or connection to a document service.

Canvas text remains in the live preview. PDF output replaces that visible raster text with the selectable PDF text layer, so the text is not duplicated. Logos, signatures, shapes and layout artwork remain graphics. Company values, document snapshots, visibility settings, payment data and calculations continue to come from the existing document model.

Long terms, bank instructions, notes and additional information that do not fit safely below totals continue onto a selectable A4 page. This avoids clipping long text. Invoice line pagination and payment-code fallback pages remain in the existing renderer.

## Acceptance evidence

The dedicated `tests/browser_b3_3_1_searchable_pdf.py` acceptance generated real PDF files and used PyMuPDF, independently of the application, to extract and search their contents. It covered all five document types across Simple, Advanced and Entrepreneur, plus Classic, Modern and Compact invoices. It verified document numbers, seller and customer names, item text, totals, payment details, an RF reference, and notes; search locations matched the extracted text. A hidden customer email was absent and document numbers were not duplicated. Unicode fixtures were constructed from code points to avoid shell/source-encoding substitution.

The A.4 PDF acceptance generated and independently extracted **60 PDFs** across English, Finnish, Estonian, Swedish, German, Spanish, Turkish, Greek, Ukrainian, Polish, Lithuanian and Latvian, covering all five document types. It separately verified Nordic, Baltic, Polish, Turkish, Greek, Ukrainian Cyrillic and Euro characters, Finnish date/amount formatting with German document labels, and stable totals. All 60 short-document PDFs were one page. It also checked three invoice layouts, preview/document-language independence and unsaved draft preservation.

The browser acceptance checked PDF export through an actual mobile download at 390 px and found no horizontal overflow in the editor. The in-memory browser workflow generated both a regular and a 32-line PDF. Offline PDF generation was exercised with the service worker serving the PDF libraries and font files from the app-shell cache.

### Visual and performance measurements

Measurements below are from the local browser acceptance run on 10 December 2026; they are test-machine timings, not a device performance guarantee.

| Fixture | New selectable PDF | Previous raster PDF | Observation |
|---|---:|---:|---|
| 60 short PDFs, average | 53,894 B; 109.0 ms | 124,562 B; 53.8 ms | Average file size fell 56.7%; average export time was about 2.0× longer. |
| 1-line long-content fixture | 109,250 B; 236.4 ms; 2 pages | 320,590 B; 146.3 ms | Long note/payment content remained extractable. |
| 30 lines, logo and signature | 333,810 B; 503.8 ms; 9 pages | 1,368,599 B; 390.2 ms | All tested lines, note and total remained extractable. |
| 100 lines | 895,078 B; 1,310.5 ms; 27 pages | 3,980,040 B; 1,004.7 ms | All tested lines, note and total remained extractable. |

The mean absolute visual difference between rendered new and old invoice PDFs was **2.77/255** in the comparison fixture. The PDF now uses Noto Sans instead of the prior platform-dependent canvas font stack, so a pixel-identical match is not claimed. The observed difference was small in the measured fixture; long customer text and unusual glyph combinations still merit visual review on target devices.

## Regression results

| Area | Result |
|---|---|
| Real selectable PDF text and independent search | PASS |
| Invoice number, seller/customer, descriptions, amounts and total | PASS |
| IBAN, RF payment reference and notes | PASS |
| Greek, Ukrainian Cyrillic, Turkish, Nordic/Baltic/Polish glyphs, Euro and NBSP | PASS |
| Duplicate-text check and hidden optional customer email | PASS |
| Invoice, quote, receipt, credit note and payslip | PASS |
| Simple, Advanced and Entrepreneur plans | PASS |
| Classic, Modern and Compact invoice layouts | PASS |
| A4 visual comparison | PASS with measured font-related difference; not pixel-identical |
| Finnish barcode and vector geometry | PASS in B.3.1 browser acceptance |
| EPC QR independently decoded from PDF | PASS in B.3.2 browser acceptance |
| Saved document snapshots, calculations and backup format | PASS; no schema or format change |
| Offline/PWA, local fonts and PDF libraries | PASS; app-shell cache `v0.9.22` |
| Mobile editor PDF download at 390 px | PASS |
| Node unit tests | PASS — 84/84 |
| Project syntax check | PASS |
| B.1, B.2.1, B.2.2, B.3.1 browser regressions | PASS |
| B.3.2 QR and offline searchable-PDF regression | PASS |
| A.4 localized PDF/formatting regression | PASS — 60 PDFs, 12 document languages |
| Offline PWA and local data retention | PASS at `/CompanyTools/InvoicePico/` |
| In-memory UI, calculation, backup and PDF workflow | PASS |
| `git diff --check` | PASS |

The full 7,176-case localization/responsive matrix was not repeated for this PDF-engine change. The unit localization catalog checks and the 12-language PDF extraction test passed. The existing eight-width QR/barcode and editor browser tests also passed.

## Compatibility, limits and remaining scope

- No IndexedDB schema, document data, calculation, payment-reference algorithm, backup encryption format or subscription capability was changed. Existing documents are not rewritten; regeneration uses their saved snapshots and visibility rules.
- Newly generated PDFs use embedded Noto Sans and may not be pixel-identical to older raster exports. Previously downloaded PDFs remain unchanged. The application does not maintain a separate PDF archive.
- The bundled fonts cover the tested Latin, Greek and Cyrillic content. Unsupported scripts fail clearly; CJK, Arabic shaping and other untested writing systems are not claimed as supported by this font/rendering path.
- The canvas-rendered graphics background remains a JPEG; the document text is native PDF text. Thus the feature makes the text selectable/searchable, but it does not make every graphic element vector-based.
- B.3.1 physical barcode print-quality measurement and bank-reader acceptance remain **BLOCKED**. This implementation adds no physical scanning evidence. B.3.2 bank-app/PSP acceptance remains unverified despite independent QR decoding.
- B.3.3.2 visual template presets and payment-layout configuration are not started.
- No Git commit or push was made.
