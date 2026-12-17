# Backup security and compatibility — C.2

The C.2 cryptographic profiles and validation boundaries below remain in force. C.3/C.4 integration is now implemented; statements about unstarted phases and shell v0.9.34 describe that earlier checkpoint. Current shell v0.9.36, unchanged Core 1.0.0 and integrated evidence are documented in [C.4](RELEASE_CLOSURE_C_4_REPORT.md) and [development status](DEVELOPMENT_STATUS.md). No wire-format change was made.

## Confirmed baseline findings

The previous `backup.js` encrypted one entire workspace plus optional shared interface language in an explicit v1 JSON container. Business records, organization/settings, documents/snapshots, clients, catalog, payment/credit histories, reminders and recurring-template fields were present because the complete workspace object was included. Camera images, shell caches, connection state and unsubmitted DOM forms were not included.

The v1 implementation used PBKDF2-SHA-256 240,000 iterations, secure random 16-byte salt/12-byte IV and AES-256-GCM. A wrong password or modified ciphertext failed authentication; its user message already allowed both password and damage explanations. Header fields were profile-checked but not included as AAD. There was a 20,000,000-character input guard, without a complete resource/shape policy or authenticated record manifest.

The decrypt path invoked the existing general sanitizer. Source inspection confirmed filtering/normalization of unsupported documents, malformed payments/credits/reminders/occurrences and some unsupported/missing fields. Import remapped workspace ownership, created a new workspace and used the existing transaction completion path; it did not replace an existing workspace. However, the UI did not offer file-only verification or a separate review/confirmation. Export used the active in-memory workspace and could race saves or omit unsubmitted forms. These are observed implementation properties, not claims that a known user's files were damaged.

## C.2 controls

- New v2 export profile uses authenticated header semantics and a manifest inside encrypted content. V1 decryption remains available with its original KDF parameters.
- New-file verification performs no database access or business-data writes. C.1 relationship inspection is reused without replacing the current workspace's health result with a selected file's result.
- Validation rejects malformed/unsupported financial records and mandatory future features. It does not filter records until counts appear valid. Ordinary Unicode notes and current issued snapshots are retained.
- Normal export waits for committed saves, blocks unresolved forms/conflicts, reads an authoritative snapshot, validates and encrypts locally. A separately labelled session-recovery path keeps its weaker provenance explicit.
- Explicit restore validates before starting the transaction, uses `add` with a fresh isolated workspace ID, and checks destination collisions and persistent restore-operation/file metadata in that same transaction. No in-place replacement/merging is offered.
- Operation IDs make the same operation idempotent. File fingerprints block unintended repeat imports; another copy requires a separate explicit confirmation. Abort/quota failures leave no partial workspace. After an uncertain completion, actual stored operation metadata is checked before a retry can add anything.
- AbortSignal cancellation is checked before opening the write transaction and can abort an active transaction. Committed work is not represented as reversible cancellation.
- Post-commit read and supported validation precede activation of the new workspace. Verified imports carry a validation marker so the older startup sanitizer does not silently rewrite their histories on reload. Future migrations must explicitly review this path rather than bypassing financial validation.
- Remapping changes the workspace container and explicit `workspaceId` ownership only. Stable document/event IDs, financial values, reference strings, reminder history and occurrence links are retained. Missing known optional UI defaults can be supplied without fabricating historical financial events.

## Compatibility policy

| Input | Behavior |
|---|---|
| Supported current v2 | Authenticate header/content, validate manifest and records, review, add new workspace |
| Supported historical v1 | Original crypto profile, deep record validation, derived review summary and explicit legacy warning; known optional defaults adapted |
| Invalid/missing mandatory financial links | Reject restoration; retain file/current workspace |
| Unknown record types, financial event fields, schema or required capability | Reject as unsupported; no downgrade or silent omission |
| Wrong password or authentication damage | Combined decrypt-failure message; no internal cryptographic exception details |
| Too large/deep or unsafe embedded content | Reject before business writes |
| Same in-progress operation retried | Return the already committed workspace when present |
| Same file requested again | Require explicit another-copy confirmation |
| Existing destination ID appears in another tab | Conflict; preserve that workspace |

The frozen v1 fixture in `tests/fixtures/c2-legacy-v1.ipbackup` is independently constructed synthetic test data with an explicitly published test-only passphrase. Fixed fixture bytes are not a production salt/IV policy. Production always draws fresh random values.

## Secrets and local data

No backup, plaintext workspace, password, key or financial event is uploaded. All new code uses the browser's existing local APIs; there are no new runtime packages or remote crypto services. The same-origin worker is terminated after use or cancellation. Password fields are cleared after successful operations, retained only for correction after an error, and never written to localStorage/IndexedDB, URLs, telemetry or shell caches.

Decrypted review data is released when cancelled, superseded or left. Temporary plaintext byte buffers are cleared where practical. JavaScript strings, structured clones and garbage collection prevent a guarantee of zeroization. Local IndexedDB remains the existing browser-profile database; backup encryption does not add database-at-rest encryption or defend against an already compromised device/browser extension.

## Verification limits

GCM authentication proves integrity under the passphrase-derived key, not official publisher identity or the truth of user-entered records. Manifest counts describe the selected encrypted payload, not proof that no other record ever existed. Canonical financial validation checks supported logical consistency; it is not a legal/accounting certification or evidence of bank settlement. Historical notes and declared send/payment data remain user statements.

Raster assets are restricted by type/size and signature geometry is checked. This is not an independent audit of every browser image decoder or a promise to detect every form of historical corruption. Data that cannot be safely interpreted is blocked or explicitly marked for review.

File preparation and locally observed verification/recovery checks cannot prove permanent retention on external storage. Persistent browser permission and transaction completion do not guarantee physical disk durability after power loss, site-data clearing, browser-profile deletion or device loss. Benchmarks and browser emulation are not physical iOS/Android or native-speaker acceptance.

## Deployment and future work

All modules and the worker are bundled in shell v0.9.34, using relative paths under `/CompanyTools/InvoicePico/`. Two-port testing exercises distinct origins, not a same-origin path rename. No Cloudflare deployment, production domain, Firebase, Stripe, cloud backup or synchronization was added. Canonical legal contract bodies remain unchanged.

C.3 and C.4 were not started; this request does not define their detailed implementation scope. Any later hosting/authentication/commercial-launch work, broader recovery UX or additional data-model migrations require their own scope and acceptance. No automatic Git commit or push is performed.
