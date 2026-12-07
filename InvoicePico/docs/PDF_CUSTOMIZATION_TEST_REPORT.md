# PDF customization test report

**Run date:** 7 December 2026

## Existing PDF checks

- The complete Node suite passed (38/38), including existing invoice calculation and backup cases.
- `python tests/browser_in_memory.py` generated a valid PDF for a demo invoice and a five-page long invoice in the test flow; the browser harness verified the PDF blob and existing PDF smoke checks.
- The same browser flow reached the invoice editor, rendered the existing preview, and completed the test PDF export without page errors.
- New source paths apply the document snapshot's plan and accent, suppress the mark for Simple, add the small Simple footer, preserve raster logo aspect ratio, and use Entrepreneur logo size/placement and modern header stripe settings.

## Not verified

The PDF visual checks were not expanded to cover each brand color, all logo sizes/aspect ratios, right placement, all three layouts, every document kind, long translated content, signature, or branded multipage documents. Signature output is not implemented. Browser canvas fonts remain system-dependent and PDF text remains rasterized/non-selectable. Do not treat this report as evidence of jurisdiction-specific document compliance.

