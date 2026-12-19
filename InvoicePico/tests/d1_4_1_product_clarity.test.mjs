import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {DISPLAY_BRANDING,displayMetadata,materializeBrandMessages} from '../src/display-branding.js';
import {DISPLAY_BRAND_MESSAGES} from '../src/i18n-display-branding.js';
import {DEMO_TIER_PRESENTATION} from '../src/tier-presentation.js';
import {D1_4_1_TRANSLATIONS,PAYMENT_EXPLANATIONS} from '../src/i18n-d1-4-1.js';
import {LANGUAGES,TRANSLATION_SOURCE_KEYS,t,hasTranslation} from '../src/i18n.js';
import {PLANS,planHasCapability,makeDocument,resolvePaymentProfile,paymentReferenceSchemesForProfile} from '../src/model.js';
import {INVOICEPICO_CONFIG} from '../src/app-config.js';
import {c2Fixture,C2_PASSWORD} from './c2_fixture.mjs';
import {encryptBackup,verifyBackup} from '../src/backup.js';
import {brandedStaticDocuments} from '../../scripts/display-metadata.mjs';
const read=n=>readFileSync(new URL('../'+n,import.meta.url),'utf8');
const baseline=JSON.parse(read('docs/evidence/d1_4_1/baseline/all-locale-values.json'));
test('D141 existing 27,025 translations remain exact, four new messages complete in every locale',()=>{
 assert.equal(TRANSLATION_SOURCE_KEYS.length,1179);assert.equal(LANGUAGES.length,23);
 for(const {code} of LANGUAGES){for(const [key,value] of Object.entries(baseline[code]))assert.equal(t(key,code),value,code+': '+key);for(const key of Object.values(PAYMENT_EXPLANATIONS)){assert.ok(hasTranslation(key,code));assert.equal(t(key,code),D1_4_1_TRANSLATIONS[code][key]);if(code!=='en')assert.notEqual(t(key,code),key)}}
 assert.match(t(PAYMENT_EXPLANATIONS.references,'fi'),/pankkitapahtuman viite/);assert.match(t(PAYMENT_EXPLANATIONS.references,'et'),/pangatehingu viide/);assert.match(t(PAYMENT_EXPLANATIONS.references,'sv'),/banktransaktionens referens/);
});
test('D141 tier presentation reflects existing model instead of inventing exclusive document capabilities',()=>{
 assert.deepEqual(Object.keys(PLANS),['simple','advanced','entrepreneur']);
 for(const plan of Object.values(PLANS))for(const kind of ['invoice','quote','credit','receipt'])assert.ok(plan.features.includes(kind));
 assert.deepEqual(Object.values(PLANS).map(p=>p.features.includes('payslip')),[false,false,true]);
 for(const capability of ['document.customLogo','document.accentColor'])assert.deepEqual(Object.keys(PLANS).map(id=>planHasCapability(id,capability)),[false,true,true]);
 for(const capability of ['document.logoSizing','document.layoutPresets','document.signature','workspace.branding'])assert.deepEqual(Object.keys(PLANS).map(id=>planHasCapability(id,capability)),[false,false,true]);
 for(const key of ['Quotes and credit notes','Line and invoice discounts','Camera-assisted contact import','Payment tracking','Recurring invoices']){assert.ok(DEMO_TIER_PRESENTATION[0].includes(key));assert.ok(!DEMO_TIER_PRESENTATION[1].includes(key))}
 assert.ok(DEMO_TIER_PRESENTATION[1].includes('Custom logo and document accent color'));assert.ok(DEMO_TIER_PRESENTATION[2].includes('Payroll statements (manual)'));
 assert.deepEqual(DEMO_TIER_PRESENTATION[2].find(x=>typeof x==='object'),{label:'Invoice layout',choices:['Classic','Modern','Compact']});assert.ok(!DEMO_TIER_PRESENTATION[0].includes('Unlimited invoices and receipts'));
 for(const row of DEMO_TIER_PRESENTATION)for(const feature of row.slice(1))for(const key of typeof feature==='string'?[feature]:[feature.label,...feature.choices])for(const {code} of LANGUAGES)assert.ok(hasTranslation(key,code),key+' '+code);
});
test('D141 display branding is frozen and uses complete catalog messages with current text unchanged',()=>{
 assert.ok(Object.isFrozen(DISPLAY_BRANDING));assert.deepEqual(DISPLAY_BRANDING,{product:'InvoicePico',family:'Company Tools',studio:'EggHeadStudio'});
 const defaults=materializeBrandMessages(DISPLAY_BRAND_MESSAGES),synthetic=materializeBrandMessages(DISPLAY_BRAND_MESSAGES,{product:'ExampleProduct',family:'ExampleFamily',studio:'ExampleStudio'});
 for(const {code} of LANGUAGES){assert.equal(Object.keys(defaults[code]).length,29);for(const [key,value] of Object.entries(defaults[code])){assert.equal(value,baseline[code][key]);if(DISPLAY_BRAND_MESSAGES[code][key].includes('{product}'))assert.ok(synthetic[code][key].includes('ExampleProduct'));assert.ok(!/\{(?:product|family|studio)\}/u.test(synthetic[code][key]))}}
 assert.equal(synthetic.en['Created with InvoicePico'],'Created with ExampleProduct');assert.equal(synthetic.fi['Created with InvoicePico'],'Luotu ExampleProductlla');
});
test('D141 synthetic metadata changes only display fields and escapes HTML',()=>{
 const html=read('index.html'),manifest=JSON.parse(read('manifest.webmanifest')),synthetic=brandedStaticDocuments(html,manifest,{product:'Example & Product',family:'Example Family',studio:'Example Studio'});
 assert.match(synthetic.html,/<title>Example &amp; Product — Example Family<\/title>/u);
 assert.equal(synthetic.manifest.name,'Example & Product — Example Family');assert.equal(synthetic.manifest.short_name,'Example & Product');
 for(const [key,value] of Object.entries(manifest))if(!['name','short_name'].includes(key))assert.deepEqual(synthetic.manifest[key],value,key);
 for(const key of ['id','start_url','scope','icons'])assert.deepEqual(synthetic.manifest[key],manifest[key]);
 const current=brandedStaticDocuments(html,manifest);assert.equal(current.html,html);assert.deepEqual(current.manifest,manifest);assert.equal(displayMetadata().appTitle,'InvoicePico | Company Tools');
});
test('D141 technical identities and user-owned invoice identity are independent of display branding',async()=>{
 assert.equal(INVOICEPICO_CONFIG.id,'invoicepico');assert.equal(INVOICEPICO_CONFIG.basePath,'/CompanyTools/InvoicePico/');assert.equal(INVOICEPICO_CONFIG.storage.databaseName,'invoicepico-local-v1');assert.equal(INVOICEPICO_CONFIG.backup.format,'invoicepico.encrypted-backup');
 const workspace=c2Fixture();workspace.org.name='InvoicePico customer business';const before=structuredClone(workspace);materializeBrandMessages(DISPLAY_BRAND_MESSAGES,{product:'ExampleProduct',family:'ExampleFamily',studio:'ExampleStudio'});assert.deepEqual(workspace,before);
 const verified=await verifyBackup(await encryptBackup(workspace,C2_PASSWORD),C2_PASSWORD);assert.equal(verified.version,2);assert.deepEqual(verified.workspace.documents,workspace.documents);assert.deepEqual(verified.workspace.settings,workspace.settings);assert.deepEqual(verified.workspace.paymentLedger,workspace.paymentLedger);assert.deepEqual(verified.workspace.creditAllocations,workspace.creditAllocations);
});
test('D141 interface language cannot select bank profile; existing OCR and generic scheme guards are unchanged',()=>{
 const w=c2Fixture();w.settings.paymentProfileCountry='OTHER';const doc=makeDocument(w,'invoice');doc.currency='EUR';
 for(const language of ['fi','et','sv','en']){doc.documentLanguage=language;assert.equal(resolvePaymentProfile(w,doc),'OTHER');assert.deepEqual(paymentReferenceSchemesForProfile('OTHER',w,doc),['none','unstructured','iso11649'])}
 w.settings.paymentProfileCountry='SE';w.org.bankgiro='1234567';w.settings.swedishOcrAgreement={mode:'ocr2',fixedLengths:[]};assert.ok(!paymentReferenceSchemesForProfile('SE',w,doc).includes('seOcr'));doc.currency='SEK';assert.ok(paymentReferenceSchemesForProfile('SE',w,doc).includes('seOcr'));
});
