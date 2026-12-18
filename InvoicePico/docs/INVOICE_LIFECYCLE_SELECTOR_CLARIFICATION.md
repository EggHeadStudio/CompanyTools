# Invoice lifecycle selector — owner clarification

18 December 2026. **PASS**, shell/cache **0.9.42**. This later owner instruction supersedes the earlier requirement to display disabled Paid/Overdue options.

## Interface

- The editable selector contains exactly **Draft, Sent, Cancelled**, subject to existing lifecycle and payment guards. Paid, Overdue and other derived financial states are never selectable options.
- One colored effective-state badge appears next to the selector when the calculated state differs from its lifecycle caption. At small widths it wraps above the selector. Draft, Sent and Cancelled do not add a duplicate header badge.
- Paid stays green in the editor, Documents and Payment Tracking. Overdue, partial payments, credit-only and mixed settlements retain their existing authoritative presentation, dashboard calculations, filters and chart values.
- The selector uses neutral styling rather than borrowing the financial badge's color. Payment Tracking retains its badge and removes the identical subtitle beneath its heading.
- Selecting a lifecycle value cannot create a payment or manually assign Overdue. Forged native options are also rejected. Existing restrictions on cancelling an invoice with recorded payments remain enforced.

## Preservation

`invoiceStatusSelection().value` still represents the effective state for existing display/filter consumers; its separate `lifecycleValue` drives the editable control. These are transient presentation properties, never persisted fields. No second financial resolver, ledger event, database field or backup format was introduced.

Only `src/invoice-payment-ui.js`, `src/app.js`, `styles.css`, and the matching `src/app-config.js`/`sw.js` version changed since the fully tested D.1.2 checkpoint. All other runtime files in that checkpoint's source manifest—including the financial model, database, PDF renderer, encoders and CompanyToolsCore—retain their exact hashes. No new UI strings or translation keys: **1,171 keys in each of 23 locales**.

## Executed checks

| Check | Result |
|---|---|
| Application unit tests | 209/209 PASS |
| Core unit tests | 19/19 PASS |
| Application and Core syntax gates | PASS |
| Targeted existing browser suites | 10/10 PASS |
| Effective financial status suite | 78 cases, six tier/device contexts, all 23 locales and eight widths PASS |
| Payment dialog | Exact prefill, edits/language preservation, partial/full payments, validation, cancellation, duplicate/stale review and two-tab retry PASS |
| Additional suites | D.1.2 editor/settings/navigation/A4/workflows, payment ledger, credits, editor localization, smoke, published-path offline and actual service-worker update PASS |
| Light/dark desktop/touch checks | Four cases PASS; screenshots visually reviewed |
| Whitespace | `git diff --check` PASS |
| Commercial/demo protection | Expected commercial BLOCKED/2; demo PASS/0 |

Existing assertions about amounts, balances, immutable documents, ledgers, credits, charts and filters remain. Presentation expectations now assert the lifecycle selector **and** the separate effective badge. Readiness waits use the visible lifecycle selector because a redundant Draft header badge is intentionally hidden. Initial attempts and logs are retained; guarded resumption only reruns failed or changed tests with an identical runtime fingerprint. The initial payment-ledger startup timeout passed unchanged on retry; its later obsolete Paid/partial dropdown expectations were updated to verify both surfaces explicitly.

The previous **50-suite /10,120-case** complete D.1.2 run remains evidence for **0.9.41**, before this clarification. This narrow change reran the listed 10 relevant browser suites rather than claiming a fresh complete global matrix. Physical phones and native screen readers were not tested. No commit, push or deployment; no D.1.3/D.1.4 work.

Evidence: [acceptance](evidence/status-dropdown-clarification/acceptance.json), [source hashes](evidence/status-dropdown-clarification/source.json), [browser ledger](evidence/status-dropdown-clarification/browser-results.json), [financial states](evidence/status-dropdown-clarification/unified/browser-results.json), [reviewed screenshots](evidence/status-dropdown-clarification/visual-review.json).
