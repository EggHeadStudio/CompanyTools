/**
 * @typedef {Object} StorageInspectionAdapter
 * @property {()=>Promise<unknown>} read App-owned authoritative read.
 * @property {()=>Promise<void>} [probe] Optional app-owned, reversible transaction probe.
 * Core does not implement these callbacks, choose a database or decide that a write committed.
 */
/** Capability checks only. Importing this module never opens or changes a database. */
export function storageCapabilities(environment = globalThis) {
  let indexedDB = false, manager;
  try { indexedDB = !!environment.indexedDB; } catch { /* Denied capability. */ }
  try { manager = environment.navigator?.storage; } catch { /* Denied capability. */ }
  const method = name => { try { return typeof manager?.[name] === 'function'; } catch { return false; } };
  return {indexedDB,storageApi:!!manager,canEstimate:method('estimate'),canCheckPersistence:method('persisted'),canRequestPersistence:method('persist')};
}
export function normalizeStorageEstimate(value) {
  const number = v => typeof v === 'number' && Number.isFinite(v) && v >= 0 ? v : null;
  const usage = number(value?.usage), quota = number(value?.quota);
  return {usage,quota,percentage:usage !== null && quota > 0 ? Math.min(100,Math.round(usage/quota*100)) : null};
}
/** Only explicit caller action should request permission; this function never runs on import. */
export async function persistenceStatus(environment = globalThis, request = false) {
  let manager; try { manager = environment.navigator?.storage; } catch { return 'unknown'; }
  const method = request ? 'persist' : 'persisted';
  try { if (typeof manager?.[method] !== 'function') return 'unsupported'; return await manager[method]() ? 'granted' : request ? 'denied' : 'not-granted'; } catch { return 'unknown'; }
}
/** Explicit categories, never arbitrary exception text/codes containing business data. */
export function classifyStorageError(error) {
  if (error?.code === 'storage-conflict') return 'conflict';
  if (error?.name === 'QuotaExceededError') return 'quota';
  if (['SecurityError','InvalidStateError','VersionError','NotSupportedError'].includes(error?.name)) return 'unavailable';
  return error?.name === 'AbortError' ? 'cancelled' : 'failed';
}
