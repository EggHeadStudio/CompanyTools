# InvoicePico data-flow audit

**Scope checked:** repository source in this workspace, including `index.html`, app modules, integrations and legal pages. **Audit date:** 7 December 2026. This is a source review, not a live hosting-provider audit or packet capture. Detailed activity/role/retention rows are in `PRIVACY_PROCESSING_REGISTER.md`; service and transfer inventory is in `THIRD_PARTY_SERVICES_AND_TRANSFERS.md`.

## Data handled in the browser

| Data | Current handling | Sent to InvoicePico application server? |
|---|---|---|
| Company name, address, email, phone, registration/tax IDs, bank/payee details, logo | Stored in the workspace record in IndexedDB for the current origin/profile | No application API/upload is present |
| Client and employee name/contact/tax details | Stored as workspace clients or document content in IndexedDB | No application API/upload is present |
| Invoices, quotes, credit notes, receipts, manual payroll statements, amounts, tax, notes, status, language | Stored in IndexedDB; calculations and previews are client-side | No application API/upload is present |
| Active workspace identifier and Interface Language | `localStorage` keys `invoicepico_active` and `invoicepico_interface_language` | No |
| Appearance, locale, default document language, last-backup timestamp | Workspace settings in IndexedDB | No |
| Selected image for OCR | Camera/file input or drag-drop, temporary object URL, local Tesseract.js worker and local language model; parsed suggestions remain in memory until saved | No image/text upload code found; software/model files come from the same-origin static app host |
| PDF | Rendered with browser canvas and assembled in the browser; downloaded or printed only after user action | No |
| Encrypted backup | Workspace JSON encrypted in browser with PBKDF2-SHA256 and AES-256-GCM; user downloads or selects a file destination | No automatic upload |
| Support information | No in-app support form or support transmission flow found | None in this build |

The user may independently send, print, email, upload or save an exported document/backup using their browser, operating system or a third-party service. Those actions can disclose data to the selected recipient/provider and are outside the application's automatic data flow.

## Network and hosting

- `index.html` references local styles, icons, manifest and JavaScript. No remote fonts, analytics scripts, ad pixels or remote UI libraries were found in the application shell.
- The application has no analytics/tracking integration or document API. The only `fetch` calls are inside the disabled Stripe adapter (`src/stripe.js`); no app checkout action invokes them in this build. `BILLING_CONFIG.enabled` is `false`, Firebase is disabled, and no Stripe secret appears in frontend source.
- The public production URL is served by GitHub Pages. GitHub's published privacy statement says it may collect technical information from visitors to GitHub Pages, including IP address logs. EggHeadStudio's exact role, GitHub configuration, processing terms, retention, locations and transfer safeguards for this deployment were not established by source review and need confirmation. Do not claim that the website collects no personal data.
- `sw.js` precaches an explicit shell and its fetch handler also runtime-caches same-origin successful GET responses except request paths containing `/api/`; it skips non-GET and cross-origin requests. No workspace-data GET endpoint is used by this app and no workspace records or generated PDFs are explicitly added to the cache. This is broader than a strict static-only allowlist: any future same-origin sensitive GET endpoint outside `/api/` could be cached. Do not add such an endpoint without cache exclusion and tests.
- No application cookies, `sessionStorage`, analytics identifiers or optional tracking storage were found. Browser/host infrastructure may have separate behavior; confirm against current provider terms.

## Future integrations (not active)

Stripe checkout/portal adapter code is present but disabled and not connected to an active UI flow. Firebase authentication is not implemented. A Cloudflare Worker scaffold and integration notes exist in the repository but are not deployed by the static GitHub Pages app. If activated, account identifiers, auth tokens, subscription status, payment-session references, support and provider logs could be processed by those services. This audit makes no claim about their future configuration. Re-audit and publish updated notices, contracts and processor arrangements before enabling any integration.

## Safeguards and limitations

- Imported backups are decrypted in memory, validated, assigned a fresh workspace ID and restored as a new workspace rather than overwriting an existing workspace.
- Exported backups require a passphrase of at least 10 characters and use AES-256-GCM with PBKDF2-SHA256 (240,000 iterations). The passphrase is not uploaded or recoverable by the app. A weak passphrase, lost passphrase, damaged file or lost file can prevent recovery.
- IndexedDB can be removed or evicted. Browser persistent-storage requests are best effort. Local storage is not a permanent archive.
- This review does not verify GitHub Pages traffic at the network layer, browser extension behavior, OS OCR internals, user-selected third-party services, hosting-region routing or provider retention.

## Required before release

Confirm provider identity and GitHub's terms/DPA and deployment details; map controller/processor roles and lawful bases for host and support data; verify recipients, transfer mechanism, location and retention; define incident handling; decide whether a DPA is needed for any business-service configuration; and repeat a production network/hosting review after each integration change. Never describe a source-only audit as a full GDPR assessment or claim that no personal information is processed by the host.

## Batch 004.1 supplement — OCR application and signature data

The scan-to-document feature keeps OCR suggestions in page memory until the user applies reviewed fields or saves/updates a contact. Applying the scan writes only the approved contact fields to the selected local document after conflict handling. The implementation adds no OCR upload endpoint or remote OCR processor.

Entrepreneur signature strokes are normalized point arrays stored as part of the selected document in IndexedDB. They are included in encrypted user-created backups and are sanitized on import. PDF generation draws the strokes locally in the browser. The app does not collect signature images or send stroke points to an application server. A signature is a visual document mark, not a verified identity credential.

These statements describe application source behavior. They are not a packet capture of the live GitHub Pages host; static host request metadata can still be processed by the hosting provider.
