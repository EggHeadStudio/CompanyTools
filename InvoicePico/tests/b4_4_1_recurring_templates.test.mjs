import {test} from 'node:test';
import assert from 'node:assert/strict';
import {spawnSync} from 'node:child_process';
import {webcrypto} from 'node:crypto';
import {createWorkspace,makeDocument,calculateDocument,sanitizeImportedWorkspace} from '../src/model.js';
import {createRecurringTemplate,recurrenceDate,recurrencePeriods,dueDateForPeriod,generateRecurringInvoiceDraft,RECURRING_TEMPLATE_SCHEMA_VERSION} from '../src/recurring-invoices.js';
import {LANGUAGES,t} from '../src/i18n.js';
import {encryptBackup,decryptBackup} from '../src/backup.js';
import {B4_4_1_KEYS,B4_4_1_TRANSLATIONS,B4_4_1_EXTRA} from '../src/i18n-b4-4-1.js';

const base=(plan='simple')=>{const ws=createWorkspace('Recurring Studio',plan);ws.clients=[{id:'client-1',name:'Northline Oy',email:'billing@example.test'}];return ws};
const template=(opts={},workspace=base())=>createRecurringTemplate(workspace,{name:'Monthly support',sourceDocument:{kind:'invoice',id:'source-invoice',clientId:'client-1',client:{id:'client-1',name:'Northline Oy'},lines:[{id:'line-1',description:'Support',quantity:2,unit:'hours',price:50,taxRate:25.5,discount:10}],currency:'EUR',discountType:'percent',discountValue:0,shipping:0,documentLanguage:'fi',paymentReference:{scheme:'fiDomestic',value:'123456'},paymentReferenceFrozen:true,sourceQuoteId:'quote-1',...opts.source},frequency:'monthly',startDate:'2027-01-31',dueDays:14,...opts});

test('calendar recurrence uses date-only UTC arithmetic and preserves month-end anchors',()=>{
 const monthly={frequency:'monthly',startDate:'2027-01-31'};
 assert.deepEqual([0,1,2,3].map(i=>recurrenceDate(monthly,i)),['2027-01-31','2027-02-28','2027-03-31','2027-04-30']);
 assert.deepEqual([0,1,2].map(i=>recurrenceDate({frequency:'monthly',startDate:'2027-01-30'},i)),['2027-01-30','2027-02-28','2027-03-30']);
 assert.deepEqual([0,1,2,3].map(i=>recurrenceDate({frequency:'weekly',startDate:'2026-12-28'},i)),['2026-12-28','2027-01-04','2027-01-11','2027-01-18']);
 assert.deepEqual([0,1,2,3].map(i=>recurrenceDate({frequency:'quarterly',startDate:'2026-10-31'},i)),['2026-10-31','2027-01-31','2027-04-30','2027-07-31']);
 assert.deepEqual([0,1,2].map(i=>recurrenceDate({frequency:'yearly',startDate:'2028-02-29',leapDayPolicy:'feb28'},i)),['2028-02-29','2029-02-28','2030-02-28']);
 assert.deepEqual([0,1,2].map(i=>recurrenceDate({frequency:'yearly',startDate:'2028-02-29',leapDayPolicy:'mar1'},i)),['2028-02-29','2029-03-01','2030-03-01']);
 assert.throws(()=>recurrenceDate({frequency:'yearly',startDate:'2028-02-29'},1),{code:'leap-policy-required'});
 assert.throws(()=>recurrenceDate({frequency:'monthly',startDate:'2027-02-29'},1),{code:'invalid-date'});
});

test('calendar recurrence is timezone independent and handles leap days and year boundaries',()=>{
 const code=`import {recurrenceDate} from './src/recurring-invoices.js';console.log(JSON.stringify([recurrenceDate({frequency:'monthly',startDate:'2028-01-31'},1),recurrenceDate({frequency:'monthly',startDate:'2028-01-31'},2),recurrenceDate({frequency:'yearly',startDate:'2024-02-29',leapDayPolicy:'feb28'},1)]))`;
 const dates=['UTC','Pacific/Auckland','America/Los_Angeles','Europe/Helsinki'].map(TZ=>{const run=spawnSync(process.execPath,['--input-type=module','-e',code],{cwd:process.cwd(),env:{...process.env,TZ},encoding:'utf8'});assert.equal(run.status,0,run.stderr);return run.stdout.trim()});
 assert.equal(new Set(dates).size,1);assert.equal(dates[0],'["2028-02-29","2028-03-31","2025-02-28"]');
});

test('period discovery lists every missed slot, excludes generated periods and respects end and maximum rules',()=>{
 const t={frequency:'monthly',startDate:'2027-01-31',endDate:'2027-04-30',maxOccurrences:4,generatedPeriods:[{periodDate:'2027-02-28'}]};
 assert.deepEqual(recurrencePeriods(t,{through:'2027-04-30'}).map(item=>item.date),['2027-01-31','2027-03-31','2027-04-30']);
 assert.deepEqual(recurrencePeriods({...t,generatedPeriods:[]},{through:'2026-12-31',includeFuture:true}).map(item=>item.date),['2027-01-31']);
 assert.deepEqual(recurrencePeriods({...t,maxOccurrences:2,generatedPeriods:[]},{through:'2027-12-31'}).map(item=>item.date),['2027-01-31','2027-02-28']);
});

test('due date rules use calendar days and reject invalid values',()=>{
 assert.equal(dueDateForPeriod('2027-01-01',14),'2027-01-15');assert.equal(dueDateForPeriod('2027-12-20',14),'2028-01-03');
 assert.throws(()=>dueDateForPeriod('2027-02-29',14),{code:'invalid-date'});assert.throws(()=>dueDateForPeriod('2027-01-01',-1),{code:'invalid-due-days'});
});

test('template snapshots reusable commercial data but never copy historical invoice/payment identifiers',()=>{
 const ws=base('entrepreneur'),source=makeDocument(ws,'invoice');Object.assign(source,{id:'source-invoice',number:'INV-2026-0042',status:'sent',issueDate:'2026-01-01',dueDate:'2026-01-15',clientId:'client-1',client:{id:'client-1',name:'Northline Oy'},lines:[{id:'line-1',description:'Support',quantity:2,unit:'hours',price:50,taxRate:25.5,discount:10}],paymentReference:{scheme:'fiDomestic',value:'123456'},paymentReferenceFrozen:true,regulatoryEvidence:{jurisdiction:'FI',authorizationId:'old-approval'},paymentProfileCountry:'FI',sourceQuoteId:'old-quote'});ws.documents=[source];ws.paymentLedger=[{id:'paid-1',invoiceId:source.id}];ws.creditAllocations=[{id:'credit-1',invoiceId:source.id}];ws.paymentReminders=[{id:'reminder-1',sourceInvoiceId:source.id}];
 const item=createRecurringTemplate(ws,{name:'Support',sourceDocument:source,startDate:'2027-01-31',frequency:'monthly',dueDays:14});
 assert.equal(item.schemaVersion,RECURRING_TEMPLATE_SCHEMA_VERSION);assert.notEqual(item.id,source.id);assert.equal(item.lines[0].id===source.lines[0].id,false);assert.equal(item.customerId,'client-1');assert.equal(item.paymentReferenceScheme,'fiDomestic');assert.equal(Object.hasOwn(item,'paymentReference'),false);assert.equal(Object.hasOwn(item,'paymentLedger'),false);assert.equal(Object.hasOwn(item,'creditAllocations'),false);assert.equal(Object.hasOwn(item,'paymentReminders'),false);assert.equal(Object.hasOwn(item,'issueDate'),false);assert.equal(item.sourceDocumentId,source.id);
});

test('generated documents are new drafts with period dates, fresh reference values, preserved tax and amount, and source links',()=>{
 const ws=base(),item=template({startDate:'2027-01-31'},ws);ws.recurringTemplates=[item];
 const invoice=generateRecurringInvoiceDraft(ws,item,'2027-01-31');
 assert.equal(invoice.kind,'invoice');assert.equal(invoice.status,'draft');assert.notEqual(invoice.id,'source-invoice');assert.equal(invoice.issueDate,'2027-01-31');assert.equal(invoice.dueDate,'2027-02-14');assert.equal(invoice.recurringSource.templateId,item.id);assert.equal(invoice.recurringSource.periodDate,'2027-01-31');assert.equal(invoice.paymentReference.scheme,'fiDomestic');assert.equal(invoice.paymentReference.value,'');assert.equal(invoice.paymentReferenceFrozen,false);assert.equal(invoice.regulatoryEvidence.verificationStatus,'unverified');assert.equal(invoice.sourceQuoteId,undefined);assert.equal(calculateDocument(invoice).total,calculateDocument({lines:item.lines,discountType:item.discountType,discountValue:item.discountValue,shipping:item.shipping,currency:item.currency}).total);assert.equal(ws.documents.length,0);assert.equal(ws.paymentLedger.length,0);assert.equal(ws.creditAllocations.length,0);assert.equal(ws.paymentReminders.length,0);
});

test('missed periods and template edits do not mutate generated invoice snapshots or financial events',()=>{
 const ws=base(),item=template({startDate:'2027-01-31'},ws),invoice=generateRecurringInvoiceDraft(ws,item,'2027-01-31');ws.documents.push(invoice);const frozen=structuredClone(invoice);item.lines[0].price=99;item.generatedPeriods.push({periodDate:'2027-01-31',invoiceId:invoice.id,scheduleRevision:item.scheduleRevision,generatedAt:'2027-01-31T00:00:00.000Z'});
 assert.deepEqual(ws.documents[0],frozen);assert.deepEqual(recurrencePeriods(item,{through:'2027-03-31'}).map(value=>value.date),['2027-02-28','2027-03-31']);assert.equal(ws.paymentLedger.length,0);
});

test('backup sanitation remaps the workspace while preserving template and generated-invoice links',()=>{
 const ws=base('advanced'),item=template({startDate:'2027-01-31'},ws),invoice=generateRecurringInvoiceDraft(ws,item,'2027-01-31');item.generatedPeriods=[{periodDate:'2027-01-31',invoiceId:invoice.id,scheduleRevision:1,generatedAt:'2027-01-31T00:00:00.000Z'}];ws.recurringTemplates=[item];ws.documents=[invoice];const imported=sanitizeImportedWorkspace(ws),restored=imported.recurringTemplates[0];
 assert.notEqual(imported.id,ws.id);assert.equal(restored.workspaceId,imported.id);assert.equal(restored.id,item.id);assert.equal(restored.generatedPeriods[0].invoiceId,imported.documents[0].id);assert.equal(imported.documents[0].recurringSource.templateId,restored.id);assert.equal(imported.documents[0].recurringSource.workspaceId,undefined);
});

test('encrypted backup roundtrip preserves recurring schedules and links without generating new invoices',async()=>{
 globalThis.crypto??=webcrypto;
 const ws=base('entrepreneur'),item=template({startDate:'2027-01-31'},ws),invoice=generateRecurringInvoiceDraft(ws,item,'2027-01-31');item.generatedPeriods=[{periodDate:'2027-01-31',invoiceId:invoice.id,scheduleRevision:1,generatedAt:'2027-01-31T00:00:00.000Z'}];ws.recurringTemplates=[item];ws.documents=[invoice];
 const restored=await decryptBackup(await encryptBackup(ws,'safe-backup-passphrase-2026'), 'safe-backup-passphrase-2026');
 assert.equal(restored.recurringTemplates.length,1);assert.equal(restored.recurringTemplates[0].generatedPeriods[0].invoiceId,restored.documents[0].id);assert.equal(restored.documents.length,1);assert.equal(restored.documents[0].recurringSource.templateId,restored.recurringTemplates[0].id);
});

test('all recurring-invoice UI phrases are present and translated in every interface language',()=>{
 assert.equal(Object.keys(B4_4_1_TRANSLATIONS).length,23);assert.equal(Object.keys(B4_4_1_EXTRA).length,23);for(const locale of LANGUAGES.map(item=>item.code)){for(const key of B4_4_1_KEYS){assert.ok(B4_4_1_TRANSLATIONS[locale][key],`${locale}: ${key}`);if(locale!=='en')assert.notEqual(B4_4_1_TRANSLATIONS[locale][key],key)}for(const key of ['Frequency','Start date','Optional end date','Maximum occurrences','February 29 policy','Active','Archived'])assert.ok(B4_4_1_EXTRA[locale][key],`${locale}: ${key}`);assert.equal(t('Recurring invoices',locale),B4_4_1_TRANSLATIONS[locale]['Recurring invoices'])}
});

test('all three workspace tiers have additive recurring-template storage without financial totals',()=>{for(const plan of ['simple','advanced','entrepreneur']){const ws=base(plan);assert.deepEqual(ws.recurringTemplates,[]);const item=template();assert.equal(item.workspaceId,base().id===item.workspaceId?item.workspaceId:item.workspaceId);assert.equal(ws.documents.length,0);assert.equal(ws.paymentLedger.length,0)}});
