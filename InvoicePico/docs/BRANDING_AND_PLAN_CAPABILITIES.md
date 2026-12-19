# Branding and demo plan capability status

All three tiers are local **demo previews**, not production entitlements.

Current D.1.4.1: [complete capability matrix](D_1_4_1_CAPABILITY_AND_TIER_MATRIX.md) and [display-only software branding](D_1_4_1_DISPLAY_BRANDING_CONTRACT.md). Workspace/company identity is user-owned and separate from software display labels.

| Capability | Simple | Advanced | Entrepreneur |
|---|---:|---:|---:|
| Default InvoicePico document styling | Yes | Yes | Yes |
| Live A4 preview, fit, zoom, pan and pages | Yes | Yes | Yes |
| Visual country document layout | Yes | Yes | Yes |
| Local company logo (PNG/JPEG/WebP) | No | Yes | Yes |
| Document accent color | No | Yes | Yes |
| Logo size and placement | No | No | Yes |
| Classic / Modern / Compact layout choices | No | No | Yes |
| Workspace accent | No | No | Yes |
| Per-document visual signature mark | No | No | Yes |
| Payslip signature | No | No | No |

Simple PDF output uses the seller name instead of the InvoicePico mark and adds a small product footer. Advanced and Entrepreneur can use a locally resized company logo and validated accent. Entrepreneur logo size/placement and selected layout are captured in document snapshots. The selected branding and signature data remain in the workspace object and encrypted backup.

Entrepreneur signatures use normalized vector points, with per-document enable, size and fixed placement choices. Pointer input supports mouse/touch/stylus-compatible events; the canvas uses `touch-action:none` during drawing. The PDF renderer draws the mark once in the concluding section/page, with a dedicated final page section when required by pagination. Payslips suppress signatures. A drawn mark is not an electronic identity or a verified signature.

Compact uses distinct header/table positions and tighter row spacing. Historical page-count examples from the earlier renderer are not current capacity guarantees; current pagination/searchable-PDF suites exercise the present engine.

## Verification and limits

- Capability gates and safe signature-coordinate import bounds have unit coverage.
- Backup round-trip preserves signature and branding; the browser test confirms signature strokes survive a reload.
- Representative Entrepreneur invoice PDF output was visually reviewed, including a multipage Compact final page with the signature.
- Release suites exercise all five primary kinds, reminders, three document styles, Unicode/searchability, independent document languages, banking codes and pagination. Exhaustive combinations of every logo aspect ratio, color and dense content are not claimed.
- The current PDF exporter uses locally bundled PDF tooling and Unicode fonts with searchable text. Canvas/bitmap previews do not mean the exported PDF is raster-only. The older raster-only statement is superseded by B.3.3.1 and later acceptance.
- Plan selection is client-side demo behavior, not a security boundary. SVG uploads are deliberately unsupported. Legacy documents cannot recover styling that was never captured.

Commercial launch remains blocked; see `COMMERCIAL_RELEASE_BLOCKERS.md`.
