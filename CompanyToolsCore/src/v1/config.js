export const CORE_VERSION = '1.0.0';
/**
 * @typedef {Object} AppConfiguration
 * @property {string} id Stable application identity; not an access-control boundary.
 * @property {string} displayName
 * @property {string} version Product release identity, separate from data schema.
 * @property {'1.x'} coreCompatibility
 * @property {string} basePath Static deployment path, including trailing slash.
 * @property {{code:string,name:string,locale:string,dir:string}[]} languages App-owned metadata.
 * @property {string} defaultLanguage
 * @property {{namespace:string,databaseName:string,schemaVersion:number,storeName:string}} storage
 * @property {{format:string,versions:number[]}} backup App-owned wire identity.
 * @property {{defaultMode:string,accent:string}} theme
 * @property {Object<string,boolean>} capabilities
 */
const plain = value => value !== null && typeof value === 'object' && Object.getPrototypeOf(value) === Object.prototype;
function invalid() { throw new TypeError('Invalid application configuration'); }
function fields(value, names) { if (!plain(value) || Object.keys(value).some(key => !names.includes(key))) invalid(); }
function text(value) { return typeof value === 'string' && value.trim().length > 0 && value.length <= 160; }
/** Validate and freeze a detached configuration. Performs no registration, storage or network work. */
export function defineAppConfig(input) {
  fields(input, ['id','displayName','version','coreCompatibility','basePath','languages','defaultLanguage','storage','backup','theme','capabilities']);
  if (!/^[a-z][a-z0-9-]{1,63}$/.test(input.id || '') || !text(input.displayName) || !/^\d+\.\d+\.\d+$/.test(input.version || '') || input.coreCompatibility !== '1.x') invalid();
  if (typeof input.basePath !== 'string' || !/^\/(?:[A-Za-z0-9_-]+\/)*$/.test(input.basePath)) invalid();
  if (!Array.isArray(input.languages) || !input.languages.length || input.languages.length > 200) invalid();
  const codes = new Set();
  for (const language of input.languages) {
    fields(language, ['code','name','locale','dir']);
    if (!text(language.code) || !text(language.name) || !text(language.locale) || !['ltr','rtl'].includes(language.dir) || codes.has(language.code)) invalid();
    try { Intl.getCanonicalLocales(language.locale); Intl.getCanonicalLocales(language.code); } catch { invalid(); }
    codes.add(language.code);
  }
  if (!codes.has(input.defaultLanguage)) invalid();
  fields(input.storage, ['namespace','databaseName','schemaVersion','storeName']);
  if (!text(input.storage.namespace) || !text(input.storage.databaseName) || !text(input.storage.storeName) || !Number.isSafeInteger(input.storage.schemaVersion) || input.storage.schemaVersion < 1) invalid();
  fields(input.backup, ['format','versions']);
  if (!text(input.backup.format) || !Array.isArray(input.backup.versions) || !input.backup.versions.length || input.backup.versions.some(v => !Number.isSafeInteger(v) || v < 1) || new Set(input.backup.versions).size !== input.backup.versions.length) invalid();
  fields(input.theme, ['defaultMode','accent']);
  if (!['light','dark','system'].includes(input.theme.defaultMode) || !/^#[\da-f]{6}$/i.test(input.theme.accent || '')) invalid();
  if (!plain(input.capabilities) || Object.entries(input.capabilities).some(([key,value]) => !/^[a-z][\w.-]*$/i.test(key) || typeof value !== 'boolean')) invalid();
  const result = structuredClone(input);
  const freeze = value => { for (const child of Object.values(value)) if (child && typeof child === 'object') freeze(child); return Object.freeze(value); };
  return freeze(result);
}
