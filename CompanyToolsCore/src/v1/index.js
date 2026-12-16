export {CORE_VERSION,defineAppConfig} from './config.js';
export {interpolate,placeholders,matchingPlaceholders,lookupTranslation,languageMetadata,negotiateLanguage,safeLocale,formatNumber,formatCurrency,formatCalendarDate} from './i18n.js';
export {storageCapabilities,normalizeStorageEstimate,persistenceStatus,classifyStorageError} from './storage.js';
export {publicError,startOperation} from './operations.js';
export {defineBackupAdapter} from './backup.js';
export {escapeHtml} from './ui.js';
