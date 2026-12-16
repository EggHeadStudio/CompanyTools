/* Public backup API; local Web Crypto only. */
import {defineBackupAdapter} from '../../CompanyToolsCore/src/v1/backup.js';
import {INVOICEPICO_CONFIG} from './app-config.js';
import {encryptBackup,verifyBackup} from './backup-crypto.js';
export const INVOICEPICO_BACKUP_ADAPTER=defineBackupAdapter({appId:INVOICEPICO_CONFIG.id,...INVOICEPICO_CONFIG.backup,encrypt:encryptBackup,verify:verifyBackup});
export {encryptBackup,decryptBackup,verifyBackup,BACKUP_LIMITS} from './backup-crypto.js';
export {downloadBlob,saveToChosenFile,backupFileName} from './backup-file.js';
