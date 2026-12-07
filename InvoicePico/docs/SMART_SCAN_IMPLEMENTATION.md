# Smart Scan implementation status

**Reviewed:** 7 December 2026

## Runtime

- OCR engine: Tesseract.js **7.0.0**, Web Worker API, Apache-2.0.
- OCR core: tesseract.js-core **7.0.0**, Apache-2.0.
- Language model source: `tesseract-ocr/tessdata_fast`, Apache-2.0, LSTM models.
- Languages shipped: English (`eng`), Finnish (`fin`), Estonian (`est`), Swedish (`swe`), German (`deu`), French (`fra`), Spanish (`spa`) and Turkish (`tur`).
- The worker, four compatible core loader files, JavaScript API and compressed language data are stored under `assets/tesseract/`. Total checked-in asset size is about 40.9 MB.
- OCR assets are lazy-loaded on the first scan. Requests use the current same-origin app base path, including the GitHub Pages `/CompanyTools/InvoicePico/` project path. The app does not call an OCR service or transmit the image/text.
- Worker termination runs in a `finally` block. Images are limited to 12 MB and scaled to a 2400 px maximum edge; image bitmaps are closed after processing. Tesseract's trained data cache and the service worker may retain downloaded OCR assets locally for later/offline use.

## User flow implemented

- Camera button requests a rear-facing stream only after a click. Capture draws a temporary JPEG locally. Cancel, navigation and page exit stop all stream tracks.
- File input supports JPG, PNG and WebP, including the mobile environment-camera hint. Desktop users can drop a file on the upload control.
- Users can rotate, trim up to 35% from each image edge, retake/select another image, choose an OCR language, retry recognition, or paste text manually.
- Extraction suggests a name, email, phone, postal code, city, country, VAT ID, business registration number and contact person using deterministic text heuristics. Labeled `FROM` and `BILL TO` sections allow an explicit supplier/customer choice.
- Results remain editable. Saving creates a new contact only after the user submits the review form; the flow does not update an existing client automatically.
- Recognition status and setup/recognition timeouts are surfaced without blocking the interface.

## Known limitations

- The parser is heuristic and can misread OCR output, country names, phone numbers, addresses, or invoice role headings. It is not a certified data extractor. Verify every field.
- No confidence percentage is shown. Tesseract's document-wide confidence is not a defensible field-level confidence signal.
- No OCR model beyond the eight listed above is installed. Other UI languages do not imply OCR support.
- The scan result currently saves a new contact; applying the result directly to an open document or confirming an overwrite of an existing contact is not implemented.
- Camera permission/device behavior has not been tested on physical iOS or Android hardware. Browser camera access generally requires HTTPS or localhost.
- Local processing means the app sends no image/text request. GitHub Pages still serves static files and may process ordinary visitor request metadata; see the data-flow and privacy documents.

## Compatibility and provenance

The ESM API, worker, core loaders and models have local licenses alongside the assets. The versioned upstream API and local-file guidance are documented by the [Tesseract.js upstream README](https://github.com/naptha/tesseract.js/blob/master/README.md) and [local installation guide](https://github.com/naptha/tesseract.js/blob/master/docs/local-installation.md). Upstream documentation describes local worker/core/language paths and Web Worker recognition. This build uses version 7 APIs and has been exercised in desktop Chromium via the local `/InvoicePico/` path; no cross-browser compatibility claim is made.
