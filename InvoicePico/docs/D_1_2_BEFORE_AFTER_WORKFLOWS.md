# D.1.2 — Before and after workflows

> **Later owner clarification — 0.9.42:** the manual selector now contains only Draft/Sent/Cancelled, with calculated financial status in a separate badge. This supersedes the disabled Paid/Overdue option requirement below. The full acceptance figures below describe the historical 0.9.41 checkpoint. See [current clarification and targeted acceptance](INVOICE_LIFECYCLE_SELECTOR_CLARIFICATION.md).

18 December 2026. **PASS** on the final runtime. Baseline is immutable `465a9f9`, served from a disposable archive; final tests use the current application, native IndexedDB and separate synthetic browser contexts.

## Measurement method

Start A at an empty workspace dashboard. Simple uses the actual public create-workspace form; Advanced and Entrepreneur use the existing production model to construct an empty workspace, without a production-account claim. No customer or catalog is required before starting A. Create the first document manually, review/export its actual PDF, and later prepare a reusable catalog item outside B's measured scope.

Count actual UI control clicks, input edits and select changes. Exclude the programmatic download anchor created by the application's download helper. Native confirmation dialogs and modal openings are recorded separately. B uses the historical seven-action scope: Documents, Create, select customer, select catalog item, remove the old placeholder, Save, Download PDF. Final B has no placeholder-removal action. These counts are not keystroke or physical-phone measurements. Route changes are actual hash events after initial dashboard settlement; modals preserve the current route.

| Context | Workflow | Deliberate interactions before → after | Route changes | Modal openings | Native confirmations |
|---|---|---:|---:|---:|---:|
| simple / desktop | A — blank workspace to first PDF without a catalog | 20 → 17 | 4 → 1 | 1 → 2 | 0 → 0 |
| simple / desktop | B — existing customer/catalog to PDF, historical seven-action scope | 7 → 6 | 2 → 2 | 0 → 0 | 0 → 0 |
| simple / desktop | C — issue and collect the outstanding invoice | 7 → 7 | 2 → 2 | 1 → 1 | 1 → 1 |
| simple / desktop | D — independent German document in Finnish UI | 3 → 3 | 0 → 0 | 0 → 0 | 0 → 0 |
| simple / desktop | E — visible essential navigation | 7 → 7 | 7 → 7 | 0 → 0 | 0 → 0 |
| advanced / desktop | A — blank workspace to first PDF without a catalog | 20 → 17 | 4 → 1 | 1 → 2 | 0 → 0 |
| advanced / desktop | B — existing customer/catalog to PDF, historical seven-action scope | 7 → 6 | 2 → 2 | 0 → 0 | 0 → 0 |
| advanced / desktop | C — issue and collect the outstanding invoice | 7 → 7 | 2 → 2 | 1 → 1 | 1 → 1 |
| advanced / desktop | D — independent German document in Finnish UI | 3 → 3 | 0 → 0 | 0 → 0 | 0 → 0 |
| advanced / desktop | E — visible essential navigation | 7 → 7 | 7 → 7 | 0 → 0 | 0 → 0 |
| entrepreneur / desktop | A — blank workspace to first PDF without a catalog | 20 → 17 | 4 → 1 | 1 → 2 | 0 → 0 |
| entrepreneur / desktop | B — existing customer/catalog to PDF, historical seven-action scope | 7 → 6 | 2 → 2 | 0 → 0 | 0 → 0 |
| entrepreneur / desktop | C — issue and collect the outstanding invoice | 7 → 7 | 2 → 2 | 1 → 1 | 1 → 1 |
| entrepreneur / desktop | D — independent German document in Finnish UI | 3 → 3 | 0 → 0 | 0 → 0 | 0 → 0 |
| entrepreneur / desktop | E — visible essential navigation | 7 → 7 | 7 → 7 | 0 → 0 | 0 → 0 |
| entrepreneur / touch | A — blank workspace to first PDF without a catalog | 20 → 17 | 4 → 1 | 1 → 2 | 0 → 0 |
| entrepreneur / touch | B — existing customer/catalog to PDF, historical seven-action scope | 7 → 6 | 2 → 2 | 0 → 0 | 0 → 0 |
| entrepreneur / touch | C — issue and collect the outstanding invoice | 7 → 7 | 2 → 2 | 1 → 1 | 1 → 1 |
| entrepreneur / touch | D — independent German document in Finnish UI | 3 → 3 | 0 → 0 | 0 → 0 | 0 → 0 |
| entrepreneur / touch | E — visible essential navigation | 12 → 13 | 12 → 13 | 0 → 0 | 0 → 0 |

## What changed

- **A:** company details and a saved customer can be entered inside the draft's editor. The first invoice no longer requires visiting Settings and Clients first. Manual lines work without a catalog. Seller validation is retained; no business identity is fabricated.
- **B:** **7 → 6 actions** in all four measured contexts. Only the exact untouched initialized line is replaced. Edited descriptions, quantity, unit, price, VAT and discounts—including intentional zero edits—are preserved. Further catalog selections append.
- **C:** lifecycle issue, manual payment review and explicit confirmation remain separate. The paid result is automatic and shared by editor, payment tracking and Documents. No sending or bank-verification claim was added.
- **D:** Finnish UI, German document, EUR and existing customer/amounts remain independent. Exporting does not issue the draft.
- **E:** desktop destinations remain visible; mobile now uses a real More index. More can require an extra intermediate navigation step for secondary destinations; this is reported, not counted as a universal action reduction.

Session-only initial-row provenance is scoped by both workspace and document. It survives same-tab saving/reload and language changes. A restored workspace copy does not inherit another workspace's marker. Older/unrecognized drafts or unavailable session storage conservatively retain their existing row; no inference from a zero total is made, and no backup or database field was added.

Evidence: [baseline events](evidence/d1_2/baseline/workflows/results.json), [final events and timings](evidence/d1_2/final/workflows/results.json), [earlier baseline browser-event probe including generated download clicks](evidence/d1_2/baseline/workflows/browser-events-with-download.json). Elapsed automation timings include machine load and are not a controlled speedup comparison.
