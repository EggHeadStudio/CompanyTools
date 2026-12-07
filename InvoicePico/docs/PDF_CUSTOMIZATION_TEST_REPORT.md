# PDF customization test report

**Run date:** 7 December 2026

## Executed checks

- Calculation and backup suite passes; totals stay unchanged through the OCR-to-document browser flow.
- `python tests/browser_batch_004_1.py` verifies editor/scan layout widths and signature drawing/undo/reload persistence without page errors.
- A local Edge PDF export of a signed one-page Entrepreneur invoice produced a 106,782-byte PDF. The rendered page was visually inspected: company header, buyer/seller blocks, line item, totals, payment information and one signature were visible. PyMuPDF reported one page; text extraction returned zero characters, consistent with the raster-PDF implementation.
- A generated 34-row Entrepreneur invoice with mixed 10%/25% taxes, line discounts and notes produced 10 pages in Classic and 6 pages in Compact. First and final pages were rasterized; the final Compact page showed totals, notes, a single signature and footer without clipping.
- Compact and Classic use separate spacing, row heights, table header positions and pagination capacity. This example confirms materially different layouts.
- Pages are rendered locally at 1240 × 1754 canvas resolution and embedded as JPEG images in PDF 1.4. Unicode is rendered through installed browser/system fonts; PDF text is raster, not selectable.

## Not verified

No exhaustive visual matrix was completed for every plan, accent color, logo shape/size/placement, document kind (quote, receipt, credit, payslip), all languages/scripts, A4 and Letter, long addresses, extreme descriptions, tax/discount combinations, every signature position/size, or backup-to-PDF workflow. No printer or real mobile browser was used. This report does not establish legal/jurisdictional document compliance or production print readiness.
