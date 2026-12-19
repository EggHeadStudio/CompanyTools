# D.1.4.1 — Display branding contract

19 December 2026. Current names remain **InvoicePico / Company Tools / EggHeadStudio**. This configuration is not a seller-identity system and grants no commercial authorization.

## Narrow API

`src/display-branding.js` exports the frozen, read-only `DISPLAY_BRANDING` object with exactly three fields: `product`, `family`, `studio`. These are developer-controlled display labels. There is no user setting, storage key, account service or mutable global override.

Actual consumers:

- Application and public wordmarks, mobile header, eyebrow, footer and demo-entry attribution.
- Application display name and route-specific page titles.
- Twenty-nine existing localized complete-message sources, including welcome, accessible home/landing labels, help, backup explanations and the Simple PDF software attribution.
- Static HTML title/description/Open Graph/apple title, boot/noscript labels, manifest display names, root redirect display text and the service worker's last-resort offline explanation.

`displayMetadata(brand)` creates the display metadata. `materializeBrandMessages(templates, brand)` uses the existing Core text interpolator to fill explicitly enumerated complete localized messages. `publicRootDisplayDocument(brand)` preserves the redirect target while rendering its display text. No runtime substring replacement is applied to translations, legal bodies, user data or documents.

`src/i18n-display-branding.js` contains complete, locale-specific templates for those exact 29 stable sources. They merge through the normal application catalogs before reverse aliases are constructed. All original 27,025 shipped source/locale values remain exact with the current names. The four new payment explanations use the existing translation system separately.

## Developer workflow

After a future owner-approved display change, update the three fields, review affected complete-message templates in every locale, and run:

```powershell
node scripts/display-metadata.mjs
```

The existing static assembler applies the same named metadata transformation. Advance the shell/cache release and execute the normal compatibility and commercial gates. Do not select a replacement name from this document.

Different product names may require changes to Finnish/Estonian inflection or articles in other languages. The synthetic-label test proves display/data separation; it is not grammatical or trademark approval of arbitrary future names. Artwork and install icons are intentionally unchanged and require a separate owner-approved branding task.

## Four occurrence categories

The machine inventory is [branding-inventory.json](evidence/d1_4_1/branding-inventory.json). It records matching source lines and classifications; a mixed line must be evaluated by its actual role.

| Category | Treatment |
|---|---|
| A — software display | Configured consumers and explicit complete-message templates |
| B — technical/persistent/commercial identity | Stable application, storage, cache, backup, route and API identities; protected readiness metadata |
| C — user-owned/sample business identity | Never transformed by software branding; company names, logos, customers and seller snapshots remain their owners' data |
| D — canonical legal text | Protected `legal.js` contract bodies and contracting-identity decisions; separate legal approval required |

Original branded localization **source keys** remain stable lookup identities. Historical catalog definitions are retained; only their final materialized display values consume the current labels. Technical comments, repository documentation and package/API names are not renamed.

## Protected identities

`invoicepico`, `/CompanyTools/InvoicePico/`, `./InvoicePico/`, manifest `id: ./`, manifest scope/start URL, IndexedDB `invoicepico-local-v1`, schema 1/store `workspaces`, all existing local/session-storage keys, workspace/document IDs, document numbers, backup `invoicepico.encrypted-backup` v1/v2, header/crypto contexts, Core v1 APIs, frozen issued snapshots and legal contracting identity remain unchanged. The cache's existing `invoicepico-shell-v` identity advances only by the normal release version.

The synthetic browser test substitutes **ExampleProduct / ExampleFamily / ExampleStudio** in one isolated module response. It checks real navigation/help/title and an exported searchable PDF, while retaining actual IndexedDB data, an existing encrypted backup, user-owned business text and stable technical identifiers. The shipped source continues to use the current names. Metadata tests independently check escaping and unchanged manifest routes/icons.

Final executable results and viewed screenshots are linked from the [release report](RELEASE_CLOSURE_D_1_4_1_REPORT.md). Independent legal, native-language and physical-device approval is not implied.
