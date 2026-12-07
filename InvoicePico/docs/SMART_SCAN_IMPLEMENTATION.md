# Smart Scan implementation status

**Reviewed:** 7 December 2026

## Runtime

- Tesseract.js 7.0.0, local Web Worker and local `tessdata_fast` models for English, Finnish, Estonian, Swedish, German, French, Spanish and Turkish (about 40.9 MB of checked-in OCR assets).
- OCR code and models load on demand from the same-origin application path. No OCR image/text API or third-party OCR service is used.
- Images are limited to 12 MB and scaled to a 2400 px maximum edge. Temporary object URLs and camera tracks are released; worker shutdown is handled in the recognition lifecycle.

## Workflows

- Camera capture, image selection/drop, rotation, crop, OCR-language choice, retry, and manual text extraction are supported.
- The user can scan from an open document. Before leaving the editor the draft is saved; the route retains the document ID and returns to that editor.
- Business card and existing invoice modes are distinct. Existing-invoice content requires explicit customer/Bill to or supplier/From selection before application.
- Suggested contact fields are editable and individually approved. A user can apply reviewed fields to the open document, save a new client, or update a selected client after confirmation.
- Conflicting populated document fields show a comparison and allow filling empty fields, replacing reviewed fields or canceling. Unrelated document and financial fields are not imported.
- OCR data remains transient until the user applies/saves it. Current document contact fields and customer changes persist in local workspace storage.

## Verification

- Unit tests cover text-field extraction, labeled seller/customer blocks, OCR language metadata and local-source assumptions.
- `tests/browser_batch_004_1.py` exercises existing-invoice role selection, application to an open invoice, preservation of a populated customer name, and unchanged invoice totals.
- A separate local Edge test previously recognized a synthetic English business card using the bundled model. This is a one-run desktop test, not a broad image corpus evaluation.

## Limitations

The parser is heuristic and can misread roles, addresses, identifiers and OCR errors. It has no defensible field-level confidence. Physical iOS/Android camera permissions and capture, Safari/Firefox workers, all OCR models, low-memory devices, difficult/rotated images and broad country-specific formats remain untested. Other UI languages do not imply OCR model support. The GitHub Pages host still receives normal static-site request metadata; “local OCR” only means image/text recognition is not sent to an application OCR service.
