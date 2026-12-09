# InvoicePico Release Closure A.1 — progress report

**Status: Incomplete.** Dashboard and shared navigation have a passing scoped translation gate. Landing and sign-in still contain untranslated application copy, so A.1 is not closed.

## Implemented

- `src/i18n.js`: completed 23 dashboard/shared phrase values in each of the 22 non-English locales (22 existing phrases plus the new stable `test workspace` key), for 506 non-English locale values. English remains the canonical source. The current 315-key union is present in all 23 catalogs.
- `src/app.js`: connected the shared brand labels, dashboard chart/table labels, document action labels, demo-card names and descriptions, and landing navigation labels to the existing `t()` system. Added the sign-in language selector and direct localization for its business-name accessibility label.
- `styles.css`: aligned the sign-in language selector at the right side of the auth header.
- `tests/browser_i18n_a1.py`: added a browser check for 23-locale switching, public-to-sign-in language persistence, route retention, unsaved sign-in input preservation, and 320–1440 px layouts in Finnish, German, Estonian, Greek and Ukrainian.
- `tests/browser_in_memory.py`: added the two shipped translation modules to its test bundle so the existing language-switch regression runs against the same catalogs as the app.
- `tests/core.test.mjs`: updated the pricing-card source assertion to require the translated labels.

The dashboard/shared gate checks 54 source keys and reports 0 unresolved values. Of the 23 newly completed phrases, 17 are dashboard/shared copy, three are subscription-tier labels, two are accessibility labels, and one is the new demo-workspace label. Eleven unchanged terms are accepted as natural identical translations: `Status` in Swedish, Norwegian, Danish, German, Dutch, Polish and Brazilian Portuguese; `Client` in French and Romanian; `Actions` in French; and `Entrepreneur` in French. These exceptions are narrowly scoped.

## Verification

- `npm.cmd test`: 43/43 passed.
- `npm.cmd run check`: passed.
- `python tests/browser_i18n_a1.py`: dashboard/shared gate and interaction checks passed for all 23 locales; no errors or overflow in the tested A.1 views.
- `python tests/browser_in_memory.py`: passed; language switching, invoice values, PDF generation, scan, backups and the mobile layout completed with no browser errors.
- `python tests/browser_i18n_coverage.py`: 23 locales and all 20 recorded states ran; the global gate failed. It found untranslated candidates on all 20 states, no unchanged accessibility attributes in the A.1 landing/sign-in/dashboard states, and 14 overflow cases, all on the out-of-scope `/app/billing` route. It recorded no browser page errors and preserved the unsaved invoice/draft values during language switching. The current audit details are in [`I18N_SOURCE_AUDIT.json`](I18N_SOURCE_AUDIT.json).

## Remaining

- Landing page: feature copy, pricing/demo explanations, trust section, FAQ and footer labels still need full localization. The global audit recorded 48 unchanged text candidates per locale (49 in French, Italian, Dutch and Slovak); this list includes some brand/legal labels and concatenated copy that still needs classification.
- Sign-in: the explanatory paragraph, auth eyebrow, plan/demo descriptions, blank-workspace instructions, backup notice and withdrawal link still need complete localization. The global audit recorded 7 unchanged text candidates per locale (8 in French). Both landing and sign-in now have no unchanged accessibility attributes in the updated audit.
- Dashboard: the scoped source-key gate passes; the global text-node comparison still reports 6–10 candidates per locale, mainly composite kind/date labels and plan/status text. Those nodes need a focused DOM classification pass before declaring the view fully clean.
- The global audit also reports 16 billing-page overflow cases; billing is outside A.1 scope and was not changed.

No commit or push was made. Translation values added here have not had independent native-speaker review.
