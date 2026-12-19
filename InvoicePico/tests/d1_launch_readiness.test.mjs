import test from 'node:test';
import assert from 'node:assert/strict';
import {mkdtemp,writeFile,mkdir,rm,readFile,cp} from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import {spawnSync} from 'node:child_process';
import {COMMERCIAL_STATE,COMMERCIAL_GATE_NAMES,defineCommercialState,commercialStateReadiness,LEGAL_CONFIGURATION,releaseReadiness} from '../src/release-readiness.js';
import {INVOICEPICO_CONFIG} from '../src/app-config.js';
import {BILLING_CONFIG,startCheckout,openBillingPortal} from '../src/stripe.js';
import {PLANS,createWorkspace,makeDocument,calculateDocument} from '../src/model.js';
import {checkCommercialReadiness,inspectPublicTree,sensitiveContent,ROOT} from '../../scripts/commercial-readiness.mjs';
import {buildStatic} from '../../scripts/build-static.mjs';
const clone=()=>structuredClone(COMMERCIAL_STATE);
test('D.1 default is immutable DEMO with no invented identity or remote services',()=>{
 assert.equal(COMMERCIAL_STATE.releaseChannel,'DEMO');assert.equal(COMMERCIAL_STATE.commercialReleaseApproved,false);
 assert.equal(COMMERCIAL_STATE.identity.parentBrand,'EggHeadStudio');assert.equal(COMMERCIAL_STATE.identity.workingProductName,'InvoicePico');
 assert.equal(COMMERCIAL_STATE.identity.finalProductName,null);assert.equal(COMMERCIAL_STATE.identity.sellerPublicName,null);
 assert.deepEqual(COMMERCIAL_STATE.markets.salesCountries,[]);assert.ok(Object.isFrozen(COMMERCIAL_STATE.gates.marketScope));
 assert.equal(BILLING_CONFIG.enabled,false);assert.equal(BILLING_CONFIG.firebaseEnabled,false);assert.equal(BILLING_CONFIG.apiBase,'');
 for(const name of ['legalSellerName','countryOfEstablishment','registeredAddress','registrationNumber','vatId','legalContact','supportContact','privacyContact'])assert.equal(LEGAL_CONFIGURATION[name],'');
 assert.equal(releaseReadiness().overall,'BLOCKED');
});
test('D.1 strict schema rejects missing, future, unknown, mistyped and activation fields',()=>{
 for(const mutate of [s=>delete s.gates,s=>s.schemaVersion=2,s=>s.ready=true,s=>s.identity.vatId='invented',s=>s.gates.productIdentity.approved=true,s=>s.gates.unknown={status:'EXTERNALLY_REVIEWED',evidence:null},s=>s.services.billing='ACTIVE',s=>s.services.authentication='ACTIVE',s=>s.services.apiBase='https://invalid.example',s=>s.productionActivationImplemented=true,s=>s.commercialReleaseApproved='true',s=>s.markets.salesCountries=['FI','FI'],s=>s.markets.salesCountries=['unknown']]){
  const state=clone();mutate(state);assert.throws(()=>defineCommercialState(state),TypeError);assert.equal(commercialStateReadiness(state).overall,'BLOCKED');assert.equal(commercialStateReadiness(state).demoSafe,false);
 }
});
test('D.1 names, status flags, invented evidence and unreviewed markets cannot approve commerce',async()=>{
 const state=clone();state.commercialReleaseApproved=true;state.releaseChannel='PRODUCTION';state.identity.finalProductName='Synthetic candidate';state.identity.sellerPublicName='Synthetic seller';state.markets={customerTypes:'BOTH',salesCountries:['FI'],sellerCountries:['FI'],buyerCountries:['FI'],reviewedCountries:[]};
 for(const name of COMMERCIAL_GATE_NAMES)state.gates[name]={status:'EXTERNALLY_REVIEWED',evidence:'approval:synthetic-untrusted'};
 const result=await checkCommercialReadiness({state});assert.equal(result.commercialRelease,'BLOCKED');assert.equal(result.demoSafety,'FAIL');assert.ok(result.reasons.includes('unreviewed-sales-country'));assert.ok(result.reasons.includes('production-activation-not-implemented'));
 state.markets.reviewedCountries=['FI'];assert.equal((await checkCommercialReadiness({state})).commercialRelease,'BLOCKED');
 state.identity.sellerPublicName=null;assert.ok(commercialStateReadiness(state).reasons.includes('legal-seller-unconfirmed'));
});
test('D.1 browser localStorage/session flags and each demo tier are not entitlements',()=>{
 const original=globalThis.localStorage;globalThis.localStorage={getItem:()=>JSON.stringify({commercialReleaseApproved:true,paid:true,plan:'entrepreneur'}),setItem(){throw Error('must not write')}};
 try{for(const plan of Object.keys(PLANS)){const ws=createWorkspace('D1 synthetic',plan),doc=makeDocument(ws,'invoice');assert.equal(ws.plan,plan);assert.ok(calculateDocument(doc).total>=0);assert.equal(commercialStateReadiness().overall,'BLOCKED');assert.equal(BILLING_CONFIG.enabled,false);}}finally{if(original===undefined)delete globalThis.localStorage;else globalThis.localStorage=original;}
});
test('D.1 billing adapter cannot initiate checkout or portal even with a fake token/tier',async()=>{
 const original=globalThis.fetch;globalThis.fetch=()=>{throw Error('unexpected network')};
 try{await assert.rejects(startCheckout('entrepreneur','fake-browser-token'),/not connected/);await assert.rejects(openBillingPortal('fake-browser-token'),/not been configured/);assert.throws(()=>{BILLING_CONFIG.enabled=true},TypeError);}finally{globalThis.fetch=original;}
});
test('D.1 display rebranding leaves persisted application and frozen backup identities intact',async()=>{
 const before=JSON.stringify(INVOICEPICO_CONFIG);const state=clone();state.identity.workingProductName='Synthetic future display';defineCommercialState(state);
 assert.equal(JSON.stringify(INVOICEPICO_CONFIG),before);assert.equal(INVOICEPICO_CONFIG.id,'invoicepico');assert.deepEqual(INVOICEPICO_CONFIG.storage,{namespace:'invoicepico',databaseName:'invoicepico-local-v1',schemaVersion:1,storeName:'workspaces'});assert.deepEqual(INVOICEPICO_CONFIG.backup,{format:'invoicepico.encrypted-backup',versions:[1,2]});
 const crypto=await readFile(new URL('../src/backup-crypto.js',import.meta.url),'utf8');assert.match(crypto,/invoicepico\.workspace|INVOICEPICO_CONFIG/);
});
test('D.1 missing release evidence stays blocked and does not stop normal demo development',async()=>{
 const dir=await mkdtemp(path.join(os.tmpdir(),'d1-evidence-'));
 try{await mkdir(path.join(dir,'InvoicePico/docs'),{recursive:true});const artifact=path.join(dir,'public');await buildStatic(artifact);const result=await checkCommercialReadiness({root:dir,artifact});assert.equal(result.commercialRelease,'BLOCKED');assert.ok(result.prerequisites.some(x=>x.startsWith('missing-release-document:')));assert.equal(result.demoSafety,'PASS');}finally{await rm(dir,{recursive:true,force:true});}
});
test('D.1 CLI distinguishes expected commercial BLOCKED from passing demo safety and invalid input',()=>{
 for(const [args,exit] of [[['--commercial','--json'],2],[['--demo','--json'],0],[['--ready'],1]]){
  const run=spawnSync(process.execPath,[path.join(ROOT,'scripts/check-commercial-readiness.mjs'),...args],{encoding:'utf8'});assert.equal(run.status,exit,run.stdout+run.stderr);
  if(exit!==1){const data=JSON.parse(run.stdout);assert.equal(data.commercialRelease,'BLOCKED');assert.equal(data.demoSafety,'PASS');assert.ok(data.reasons.length>10);}
 }
});
test('D.1 credential detection rejects synthetic credential shapes without echoing their values',async()=>{
 const secret='sk_'+'live_'+'X'.repeat(24);assert.equal(sensitiveContent(secret),true);assert.equal(sensitiveContent('STRIPE_SECRET_KEY is a server environment variable'),false);
 const dir=await mkdtemp(path.join(os.tmpdir(),'d1-secret-'));
 try{await writeFile(path.join(dir,'index.html'),secret);const scan=await inspectPublicTree(dir);assert.ok(scan.findings.some(x=>x.code==='credential-pattern'));assert.ok(!JSON.stringify(scan).includes(secret));}finally{await rm(dir,{recursive:true,force:true});}
});
test('D.1 built public tree excludes decisions, fixtures, envs, source maps and secrets; injected files fail',async()=>{
 const dir=await mkdtemp(path.join(os.tmpdir(),'d1-artifact-'));
 try{await buildStatic(dir);const clean=await checkCommercialReadiness({artifact:dir});assert.equal(clean.demoSafety,'PASS');assert.equal(clean.commercialRelease,'BLOCKED');assert.ok(clean.scannedFiles>50);
  for(const name of ['.env','InvoicePico/docs/private-decision.json','InvoicePico/src/example.ipbackup','InvoicePico/src/debug.map']){await mkdir(path.dirname(path.join(dir,name)),{recursive:true});await writeFile(path.join(dir,name),'synthetic');}
  const bad=await checkCommercialReadiness({artifact:dir});assert.equal(bad.demoSafety,'FAIL');assert.equal(bad.safetyIssues.filter(x=>x.startsWith('non-public-file:')).length,4);
  await writeFile(path.join(dir,'InvoicePico/src/stripe.js'),'export const BILLING_CONFIG={enabled:true};');const changed=await checkCommercialReadiness({artifact:dir});assert.ok(changed.safetyIssues.includes('artifact-source-mismatch:InvoicePico/src/stripe.js'));
 }finally{await rm(dir,{recursive:true,force:true});}
});
test('D.1 removed CI demo guard and mismatched shell/config fail the executable preflight',async()=>{
 const dir=await mkdtemp(path.join(os.tmpdir(),'d1-deployment-contract-'));
 try{
  for(const name of ['scripts/commercial-readiness.mjs','scripts/check-commercial-readiness.mjs','InvoicePico/src/release-readiness.js','InvoicePico/src/stripe.js','InvoicePico/src/app-config.js','InvoicePico/src/display-branding.js','InvoicePico/index.html','InvoicePico/styles.css','InvoicePico/sw.js','InvoicePico/manifest.webmanifest','CompanyToolsCore/src/v1/config.js','CompanyToolsCore/src/v1/i18n.js','CompanyToolsCore/src/v1/ui.js','.github/workflows/deploy.yml']){
   await mkdir(path.dirname(path.join(dir,name)),{recursive:true});await cp(path.join(ROOT,name),path.join(dir,name));
  }
  await mkdir(path.join(dir,'InvoicePico/assets'));await writeFile(path.join(dir,'package.json'),'{"type":"module"}');
  await writeFile(path.join(dir,'.github/workflows/deploy.yml'),'name: synthetic workflow without guard\n');
  await writeFile(path.join(dir,'InvoicePico/sw.js'),"const CACHE = 'synthetic-old-shell';\n");
  const run=spawnSync(process.execPath,[path.join(dir,'scripts/check-commercial-readiness.mjs'),'--demo','--json'],{encoding:'utf8'});assert.equal(run.status,1,run.stderr);
  const result=JSON.parse(run.stdout);assert.equal(result.commercialRelease,'BLOCKED');assert.ok(result.safetyIssues.includes('demo-deployment-contract-missing'));assert.ok(result.safetyIssues.includes('shell-config-version-mismatch'));
 }finally{await rm(dir,{recursive:true,force:true});}
});
