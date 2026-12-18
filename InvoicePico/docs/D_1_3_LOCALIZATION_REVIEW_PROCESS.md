# Reusable localization review process

## Scope and trust boundary

Review one small, explicitly requested locale group at a time. D.1.3.1 covers the **entire English and Finnish merged catalogs**. The other 21 existing dictionaries retain their previous values; four necessary sources (two complete messages and two payroll headings) were added in every locale. No next semantic language batch or D.1.4 work is started here.

The audit script enumerates evidence. It cannot certify meaning, grammar, idiom, accounting correctness or legality. An enumerated key starts **PENDING**. Only an explicit contextual decision by an identified reviewer may change that status. AI-assisted review must say so; it is not independent native-speaker review.

## Capture an actual baseline

From the repository root:

```powershell
git status --short
node scripts/audit-localization-quality.mjs --locales=en,fi --out=InvoicePico/docs/evidence/NEW_BATCH/baseline-inventory.json
```

Record the actual commit, shell/cache/Core versions, merged keys and per-locale counts. Preserve source hashes or an isolated snapshot, existing work and previous evidence. Serve the repository root so `InvoicePico/` can import sibling `CompanyToolsCore/`. Do not deploy review inventories.

## Review the complete selected inventory

For every key/locale record:

1. Read the actual current value, stable source key, interpolation/plural requirements and recorded source context. English values may differ from their source keys.
2. Locate the real role: navigation, form label, native option, action, dialog, validation, notification, accessibility attribute or document/PDF label. Where a key is dynamically constructed or legacy, do not call it unused merely because an exact literal search has no match.
3. Distinguish application-owned interface copy, authored demo examples, user-owned data, technical identifiers and canonical legal content. User data is not a translation backlog. Protected English legal bodies are excluded; their application-owned navigation/warnings are reviewed separately.
4. Evaluate meaning, naturalness, professional terminology, cases/compounds, capitalization, punctuation, action direction, negation, singular/plural, narrow-component suitability and consistency with the glossary.
5. Record unchanged acceptance or exact old/new correction, rationale, confidence, terminology reference and whether a qualified specialist must approve legal/accounting/bank meaning. Never auto-approve legal terminology.
6. Preserve stable keys. If a genuinely new complete message is required, explain why, translate it in all supported locales, review it explicitly and verify all placeholders. Do not assemble Finnish prose using English sentence fragments.

`translation-review.json` records `oldTranslation`, `newTranslation`, current `value`, contexts, category, findings, decision, reason, reviewer kind, specialist scope and revision. Numeric IDs are evidence references, **not lookup identities**: match revisions by `(source key, locale)`, because catalog insertion order can change.

D.1.3.1's `show_batch.py` displayed each pair for direct AI reading; twelve explicit batch decision files recorded that review. `record_batch.py` only stores the recorded decisions and refuses overlapping/non-pending ranges. It does not evaluate language. `implement_review.py` is a one-time application of those decisions, not a future automatic translation tool; do not rerun it against already modified source.

## Apply changes and reconcile checkpoints

Use the existing static catalog architecture. No prefix stripping, blind regular-expression rewrites, English filler or runtime fallback workarounds. The current reviewed pack is `src/i18n-d1-3-1.js`; original source keys remain stable.

Each locale gets a separate reviewed checkpoint. Reconcile only exact value **and context** revisions:

```powershell
node scripts/audit-localization-quality.mjs --locales=en --checkpoint=InvoicePico/docs/evidence/d1_3_1/review-checkpoint-en.json --out=InvoicePico/docs/evidence/NEW_BATCH/en-delta.json
node scripts/audit-localization-quality.mjs --locales=fi --checkpoint=InvoicePico/docs/evidence/d1_3_1/review-checkpoint-fi.json --out=InvoicePico/docs/evidence/NEW_BATCH/fi-delta.json
```

- Missing/empty values and placeholder mismatches are technical failures.
- Copied English, suspicious prefixes, control/format characters and whitespace are **review findings**, not automatic semantic verdicts.
- Known status captions and duplicate distinct statuses are checked separately.
- New keys appear in `newKeys` and stay PENDING.
- Changed values or contexts appear in `changedReviews` and stay PENDING.
- Unchanged explicit reviews retain their provenance, including pending specialist limitations. Reconciliation must remain stable on a second run.
- Review and sign the delta explicitly; never mark it accepted just because a script finished.

The EN/FI final reconciliation evidence has zero pending changes. A dry-run Estonian inventory demonstrates **all entries remain PENDING** without prior decisions; it is a workflow example, not Estonian semantic acceptance.

## Contextual engineering acceptance

1. Add independent expected translations for important corrections. The frozen review is the expected-value contract; never derive all expected wording from the active runtime dictionaries.
2. Exercise actual public/app views, every current document editor, dynamic financial dialogs, native options, OCR, settings, backups, failures and all current tiers. Preserve inactive subscriptions/account integration.
3. Switch EN ↔ FI and FI → a third language → FI with drafts, open dialogs, visible errors, native status selection and authenticated restore review. Assert route, user content, document language, currency, customer, references, amounts and financial history are unchanged.
4. Verify all five document types and reminders using rendered pages **and extracted searchable Unicode text**, all current layouts, independent document language and backup reopening. Do not mutate frozen snapshots.
5. Capture and **view** real screenshots at representative widths. Execute all eight required widths and inspect internal dialog/card bounds as well as root overflow. Fix specific layouts, not tests or business wording by deletion.
6. After the last runtime correction execute the full existing browser list plus new suites, full current global 23-locale/eight-width matrix, application/Core unit/syntax checks, independent Core harness, PDF, bank/financial, storage/backup, real SW update and safe static artifact checks.
7. Record source fingerprints. A production source change invalidates earlier final-source passes. Keep failed attempts and rerun affected tests honestly; never reuse historical counts as new executions.
8. Commercial preflight must remain BLOCKED/exit 2; inactive demo preflight must PASS. No commit, push or deployment without the separate owner instruction.

## Next-language handoff

The exact remaining semantic scope is **et, sv, nb, da, de, es, tr, fr, it, nl, pl, pt-PT, pt-BR, uk, cs, sk, hu, ro, el, lt, lv**: 1,175 current values each. Technical completeness does not imply semantic acceptance. The owner chooses the next locale group. Begin from that locale's explicit checkpoint (none approved by this release), the current catalog and glossary; retain new-key/context delta tracking thereafter. Qualified legal/native/accounting review remains separate.
