# Branding and demo plan capability status

All three plan levels remain local **demo previews**. The browser-side matrix is centralized in `PLANS` in `src/model.js`; it is not a production entitlement system.

| Capability | Simple | Advanced | Entrepreneur |
|---|---:|---:|---:|
| Default InvoicePico document styling | Yes | Yes | Yes |
| Company logo upload (PNG/JPEG/WebP; resized locally) | No | Yes | Yes |
| Accent color with contrast threshold | No | Yes | Yes |
| Logo size (small/medium/large) | No | No | Yes |
| Logo placement (left/right) | No | No | Yes |
| Workspace accent color | No | No | Yes |
| Signature drawing and document placement | No | No | **Not implemented** |

The Simple renderer suppresses the upper-left InvoicePico mark and shows the seller name there; its PDF footer says “Created with InvoicePico.” Advanced and Entrepreneur documents can use a validated local company raster logo and accent. Logo aspect ratio is preserved in PDF drawing. Entrepreneur placement and size are reflected in the preview/PDF; workspace accent is scoped to the authenticated workspace shell.

Brand settings are included in the existing workspace object and encrypted backup. New documents receive a small appearance snapshot. Existing sent documents keep their seller and appearance snapshots when settings change; legacy records are migrated to a best-effort snapshot. Duplicated documents are drafts and inherit the current preview tier and settings. Switching demo tiers does not delete saved logo/brand settings.

## Limits

- Plan selection is client-side demonstration behavior, not an access-control boundary. Future paid entitlements need server verification.
- There is no custom per-document branding editor, signature editor, signature renderer, live settings preview, or workspace logo in the app header yet. `document.signature` is reserved in the capability map but must not be presented as a delivered feature.
- `modern` currently changes the document header accent bar; `compact` is stored as a preset but does not yet have a distinct compact pagination/layout implementation.
- PDF preview and export have not had a dedicated visual comparison for every brand option, every document kind, or multipage output after these branding changes.
- SVG upload is deliberately not accepted. Only PNG, JPEG and WebP images are accepted and rasterized locally.
- Historical records created before this migration cannot recover a prior logo/theme that was never stored; their migration captures the current workspace appearance as the best available baseline.

The project remains blocked for commercial release under `COMMERCIAL_RELEASE_BLOCKERS.md`.
