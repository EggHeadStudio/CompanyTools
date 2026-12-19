/* Bind explicit linguistic decisions to their final static-module contexts. */
import fs from 'node:fs';
import assert from 'node:assert/strict';
import crypto from 'node:crypto';
import {inventory,reconcileReview} from '../../../../scripts/audit-localization-quality.mjs';
const dir=new URL('./',import.meta.url),read=n=>JSON.parse(fs.readFileSync(new URL(n,dir))),write=(n,v)=>fs.writeFileSync(new URL(n,dir),JSON.stringify(v,null,2)+'\n');
const review=read('translation-review.json'),current=await inventory(['et','sv']);
assert.equal(review.reviewedRecords,2350);assert.equal(current.entries.length,2350);
for(const entry of review.entries){
 const now=current.entries.find(e=>e.id===entry.id);assert.equal(now.value,entry.newTranslation,entry.id);assert.notEqual(entry.status,'PENDING');
 assert.deepEqual(now.contexts.locations,entry.contexts.locations,'Unexpected application-context change: '+entry.id);
 entry.baselineRevision??=entry.revision;entry.baselineContexts??=entry.contexts;
 Object.assign(entry,{value:now.value,currentTranslation:now.value,revision:now.revision,contexts:now.contexts,findings:now.findings});
 entry.reviewer.finalContextConfirmation='Existing application locations unchanged; explicitly reviewed corrected values are now owned by the normal static D.1.3.2 catalog merge.';
}
review.statusFindings=current.statusFindings;assert.deepEqual(current.statusFindings,{et:[],sv:[]});write('translation-review.json',review);
write('translation-changes.json',{schemaVersion:1,sourceKeys:1175,newSourceKeys:0,reviewKind:review.reviewKind,entries:review.entries.filter(e=>e.linguisticDecision==='CORRECTED').map(({id,locale,key,oldTranslation,newTranslation,reason,contexts,terminologyReferences,specialistReviewRequired,specialistReason})=>({id,locale,key,oldTranslation,newTranslation,reason,contexts,terminologyReferences,specialistReviewRequired,specialistReason}))});
for(const locale of ['et','sv'])write('review-checkpoint-'+locale+'.json',{...current,locales:[locale],entries:review.entries.filter(e=>e.locale===locale)});
const results={};
for(const locale of ['en','fi','et','sv']){
 const actual=await inventory([locale]),prior=locale==='en'||locale==='fi'?JSON.parse(fs.readFileSync(new URL('../d1_3_1/review-checkpoint-'+locale+'.json',dir))):read('review-checkpoint-'+locale+'.json');
 const old=new Map(prior.entries.map(e=>[e.key,e]));const first=actual.entries.map(e=>reconcileReview(e,old.get(e.key)));
 assert.equal(first.filter(e=>e.status==='PENDING').length,0,locale+' invalidated review');
 const second=first.map(e=>reconcileReview(e,e));assert.deepEqual(second,first,locale+' unstable second reconciliation');
 results[locale]={records:first.length,pending:0,newKeys:0,changedContexts:0,secondReconciliationStable:true};
 write('reconciled-'+locale+'.json',{...actual,entries:first});
}
const facts=read('baseline/facts.json');
for(const [name,sha] of Object.entries(facts.priorReviewHashes))assert.equal(crypto.createHash('sha256').update(fs.readFileSync(new URL('../d1_3_1/'+name,dir))).digest('hex'),sha,'Historical EN/FI evidence changed: '+name);
write('checkpoint-reconciliation.json',{result:'PASS',locales:results,historicalEnFiFilesBytePreserved:true});
console.log('PASS explicit final decisions, all four checkpoints stable twice; historical EN/FI evidence unchanged');
