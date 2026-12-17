# InvoicePico 0.9.0 test report — 2026-12-03

Historical checkpoint evidence, preserved as originally measured. Current engineering acceptance: [C.4](RELEASE_CLOSURE_C_4_REPORT.md) and [C-phase closure](RELEASE_CLOSURE_C_FINAL_ACCEPTANCE.md). The old test counts, raster-PDF observations and browser limits below do not describe the current release.

## Performed
- Node.js native unit tests: **22/22 passed**, covering tier previews, decimal/tax calculation, global discounts, taxes per row, payroll sums, ID numbering, error validation, encrypted backup roundtrip and OCR text parsing.
- JavaScript syntax checked for all frontend core modules and Stripe Worker scaffold.
- Headless Chromium `about:blank` injected-page smoke test with a mock IndexedDB: landing, sign-in, advanced workspace, dashboard, invoice editor, customer selection, line editing, totals, PDF export generation, text parsing in scan, backup and billing screens, plus an Entrepreneur mobile dashboard. **No JavaScript page errors observed** in that test.
- At 390 px mobile viewport, no horizontal document overflow in the tested dashboard.
- Exported sample PDF verified by `pdfinfo`: PDF 1.4, one page, A4 dimensions, valid file. PDF raster inspected with Poppler. A 32-line test document produced a valid five-page A4 PDF; the final page totals and bank details were visually inspected.
- Source package uses no npm runtime dependencies or remote JS.

## Important test limitations
- Environment browser policies blocked Chromium HTTP localhost/file navigations with `ERR_BLOCKED_BY_ADMINISTRATOR`. Browser test therefore injected JS into an in-memory page with a fake IndexedDB adapter; it did NOT prove actual IndexedDB persistence or Service Worker registration on a served site.
- No physical iPhone, Android or external end-to-end GitHub Pages deployment tested.
- Real Stripe/Firebase/Cloudflare integrations are NOT connected and were not tested with live credentials.
- OCR photo recognition was not independently tested on devices implementing TextDetector.
- No penetration test, country-law audit, payroll-law audit, multi-user sync audit or production load test performed.

## Local verification commands

```bash
cd EggHeadStudio_CompanyTools/InvoicePico
npm test
npm run check
python tests/browser_in_memory.py
```

> Last command requires Playwright/Chromium installed. Standard users do not need Playwright to run the app.
