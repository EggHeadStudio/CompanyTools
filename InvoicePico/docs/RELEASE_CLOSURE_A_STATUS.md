# InvoicePico release status

**Localization status: Release Closure A. engineering acceptance is complete (A.1–A.4).** Independent linguistic QA and commercial production readiness remain open. No commit or push was made.

## A.1

The public landing page, sign-in/demo page, dashboard and shared navigation use the common interface-language preference across all 23 supported locales. The A.1 browser gate passed with zero unchanged application-owned candidates, and it verified route and sign-in draft retention. Details: [RELEASE_CLOSURE_A_1_REPORT.md](RELEASE_CLOSURE_A_1_REPORT.md).

## A.2

All existing invoice, quote, receipt, credit note and payslip editor controls are connected to the shared translation system. The catalog has 434 complete entries in each of 23 locales at the A.2 milestone, including 60 A.2 source keys. The A.2 browser gate passed for all five editor routes and all locales, with zero verified untranslated application-owned editor strings. Interface/document language independence, unsaved values, totals, signature data, PDF generation and responsive layouts passed. Translation text is machine-assisted and has not received native-speaker review.

Details: [RELEASE_CLOSURE_A_2_REPORT.md](RELEASE_CLOSURE_A_2_REPORT.md).

## A.3.1

Documents, Clients, Items & Services, and Scan & Import are localized across all 23 supported languages. The catalog contained 500/500 entries per locale at the A.3.1 milestone. The A.3.1 browser gate passed across all locales and targeted dynamic workflows; the responsive sweep passed at eight widths across six visual locales. A.1, A.2, in-memory browser, unit, and syntax regressions passed. Translation drafts remain machine-assisted and have not received native-speaker review.

Details: [RELEASE_CLOSURE_A_3_1_REPORT.md](RELEASE_CLOSURE_A_3_1_REPORT.md).

## A.3.2

Settings, Backups, Billing, Help, and Legal & Privacy interface content are localized across all 23 supported languages. The catalog contained 746/746 entries per locale at the A.3.2 milestone. Its 292-key inventory included 46 previously present keys, so A.3.2 added 246 net keys. The A.3.2 browser gate passed across six routes and 23 locales; dynamic settings, encrypted backup export/restore, delete confirmations, and legal-body preservation passed. Its responsive sweep passed across five routes, six visual locales, and eight widths, with no horizontal overflow. Unit tests passed 43/43 and the syntax check passed.

Details: [RELEASE_CLOSURE_A_3_2_REPORT.md](RELEASE_CLOSURE_A_3_2_REPORT.md).

## Remaining scope

- Release Closure A.4 is complete; see the A.4 acceptance section below.
- Canonical English legal contract bodies remain untranslated and unchanged.
- Translation drafts across the completed closures are machine-assisted and still need native-speaker review before a language-quality sign-off.

## A.4 â€” Final global localization acceptance

**Engineering acceptance: PASS.** All 23 locales have 747 catalog entries. The global rendered audit passed across 39 screen/state groups, 23 locales and eight widths (7,176 combinations), with zero untranslated application-owned strings or attributes, horizontal overflow, or page errors. A.4 also passed the PDF/document-language and Finnish-formatting-locale checks, offline language switching under the `/CompanyTools/InvoicePico/` base path, and the isolated backup workflow.

Verification: 44/44 unit tests, `npm.cmd run check`, A.1â€“A.3.2 browser gates, the completed global matrix, in-memory workflows, A.4 PDF cases and A.4 offline/PWA cases passed. The first aggregate run had two stale verifier assertions; each was fixed and its suite passed on a targeted rerun. A second aggregate rerun passed through A.3.2 but was interrupted during its repeated global matrix. Therefore, the final status is supported by the completed initial global run and successful focused reruns, not by one fully completed post-fix aggregate invocation.

Translation text is still machine-assisted and needs independent native-speaker review in all 23 locales. Commercial production readiness remains blocked. No live hosted deployment or physical-device testing was performed. No commit or push was made.

Details: [RELEASE_CLOSURE_A_4_FINAL_REPORT.md](RELEASE_CLOSURE_A_4_FINAL_REPORT.md) and [RELEASE_CLOSURE_A_4_TEST_RESULTS.json](RELEASE_CLOSURE_A_4_TEST_RESULTS.json).
