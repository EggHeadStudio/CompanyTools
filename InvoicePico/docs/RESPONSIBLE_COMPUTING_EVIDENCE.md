# Responsible computing evidence

**Reviewed:** 7 December 2026. This is evidence for bounded architecture statements, not an environmental assessment.

## Supported by inspected implementation

| Public statement | Evidence | Limitation |
|---|---|---|
| Document editing, calculations, preview rendering and PDF generation run in the browser | `src/model.js`, `src/app.js`, `src/pdf.js`; no document endpoint or app API call found | GitHub Pages still serves app files and may process visitor technical information. |
| No default InvoicePico cloud invoice archive | `src/db.js` stores workspace in IndexedDB; no cloud document API is implemented | User-selected export destinations may be cloud storage; static host logs are separate from invoices. |
| Users choose where to store exported backups | `src/backup.js` supports a user-triggered download or file picker | Browser/OS may save to a synced location selected by the user. |
| OCR runs locally using a vendored Web Worker and OCR models | `src/ocr.js` dynamically loads same-origin Tesseract.js 7 assets; no remote OCR API/CDN or image upload request found | Eight models add about 40.9 MB of app assets. First-use CPU, memory, and model download costs are real; no environmental savings are claimed. Physical browser/OS testing is incomplete. |
| The worker precaches a named shell and may runtime-cache same-origin successful GET responses | `sw.js` install list and fetch handler; paths containing `/api/`, non-GET and cross-origin requests are excluded | Broader than a static-only allowlist; current app has no workspace-data GET route. Browser may evict cache; it is not an archive or environmental measure. |
| No analytics pixel, analytics library, remote font or remote UI script found in app shell/source | `index.html`, source imports and static source search | Recheck after code, host or integration changes. |

## Claims intentionally not made

No quantified carbon, energy, water or emissions savings; no zero-impact or carbon-neutral claim; no environmental certification; and no claim that InvoicePico is greener than another service. Local-first processing may reduce some provider-side document copies, but that alone does not establish total environmental benefit. The landing copy describes product architecture and design goals only, not a measured environmental outcome.

Directive (EU) 2024/825 applies from 27 September 2026. Treat generic environmental claims and comparative benefits carefully; do not make a claim without relevant evidence and legal review.

## Review trigger

Re-audit if server-side processing, analytics, authentication, billing, cloud backup, APIs, dependencies or hosting change. Inspect production traffic and record date, browser, paths and results before making stronger claims. No badge or quantified claim should be generated automatically.

Source checked 7 December 2026: https://eur-lex.europa.eu/eli/dir/2024/825/oj/eng
