# InvoicePico local storage reliability model — C.1

This document records the C.1 design checkpoint. Its deferred C.2 paragraphs are historical: C.2/C.3 are implemented. Current integrated results and remaining limits are in [C.4](RELEASE_CLOSURE_C_4_REPORT.md) and [C-phase acceptance](RELEASE_CLOSURE_C_FINAL_ACCEPTANCE.md); the detailed format is in [the backup specification](ENCRYPTED_BACKUP_FORMAT_SPEC.md). Database identity/schema remain unchanged.

InvoicePico stores business records in the current browser profile. C.1 adds visibility and write protection to the existing storage adapter. It does not provide external backup, remote synchronization or a certified accounting audit.

## Data locations and baseline risks

| Location | Contents |
|---|---|
| IndexedDB `invoicepico-local-v1`, version 1, `workspaces` store | Whole workspace records: organization/settings, customers, catalog, documents and issued snapshots, reference sequences, payment events, credit allocations, reminder snapshots and recurring templates/history |
| localStorage | Active workspace ID, interface-language preference and existing non-document preferences; no backup password or encryption key |
| Cache API/service worker | Static application modules, bundled dependencies/fonts and shell resources; workspace business records are not added to the shell cache |
| Memory and editable DOM | Active workspace, unsaved editor values, customer/catalog/settings/template forms, pending operation identifiers, selected camera/OCR material, signature/preview state and storage-health metadata |
| User-selected/downloaded encrypted file | Existing `.ipbackup` export; the browser cannot prove that a downloaded file was kept on another device or drive |

Before C.1, the adapter already resolved many writes on `transaction.complete`. Payment, credit, reminder, recurring and quote conversion operations used single-workspace read/write transactions and operation-specific idempotency/revision rules. However, generic workspace saves merged selected histories and replaced most other collections without a general stale-revision check. Autosave cleared its pending flag before commit; `flushSave()` swallowed failures. The editor could display a success label independently of transaction completion. Form navigation and connection-error recovery were incomplete.

Document edits remain debounced autosaves. Client/catalog forms, workspace settings and recurring templates require their existing explicit submission. Payments, reversals, credits, reminders and recurring invoice generation retain explicit user review/confirmation and existing operation identities. A native leave-page dialog is used only when there are unsaved forms, pending writes or failed saves. Theme and logo updates preserve the current Settings DOM and its other unsaved values. Escape without an open modal does not clear form-dirty state; confirmed OCR application clears that state after the write commits.

## Central metadata and health checks

`src/storage-health.js` holds a session-only structured snapshot and emits updates to subscribers. It records capability, readability/writability, persistence result, approximate quota/usage, pending writes, last committed write, last failed write, connection state and read-only integrity results. Error metadata is limited to category/code/time, without customer names, amounts, banking details or arbitrary exception messages.

`inspectStorage()` runs on Settings entry or explicit request. It reads stored workspace records and can use a small random-key probe in the existing store. The probe inserts and removes its own record in one transaction; a successful commit leaves no probe record. It does not modify any existing workspace. The probe is excluded from the business save indicator and last completed business-write time. Full integrity inspection occurs only on user request. There is no continuous scan or polling.

Health levels distinguish unchecked, currently healthy, attention, failed and unavailable. A healthy check means only that the implemented checks completed. Persistent permission and quota estimates cannot guarantee continued retention or future writable space.

## Persistence and estimates

Capability detection checks `navigator.storage`, `persisted()`, `persist()` and `estimate()` independently. Persistence is requested only by a user-triggered action. Granted, not granted/denied, unsupported and unknown/error states remain distinct; no request is repeated automatically at startup or after denial. Browser permission decisions differ between implementations.

Usage and quota are approximate origin-wide values, including other same-origin applications and Cache API resources. They are not exact database size, free physical disk space or guaranteed future capacity. Missing, negative, nonfinite, zero and inconsistent values do not produce division by zero or false precision. A reported ratio of 85% or more shows a contextual backup/storage-review warning. It does not trigger deletion or cache clearing.

Sources consulted for the implementation: [WHATWG Storage Standard](https://storage.spec.whatwg.org/) and [MDN storage quotas and eviction criteria](https://developer.mozilla.org/en-US/docs/Web/API/Storage_API/Storage_quotas_and_eviction_criteria).

## Save semantics and failure handling

Save states are unchecked, unsaved, saving, saved, failed, conflict and unavailable. A request success event is insufficient: saved state follows the transaction's completion event. The write queue remains serialized, and edits made while a write is in flight remain dirty until included in a subsequent committed snapshot. Reconciliation preserves active document object references.

Quota, abort, inactive/closed transaction, security, version and unexpected failures keep the session draft in memory/DOM where possible. Failed work is not marked saved. A visible localized notice offers retry, encrypted session export and an explicitly confirmed reload of the stored version. Retries are user initiated and finite. Critical financial retries retain the existing operation identifiers; the generic retry does not invent a payment, credit or issued document. Failed status changes restore the visible document status while preserving the database's committed state.

Native `beforeunload` protection is best effort. Page hide does not perform the only critical write; visibility changes may flush an already dirty debounce while the page is still active. Neither mechanism guarantees survival after sudden shutdown or power loss. A completed IndexedDB transaction is described as a completed browser database write, not proof of physical-disk durability or an external backup.

## Stale edits and financial relationships

Every business-workspace write adds an optional `_storageRevision` field in the existing object store. The IndexedDB schema version remains **1**. Dedicated transactional operations increment the revision in the same commit as their domain changes. The adapter compares the generic writer's revision to the authoritative stored record inside the read/write transaction.

When a baseline is available, a three-way merge keeps unchanged authoritative values, merges independent document/client/catalog IDs and unrelated top-level workspace changes, and rejects conflicting changes to the same record or section. Payment, credit, reminder and recurring histories remain authoritative from the transactional database. Reference sequences never move backward. Financially linked invoices cannot have their financial values silently changed or their source records deleted by a generic save.

Baseline snapshots are in memory and bounded to four revisions per workspace and sixteen total. If the required baseline has expired, stale writes fail closed with conflict guidance. A fresh reload/import remains possible through explicit review; there is no silent last-writer-wins fallback. BroadcastChannel contains only workspace/sender IDs and remains an advisory notification, not a correctness mechanism.

A stale workspace that was deleted in another tab cannot be recreated by saving its old revision. Import sanitation removes only this local concurrency revision when creating the existing new workspace copy. Generic saves also reject newly introduced duplicate document numbers within the same document kind; historical duplicate counts are preserved for review.

## Database lifecycle

Open failures reset the connection promise so a deliberate retry can reopen. `versionchange` closes the idle application connection and shows refresh guidance. `blocked` rejects with close/refresh-other-tabs guidance, and any late successful connection from a rejected request is closed. Unexpected closure or an invalid-state transaction resets the cached connection. Transaction error/abort/completion handlers preserve atomicity and reject failed operations. Repeated abort cleanup tolerates an already finished transaction.

The application never deletes/recreates the database, clears user workspaces or fabricates missing financial records as recovery. A genuinely newer database version requires compatible application code; C.1 does not downgrade it.

## Read-only integrity coverage

The explicit diagnostic checks workspace/document IDs, duplicate record IDs, document types/numbers/currencies, obvious invalid numeric line values, quote conversion backlinks, linked credit sources, payment and reversal references, credit allocation/reversal references, reminder sources, workspace/currency relationships, recurring template versions, occurrence uniqueness and generated-invoice backlinks. Reports contain issue codes, counts and limited record identifiers. Inspection never calls a write, delete, sanitizer or repair routine. A failed inspection replaces a previous result with unavailable status and unknown record coverage; it does not retain an old clean result as the latest outcome.

The checker yields periodically when inspecting large record collections. It is not a full accounting audit: it does not prove that a customer paid, reconcile bank data, certify tax treatment, validate every historical snapshot byte, authenticate external regulatory evidence or prove absence of all corruption. Unknown/unsupported structures require user review. Existing import validation remains separate from diagnostics.

## Backup, origin and recovery boundaries

The backup UI labels new export activity as **Last encrypted backup prepared**. Legacy `lastBackup` timestamps are not treated as independently verified preparation evidence. Preparation metadata cannot prove that a download was retained or that an external copy is recoverable. Backup passphrases are used transiently by the existing PBKDF2/AES-GCM flow; they are not stored or logged. The existing encrypted format and import workflow are retained.

Recovery guidance is to keep the current page open, retry after reviewing storage/other tabs, export an encrypted file, and deliberately review a stored version. No automatic backup restore, plaintext cache, financial repair or deletion occurs.

Storage is origin-specific. `https://eggheadstudio.github.io/CompanyTools/InvoicePico/` and a future custom Cloudflare domain have different origins. Redirects, repository changes and ordinary shell updates do not grant the new origin access to the old origin's IndexedDB. C.1 uses relative paths and does not transfer records between origins. C.2 must separately implement and verify an explicit encrypted export/import and migration workflow.

## Remaining C.2 scope

Backup format/version redesign, deeper independent backup verification, guided recovery/import review, deliberate cross-origin portability and migration, and any related recovery tooling are deferred to C.2. Cloud hosting, production authentication, entitlements, Stripe, cloud backups and cross-device synchronization are outside this model.
