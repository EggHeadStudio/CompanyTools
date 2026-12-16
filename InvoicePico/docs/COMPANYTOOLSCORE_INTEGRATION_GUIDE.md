# Integrating a future CompanyTools application

This is a technical recipe for a future tool, not a statement that another commercial application exists. The only other consumer today is `CompanyToolsCore/tests/harness/`, a synthetic developer test excluded from deployment.

## 1. Serve and import the complete static tree

From the repository root, run `python -m http.server 8000`. Open `/InvoicePico/` for the existing app or `/CompanyToolsCore/tests/harness/` for the test. In VS Code, run Live Server against the repository root. Opening `index.html` with `file://` or serving only InvoicePico cannot provide its sibling Core modules/service worker.

A future app can import the barrel or just the leaf it uses:

```js
import {defineAppConfig} from '../../CompanyToolsCore/src/v1/config.js';
import {lookupTranslation,formatNumber} from '../../CompanyToolsCore/src/v1/i18n.js';
```

Adjust the relative depth to your module. Do not use bare npm specifiers, absolute origin URLs or a CDN. Keep the API major in the path. Review the [public API](COMPANYTOOLSCORE_API_CONTRACT.md) before depending on an export.

## 2. Supply your own identity and resources

```js
const config = defineAppConfig({
  id:'example-tool', displayName:'Example developer tool', version:'0.0.1',
  coreCompatibility:'1.x', basePath:'/CompanyTools/Example/',
  languages:[{code:'en',name:'English',locale:'en-GB',dir:'ltr'}],
  defaultLanguage:'en',
  storage:{namespace:'example-tool',databaseName:'example-tool-local-v1',
    schemaVersion:1,storeName:'records'},
  backup:{format:'example-tool.backup',versions:[1]},
  theme:{defaultMode:'light',accent:'#7653ec'},
  capabilities:{localData:true}
});
const catalog={en:{'Hello {name}':'Hello {name}'}};
const text=lookupTranslation(catalog,'Hello {name}','en','en',{name:'Reader'});
```

The example is illustrative configuration, not an implemented schema/product. Do not import InvoicePico's catalogs or financial modules. Render `text` using DOM `textContent` or escaped HTML. Validate placeholders in tests. Choose your own fallback/aliases and preference key; Core does not persist preferences. Keep interface language, content/document language, formatting locale, jurisdiction, payment profile and currency distinct if your app has such concepts.

## 3. Own your storage adapter

Core's storage helpers detect APIs and normalize quota/persistence/error results. They never pick a database or implement your transactions. Supply app-owned authoritative `read()` and, if justified, a reversible `probe()` for your own health UI. Call `persistenceStatus(environment, true)` only after a deliberate user action. Do not report a save succeeded until your own transaction completes.

Use independent database and preference identities to prevent accidental collisions. These names do not restrict access by other scripts on the same origin. If true separation is required, design separate origins and an appropriate security model. Do not migrate, rename or access InvoicePico's `invoicepico-local-v1` database as part of adopting Core.

For async work, `startOperation(task)` exposes a promise and running/succeeded/failed/cancelled state. Your task may inspect AbortSignal, but you must implement cancellation of any real transaction yourself. Aborting a promise is not rollback of an already committed write. Map categories to your localized messages; `publicError(error, ['literal-approved-code'])` is a diagnostic projection, not permission to display arbitrary exception text.

## 4. Bind an application-specific backup adapter

```js
import {defineBackupAdapter} from '../../CompanyToolsCore/src/v1/backup.js';
const adapter=defineBackupAdapter({
  appId:config.id, ...config.backup,
  verify:verifyOwnAuthenticatedFile,
  encrypt:encryptOwnValidatedSnapshot
});
// Functions above must be implemented and security-reviewed by the application.
const checked=await adapter.verifyFor(config.id,selectedFileText,password);
```

The callback must reject unrelated formats/versions before interpreting business records, authenticate the file, validate its own complete schema/relationships/resource limits and return review information without writing. Use explicit review and confirmation before your own atomic restore. Similar encryption algorithms are not cross-product compatibility. Core supplies no encrypted format, fallback plaintext backup, account key or universal importer. Reusing the contract does not let a future tool trust or import InvoicePico data.

InvoicePico deliberately retains its C.2 crypto, validation and restore transactions. A future tool needs its own security specification/tests; do not copy invoice assumptions into Core. The developer harness demonstrates a synthetic verifier only and throws on encryption, so it must never be treated as a backup implementation.

## 5. Include every shared runtime file in deployment and offline assets

CI and browser simulations use `node scripts/build-static.mjs <empty-output-directory>`. Current output includes only InvoicePico and Core production sources plus the existing redirect. When adding a real future app, deliberately extend that allowlist and test its import targets. Do not copy developer tests/docs into public navigation or depend on symlinks.

Your service worker must precache every Core leaf your consumer requires, with relative URLs resolved from the app base. Include transitive leaves; a cached barrel alone is insufficient. Cache static code/assets only, never decrypted records, backup files/passwords/keys. Advance the app shell cache version after changes while preserving application databases. Test both a fresh load at the published subpath and an offline restart, not merely a localhost root import.

## 6. Gate changes with both library and application tests

From `CompanyToolsCore/`: `npm test`, `npm run check`. From `InvoicePico/`: `npm test`, `npm run test:core`, `npm run check`, and the documented browser regression runner against a server rooted at the repository root. `browser_c3_core_integration.py` builds and serves the real artifact as a second environment and independently loads the harness.

Keep old-major paths compatible, retain frozen backup fixtures and independent verification, and test import side effects, unsafe inputs, database identities, failure/commit semantics, multiple app identities, localization, responsive views and offline loading. Applications own migrations and financial rules. Do not infer cross-app synchronization, cloud accounts, production readiness or same-origin isolation from a passing Core test.
