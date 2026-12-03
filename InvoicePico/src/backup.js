/* Encrypted, manual multi-device transfer. Never transmits workspace data to a server. */
import {sanitizeImportedWorkspace,safeFilePart,isSupportedLanguage} from './model.js';
const encoder=new TextEncoder(),decoder=new TextDecoder();
const b64=bytes=>{const data=new Uint8Array(bytes);let result='';for(let i=0;i<data.length;i+=8192)result+=String.fromCharCode(...data.subarray(i,i+8192));return btoa(result)};
const unb64=text=>Uint8Array.from(atob(text),c=>c.charCodeAt(0));
const ITERATIONS=240000;
async function deriveKey(passphrase,salt){
 const base=await crypto.subtle.importKey('raw',encoder.encode(passphrase),'PBKDF2',false,['deriveKey']);
 return crypto.subtle.deriveKey({name:'PBKDF2',salt,iterations:ITERATIONS,hash:'SHA-256'},base,{name:'AES-GCM',length:256},false,['encrypt','decrypt']);
}
export async function encryptBackup(workspace,passphrase,preferences={}){
 if(typeof passphrase!=='string'||passphrase.length<10)throw new Error('Choose a backup passphrase of at least 10 characters.');
 const salt=crypto.getRandomValues(new Uint8Array(16)),iv=crypto.getRandomValues(new Uint8Array(12));
 const payload={format:'invoicepico.workspace',version:1,exportedAt:new Date().toISOString(),preferences:{interfaceLanguage:isSupportedLanguage(preferences.interfaceLanguage)?preferences.interfaceLanguage:undefined},workspace};
 const key=await deriveKey(passphrase,salt);
 const encrypted=await crypto.subtle.encrypt({name:'AES-GCM',iv},key,encoder.encode(JSON.stringify(payload)));
 return JSON.stringify({format:'invoicepico.encrypted-backup',version:1,kdf:'PBKDF2-SHA256',iterations:ITERATIONS,cipher:'AES-256-GCM',salt:b64(salt),iv:b64(iv),data:b64(encrypted)},null,2);
}
export async function decryptBackup(text,passphrase){
 if(text.length>20_000_000)throw new Error('Backup file is too large.');
 let env;try{env=JSON.parse(text)}catch{throw new Error('This is not a valid JSON backup file.')}
 if(env?.format!=='invoicepico.encrypted-backup'||env.version!==1||env.kdf!=='PBKDF2-SHA256'||env.cipher!=='AES-256-GCM'||env.iterations!==ITERATIONS)throw new Error('Unsupported InvoicePico encrypted backup.');
 try {
   const salt=unb64(env.salt),iv=unb64(env.iv); if(salt.length!==16||iv.length!==12)throw new Error('Invalid header');
   const key=await deriveKey(passphrase,salt);
   const plain=await crypto.subtle.decrypt({name:'AES-GCM',iv},key,unb64(env.data));
   const data=JSON.parse(decoder.decode(plain));if(data.format!=='invoicepico.workspace'||data.version!==1)throw new Error('Invalid workspace');
   const workspace=sanitizeImportedWorkspace(data.workspace);if(isSupportedLanguage(data.preferences?.interfaceLanguage))workspace.__backupPreferences={interfaceLanguage:data.preferences.interfaceLanguage};return workspace;
 }catch{throw new Error('Unable to unlock this backup. The password may be incorrect or the file may be damaged.')}
}
export function downloadBlob(data,filename,mime='application/octet-stream'){
 const blob=data instanceof Blob?data:new Blob([data],{type:mime}),url=URL.createObjectURL(blob);
 const a=document.createElement('a');a.href=url;a.download=filename;document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),2000);return blob;
}
export async function saveToChosenFile(data,filename){
 if(typeof window.showSaveFilePicker!=='function')return {saved:false,unsupported:true};
 try {const handle=await window.showSaveFilePicker({suggestedName:filename,types:[{description:'InvoicePico encrypted backup',accept:{'application/json':['.ipbackup']}}]});
   const stream=await handle.createWritable();await stream.write(data);await stream.close();return {saved:true,filename:handle.name};
 }catch(e){if(e.name==='AbortError')return {saved:false,cancelled:true};throw e}
}
export function backupFileName(workspace){return `${safeFilePart(workspace.name)}-${new Date().toISOString().slice(0,10)}.ipbackup`}
