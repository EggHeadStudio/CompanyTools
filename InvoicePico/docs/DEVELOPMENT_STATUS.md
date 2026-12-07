# InvoicePico development status

**Status reviewed:** 7 December 2026

## Batch 004.1 — current result

Batch 004.1 is **partially implemented and not complete**. Localized feature labels, OCR-to-open-document application, Entrepreneur signature drawing and PDF placement, a distinct Compact pagination mode, backup persistence, and regression coverage have been added. The requirement for a fully translated and meaningfully validated 23-language application is still unmet; see `I18N_TEST_REPORT.md`. Visual PDF QA remains representative rather than exhaustive, and physical iOS/Android camera use has not been tested.

The preceding landing-page hero correction remains in place. The service worker shell cache was advanced to `invoicepico-shell-v0.9.5` so clients request updated application modules.

### Verified in this workspace

- `npm.cmd test`: 40/40 Node tests passed.
- `npm.cmd run check`: checked JavaScript modules and service worker passed syntax checks.
- `python tests/browser_batch_004_1.py`: existing-invoice party selection, reviewed field application, populated customer preservation, unchanged invoice total, signature draw/undo/reload persistence, and no horizontal overflow at 320, 375, 390, 430, 768, 1024 and 1440 CSS pixels; no page errors.
- Separate local Edge PDF render: a 34-line Entrepreneur invoice produced 10 Classic pages and 6 Compact pages. Signature was rendered on the final page. One page from each layout was visually inspected.
- Manual browser flow generated a one-page signed PDF without browser errors.
- Encrypted workspace backup round-trip tests preserve document language, signature strokes and brand settings.

These checks do not establish exhaustive localization, print-production readiness, jurisdictional compliance, real device camera support, or live GitHub Pages behavior.

## Feature status

| Area | Status |
|---|---|
| Interface language | 23 locales and 113 shared catalog keys have values. Full UI translation and native-speaker review are incomplete. |
| Document language | Default and per-document choices remain separate; localized PDF labels are available for the source catalog. Human review is incomplete. |
| Smart Scan | Local Tesseract OCR; user-reviewed suggestions can apply to an open document, save as a customer or update a selected customer after confirmation. Heuristic extraction can be wrong. |
| Entrepreneur signature | Normalized vector strokes, per-document enable/size/placement, undo/clear and local persistence; final-page PDF drawing. It is a visual mark, not identity verification. |
| PDF layouts | Classic and Modern retain their existing structures. Compact has tighter spacing and greater measured line capacity; broad branded/document-kind comparison remains incomplete. |
| Offline/PWA | Existing service worker and install metadata remain. Cache version was bumped. Actual install flows on target devices have not been tested. |
| Landing hero | Responsive desktop/mobile assets remain in place; no live deployment check was made during this batch. |
| Commercial release | Blocked. Demo tiers remain local previews; authentication, checkout, legal inputs and release safeguards remain unresolved. |

## Remaining Batch 004.1 work

- Translate and review every application-owned interface string in all 23 locales, including all editor/document kinds, modals, validation, notifications and dynamic states.
- Add rendered-view localization coverage and native-speaker review; dictionary key checks alone are insufficient.
- Run a broader PDF matrix across logos, colors, all document kinds, long Unicode content, notes, tax variants, page sizes and signatures/placements.
- Verify on physical iOS and Android devices, including camera permission, install, safe areas and storage behavior.
- Verify the live GitHub Pages deployment and its actual cache/update behavior.

Legal drafts and commercial safeguards from Batch 003 remain in place. Stripe and Firebase are not activated. See `COMMERCIAL_RELEASE_BLOCKERS.md`, `DATA_FLOW_AUDIT.md` and the feature reports for details.

No commit or push was performed.
