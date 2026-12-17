import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFile,stat} from 'node:fs/promises';
import {calculateDocument,makeDocument,createWorkspace,demoWorkspaces,documentNumber,validateDocument,sanitizeImportedWorkspace,sanitizeSignature,sanitizeRegulatoryEvidence,COUNTRY_LAYOUTS,REGULATORY_SYSTEMS,formatMoney,PLANS,planHasCapability,DOCUMENT_FIELD_DEFAULTS,DOCUMENT_FIELD_KEYS,PAYMENT_REFERENCE_SCHEMES,SUPPORTED_PAYMENT_REFERENCE_SCHEMES,effectiveDocumentFieldVisibility,resolvePaymentProfile,sanitizePaymentReference,validateUnstructuredPaymentReference} from '../src/model.js';
import {encryptBackup,decryptBackup} from '../src/backup.js';
import {parseContactText,OCR_LANGUAGES} from '../src/ocr.js';
import {LANGUAGES,CORE_TRANSLATION_SOURCE_KEYS,TRANSLATION_SOURCE_KEYS,TRANSLATION_KEY_COUNTS,MISSING_TRANSLATION_KEYS,EMPTY_TRANSLATION_KEYS,t,hasTranslation,detectLanguage,saveInterfaceLanguage,documentLocale,plural} from '../src/i18n.js';
import {LEGAL_DOCUMENTS,LEGAL_INDEX,LEGAL_VERSION,createLocalAcknowledgement} from '../src/legal.js';
import {LEGAL_CONFIGURATION,commercialReleaseChecks,releaseReadiness} from '../src/release-readiness.js';

const sample=(kind='invoice')=>{const ws=createWorkspace('Test Ltd','entrepreneur');ws.org.name='Test Ltd';const d=makeDocument(ws,kind);d.client={name:'Acme Ltd'};d.lines=[{id:'one',description:'Service',quantity:2,price:100,taxRate:25.5,discount:0}];return {ws,d}};
test('all three demonstration tiers exist independently',()=>{const d=demoWorkspaces();assert.equal(d.length,3);assert.deepEqual(d.map(x=>x.plan),['simple','advanced','entrepreneur']);assert.equal(new Set(d.map(x=>x.id)).size,3)});
test('default sample document amount is mathematically exact',()=>{const {d}=sample();const r=calculateDocument(d);assert.equal(r.subtotal,200);assert.equal(r.tax,51);assert.equal(r.total,251)});
test('line discounts applied before tax',()=>{const {d}=sample();d.lines[0].discount=10;const r=calculateDocument(d);assert.equal(r.lineDiscount,20);assert.equal(r.tax,45.9);assert.equal(r.total,225.9)});
test('global discount distributed across differing tax rates',()=>{const {d}=sample();d.lines=[{id:'a',description:'A',quantity:1,price:100,taxRate:25,discount:0},{id:'b',description:'B',quantity:1,price:100,taxRate:0,discount:0}];d.discountType='fixed';d.discountValue=20;const t=calculateDocument(d);assert.equal(t.subtotal,200);assert.equal(t.invoiceDiscount,20);assert.equal(t.tax,22.5);assert.equal(t.total,202.5)});
test('shipping excluded from tax and included in total',()=>{const {d}=sample();d.shipping=20;const t=calculateDocument(d);assert.equal(t.tax,51);assert.equal(t.total,271)});
test('excessive discount cannot make negative document total',()=>{const {d}=sample();d.discountType='fixed';d.discountValue=999999;const t=calculateDocument(d);assert.equal(t.invoiceDiscount,200);assert.equal(t.total,0)});
test('fractional quantity and rounding handled',()=>{const {d}=sample();d.lines[0].quantity=1.5;d.lines[0].price=2.33;d.lines[0].taxRate=25.5;const t=calculateDocument(d);assert.equal(t.subtotal,3.5);assert.equal(t.tax,0.89);assert.equal(t.total,4.39)});
test('payroll deductions compute manually without implied tax rate',()=>{const {d}=sample('payslip');d.earnings=[{description:'Base',amount:4000},{description:'Bonus',amount:500}];d.deductions=[{description:'Withheld',amount:1125}];const t=calculateDocument(d);assert.equal(t.gross,4500);assert.equal(t.deductions,1125);assert.equal(t.total,3375)});
test('numbering increments within each type and current year',()=>{const ws=createWorkspace();ws.documents.push(makeDocument(ws,'invoice'));const next=makeDocument(ws,'invoice');assert.match(next.number,/INV-\d{4}-0002/);assert.match(documentNumber(ws,'quote'),/QTE-\d{4}-0001/)});
test('tax values outside range constrained',()=>{const {d}=sample();d.lines[0].taxRate=200;const r=calculateDocument(d);assert.equal(r.tax,200)});
test('validation catches missing customer and zero lines',()=>{const {ws,d}=sample();d.client={name:''};d.lines=[];const errors=validateDocument(d,ws.org);assert.ok(errors.some(e=>e.includes('customer')));assert.ok(errors.some(e=>e.includes('line')))});
test('demo tiers are distinct capability previews and contain no sale prices',()=>{assert.equal(PLANS.simple.features.includes('payslip'),false);assert.equal(PLANS.entrepreneur.features.includes('payslip'),true);for(const plan of Object.values(PLANS))assert.equal(Object.hasOwn(plan,'price'),false)});
test('branding capabilities are centrally gated by demo plan',()=>{assert.equal(planHasCapability('simple','document.customLogo'),false);assert.equal(planHasCapability('advanced','document.customLogo'),true);assert.equal(planHasCapability('advanced','workspace.branding'),false);assert.equal(planHasCapability('entrepreneur','workspace.branding'),true);assert.equal(planHasCapability('entrepreneur','document.signature'),true)});
test('signature defaults off and imports only safe normalized vector strokes',()=>{
 const ws=createWorkspace('Signature Ltd','entrepreneur'),doc=makeDocument(ws,'invoice');assert.deepEqual(doc.signature,{enabled:false,position:'dedicated',size:'medium',strokes:[]});
 const clean=sanitizeSignature({enabled:true,position:'seller',size:'large',strokes:[[{x:0,y:0},{x:1,y:1},{x:2,y:.5}],[{x:.2,y:.2}]]});
 assert.equal(clean.enabled,true);assert.equal(clean.position,'seller');assert.equal(clean.size,'large');assert.deepEqual(clean.strokes,[[{x:0,y:0},{x:1,y:1}]]);
});
test('malformed import rejected',()=>{assert.throws(()=>sanitizeImportedWorkspace({clients:[],org:{}}),/Unsupported/)});
test('import becomes a new distinct workspace',()=>{const ws=createWorkspace();const imported=sanitizeImportedWorkspace(ws);assert.notEqual(imported.id,ws.id);assert.equal(imported.plan,ws.plan)});
test('import sanitizes logo formats and branding snapshot values',()=>{const ws=createWorkspace('Brand Ltd','simple'),doc=makeDocument(ws,'invoice');doc.sellerSnapshot={...ws.org,logoData:'data:image/svg+xml;base64,PHN2Zz4='};doc.brandingSnapshot={plan:'simple',accent:'url(javascript:alert(1))',logoPlacement:'outside',logoSize:'huge',layout:'freeform',signatureStrokes:[[{x:2,y:0},{x:.5,y:.5}]]};ws.org.logoData='data:image/svg+xml;base64,PHN2Zz4=';ws.documents.push(doc);const restored=sanitizeImportedWorkspace(ws);assert.equal(restored.org.logoData,'');assert.equal(restored.documents[0].sellerSnapshot.logoData,'');assert.equal(restored.documents[0].brandingSnapshot.accent,'#7653ec');assert.equal(restored.documents[0].brandingSnapshot.logoPlacement,'left');assert.equal(restored.documents[0].brandingSnapshot.signatureStrokes.length,0)});
test('encrypted backup contains no plaintext customer/company name',async()=>{const ws=createWorkspace('Secret Customer Ltd');const s=await encryptBackup(ws,'safe-backup-passphrase');assert.ok(s.includes('AES-256-GCM'));assert.ok(!s.includes('Secret Customer Ltd'));const unwrapped=await decryptBackup(s,'safe-backup-passphrase');assert.equal(unwrapped.name,'Secret Customer Ltd');assert.notEqual(unwrapped.id,ws.id)});
test('wrong backup password rejected',async()=>{const s=await encryptBackup(createWorkspace(),'password-1234');await assert.rejects(()=>decryptBackup(s,'bad-password'),/Unable to unlock/)});
test('short backup passphrase rejected',async()=>{await assert.rejects(()=>encryptBackup(createWorkspace(),'short'),/10 characters/)});
test('corrupt backup format rejected',async()=>{await assert.rejects(()=>decryptBackup('{"format":"wrong"}','long-password'),/Unsupported/)});
test('scan extraction finds name, email and VAT number',()=>{const c=parseContactText('Acme Ltd\nBusiness Avenue 10\ncontact@acme.com\nVAT: GB123456789');assert.equal(c.name,'Acme Ltd');assert.equal(c.email,'contact@acme.com');assert.ok(c.vatId.includes('GB'))});
test('invoice scan distinguishes seller and buyer blocks when both are labeled',()=>{const text='FROM:\nSupplier Ltd\nSupplier Road 4\nsales@supplier.example\nVAT ID: DE123456789\nBILL TO:\nCustomer Oy\nBuyer Avenue 8\n00100 Helsinki\nhello@customer.example\nVAT ID: FI12345678';const buyer=parseContactText(text,'buyer'),seller=parseContactText(text,'seller');assert.equal(buyer.name,'Customer Oy');assert.equal(buyer.email,'hello@customer.example');assert.equal(buyer.city,'Helsinki');assert.equal(seller.name,'Supplier Ltd');assert.equal(seller.email,'sales@supplier.example');assert.equal(seller.partyBlocksDetected,true);const business=parseContactText('Example Oy\nY-tunnus: 1234567-8\nFinland');assert.equal(business.registrationNumber,'1234567-8');assert.equal(business.country,'Finland')});
test('local OCR language assets cover all seven requested market languages and English',()=>{assert.deepEqual(Object.keys(OCR_LANGUAGES),['en','fi','et','sv','de','fr','es','tr']);assert.equal(OCR_LANGUAGES.fi.code,'fin')});
test('scan source loads only local OCR code and has no TextDetector or remote URL dependency',async()=>{const source=await readFile(new URL('../src/ocr.js',import.meta.url),'utf8');assert.match(source,/assets\/tesseract/);assert.doesNotMatch(source,/TextDetector|https?:\/\//i)});
test('format money across global currencies',()=>{assert.match(formatMoney(10.5,'EUR'),/10[.,]50/);assert.ok(formatMoney(20,'JPY').includes('20'))});
test('encryption works for a workspace larger than typical JS spread-call limits',async()=>{
 const ws=createWorkspace('Growing business');
 ws.clients=Array.from({length:2200},(_,i)=>({id:`c${i}`,name:`Customer ${i}`,address:'Long Street 100, Helsinki Finland',email:`customer${i}@example.test`}));
 const encrypted=await encryptBackup(ws,'safe-backup-passphrase');const restored=await decryptBackup(encrypted,'safe-backup-passphrase');
 assert.equal(restored.clients.length,2200);
});
test('global discount with a zero-price final row never overtaxes other lines',()=>{
 const {d}=sample();d.lines=[{id:'a',description:'Charge',quantity:1,price:100,taxRate:25,discount:0},{id:'b',description:'Free',quantity:1,price:0,taxRate:0,discount:0}];
 d.discountType='fixed';d.discountValue=20;const t=calculateDocument(d);
 assert.equal(t.tax,20);assert.equal(t.total,100);
});
test('all supported locales have native names and core interface and document labels',()=>{
 assert.equal(LANGUAGES.length,23);
 for(const {code} of LANGUAGES)for(const key of CORE_TRANSLATION_SOURCE_KEYS){assert.ok(hasTranslation(key,code),`${code} is missing core key: ${key}`);assert.ok(t(key,code))}
});
test('all locale catalogs include the full source inventory without empty values or placeholder drift',()=>{
 assert.ok(TRANSLATION_SOURCE_KEYS.length>=CORE_TRANSLATION_SOURCE_KEYS.length);
 assert.equal(TRANSLATION_KEY_COUNTS.en,TRANSLATION_SOURCE_KEYS.length);
 const vars=value=>[...String(value).matchAll(/\{(\w+)\}/g)].map(match=>match[1]).sort().join(',');
 for(const {code} of LANGUAGES){assert.equal(TRANSLATION_KEY_COUNTS[code],TRANSLATION_SOURCE_KEYS.length,`${code} key count`);assert.deepEqual(MISSING_TRANSLATION_KEYS[code]||[],[],`${code} missing keys`);assert.deepEqual(EMPTY_TRANSLATION_KEYS[code],[],`${code} empty values`);for(const key of TRANSLATION_SOURCE_KEYS)assert.equal(vars(t(key,'en')),vars(t(key,code)),`${code} placeholder mismatch: ${key}`)}
});
test('A.4 terminology corrections remove source-language artifacts in key recovery and reference labels',()=>{
 const recovery='A practical guide to local storage, export and recovery.';
 for(const {code} of LANGUAGES.filter(({code})=>code!=='en'))assert.ok(!/^A\s/.test(t(recovery,code)),`${code} recovery guide retained the English article`);
 assert.equal(t('Customer reference','uk'),'Референс клієнта');
 assert.equal(t('Original invoice reference','uk'),'Посилання на оригінальний рахунок');
 assert.equal(t('Client reference / PO','uk'),'Референс клієнта / номер замовлення');
});
test('Estonian localization group completes all current source keys with matching placeholders',()=>{
 assert.equal(TRANSLATION_KEY_COUNTS.et,TRANSLATION_SOURCE_KEYS.length);
 assert.deepEqual(MISSING_TRANSLATION_KEYS.et,[]);
 const vars=value=>[...String(value).matchAll(/\{(\w+)\}/g)].map(match=>match[1]).sort().join(',');
 for(const key of TRANSLATION_SOURCE_KEYS){assert.ok(t(key,'et').trim(),`et empty translation: ${key}`);assert.equal(vars(t(key,'en')),vars(t(key,'et')),`et placeholder mismatch: ${key}`)}
});
test('locale plural rules select supported categories for each language',()=>{
 for(const {code,locale} of LANGUAGES){const rules=new Intl.PluralRules(locale),forms=Object.fromEntries(rules.resolvedOptions().pluralCategories.map(category=>[category,category]));for(const count of [0,1,2,5,21])assert.equal(plural(count,forms,code),rules.select(count),`${code} plural category for ${count}`)}
});
test('browser language detection handles regional tags and falls back safely',()=>{
 assert.equal(detectLanguage(['fi-FI','en-US']),'fi');assert.equal(detectLanguage(['pt-BR']),'pt-BR');assert.equal(detectLanguage(['pt-AO']),'pt-PT');assert.equal(detectLanguage(['ja-JP']),'en');assert.equal(documentLocale('uk'),'uk-UA');
});
test('manual interface preference persists separately from a document language',()=>{
 const values=new Map();const storage={getItem:key=>values.get(key)||null,setItem:(key,value)=>values.set(key,value)};
 assert.equal(saveInterfaceLanguage('fi',storage),'fi');assert.equal(storage.getItem('invoicepico_interface_language'),'fi');
 const ws=createWorkspace('Language Ltd','simple','fi'),doc=makeDocument(ws,'invoice');doc.documentLanguage='de';
 assert.equal(ws.settings.defaultDocumentLanguage,'fi');assert.equal(doc.documentLanguage,'de');assert.equal(ws.settings.interfaceLanguage,undefined);
});
test('document language stays per-document and does not change calculations or currency',()=>{
 const ws=createWorkspace('Language Ltd','simple','fi'),a=makeDocument(ws,'invoice'),b=makeDocument(ws,'payslip');a.lines=[{id:'one',description:'Service',quantity:2,price:100,taxRate:25,discount:0}];
 const total=calculateDocument(a).total;a.documentLanguage='de';b.documentLanguage='en';assert.equal(calculateDocument(a).total,total);assert.equal(a.currency,'EUR');assert.equal(b.documentLanguage,'en');assert.equal(ws.settings.defaultDocumentLanguage,'fi');
});
test('backup round trip preserves workspace document language and shared interface preference',async()=>{
 const ws=createWorkspace('Language Ltd','entrepreneur','fi'),doc=makeDocument(ws,'invoice');doc.documentLanguage='de';doc.brandingSnapshot.accent='#244da0';doc.brandingSnapshot.layout='compact';doc.signature={enabled:true,position:'below-notes',size:'large',strokes:[[{x:.1,y:.8},{x:.3,y:.4},{x:.9,y:.6}]]};ws.settings.workspaceBranding.accent='#287858';ws.documents.push(doc);
 const encoded=await encryptBackup(ws,'safe-backup-passphrase',{interfaceLanguage:'fi'}),restored=await decryptBackup(encoded,'safe-backup-passphrase');
 assert.equal(restored.settings.defaultDocumentLanguage,'fi');assert.equal(restored.documents[0].documentLanguage,'de');assert.equal(restored.documents[0].brandingSnapshot.accent,'#244da0');assert.equal(restored.documents[0].brandingSnapshot.layout,'compact');assert.deepEqual(restored.documents[0].signature,doc.signature);assert.equal(restored.settings.workspaceBranding.accent,'#287858');assert.equal(restored.__backupPreferences.interfaceLanguage,'fi');
});
test('legacy documents without language use English when imported',()=>{
 const ws=createWorkspace('Legacy Ltd');const legacy=structuredClone(ws);legacy.documents=[{id:'old',kind:'invoice',currency:'EUR',number:'INV-OLD',lines:[]}];delete legacy.settings.defaultDocumentLanguage;
 const restored=sanitizeImportedWorkspace(legacy);assert.equal(restored.settings.defaultDocumentLanguage,'en');assert.equal(restored.documents[0].documentLanguage,'en');
});
test('all eight legal drafts are directly addressable and explicitly marked as drafts',()=>{
 assert.equal(LEGAL_DOCUMENTS.length,8);assert.equal(Object.keys(LEGAL_INDEX).length,8);
 for(const slug of ['terms','privacy','data-backups','billing','consumer-rights','cookies-storage','responsible-computing','company'])assert.ok(LEGAL_INDEX[slug]);
 assert.match(LEGAL_INDEX.company.sections[0][1],/PENDING — not supplied/);
 assert.match(LEGAL_INDEX.billing.sections[0][1],/No live subscriptions/);
 assert.match(LEGAL_INDEX.privacy.sections[1][1],/IndexedDB/);
 assert.match(LEGAL_INDEX['consumer-rights'].sections[2][1],/19 June 2026/);
 assert.match(LEGAL_INDEX.terms.sections.find(([title])=>title==='Proportionate liability and mandatory rights')[1],/No such cap is agreed/);
 assert.ok(LEGAL_INDEX['data-backups'].sections.some(([title])=>title==='EggHeadStudio responsibilities'));
 assert.ok(LEGAL_INDEX['data-backups'].sections.some(([title])=>title.startsWith('Customer responsibilities')));
 assert.ok(LEGAL_VERSION.startsWith('draft-'));
});
test('commercial release validator never approves this build and identifies missing owner inputs',()=>{
 const checks=commercialReleaseChecks();
 assert.equal(releaseReadiness().overall,'BLOCKED');
 assert.ok(checks.some(x=>x.id==='seller-identity'&&x.status==='BLOCKED'));
 assert.ok(checks.some(x=>x.id==='withdrawal-cancellation'&&x.status==='BLOCKED'));
 assert.ok(checks.some(x=>x.id==='demo-mode'&&x.status==='PASS'));
 assert.ok(checks.some(x=>x.id==='nonessential-tracking'&&x.status==='N/A'));
 assert.equal(LEGAL_CONFIGURATION.legalSellerName,'');
 assert.doesNotMatch(JSON.stringify(releaseReadiness()),/legally compliant/i);
});
test('local legal test acknowledgment requires both explicit choices and is never represented as secure evidence',()=>{
 assert.throws(()=>createLocalAcknowledgement({termsAccepted:true,privacyAcknowledged:false}),/review both/i);
 const record=createLocalAcknowledgement({termsAccepted:true,privacyAcknowledged:true,tier:'advanced',interfaceLanguage:'fi',now:'2026-12-03T12:00:00.000Z'});
 assert.equal(record.recordType,'local-preview-only');assert.equal(record.tamperResistant,false);assert.equal(record.termsVersion,LEGAL_VERSION);assert.equal(record.accountIdentifier,null);assert.equal(record.checkoutSessionReference,null);assert.equal(record.documentLanguage,'en');assert.equal(record.interfaceLanguage,'fi');
});
test('static validation build has no app upload, analytics or active billing flow',async()=>{
 const [html,app,ocr,stripe,worker]=await Promise.all(['../index.html','../src/app.js','../src/ocr.js','../src/stripe.js','../sw.js'].map(path=>readFile(new URL(path,import.meta.url),'utf8')));
 assert.doesNotMatch(html,/<script[^>]+src=["']https?:/i);assert.doesNotMatch(html,/fonts\.googleapis|googletagmanager|google-analytics|facebook\.net/i);
 assert.doesNotMatch(app,/\bfetch\s*\(|XMLHttpRequest|sendBeacon/i);assert.doesNotMatch(ocr,/\bfetch\s*\(|XMLHttpRequest|sendBeacon/i);
 const {BILLING_CONFIG}=await import('../src/stripe.js');assert.equal(BILLING_CONFIG.enabled,false);assert.equal(BILLING_CONFIG.apiBase,'');assert.equal(BILLING_CONFIG.firebaseEnabled,false);assert.ok(Object.isFrozen(BILLING_CONFIG));assert.match(stripe,/COMMERCIAL_STATE/);assert.doesNotMatch(app,/startCheckout\s*\(/);
 assert.match(worker,/url\.origin\s*!==\s*self\.location\.origin/);assert.match(worker,/request\.method\s*!==\s*'GET'/);
 assert.match(worker,/release-readiness\.js/);
 assert.match(app,/function withdrawalPage\(\)/);assert.match(app,/This page does not submit a request or create a receipt/);
 assert.match(app,/\$\{h\(t\('Demo preview',interfaceLanguage\)\)\} <span>\$\{h\(t\('not for sale',interfaceLanguage\)\)\}<\/span>/);assert.doesNotMatch(app,/€\$\{PLANS\[id\]\.price/);
});
test('landing hero selects exactly one correctly based responsive WebP source',async()=>{
 const [app,css,desktop,mobile]=await Promise.all([
  readFile(new URL('../src/app.js',import.meta.url),'utf8'),readFile(new URL('../styles.css',import.meta.url),'utf8'),
  stat(new URL('../assets/bg_desktop.webp',import.meta.url)),stat(new URL('../assets/bg_mobile.webp',import.meta.url))
 ]);
 assert.match(app,/<div class="hero-visual" aria-hidden="true"><picture class="hero-picture"><source media="\(max-width: 1023px\)" srcset="\.\/assets\/bg_mobile\.webp"/);
 assert.match(app,/<img src="\.\/assets\/bg_desktop\.webp" alt=""[^>]+width="1920" height="1080"/);
 assert.match(css,/\.hero\{position:relative;isolation:isolate;display:block;width:100vw/);
 assert.match(css,/@media\(max-width:1023px\)\{\.hero\{display:flex;flex-direction:column/);
 assert.match(css,/aspect-ratio:1080\/1920/);
 assert.ok(desktop.size>1000&&mobile.size>1000);
});
test('new scan, signature and compact controls use the existing translation and capability systems',async()=>{
 const [app,pdf]=await Promise.all([readFile(new URL('../src/app.js',import.meta.url),'utf8'),readFile(new URL('../src/pdf.js',import.meta.url),'utf8')]);
 for(const {code} of LANGUAGES)for(const key of ['Scan & Autofill','Apply to this document','Signature','Enable signature for this document','Compact'])assert.ok(hasTranslation(key,code),`${code} missing feature label: ${key}`);
 assert.match(app,/data-action="apply-scan-to-document"/);assert.match(app,/reviewedScanValues\(form\)/);assert.match(app,/scanPartyConfirmed/);assert.match(app,/data-signature-field="enabled"/);
 assert.match(pdf,/layout==='compact'/);assert.match(pdf,/function drawSignature\(/);assert.match(pdf,/doc\.kind==='payslip'\|\|!planHasCapability\(doc\.brandingSnapshot\?\.plan\|\|'simple','document\.signature'\)/);
});

test('B.1 reference concepts remain separate and payment terms are initialized without appended data',()=>{
 const {ws,d}=sample('invoice');
 assert.match(d.number,/^INV-\d{4}-\d{4}$/);assert.equal(d.reference,'');assert.deepEqual(d.paymentReference,{scheme:'none',value:'',unsupportedScheme:''});
 d.reference='PO-12345678';d.paymentReference={scheme:'unstructured',value:'BANK REF 65463'};
 assert.equal(d.reference,'PO-12345678');assert.equal(d.paymentReference.value,'BANK REF 65463');assert.equal(d.terms,'Payment due within 14 days');
 d.documentLanguage='de';assert.equal(d.terms,'Payment due within 14 days','changing document language must not rewrite existing user content');
});
test('B.1 field visibility inherits creation-time defaults, allows draft overrides and freezes issued appearance',()=>{
 const ws=createWorkspace('Visibility Ltd');ws.settings.documentFieldVisibility={...DOCUMENT_FIELD_DEFAULTS,customerEmail:false,notes:false,bankBarcode:true,virtualBankBarcode:false};
 const d=makeDocument(ws,'invoice');assert.equal(effectiveDocumentFieldVisibility(d,ws).customerEmail,false);assert.equal(effectiveDocumentFieldVisibility(d,ws).sellerEmail,true);assert.equal(effectiveDocumentFieldVisibility(d,ws).bankBarcode,true);assert.equal(effectiveDocumentFieldVisibility(d,ws).virtualBankBarcode,false);
 d.fieldVisibility={customerEmail:true,customerReference:false};assert.equal(effectiveDocumentFieldVisibility(d,ws).customerEmail,true);assert.equal(effectiveDocumentFieldVisibility(d,ws).customerReference,false);
 ws.settings.documentFieldVisibility.notes=true;assert.equal(effectiveDocumentFieldVisibility(d,ws).notes,false,'workspace defaults only seed new documents');
 d.status='sent';d.visibilitySnapshot=effectiveDocumentFieldVisibility(d,ws);ws.settings.documentFieldVisibility.customerEmail=true;ws.settings.documentFieldVisibility.bankBarcode=false;d.fieldVisibility.customerEmail=false;
 assert.equal(effectiveDocumentFieldVisibility(d,ws).customerEmail,true,'issued appearance uses the frozen snapshot');assert.equal(effectiveDocumentFieldVisibility(d,ws).customerReference,false);assert.equal(effectiveDocumentFieldVisibility(d,ws).bankBarcode,true,'workspace default changes do not rewrite issued code visibility');
});
test('B.1 conservative visibility policy keeps essential party, tax and bank details outside optional toggles',()=>{
 for(const field of ['customerEmail','customerPhone','sellerEmail','sellerPhone','sellerWebsite','customerReference','paymentReference','paymentTerms','notes','additionalInfo'])assert.ok(DOCUMENT_FIELD_KEYS.includes(field));
 for(const protectedField of ['sellerName','sellerAddress','sellerCountry','sellerVatId','customerName','customerAddress','customerVatId','invoiceNumber','issueDate','bankDetails'])assert.ok(!DOCUMENT_FIELD_KEYS.includes(protectedField));
});
test('B.1 core references and visibility are available in all three plan tiers',()=>{
 for(const plan of ['simple','advanced','entrepreneur']){const ws=createWorkspace(`${plan} workspace`);ws.plan=plan;const d=makeDocument(ws,'invoice');assert.equal(d.paymentReference.scheme,'none');assert.ok(Object.hasOwn(d,'reference'));for(const field of ['customerReference','bankBarcode','virtualBankBarcode'])assert.ok(DOCUMENT_FIELD_KEYS.includes(field));assert.equal(effectiveDocumentFieldVisibility(d,ws).customerReference,true);assert.equal(effectiveDocumentFieldVisibility(d,ws).bankBarcode,false);assert.equal(effectiveDocumentFieldVisibility(d,ws).virtualBankBarcode,false)}
});
test('B.1 payment profiles derive from the account or seller country, never interface language',()=>{
 const ws=createWorkspace('Profile Ltd');ws.org.country='Finland';ws.org.iban='FI21 1234';ws.org.currency='EUR';ws.settings.paymentProfileCountry='auto';
 assert.equal(resolvePaymentProfile(ws),'FI');ws.org.iban='DE89 3704';assert.equal(resolvePaymentProfile(ws),'DE');
 const doc=makeDocument(ws,'invoice');doc.paymentProfileCountry='NL';assert.equal(resolvePaymentProfile(ws,doc),'NL');
 ws.settings.paymentProfileCountry='SE';doc.paymentProfileCountry='workspace';assert.equal(resolvePaymentProfile(ws,doc),'SE');
 assert.equal(ws.org.iban,'DE89 3704');assert.equal(ws.org.currency,'EUR');assert.deepEqual(SUPPORTED_PAYMENT_REFERENCE_SCHEMES,['none','unstructured','fiDomestic','eeDomestic','iso11649','seOcr']);
});
test('B.1 reference validation stays explicitly unstructured and preserves unsupported schemes safely',()=>{
 assert.equal(validateUnstructuredPaymentReference('INV REF 123'), 'valid');assert.equal(validateUnstructuredPaymentReference('x'.repeat(141)),'too-long');assert.equal(validateUnstructuredPaymentReference('bad\nref'),'control-character');
 const safe=sanitizePaymentReference({scheme:'rf-standard-not-enabled',value:'RF value 65463'});assert.equal(safe.scheme,'none');assert.equal(safe.unsupportedScheme,'rf-standard-not-enabled');assert.equal(safe.value,'RF value 65463');
 assert.equal(PAYMENT_REFERENCE_SCHEMES.fiDomestic.implemented,true);assert.equal(PAYMENT_REFERENCE_SCHEMES.eeDomestic.implemented,true);assert.equal(PAYMENT_REFERENCE_SCHEMES.iso11649.implemented,true);assert.equal(PAYMENT_REFERENCE_SCHEMES.seOcr.implemented,true);
});
test('B.1 visibility, payment references and profile survive encrypted backup restore',async()=>{
 const {ws,d}=sample('invoice');d.reference='PO-2026-7';d.paymentReference={scheme:'unstructured',value:'ACCT MATCH 65463'};d.paymentProfileCountry='DE';d.visibilityDefaultsSnapshot={...DOCUMENT_FIELD_DEFAULTS,customerEmail:false,bankBarcode:true};d.fieldVisibility={notes:false,virtualBankBarcode:true};d.visibilitySnapshot=null;d.additionalInfo='Keep this extra note';ws.settings.documentFieldVisibility={...DOCUMENT_FIELD_DEFAULTS,sellerPhone:false,bankBarcode:true,virtualBankBarcode:false};ws.settings.paymentProfileCountry='FI';ws.documents.push(d);
 const restored=await decryptBackup(await encryptBackup(ws,'safe-backup-passphrase'),'safe-backup-passphrase'),copy=restored.documents.find(x=>x.id===d.id);
 assert.equal(copy.reference,'PO-2026-7');assert.deepEqual(copy.paymentReference,{scheme:'unstructured',value:'ACCT MATCH 65463',unsupportedScheme:''});assert.equal(copy.paymentProfileCountry,'DE');assert.equal(copy.visibilityDefaultsSnapshot.customerEmail,false);assert.equal(copy.visibilityDefaultsSnapshot.bankBarcode,true);assert.equal(copy.fieldVisibility.notes,false);assert.equal(copy.fieldVisibility.virtualBankBarcode,true);assert.equal(copy.additionalInfo,'Keep this extra note');assert.equal(restored.settings.documentFieldVisibility.sellerPhone,false);assert.equal(restored.settings.documentFieldVisibility.bankBarcode,true);assert.equal(restored.settings.documentFieldVisibility.virtualBankBarcode,false);assert.equal(restored.settings.paymentProfileCountry,'FI');assert.equal(calculateDocument(copy).total,calculateDocument(d).total);
});

test('B.3.3.2 country layouts and unverified regulatory evidence are additive, local, and backup-safe',async()=>{
 assert.deepEqual(Object.keys(COUNTRY_LAYOUTS),['standard','fi','ee','de','nl','se']);
 assert.deepEqual(Object.keys(REGULATORY_SYSTEMS),['MX','AR','CO','BR','CL','PT','IN','SA']);
 const ws=createWorkspace('Country layout Ltd','simple','fi');ws.settings.taxJurisdiction='DE';ws.settings.documentBranding.countryLayout='de';ws.settings.documentFieldVisibility.regulatoryIdentifier=false;
 const doc=makeDocument(ws,'invoice');doc.brandingSnapshot.countryLayout='fi';doc.documentLanguage='de';doc.taxJurisdiction='FI';doc.regulatoryEvidence=sanitizeRegulatoryEvidence({jurisdiction:'FI',fiscalDocumentType:'Invoice',authoritySystemId:'Example authority',authorizationId:'AUTH-204',series:'A-1',issuedAt:'2026-12-11T09:30',payloadReference:'local:test-reference',verificationUrl:'https://example.test/verify?id=1',authorityPayload:'original-authority-data',source:'manual',verificationStatus:'verified',validationEvidence:'checksum passed',validatedAt:'2026-12-11T09:30:00Z',notes:'For review only'});doc.fieldVisibility={regulatoryIdentifier:false};
 assert.equal(doc.brandingSnapshot.countryLayout,'fi');assert.equal(doc.documentLanguage,'de');assert.equal(doc.taxJurisdiction,'FI');assert.equal(doc.regulatoryEvidence.verificationStatus,'unverified');assert.equal(effectiveDocumentFieldVisibility(doc,ws).regulatoryIdentifier,false);assert.equal(doc.regulatoryEvidence.authorizationId,'AUTH-204');
 doc.status='sent';doc.visibilitySnapshot=effectiveDocumentFieldVisibility(doc,ws);doc.regulatoryEvidenceSnapshot=structuredClone(doc.regulatoryEvidence);ws.documents=[doc];
 const backup=await encryptBackup(ws,'country-layout-passphrase'),restored=await decryptBackup(backup,'country-layout-passphrase'),copy=restored.documents[0];
 assert.equal(restored.settings.taxJurisdiction,'DE');assert.equal(restored.settings.documentBranding.countryLayout,'de');assert.equal(copy.brandingSnapshot.countryLayout,'fi');assert.equal(copy.documentLanguage,'de');assert.equal(copy.taxJurisdiction,'FI');assert.equal(copy.regulatoryEvidenceSnapshot.authorizationId,'AUTH-204');assert.equal(copy.regulatoryEvidenceSnapshot.verificationStatus,'unverified');assert.equal(copy.visibilitySnapshot.regulatoryIdentifier,false);
 const imported=sanitizeImportedWorkspace(restored),importedDoc=imported.documents[0];assert.equal(importedDoc.regulatoryEvidence.verificationStatus,'unverified');assert.equal(importedDoc.regulatoryEvidenceSnapshot.verificationStatus,'unverified');assert.equal(importedDoc.brandingSnapshot.countryLayout,'fi');
});

test('B.3.3.2 regulatory text sanitizer rejects active content and non-HTTPS verification URLs',()=>{
 const evidence=sanitizeRegulatoryEvidence({jurisdiction:'MX',authorizationId:'<img src=x onerror=alert(1)> CFDI',verificationUrl:'javascript:alert(1)',authorityPayload:'<script>alert(1)</script>payload',source:'integration',verificationStatus:'verified',validatedAt:'2026-12-11T11:00:00Z'});
 assert.equal(evidence.jurisdiction,'MX');assert.doesNotMatch(evidence.authorizationId,/[<>]/u);assert.equal(evidence.verificationUrl,'');assert.doesNotMatch(evidence.authorityPayload,/[<>]/u);assert.equal(evidence.source,'integration');assert.equal(evidence.verificationStatus,'unverified');assert.equal(evidence.validatedAt,'');
});

test('B.3.3.2 new settings, regulatory evidence, and first-page payment labels are translated across all locales',()=>{
 const keys=['Country document layout','Finnish payment layout','Estonian business layout','German business layout','Dutch business layout','Swedish Bankgiro layout','Seller tax jurisdiction','Regulatory Information & Verification','Status: unverified','Manual entry is never marked verified. No official authority approval is inferred from identifiers, codes, URLs, or checksums.','Payment codes appear on the first invoice page.','EPC QR is ready. It will appear on the first invoice page.'];
 for(const {code} of LANGUAGES)for(const key of keys)assert.ok(hasTranslation(key,code),`${code} is missing ${key}`);
});
test('B.1 new document controls are translated in all 23 supported locales',()=>{
 const keys=['Payment reference','Payment reference scheme','No payment reference','Unstructured / free-text','Payment profile','Use workspace profile','Use payment-account country or seller country','Fields shown in document','Show {field} in document','Additional information','Customer reference / purchase order','Saved contact reference','Reference must be 140 characters or fewer.','Reference cannot contain control characters.','This reference is unstructured and is not validated against a national scheme.','This saved reference scheme is unavailable; the entered value has been preserved.','Visibility defaults affect new documents. Drafts keep their overrides, and issued documents keep their saved appearance.','Visibility is locked because this document has been issued.'];
 for(const {code} of LANGUAGES)for(const key of keys)assert.ok(hasTranslation(key,code),`${code} missing B.1 label: ${key}`);
});
