# InvoicePico localization style guide

Working engineering standard from D.1.3.1. Applies to subsequent small locale reviews; it is not legal, accounting or independent native-speaker certification.

## English

- Use clear international **British English**: colour, organised, finalise. Keep registered names, imported user content and protected canonical contract bodies intact.
- Use sentence case for ordinary headings, labels and buttons. Preserve intentional uppercase document titles, eyebrow styling and named legal document titles.
- Use **Customer** for the saved customer/contact entity; **Quote** for concise UI, *quotation* in expanded explanations, **Credit note**, **Receipt**, **Payroll statement**. Do not rename stored `clients` fields to make the prose consistent.
- Buttons name the action: Save, Create, Add, Record payment, Reverse recorded payment, Verify backup. A local file chooser **chooses** a logo; it does not upload it to a server.
- Describe dates explicitly: issue date, due date, payment date. A heading *Issued* may label a date; a document lifecycle *issued* means finalised in this app and does not prove delivery.
- Keep Draft, Sent, Cancelled, Paid and Overdue captions capitalised consistently. Paid/Overdue are calculated badges, not manual choices. Avoid duplicate adjacent badges/subtitles.
- Errors name the problem and a practical next step. Do not turn *unsupported* into *supported*, or describe malformed input as morally inappropriate content.
- Use short headings plus full explanatory text. Replace developer jargon (*origin write*, *processor*, *override*, *payload*) with the concrete user concept where possible; preserve standard names where precision requires them.
- Describe actual capabilities. Searchable Unicode PDFs are no longer raster-only. A cash-receipts chart is not accounting revenue. No production subscriptions or cloud accounts are activated by wording changes.

## Finnish

- Write natural professional Finnish, with ordinary sentence structure and correct cases/compound words: **maksuviite**, **hyvityslasku**, **laskuluonnos**, **virtuaaliviivakoodi**, **demotaso**, **tallennustila**.
- Avoid English word order, unnecessary loanwords and literal combinations such as *paikallinen ensimmäinen varastointi*, *demosuunnitelma*, *luottotieto* for credit note, *nosto* for consumer withdrawal or *prosessor* for a data processor.
- Use sentence case; no gratuitous capitals in common nouns. Preserve deliberate uppercase document headings and official/proper names.
- Prefer concise imperative actions: **Tallenna**, **Luo**, **Lisää**, **Kirjaa maksu**, **Kumoa maksukirjaus**, **Peruuta**. Distinguish cancellation from reversal of a financial record.
- Use **asiakas**, **myyjä** and **asiakirjan antaja** according to the actual role. The app does not automatically send documents.
- Use **Maksuehdot** for payment terms, **maksuaika päivinä** for a numeric payment-period offset, **päiväys**, **eräpäivä**, **maksupäivä**, **avoin saldo** and **hyvityksen kohdistus** consistently.
- App finalisation is **vahvistaminen** in explanatory copy; owner-specified manual Sent remains **Lähetetty**. It is not independent legal approval. The date heading Issued remains **Päivätty**.
- Distinguish **laskurivi**, catalog **nimike** and payroll **palkkaerä**. Products and services both fit an invoice line.
- Do not append a Finnish case ending blindly to `{amount}`, `{plan}` or another formatted variable. Rephrase the whole sentence: *Kirjataanko maksu, jonka summa on {amount}?*
- Check punctuation, relative-clause commas, case agreement, negative meaning, singular/plural and complete linked acknowledgements in their actual DOM context.

## Shared technical rules

1. Keep stable source keys even if their English display values change. English is also a translated catalog. Review English display aliases separately in test expectations; never weaken actual DOM checks.
2. Translate complete sentences. Parameters may be interpolated; do not assemble prose from English prefixes/suffixes. A complete new source requires every supported locale, exact placeholders, context evidence and an explicit review.
3. Keep placeholders byte-for-byte, including case and multiplicity. Keep plural categories appropriate to the language. This catalog uses existing pluralization/interpolation; do not invent a new runtime scheme.
4. Preserve IBAN, BIC, SEPA, RF, ISO standard numbers and legitimate product names. Country names may match English (e.g. Chile). Review copied-English findings individually; they are not automatic defects or automatic approvals.
5. Do not translate customer names, company names, user descriptions, addresses, notes, numbers, references or other user-owned data. Application-authored landing examples are a different ownership category.
6. Never derive currency, tax jurisdiction, banking profile or document language from Interface Language. Never rewrite saved/issued snapshots to follow a UI change.
7. Preserve authoritative legal contract bodies. Record significant UI wording separately with old/proposed text, scope and required qualified reviewer. Correcting grammar is not legal approval.
8. Use explicit source bindings on dynamic messages and accessibility attributes. Switch an open dialog repeatedly through EN/FI/a third locale; retain field values and current validation.
9. Keep labels readable at 320–1920px. Wrap or fix the specific layout; do not hide critical amounts/content or make text unreadably small. Inspect screenshots, including scrollable dialog content, rather than relying solely on document scrollWidth.
10. Keep the current financial/status/storage/backup algorithms intact. Record actual test executions on the final source revision, not historical totals.

## Review ownership

`REVIEWED_UNCHANGED`, `CORRECTED` and `ADDED_REVIEWED` are linguistic engineering decisions. `REQUIRES_SPECIALIST_REVIEW` is a separate approval limitation and can coexist with a high-confidence grammatical correction. The reusable audit creates **PENDING** records only; scripts do not prove semantic quality.

Use the [glossary](INVOICEPICO_TERMINOLOGY_GLOSSARY.md), [review process](D_1_3_LOCALIZATION_REVIEW_PROCESS.md) and complete EN/FI review evidence as the next batch's reference. Do not present this guide as certification of the other 21 locales.
