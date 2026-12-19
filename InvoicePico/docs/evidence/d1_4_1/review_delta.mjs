/* Enumerate the delta only; decisions are separately recorded after direct review. */
import fs from 'node:fs';
import {inventory,reconcileReview} from '../../../../scripts/audit-localization-quality.mjs';
const HERE=new URL('./',import.meta.url),read=n=>JSON.parse(fs.readFileSync(new URL(n,HERE)));
const current=await inventory(['en','fi','et','sv']);
const prior=Object.fromEntries(['en','fi','et','sv'].map(locale=>[locale,new Map(read(`../${['en','fi'].includes(locale)?'d1_3_1':'d1_3_2'}/review-checkpoint-${locale}.json`).entries.map(e=>[e.key,e]))]));
const delta=current.entries.filter(e=>reconcileReview(e,prior[e.locale].get(e.key)).status==='PENDING');
fs.writeFileSync(new URL('localization-delta-pending.json',HERE),JSON.stringify({...current,entries:delta},null,2)+'\n');
const keys=[...new Set(delta.map(e=>e.key))];console.log('Pending context/new-key delta:',delta.length,'records;',keys.length,'keys');
for(const key of keys){const old=prior.en.get(key),now=delta.find(e=>e.key===key);console.log(JSON.stringify({key,meaningChanged:!!old&&old.value!==now.value,previousLocations:old?.contexts.locations.map(l=>[l.file,l.line]),currentLocations:now.contexts.locations.map(l=>[l.file,l.line]),catalogs:now.contexts.catalogModules}));}
fs.writeFileSync(new URL('localization-current-inventory.json',HERE),JSON.stringify(current,null,2)+'\n');
