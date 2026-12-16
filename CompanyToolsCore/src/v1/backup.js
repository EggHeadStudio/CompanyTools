/**
 * @typedef {Object} BackupAdapter
 * @property {string} appId Application identity, not merely an encryption algorithm.
 * @property {string} format App-owned format identifier.
 * @property {number[]} versions Supported on-disk versions.
 * @property {Function} verify Authenticates, validates complete app schema; NEVER writes storage.
 * @property {Function} encrypt Validates and encrypts according to app-owned profiles.
 *
 * No generic decrypt/import/restore implementation. The app must validate its wire
 * format and business relationships. An algorithm match grants no compatibility.
 */
export function defineBackupAdapter({appId,format,versions,verify,encrypt} = {}) {
  if (typeof appId !== 'string' || !/^[a-z][a-z0-9-]{1,63}$/.test(appId) || typeof format !== 'string' || !format || !Array.isArray(versions) || !versions.length || versions.some(v=>!Number.isSafeInteger(v)||v<1) || typeof verify !== 'function' || typeof encrypt !== 'function') throw new TypeError('Invalid backup adapter');
  const assertOwner = requested => { if (requested !== appId) throw Object.assign(new Error('Incompatible backup application'),{code:'backup-incompatible'}); };
  return Object.freeze({appId,format,versions:Object.freeze([...versions]),verifyFor(requested,...args){assertOwner(requested);return verify(...args);},encryptFor(requested,...args){assertOwner(requested);return encrypt(...args);}});
}
