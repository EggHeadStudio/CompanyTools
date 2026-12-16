# InvoicePico encrypted backup format

## Supported versions and design decision

C.2 writes container **v2**, payload/manifest schema **2**, with the existing workspace model and IndexedDB schema **1**. It reads supported v1 and v2 containers. Unknown versions or mandatory capabilities fail closed; there is no speculative downgrade.

The earlier implementation used Web Crypto PBKDF2-HMAC-SHA-256 (240,000 iterations), a random 16-byte salt, a random 12-byte IV and AES-256-GCM. It had an explicit container/payload version, but no authenticated manifest, no associated authentication of the header and no complete pre-write financial validation. Decryption called the general import sanitizer, which could filter unsupported documents/events or normalize data without a review. Normal UI export encrypted the in-memory workspace without coordinating all pending saves/forms. UI restore created a new workspace, with no overwrite, but performed the import immediately after decryption.

AES-GCM, CSPRNG salt/IV generation and Web Crypto are retained. A v2 boundary is justified by header AAD, the new authenticated manifest, stricter restore validation and a stronger new-export KDF work factor. Reinterpreting these changes as v1 would make existing files ambiguous. Historical files are never modified or silently re-encrypted.

## V2 outer JSON

| Field | Exact interpretation |
|---|---|
| `format` | `invoicepico.encrypted-backup` |
| `version` | Number `2` |
| `kdf` | `PBKDF2-SHA256` |
| `iterations` | Number `600000` |
| `cipher` | `AES-256-GCM` |
| `salt` | Canonical padded Base64, exactly 16 random bytes |
| `iv` | Canonical padded Base64, exactly 12 random bytes |
| `payloadSchema` | Number `2` |
| `ciphertextBytes` | Ciphertext plus 16-byte authentication tag length |
| `data` | Canonical padded Base64 of ciphertext followed by GCM tag |

Security-relevant header semantics are authenticated by AES-GCM additional authenticated data. AAD is UTF-8 `JSON.stringify()` of a newly constructed object with fields in exactly the table order above, **excluding `data`**. The writer emits compact JSON. A reader constructs the same ordered header rather than authenticating arbitrary JSON whitespace/property order. Unknown header fields are rejected. Header values that alter interpretation must match the supported profile before any expensive key derivation; salt/IV alteration or authenticated-value changes cannot silently reinterpret ciphertext.

There are no names, totals, document identifiers or workspace counts in this header. Download names use `InvoicePico` and a UTC preparation timestamp, without the company name. File size and general format/KDF metadata remain visible.

## Key derivation and encryption

Passphrases are encoded directly as UTF-8, with no Unicode normalization, preserving the original v1 convention. New exports retain the existing minimum of 10 JavaScript string units and cap input at 4,096 units. A long unique passphrase is recommended; the minimum alone does not establish password strength.

Web Crypto imports the passphrase as a non-extractable PBKDF2 base key and derives a non-extractable 256-bit AES-GCM key. Every new encryption requests a fresh random salt and IV from `crypto.getRandomValues`. The GCM tag is 128 bits. This is random nonce generation, not a mathematical assertion that random draws can never collide. No custom cipher, raw-password AES key, remote crypto dependency, plaintext fallback or key persistence is used.

The 600,000-iteration setting is informed by the [OWASP password-storage PBKDF2 guidance](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html). That guidance concerns password hashing; applying its work factor to this password-derived encryption key is an engineering choice, benchmarked locally, not a FIPS certification claim. Authenticated encryption and secure randomness follow the principles in the [OWASP cryptographic storage guidance](https://cheatsheetseries.owasp.org/cheatsheets/Cryptographic_Storage_Cheat_Sheet.html). Implementation uses the browser's [SubtleCrypto API](https://developer.mozilla.org/en-US/docs/Web/API/SubtleCrypto).

## Authenticated plaintext payload

The decrypted UTF-8 JSON object has `format: invoicepico.workspace`, `version: 2`, `manifest`, `preferences` and `workspace`. The workspace includes organization, settings, customers, catalog, all supported documents and issued snapshots, reference sequences, payment/reversal events, credit allocations/reversals, reminder snapshots/send declarations, recurring templates/occurrences and stored raster logo/vector signature data. Shared interface language is optional payload preference metadata. Restoration preserves the current interface preference; document/default languages remain in their own records.

Excluded: unsent form fields, transient camera/OCR images, active-workspace/browser connections, session-only storage diagnostics, shell caches, browser permissions, passwords and keys. Normal export first resolves saves and reads a consistent authoritative workspace. `session-recovery` exports are separately labelled and can contain uncommitted in-memory workspace edits; they never serialize arbitrary DOM fields as financial records.

### Manifest

- `schemaVersion: 2`, `applicationBuild: 0.9.34`.
- Random `backupId`, creation timestamp and `scope` (`committed-workspace` or `session-recovery`).
- `requires: [workspace-v1]` and the supported included collection names.
- Counts: one workspace, documents by supported kind, customers, products, payment events, credit events, reminders, recurring templates and generated-invoice relationships.

Manifest counts must equal the actual authenticated records; no records are dropped to make them match. Unsupported manifest fields, schema versions or required features fail validation. AES-GCM supplies content authentication under the derived key. The SHA-256 file fingerprint used for repeated-restore detection identifies canonical header/ciphertext semantics; it is not publisher authentication, a substitute for GCM or proof of historical completeness.

## V1 reader and compatibility API

V1 accepts the original exact algorithm profile: PBKDF2-SHA-256 240,000 iterations, 16-byte salt, 12-byte IV, AES-256-GCM without AAD, payload `invoicepico.workspace` version 1. Its algorithm/version fields remain strictly checked. Wrong password or altered IV/salt/ciphertext cannot produce accepted plaintext without successful GCM authentication.

V1 has no manifest. Review counts are calculated from decrypted records and clearly marked for legacy compatibility review. Unknown application build and backup ID remain `null`; no modern build or committed-export provenance is invented. An authenticated valid legacy creation timestamp is retained when present. Missing supported nonfinancial defaults can be supplied by the isolated remapping adapter. Original numbers, dates, lines, totals and histories are retained; unsupported or invalid records are blocked rather than silently filtered.

The retained `decryptBackup()` compatibility API still returns a new workspace and applies the earlier payment-reference canonical formatting. The C.2 UI uses `verifyBackup()` and lossless reviewed remapping instead, retaining stored reference values exactly. No numbering/reference/barcode/QR algorithm was changed.

## Input limits and data validation

Maximum selected file: **64 MiB**. Maximum decrypted payload: **47 MiB**. The limits account for Base64 expansion; inputs are checked before decryption and again after decoding. Limits also include depth 32, 100,000 logical records, 2,000,000 traversed nodes, 100,000 characters per ordinary string, 4 MiB per encoded raster logo, 2,000 fields per object, 2,000 document lines, and the existing normalized signature bounds. Individual arrays cannot exceed the record bound. Large files can still require substantial temporary memory; these bounds are not a device-memory guarantee.

The parser checks nesting before JSON parse, canonical Base64, salt/IV sizes, ciphertext length, supported profiles and UTF-8 validity. Traversal rejects prototype-control keys, nonfinite numbers and unsafe logo types, including SVG. Ordinary international text/notes are retained, displayed as escaped text, not imported HTML. No archives are accepted; there is no asset path extraction or automatic URL opening.

Validation uses the canonical financial model and C.1 read-only relationship checker without publishing a foreign file's result as the current workspace's storage health. It checks supported collections/types/versions, identifiers, duplicate operations, currencies/numbers/dates, financial numeric values, payment/credit reversals, balances, linked credit notes, quote conversion, reminder arithmetic/snapshots and recurring occurrence links. Unknown financial event fields/types and mandatory future capabilities are rejected. This is logical/structural validation, not a legal audit, bank confirmation, independent asset-codec certification or proof that no business record was ever omitted before export.

## Implementation locations

`backup.js` is the public API. `backup-crypto.js` owns the container, `backup-validation.js` owns read-only checks/remapping, `backup-file.js` owns user-requested file preparation, and `backup-worker.js`/`backup-jobs.js` move heavy crypto/JSON work to a same-origin module worker where available. Worker transport is local memory, not a server upload. Unsupported worker environments use the same local functions, without a remote fallback.
