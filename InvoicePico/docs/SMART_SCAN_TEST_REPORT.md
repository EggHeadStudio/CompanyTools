# Smart Scan test report

**Run date:** 7 December 2026

## Performed

- `npm.cmd test`: 38/38 tests passed. Unit tests cover text extraction, labeled seller/buyer blocks, registration number/country parsing, OCR-language metadata and local-only OCR source references.
- `npm.cmd run check`: passed across application modules and service worker.
- `python tests/browser_in_memory.py`: passed its existing fake-IndexedDB browser flow, including manual scan text extraction, contact form, document/PDF, backup and mobile layout. No page errors or tested horizontal overflow.
- Smart Scan view overflow was checked in the browser harness at 320, 375, 390, 430, 768, 1024 and 1440 px; all passed.
- Separate local HTTP Playwright check used a synthetic canvas-rendered English business card at `http://127.0.0.1:8765/InvoicePico/`. The page loaded the local Tesseract API/core/model, recognized “Northstar Design Oy”, produced the editable review form and reported no console/page errors.
- Local OCR assets and all eight model paths were served from the project subpath; no OCR CDN or OCR API was used.
- `git diff --check`: passed; Git reported only its normal Windows LF/CRLF conversion notices.

## Not tested

- Physical camera capture, camera-denied and camera-in-use behavior on real iPhone/Android devices.
- Safari and Firefox OCR worker execution, low-memory devices, every model language, model cold-cache performance, and offline-first installation.
- A broad corpus of synthetic invoice layouts, rotated/cropped edge cases, blurred/low-light images, and country-specific identifiers.
- The existing in-memory browser harness uses fake IndexedDB and does not prove persistence or service-worker behavior. The one OCR end-to-end run was a manual local Chromium check, not a committed automated image fixture.

The recognition check confirms the local English OCR path only. It is not evidence that every image or language will parse correctly.

