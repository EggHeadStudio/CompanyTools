# Smart Scan test report

**Run date:** 7 December 2026

## Automated and browser checks

- `npm.cmd test`: 40/40 tests passed, including extraction parsing, seller/customer block distinction, OCR language metadata and local processing source checks.
- `npm.cmd run check`: syntax checks passed for application modules and service worker.
- `python tests/browser_batch_004_1.py`: existing-invoice source selection, manual text extraction, explicit buyer selection, application to the open document, populated name preservation, unchanged financial total, and no page errors.
- The same browser test exercised the editor and scan screen at 320, 375, 390, 430, 768, 1024 and 1440 CSS pixel widths without horizontal overflow.
- A separate local Edge/HTTP test exercised bundled English OCR against a synthetic business-card image. It recognized “Northstar Design Oy”; this is a single sample only.

## Not tested

- Physical iPhone/Android camera, denied/in-use camera permissions, Safari, Firefox, all OCR model languages, low-memory hardware, difficult photo conditions or a representative invoice image corpus.
- Camera resources and worker behavior across actual device navigation/suspend/resume cycles.
- Live GitHub Pages deployment, production cache behavior, installation or offline use.

Automated extraction checks and one image run do not establish accuracy on arbitrary source documents.
