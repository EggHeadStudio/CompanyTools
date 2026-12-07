# Third-party services and international transfers

**Review date:** 7 December 2026. Findings are based on repository source and public provider documentation, not the live GitHub deployment configuration or provider account.

| Service / component | Current use | Data visible to it | Transfer / open questions | Release action |
|---|---|---|---|---|
| GitHub Pages | Public static app delivery at the configured production URL | At least web request/visitor technical data may be processed by host infrastructure; source cannot establish exact deployment logs or configuration | Confirm provider role, data fields, locations, support access, transfer mechanism, subprocessor list and retention from applicable terms/account settings. | Update privacy notice with verified facts and security-header review. |
| Browser and OS | IndexedDB, localStorage, Cache Storage, camera/file picker, Web Workers, PDF and print | Local workspace data and user-selected export content | Browser/OS vendor behavior, cloud sync settings, profile backup, camera permissions and worker support differ by platform. | Test target browsers; tell users what is local and user-controlled. |
| User-selected cloud drive/email/print destination | Optional user action only; no app integration | The file or printed/sent content the user chooses | Provider terms, locations, access, retention and transfers depend on user and chosen service. | Keep export action explicit; do not describe as InvoicePico cloud backup. |
| Stripe | Adapter/scaffold only; `enabled: false`; no current checkout calls | None through the current user flow | If chosen, determine whether EggHeadStudio is seller and Stripe processor, data roles, tax, fraud, payment references, retention, webhooks, transfers and DPA terms. | Keep disabled until architecture, contracts, notices and server verification are reviewed. |
| Firebase Authentication | Worker scaffold expects verified Firebase JWT if enabled; current UI has no auth and config says disabled | No current InvoicePico customer account data | If activated, establish project region, Firebase terms, data processing, transfers, retention, deletion and account recovery. | Do not enable client integration without full audit and notice. |
| Cloudflare Worker / D1 | Backend scaffold exists; no deployed endpoint or frontend API configured | None in current deployed app flow | `worker.mjs` contains future auth/Stripe API calls; environment must provide secrets at runtime. No secrets were added. Any future D1 location, logs, backups and subprocessors require verification. | Do not deploy until security review, secrets management, DPA/transfer and retention are defined. |
| Tesseract.js and OCR models | Apache-2.0 Tesseract.js 7.0.0/core 7.0.0 plus local `tessdata_fast` language models vendored under `assets/tesseract/` | OCR input stays in the browser; requests for software/model assets go to the app same-origin static host. | No third-party OCR service/CDN is used at runtime. Model licenses and provenance must be rechecked before distributing updates. | Keep local license notices and source/version/hash manifest with the release. |
| npm/browser runtime dependencies | No npm runtime dependency is resolved by the browser; Tesseract.js is vendored as static assets. Node is used for project tests/tooling. | N/A in browser except same-origin static asset requests. | Re-check the vendored package transitive and model licenses. | Record package inventory and license compatibility before each distribution. |

## Transfer conclusion

The repository supports a limited statement: InvoicePico's current app code does not upload workspace documents through an application API, and OCR, PDF and encrypted backup generation are implemented in-browser. It does **not** support a statement that no personal data leaves a user's device in every sense: a browser makes static requests to GitHub Pages, and an individual may explicitly export or send files through other services. Actual hosting locations and international transfer mechanisms remain unverified.

## Production re-audit triggers

Any activation of authentication, Stripe, a Merchant of Record, Worker/D1, support form, analytics, cloud sync/archive, remote OCR/PDF, external fonts/scripts, crash reporting or other API must trigger a new transfer map and notice/version update before release.
