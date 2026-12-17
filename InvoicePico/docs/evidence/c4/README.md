# C.4 evidence index

Use the [C.4 report](../../RELEASE_CLOSURE_C_4_REPORT.md) and [C-final matrix](../../RELEASE_CLOSURE_C_FINAL_ACCEPTANCE.md) for final scope and results.

## Acceptance evidence

- `baseline-results.json`: fresh C.3 baseline execution before production edits; 161 app / 19 Core tests and baseline browsers.
- `final-source.json`: runtime file fingerprints after the last production correction. It is not a commit or publication record.
- `unit-static-results.json`: current 167 app / 19 Core tests, both syntax gates and whitespace check.
- `regression-results.json`: current 36-suite browser runner; require 36 completed zero-exit entries before treating it as final acceptance.
- `global/I18N_SOURCE_AUDIT.json`: complete current global matrix; require 1,166 keys/locale, 46 states, 23 locales, eight widths, zero missing/placeholder/text/attribute/option/encoding/collision/overflow/page errors.
- `select-options.json`: extra direct label/source/value preservation checks across 12 states and 23 locales, including OCR, receipt/payroll/RF and reminder-send options, plus 184 credit/header geometry cases.
- `reliability-races.json`: separate-tab transaction contention and interruption results.
- `full-recovery.json`: three tiers × development/published paths, independent decryption and offline financial recovery.
- `service-worker-update.json`: actual archived C.3 → C.4 update, deliberately fresh HTTP caching, offline interruption and exact data retention.
- `large-workspaces.json`, final `performance-*.json` and copied C.2 worker metrics: measured workload/performance evidence; see report for fixture differences and limits.
- `browser-environment.json`: actual local engine availability/versions. Unavailable Firefox/WebKit and physical-device acceptance are not implied by Chromium results.

- `catalog-repairs.json`: exact locale counts for 449 repaired existing values, alongside five new source keys per locale.

## Diagnostic and intermediate evidence

`intermediate-*`, `diagnostic-*`, `focused/`, `final-focus/` and `legacy-focus/` are correction-stage captures. Their historical names do not make them final-source acceptance. They deliberately preserve initial failures and partially completed runs. Only the final files above, checked against the final runtime fingerprint, support closure.

`update-diagnostic-before-fix.json` intentionally records **FAIL**: the new cache activated while runtime 0.9.35/1,161 keys remained in a valid fresh HTTP cache. The corrected install must instead load 0.9.36/1,166 keys; `service-worker-update.json` records that rerun. No failure is deleted or reclassified as a pass.

Fresh outputs written by older test runners into C.1/C.2/C.3 or B evidence locations are copied under `rerun-historical/` before restoring the historical tracked artifacts. This keeps checkpoint reports intact. All test records are synthetic; disposable browser contexts and local origins are used. This entire documentation/evidence tree is excluded from the published artifact.
