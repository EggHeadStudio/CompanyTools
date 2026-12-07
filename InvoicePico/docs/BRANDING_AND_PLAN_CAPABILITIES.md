# Branding and demo plan capability status

All three tiers are local **demo previews**, not production entitlements.

| Capability | Simple | Advanced | Entrepreneur |
|---|---:|---:|---:|
| Default InvoicePico document styling | Yes | Yes | Yes |
| Local company logo (PNG/JPEG/WebP) | No | Yes | Yes |
| Document accent color | No | Yes | Yes |
| Logo size and placement | No | No | Yes |
| Classic / Modern / Compact layout choices | No | No | Yes |
| Workspace accent | No | No | Yes |
| Per-document visual signature mark | No | No | Yes |
| Payslip signature | No | No | No |

Simple PDF output uses the seller name instead of the InvoicePico mark and adds a small product footer. Advanced and Entrepreneur can use a locally resized company logo and validated accent. Entrepreneur logo size/placement and selected layout are captured in document snapshots. The selected branding and signature data remain in the workspace object and encrypted backup.

Entrepreneur signatures use normalized vector points, with per-document enable, size and fixed placement choices. Pointer input supports mouse/touch/stylus-compatible events; the canvas uses `touch-action:none` during drawing. The PDF renderer draws the mark once in the concluding section/page, with a dedicated final page section when required by pagination. Payslips suppress signatures. A drawn mark is not an electronic identity or a verified signature.

Compact uses distinct header/table positions, tighter row spacing and a higher line capacity. In a representative 34-row invoice test, Classic produced 10 pages and Compact 6. This is a sample, not a universal page-count guarantee.

## Verification and limits

- Capability gates and safe signature-coordinate import bounds have unit coverage.
- Backup round-trip preserves signature and branding; the browser test confirms signature strokes survive a reload.
- Representative Entrepreneur invoice PDF output was visually reviewed, including a multipage Compact final page with the signature.
- Full combinations of brand accent, logo dimensions/aspect ratios, right placement, all document kinds, page sizes, localization and dense content have not been visually tested.
- The PDF exporter rasterizes complete pages at 1240 × 1754 canvas resolution; PDF text is not selectable/searchable and output depends on browser/system font rendering.
- Plan selection is client-side demo behavior, not a security boundary. SVG uploads are deliberately unsupported. Legacy documents cannot recover styling that was never captured.

Commercial launch remains blocked; see `COMMERCIAL_RELEASE_BLOCKERS.md`.
