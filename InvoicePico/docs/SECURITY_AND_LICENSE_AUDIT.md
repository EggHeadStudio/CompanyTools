# Security, supply-chain and license audit

**Repository source review:** 7 December 2026. No live production penetration test, GitHub settings audit or legal license opinion was performed.

**Current-source correction, 17 December 2026 (D.1):** the dated findings below preserve their original checkpoint. The current PDF engine produces searchable Unicode PDFs with locally vendored pdf-lib/fontkit and Noto fonts; `package.json` now lists pinned pdf-lib 1.17.1 and @pdf-lib/fontkit 1.1.1. OCR is local Tesseract, not native TextDetector. C.2 v2 backups use PBKDF2-SHA256 600,000 plus AES-GCM header AAD/manifest, while v1 retains 240,000. C.4 covers selected storage/races/backup/browser cases, not independent security approval. D.1 adds centralized inactive state and artifact/source/credential-pattern preflight; it does not scan all Git history, prove absence of all secrets, verify live headers or certify security/licenses. Current unresolved production boundaries are in [D security decisions](D_PRODUCTION_SECURITY_DECISIONS.md) and [architecture](D_PRODUCTION_ARCHITECTURE_FOUNDATION.md). Re-audit actual dependencies, account terms and deployment before commercial activation.

## Verified from this repository

- `index.html` loads same-origin CSS and one ES module; app modules import local files. No third-party runtime script, analytics tag or remote font was found in the app shell/source review.
- `package.json` lists no runtime packages and is marked `UNLICENSED`; project test tooling uses Node/Python/Playwright externally. Recheck lockfiles and deployed graph if dependencies are introduced.
- `LICENSE` states EggHeadStudio copyright, all rights reserved and no open-source license grant. A public GitHub repository does not itself grant an OSS license. Confirm legal rights to all artwork, names and assets before distribution.
- No production payment secret is intentionally configured in the client. `src/stripe.js` is disabled. The Cloudflare Worker example expects secrets through runtime environment; no actual secret values were added. Public repository and full Git history should still be scanned before release.
- `src/db.js` stores workspaces in browser IndexedDB. UI deletes the current workspace after confirmation. Import decrypts/sanitizes and creates a new local workspace rather than overwriting an existing one.
- `src/backup.js` uses random salt/IV, PBKDF2-SHA256 with 240,000 iterations and AES-256-GCM. Wrong password or corrupt payload is rejected. Password is not transmitted by app code.
- `src/ocr.js` uses Tesseract.js 7.0.0 and local worker/core/language assets; no remote OCR request or image upload path is present. The vendored API/core/model license notices are under `assets/tesseract/`. Confirm upstream asset hashes and license compatibility as part of release supply-chain review.
- `sw.js` precaches the app shell and runtime-caches same-origin successful GET responses unless the path includes `/api/`. This is broader than an immutable static-asset allowlist. There is no workspace-data GET route in the current app. Do not add a sensitive GET endpoint without cache exclusions and tests.
- Hash routes support the GitHub Pages project subpath. No runtime backend endpoint is configured in the app.
- No CSP is declared in repository HTML. GitHub Pages host-level headers were not checked. Inline `style` attributes and generated HTML mean a strict CSP needs careful nonce/hash or code cleanup and should be configured at a hosting layer that supports it; a meta tag is not assumed to be adequate.

## Risk register

| Priority | Risk | Current mitigation / evidence | Required follow-up |
|---|---|---|---|
| Critical | Production secrets accidentally committed | No secret values intentionally added; payment disabled | Run secret scanning over repository and history, rotate any found credential, configure secret protection. |
| Critical | Same-origin worker runtime cache could capture a future sensitive GET | Current app has no workspace GET API; `/api/` paths excluded | Use explicit shell/static allowlist or robust no-store/cache exclusions before any account/data API. Test fresh, update and offline states. |
| High | No verified CSP/security response headers | No CSP meta/header in repo; GitHub configuration outside source review | Inspect live response headers and choose compatible CSP, frame, MIME and referrer protections; document host limitations. |
| High | Browser-only data may be lost/corrupted or shared across tabs | Export/import safety and warning exist; storage remains local | Cross-browser restore, quota/eviction and multi-tab conflict testing; provide incident contact and restore help. |
| High | No production authentication, server-verified entitlements or payment webhook verification deployed | Cloudflare/Firebase/Stripe scaffold not activated | Independent review before deploying any auth, payment, webhook or user entitlement flow. Keep browser flags non-authoritative. |
| High | PDF is rasterized and not certified structured e-invoice | Product/help/terms disclose limitations | Validate output, country-specific content, accessibility, selectable text and electronic invoice formats for selected markets. |
| Medium | Native `TextDetector` support/behavior varies | Feature optional, no upload endpoint found | Browser/device test and explain image/text retention, errors and manual alternative. |
| Medium | Accessibility not independently audited | Native controls, focus styling, responsive legal pages | Keyboard/screen-reader/zoom/contrast testing; do not claim WCAG or EAA certification. |
| Medium | Open-source/third-party ownership unclear to users | Custom all-rights-reserved LICENSE; no runtime dependency found | Confirm ownership of logos, fonts/assets and product names; publish intended license/terms. |

## License disposition

The repository is marked proprietary/unlicensed, not open-source. No broad third-party runtime library was found in app imports. This is a repository review only and does not clear trademarks, imagery, generated assets, font/device stack rights, deployment content or future dependency transitive licenses. Keep SBOM/license inventory with each commercial build.
