# Responsible computing evidence

## Supported by inspected implementation

| Public statement | Evidence | Limitation |
|---|---|---|
| Document editing, calculations, preview rendering and PDF generation run in the browser | `src/model.js`, `src/app.js`, `src/pdf.js`; no document endpoint or app API call found | GitHub Pages still serves app files and may process visitor technical information |
| No default InvoicePico cloud invoice archive | `src/db.js` stores workspace in IndexedDB; no cloud document API is implemented | User-selected export destinations may be cloud storage; static host logs are separate from invoices |
| Users choose where to store exported backups | `src/backup.js` supports a user-triggered download or file picker | Browser/OS may save to a synced location selected by the user |
| OCR processing in the app is local | `src/ocr.js` uses browser `TextDetector`; no upload request | Depends on browser implementation and OS behavior, which this source audit did not independently test |
| The service worker caches static same-origin app resources | `sw.js` lists the app shell and only handles same-origin GET requests | Browser storage may evict cache; this is not an environmental measurement |
| No analytics pixel, analytics library, remote font or remote UI script found in app shell | `index.html`, source imports and static source search | Recheck after code, host or integration changes |

## Claims intentionally not made

No quantified carbon, energy, water or emissions savings; no “zero impact”, “carbon neutral”, environmental certification, or claim that InvoicePico is greener than another service. Local-first processing may reduce some provider-side document copies, but that alone does not establish total environmental benefit.

## Review trigger

Re-audit this evidence if server-side document processing, analytics, authentication, billing, cloud backup, external APIs, new dependencies or hosting changes are introduced. A reviewer should inspect network traffic in the production build and record the date, browser, test paths and results before making stronger claims.
