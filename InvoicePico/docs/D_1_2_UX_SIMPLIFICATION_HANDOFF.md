# D.1.2 — Focused UX simplification handoff

17-18 December 2026. **Specification, not implemented redesign.** Use with the [D.1.1 findings](D_PRODUCT_QUALITY_BACKLOG.md) and real [control inventory](evidence/d1_1/control-inventory-raw.json). Keep existing data, calculations, entitlement definitions and document snapshots.

## First invoice and returning user

Current first-use path: public entry → blank local workspace → Settings/company profile → Clients → Items & services → Documents/new invoice → customer picker → catalog picker → remove the original empty row → quantities/dates/reference → save/review/export → explicitly mark issued. This is functional, but several concepts must be learned before the first finished invoice. The [journey evidence](evidence/d1_1/user-journeys.json) records actual actions and PDFs, including a returning-user action count. No production-account onboarding was tested or implied.

| Screen | Primary task | Keep visible | Proposed secondary/advanced placement | Acceptance |
|---|---|---|---|---|
| First empty dashboard | Create a first invoice | One primary Create invoice, missing company-details guidance | Customer/catalog can be created as needed; avoid a forced tour | Complete from an empty local workspace; no fake account requirement |
| Returning dashboard | Resume work and collect balances | Open documents, unpaid/overdue balances, recent work | Keep scan/backup/recurring as secondary shortcuts | Same current invoice and balances after navigation/reload |
| Documents | Find, review, create | Search, document-kind filter, payment filter, one create control | Group row actions behind a named menu at narrow widths; retain keyboard access | Every existing download, correction and history action remains reachable |
| Invoice editor | Prepare and review invoice | Customer, number, dates, currency, lines, totals; distinct Save / Export PDF / issue status | One Payment details section; document design and regulatory evidence under named advanced disclosures | No setting is silently reset on collapse, language change or issue |
| Customer editor | Maintain contact | Name, address, email, country | Tax/reference/contact extras grouped below | Create/edit/delete/cancel; existing documents retain their stored data |
| Catalog | Reuse a service | Name, price, tax, unit | Longer description below | Adding first catalog item replaces an untouched empty placeholder row only; never discard an edited row |
| Recurring | Review next explicit draft | Template, next period, customer, total, Generate next invoice | Frequency/end/limits/leap-day policy grouped in editor | One generated document per period; no automatic sending |
| Settings | Maintain organization/defaults | Company identity, default currency/language, save state | Separate Company, Payment, Document appearance, Language & Region, Data & Storage sections | Unsaved form state survives section navigation and language changes |
| Backups | Protect/recover records | Create encrypted file; verify a file; explicit restore review | Storage estimates/diagnostics in a disclosure | Verification never writes; restore makes a new workspace |
| Billing | Understand current capabilities | Clear local demo status and feature comparison | Technical launch checklist belongs in developer/release documentation | No implied sale, checkout or secured entitlement |

## Duplicate controls and decisions

1. **Create invoice:** persistent header, dashboard title action and dashboard Quick actions repeat the same operation. Keep the header shortcut and one contextual empty-state action; evaluate removing the populated dashboard title duplicate. Do not remove all mobile entry points.
2. **Save document:** automatic persistence plus Save plus success toast can obscure whether a committed write finished. Keep the existing committed-save indicator; label manual Save as an explicit flush. Never claim that a click or an in-memory update is a committed save.
3. **Settings Save settings / Save company details:** same form operation at top and bottom is a useful long-form shortcut. Keep synchronized disabled/pending/error behavior; consider a single sticky action bar instead of two competing labels.
4. **Backups / Data & Storage:** the workspace-settings panel and backup page both expose storage estimates and persistence requests. Use Settings for diagnostics and Backups for file operations, with links in both directions. Keep recovery reachable when writes fail.
5. **Payment profile:** workspace default and document override are necessary independent scopes. Distinguish “Default for new documents” and “This document”; show the resolved country and why it was chosen once. Do not merge their persisted values.
6. **Document language:** global default and per-document override are necessary. Keep Interface Language separate and shared between public/app views.
7. **PDF actions:** top Download PDF and bottom Export PDF are useful long-editor shortcuts but use one verb. Print must open the current generated PDF and provide a truthful blocked-popup error; D.1.1 corrects that behavior.
8. **Destructive workspace action:** move below storage/recovery guidance inside a clearly named danger disclosure; retain explicit confirmation and backup guidance.

## Mobile priorities

Real Chromium touch emulation is recorded separately from physical devices. Inspect [390px invoice](evidence/d1_1/entrepreneur-touch-first-invoice.png), [settings](evidence/d1_1/after-settings-fi-390.png), [documents](evidence/d1_1/after-documents-sv-390.png), and [recurring review](evidence/d1_1/entrepreneur-touch-recurring-review.png).

- Keep Home/Documents/Create/Clients navigation stable. D.1.1 adds the missing Catalog/Recurring/Scan links at the top of mobile Settings so More reaches every essential destination. A future dedicated More index can group those with Settings, Backups, Billing, Help and Legal; the current destination is still named Settings.
- Avoid unconditional Bankgirot agreement and fiscal-integration controls for a straightforward Finnish invoice. Preserve their values when hidden; expose them when relevant or explicitly requested.
- Keep A4 fit-to-view as the minimum zoom. Preserve pagination, bounded zoom and drag behavior. Increase small preview hit areas using padding, without enlarging the preview panel or cropping the page.
- Keep date inputs within their grid cells and preserve native picker behavior. Test font loading, 200% text enlargement, long customer names, keyboard focus and the fixed bottom bar together.
- Separate short explanations from advanced technical warnings. Never remove actual storage-loss, unverified-payment, unsupported-standard or demo limitations merely to reduce text.

## Required implementation order and regressions

Preserve D.1.1's storage-notice DOM stability: changing a focused field and immediately clicking/tapping recovery must process the first click. Identical storage-health notifications must not replace the pressed button between pointerdown, field blur/change and click. The conditional-actions test verifies the exact saved value is restored and the unsaved value is never written.

1. Agree route/action map against the D.1.1 inventory; retain all current operations.
2. Improve empty-state first-invoice guidance and catalog placeholder-row behavior with explicit dirty-row tests.
3. Group editor/settings advanced controls; keep all persisted values and country/profile independence.
4. Simplify repeated CTAs and add a real mobile More index.
5. Enlarge small hit targets; retain the D.1.1 focus trap, accessible dialog title, return focus and field-label associations.

For every step rerun first/returning/international/mobile journeys, all three current tiers, unsaved edits/modal cancellation, payment/reference eligibility, issued snapshots, financial histories, v1/v2 recovery, A4/PDF, offline and the expanded 23-language/eight-width matrix. Do not turn this handoff into a framework migration, subscription redesign or database change.
