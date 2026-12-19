/** Enumerate evidence, never infer semantic approval. No runtime catalog mutation. */
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {fileURLToPath,pathToFileURL} from 'node:url';
import * as i18n from '../InvoicePico/src/i18n.js';
import {placeholders} from '../CompanyToolsCore/src/v1/i18n.js';
const ROOT=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const hash=value=>crypto.createHash('sha256').update(JSON.stringify(value)).digest('hex');
const IDENTIFIERS=new Set(['InvoicePico','EggHeadStudio','Company Tools','IBAN','BIC','BIC / SWIFT','VAT','PDF','OCR','A4','EUR','ISO RF','Bankgirot']);
export function qualityFindings(key,value,locale,english){
 const findings=[];
 if(typeof value!=='string'||!value.trim())return ['missing-or-empty'];
 if(JSON.stringify(placeholders(key))!==JSON.stringify(placeholders(value)))findings.push('placeholder-mismatch');
 if(/\uFFFD|\p{L}\?\p{L}|\?{2,}/u.test(value))findings.push('suspicious-encoding');
 if(/[\u0000-\u0008\u000b\u000c\u000e-\u001f\u007f]/u.test(value))findings.push('unexpected-control-character');
 if(/[\u200b\u200c\u200d\ufeff]/u.test(value))findings.push('invisible-format-character-review');
 if(value!==value.trim()||/ {2,}/u.test(value))findings.push('whitespace-review');
 if(locale!=='en'&&value===english&&!IDENTIFIERS.has(key))findings.push('copied-english-review');
 if(locale==='fi'&&/^(?:[A-Z](?:Vie |salattu |riippumaton)|Iovat|OEkaunis|A teknisten)/u.test(value))findings.push('suspicious-leading-character');
 // Confirmed D.1.3.2 defects only. Detection flags a review; it never edits text
 // or considers a successful technical check a linguistic approval.
 if(locale==='et'&&/^(?:A\. |I on |One ilus)/u.test(value))findings.push('suspicious-leading-character');
 if(locale==='sv'&&/^(?:A endast |I har |Record |Nr\. |Local demo )/u.test(value))findings.push('suspicious-leading-character');
 return findings;
}
export function statusFindings(values,locale){
 const keys=['Draft','Sent','Cancelled','Paid','Overdue','Partially paid','Settled by credit','Settled by payment and credit','Partially credited','Partially covered'];
 const expected={en:{Draft:'Draft',Sent:'Sent',Cancelled:'Cancelled',Paid:'Paid',Overdue:'Overdue'},fi:{Draft:'Luonnos',Sent:'Lähetetty',Cancelled:'Peruutettu',Paid:'Maksettu',Overdue:'Myöhässä'},et:{Draft:'Mustand',Sent:'Saadetud',Cancelled:'Tühistatud',Paid:'Makstud',Overdue:'Üle tähtaja'},sv:{Draft:'Utkast',Sent:'Skickad',Cancelled:'Makulerad',Paid:'Betald',Overdue:'Förfallen'}}[locale]||{};
 const findings=[];
 for(const [key,value] of Object.entries(expected))if(values[key]!==value)findings.push({key,type:'known-status-inconsistency',expected:value,actual:values[key]});
 for(const [index,key] of keys.entries())for(const other of keys.slice(index+1))if(values[key]&&values[key]===values[other])findings.push({key,other,type:'duplicate-distinct-status'});
 return findings;
}
export function reviewRevision({key,value,contexts,category}){return hash({key,value,contexts,category,placeholders:placeholders(key)})}
export function reconcileReview(entry,prior){
 const revision=reviewRevision(entry);
 const matches=prior?.revision===revision&&prior?.reviewer?.kind==='AI_ASSISTED_CONTEXTUAL_REVIEW'&&prior.status!=='PENDING';
 return {...entry,revision,status:matches?prior.status:'PENDING',previousReviewChanged:!!prior&&!matches,...(matches?{reviewer:prior.reviewer,reason:prior.reason,confidence:prior.confidence,linguisticDecision:prior.linguisticDecision,specialistReviewRequired:prior.specialistReviewRequired,specialistReason:prior.specialistReason,terminologyReferences:prior.terminologyReferences,oldTranslation:prior.oldTranslation,newTranslation:entry.value,decision:{revision:prior.revision,status:prior.status,reviewer:prior.reviewer}}: {})};
}
export async function inventory(locales=['en','fi']){
 const directory=path.join(ROOT,'InvoicePico/src'),files=fs.readdirSync(directory).filter(name=>/^i18n.*\.js$/u.test(name));
 const catalogs=await Promise.all(files.filter(name=>name!=='i18n.js').map(async name=>({name,exports:await import(pathToFileURL(path.join(directory,name))),source:fs.readFileSync(path.join(directory,name),'utf8')})));
 const runtime=['app.js','pdf.js','model.js','legal.js','backup-ui.js','storage-health.js'].map(name=>({name,lines:fs.readFileSync(path.join(directory,name),'utf8').split(/\r?\n/u)}));
 const pdfSource=runtime.find(file=>file.name==='pdf.js').lines.join('\n');
 const literals=key=>[JSON.stringify(key),"'"+key.replace(/\\/gu,'\\\\').replace(/'/gu,"\\'")+"'",'>'+key+'<'];
 const pdfKeys=new Set(['Invoice','Quote','Credit note','Receipt','Payroll statement',...i18n.TRANSLATION_SOURCE_KEYS.filter(key=>literals(key).some(needle=>pdfSource.includes(needle)))]);
 const keys=i18n.TRANSLATION_SOURCE_KEYS;
 const entries=[];
 for(const [index,key] of keys.entries()){
  const locations=[];
  for(const file of runtime)for(const [line,source] of file.lines.entries()){
   const offset=source.indexOf(key);if(literals(key).some(needle=>source.includes(needle))&&locations.filter(item=>item.file===file.name).length<2)locations.push({file:file.name,line:line+1,excerpt:source.slice(Math.max(0,offset-65),offset+key.length+65)});
  }
  for(const locale of locales){
   if(!i18n.LANGUAGES.some(language=>language.code===locale))throw Error('Unknown locale '+locale);
   const value=i18n.hasTranslation(key,locale)?i18n.t(key,locale):null;
   const owners=catalogs.filter(file=>Object.values(file.exports).some(object=>object&&typeof object==='object'&&Object.hasOwn(object[locale]||{},key))).map(file=>file.name);
   const category=pdfKeys.has(key)?'document-label':/legal|regulat|statutory|compliance|authority|certif|withdraw|contract|liability/iu.test(key)?'legally-significant-interface':/failed|invalid|cannot|could not|required|must |enter |unavailable|exceeds/iu.test(key)?'validation-or-feedback':/^(save|open|create|add|edit|delete|remove|cancel|close|back|download|export|import|restore|verify|record|reverse|generate|select|choose|switch|print|scan)\b/iu.test(key)?'action':/navigation|aria|close dialog|zoom|previous page|next page/iu.test(key)?'accessibility-or-navigation':'interface-copy';
   const contexts={locations,catalogModules:owners.length?owners:['i18n.js (base or final override)'],documentLabel:pdfKeys.has(key),ownership:'Application-owned translation; user field values and canonical legal contract bodies remain excluded'};
   entries.push({id:String(index+1).padStart(4,'0')+':'+locale,key,locale,value,category,contexts,placeholders:placeholders(key),terminologyReferences:[],findings:qualityFindings(key,value,locale,i18n.t(key,'en')),revision:reviewRevision({key,value,contexts,category}),status:'PENDING',proposedReplacement:null,reason:null,confidence:null,specialistReviewRequired:null,reviewer:null});
  }
 }
 return {schemaVersion:1,sourceKeys:keys.length,locales,keysPerLocale:i18n.TRANSLATION_KEY_COUNTS,statusFindings:Object.fromEntries(locales.map(locale=>[locale,statusFindings(Object.fromEntries(keys.map(key=>[key,i18n.t(key,locale)])),locale)])),generatedBy:'Enumeration only; PENDING is not semantic approval',entries};
}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url)){
 const arg=name=>process.argv.find(value=>value.startsWith('--'+name+'='))?.split('=').slice(1).join('=');
 const locales=(arg('locales')||'en,fi').split(','),destination=path.resolve(ROOT,arg('out')||'InvoicePico/docs/evidence/d1_3_1/inventory.json');
 const result=await inventory(locales),checkpoint=arg('checkpoint');
 if(checkpoint){const prior=JSON.parse(fs.readFileSync(path.resolve(ROOT,checkpoint),'utf8'));const old=new Map(prior.entries.map(entry=>[entry.key+'\0'+entry.locale,entry]));result.entries=result.entries.map(entry=>reconcileReview(entry,old.get(entry.key+'\0'+entry.locale)));result.newKeys=result.entries.filter(entry=>!old.has(entry.key+'\0'+entry.locale)).map(entry=>entry.id);result.changedReviews=result.entries.filter(entry=>entry.previousReviewChanged).map(entry=>entry.id)}
 fs.mkdirSync(path.dirname(destination),{recursive:true});fs.writeFileSync(destination,JSON.stringify(result,null,2)+'\n');
 console.log(JSON.stringify({output:path.relative(ROOT,destination),keys:result.sourceKeys,locales,records:result.entries.length,pending:result.entries.filter(entry=>entry.status==='PENDING').length}));
}
