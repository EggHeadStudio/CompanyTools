# CompanyToolsCore 1.0.0

Small, private native ES module library for EggHeadStudio tools. No framework, npm publication, runtime dependencies, global registration, network activity or database initialization.

Import the **versioned** API from `src/v1/index.js`, or a documented leaf module to avoid unused imports. The source path is also the static-hosting path; native browsers do not resolve the package name. InvoicePico consumes configuration, locale lookup/negotiation, storage capabilities/estimates/persistence/error classification, escaped HTML text, and cancellable fallback operations. Its crypto implementation, financial calculations and transactions remain application code.

```js
import {lookupTranslation, formatNumber} from './CompanyToolsCore/src/v1/index.js';
const labels = {en: {Hello: 'Hello'}, fi: {Hello: 'Hei'}};
console.log(lookupTranslation(labels, 'Hello', 'fi'));
console.log(formatNumber(12.5, 'fi-FI'));
```

Paths in an actual consumer are relative to that consumer. `InvoicePico/src/` uses `../../CompanyToolsCore/src/v1/…`. Serve the repository root, not InvoicePico alone. The Pages builder copies `CompanyToolsCore/src` beside `InvoicePico`; every runtime leaf is included in InvoicePico's service-worker shell.

Run `npm test` and `npm run check` here, or `npm run test:core` in InvoicePico. A developer-only independent harness is at `tests/harness/` when serving the repository root. It is omitted from production artifacts and public navigation. Its synthetic backup adapter demonstrates the contract only; it implements no encryption/export or business storage.

Version `1.x` preserves the documented v1 API. Breaking changes require a new major and new `src/v2/` path while old consumers keep v1. Apps own their adapters, schema migrations and acceptance gates; Core never migrates application data. Same-origin namespaces prevent accidental collisions, **not access by other same-origin JavaScript**.

See [architecture](../InvoicePico/docs/COMPANYTOOLSCORE_ARCHITECTURE.md), [API contract](../InvoicePico/docs/COMPANYTOOLSCORE_API_CONTRACT.md) and [integration guide](../InvoicePico/docs/COMPANYTOOLSCORE_INTEGRATION_GUIDE.md).
