# CompanyToolsCore public API contract

**Version:** 1.0.0. **Compatibility:** `1.x`. **Runtime:** native ES modules and standard browser/Node APIs. **Public path:** `CompanyToolsCore/src/v1/index.js`; documented leaf imports are equally public. No ambient initialization or runtime npm resolution.

## Exports

| Module / export | Contract |
|---|---|
| config: `CORE_VERSION` | Literal `1.0.0`; independent of product/cache/data-schema versions |
| config: `defineAppConfig(input)` | Returns detached, deeply frozen validated configuration; throws generic TypeError for missing/unknown/unsupported fields; no registration |
| i18n: `languageMetadata(languages, code, fallback)` | Exact code, explicit fallback, then first entry. App supplies metadata |
| i18n: `negotiateLanguage(preferred, languages, fallback, aliases)` | Case-insensitive exact language/locale, underscore handling, app-owned base aliases, base match, fallback. No preference write |
| i18n: `interpolate(template, params)` | Text substitution for `{word}`; zero/false retained, absent/null placeholders retained, inherited properties ignored |
| i18n: `placeholders(template)` | Unique sorted placeholder names |
| i18n: `matchingPlaceholders(source, translated)` | Equal placeholder-name sets; reorder/repetition accepted |
| i18n: `lookupTranslation(catalog, source, locale, fallback='en', params={}, onMissing)` | Own catalog entry, fallback entry, then source. Missing callback only if both lack the key. Returns text, not HTML |
| i18n: `safeLocale(value, fallback='en-GB')` | Canonical Intl locale; invalid/empty/nonstring input uses caller's trusted fallback |
| i18n: `formatNumber(value, locale, options)` | Finite number only; Intl.NumberFormat; invalid numeric values throw TypeError |
| i18n: `formatCurrency(value, currency, locale)` | Above with uppercase three-letter Intl currency; not a banking/currency-support registry |
| i18n: `formatCalendarDate(YYYY-MM-DD, locale, options)` | Valid actual calendar date, UTC; invalid input throws. No financial due-date policy |
| storage: `storageCapabilities(environment=globalThis)` | Read-only booleans for IndexedDB/Storage API/estimate/persisted/persist; denied getters handled |
| storage: `normalizeStorageEstimate(value)` | Finite nonnegative usage/quota or null; integer percentage capped at 100, null with no usable denominator |
| storage: `persistenceStatus(environment, request=false)` | `unsupported`, `unknown`, `granted`, `not-granted` (check), `denied` (explicit request). Never prompts unless caller passes true |
| storage: `classifyStorageError(error)` | `conflict`, `quota`, `unavailable`, `cancelled`, `failed`. Does not expose message/content or decide write success |
| operations: `publicError(error, allowedCodes=[])` | Approved exception name plus approved static code, otherwise `Error`/`operation-failed`. No raw stack/message |
| operations: `startOperation(task, {cancelCode})` | `{promise, state, cancel}`. Running → succeeded/failed/cancelled once; late results ignored; task receives AbortSignal. Cancellation cannot undo already committed app writes |
| backup: `defineBackupAdapter({appId, format, versions, verify, encrypt})` | Frozen declaration with `verifyFor(requestedAppId,...args)` / `encryptFor(...)`. Wrong requested app throws `backup-incompatible` before callbacks. Callback arguments/results remain app-owned |
| ui: `escapeHtml(value)` | Escapes `& < > " '` for text/quoted attribute insertion. Nullish becomes empty. Not URL/CSS/script sanitization or HTML parsing |

## Configuration fields

`id`, `displayName`, `version` (three numeric components), `coreCompatibility: '1.x'`, `basePath` (absolute path with trailing slash, no traversal/query/foreign origin), nonempty unique `languages` metadata `{code,name,locale,dir}`, `defaultLanguage` from that set, `storage`, `backup`, `theme`, `capabilities`. Unknown keys are rejected at declared contract levels.

`storage` is the adapter's identity declaration `{namespace,databaseName,schemaVersion,storeName}`. The app supplies the actual read/probe/transaction functions separately; functions are deliberately not cloned/frozen into serialized configuration. The storage inspection adapter JSDoc describes `read()` and optional reversible `probe()`. App code determines all schema, data ownership, transaction completion and permission timing.

`backup` declares `{format,versions}`; callbacks are bound separately with `defineBackupAdapter`. Its verifier **must** authenticate/validate the exact format and entire app schema without writing. Its encryptor must enforce app security policy. Restore review, confirmation, remapping and atomic transaction belong to the app. Core provides no crypto/container parser, master key, universal importer or success guarantee.

`theme` declares `{defaultMode:'light'|'dark'|'system',accent:'#rrggbb'}` without applying DOM/CSS. `capabilities` maps descriptive keys to booleans; these are technical capabilities, not subscription pricing/authorization. Config declarations do not mutate a theme, database, preference or route.

## Failure and security rules

Configuration and explicit numeric/date/currency shape errors throw; absent browser storage capabilities normalize rather than crash. Invalid formatter options can throw native Intl errors; callers own option validation. For public error text use localized app labels selected from safe categories, never exception `.message`. Whitelist only programmer-owned literal diagnostic codes. Operation promises preserve the original rejection for trusted app handlers; the promise is not a public diagnostic serializer.

Interpolation leaves user values unchanged and never changes amounts, language preferences or currency. DOM/HTML insertion still requires escaping. Core does not include catalogs, enforce tax calculations or select a seller jurisdiction/payment profile. Formatting locale, UI language and document language remain independent app values.

All storage/permission/task/backup callbacks run only when explicitly invoked. Importing Core accesses no browser globals. A supplied task/adapter can itself perform I/O; responsibility for that behavior remains with its owner. Namespaces/app IDs are compatibility checks, not same-origin access control.

## Versioning and adapter ownership

Public v1 behavior is covered by Core tests and app regression gates. Backward-compatible fixes/additions increment patch/minor package version while preserving existing exports and behavior. Breaking parameter/result/side-effect changes require a new major, compatibility declaration and `src/v2/` path. Keep the v1 source path available for old applications; never replace it with a breaking release. Release changes to v1 only after all consuming app gates pass. Cache versions are per app and advance separately.

No npm registry publication, dynamic remote update, plugin discovery or automatic app/data migration exists. Each app owns its catalog and storage/backup adapters, supported wire/data versions, schema migrations, static/offline asset list and acceptance evidence. Shared utility changes must never silently rewrite existing records. InvoicePico's exact C.2 v1/v2 cryptography and validation remain in its own modules.
