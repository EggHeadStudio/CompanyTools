/* InvoicePico financial and workspace model. Pure ES module: no network or dependencies. */
import {LANGUAGES,t} from './i18n.js';
import {generatePaymentReference,normalizePaymentReference} from './payment-reference.js';
export const CURRENCIES = ['EUR','GBP','USD','CAD','AUD','NZD','CHF','SEK','NOK','DKK','PLN','JPY','INR','SGD','AED','ZAR'];
export const COUNTRIES = ['Finland','United Kingdom','Ireland','Germany','France','Spain','Netherlands','Sweden','Norway','Denmark','United States','Canada','Australia','New Zealand','Other'];
export const PLANS = {
  simple: {label:'Simple',features:['invoice','receipt'],maxProfiles:1,capabilities:{'document.branding':false,'document.customLogo':false,'document.accentColor':false,'document.logoSizing':false,'document.layoutPresets':false,'document.signature':false,'workspace.branding':false}},
  advanced: {label:'Advanced',features:['invoice','quote','credit','receipt'],maxProfiles:2,capabilities:{'document.branding':true,'document.customLogo':true,'document.accentColor':true,'document.logoSizing':false,'document.layoutPresets':false,'document.signature':false,'workspace.branding':false}},
  entrepreneur: {label:'Entrepreneur',features:['invoice','quote','credit','receipt','payslip'],maxProfiles:10,capabilities:{'document.branding':true,'document.customLogo':true,'document.accentColor':true,'document.logoSizing':true,'document.layoutPresets':true,'document.signature':true,'workspace.branding':true}},
};
export const planHasCapability=(plan,capability)=>PLANS[plan]?.capabilities?.[capability]===true;
export const KIND = {invoice:'Invoice',quote:'Quote',credit:'Credit note',receipt:'Receipt',payslip:'Payroll statement'};
export const STATUS = ['draft','sent','paid','overdue','cancelled'];
export const DOCUMENT_FIELD_DEFAULTS=Object.freeze({customerEmail:true,customerPhone:true,sellerEmail:true,sellerPhone:true,sellerWebsite:true,customerReference:true,paymentReference:true,paymentTerms:true,notes:true,additionalInfo:true,bankBarcode:false,virtualBankBarcode:false,epcQr:false});
export const DOCUMENT_FIELD_KEYS=Object.freeze(Object.keys(DOCUMENT_FIELD_DEFAULTS));
export const PAYMENT_REFERENCE_SCHEMES=Object.freeze({none:{label:'No payment reference',implemented:true},unstructured:{label:'Unstructured / free-text',implemented:true},fiDomestic:{label:'Finnish domestic reference (FI)',implemented:true},eeDomestic:{label:'Estonian domestic reference (EE)',implemented:true},iso11649:{label:'ISO 11649 RF reference',implemented:true},seOcr:{label:'Swedish Bankgirot OCR reference',implemented:true}});
export const SUPPORTED_PAYMENT_REFERENCE_SCHEMES=Object.freeze(['none','unstructured','fiDomestic','eeDomestic','iso11649','seOcr']);
export const PAYMENT_PROFILE_REGISTRY=Object.freeze({FI:{code:'FI',country:'Finland',countryNames:['finland','suomi','soome'],implemented:true},DE:{code:'DE',country:'Germany',countryNames:['germany','deutschland','saksa'],implemented:true},EE:{code:'EE',country:'Estonia',countryNames:['estonia','eesti','estland'],implemented:true},NL:{code:'NL',country:'Netherlands',countryNames:['netherlands','nederland','holland','alankomaat'],implemented:true},SE:{code:'SE',country:'Sweden',countryNames:['sweden','sverige','ruotsi'],implemented:true}});
export const PAYMENT_REFERENCE_SEQUENCE_START=999999999;
export function sanitizeSwedishOcrAgreement(value={}){const source=value&&typeof value==='object'?value:{},mode=['ocr1','ocr2','ocr3','ocr4'].includes(source.mode)?source.mode:'',fixedLengths=[...new Set((Array.isArray(source.fixedLengths)?source.fixedLengths:String(source.fixedLengths||'').split(/[\s,;]+/u)).map(Number).filter(n=>Number.isInteger(n)&&n>=2&&n<=25))].slice(0,2);return {mode,fixedLengths}}
export function paymentReferenceSchemesForProfile(profile,workspace={},doc={}){const generic=['none','unstructured','iso11649'];if(profile==='FI')return ['none','fiDomestic','iso11649','unstructured'];if(profile==='EE')return ['none','eeDomestic','iso11649','unstructured'];const seller=doc.sellerSnapshot||workspace.org||{},agreement=doc.paymentReferenceAgreementSnapshot||doc.paymentReferenceAgreementOverride||workspace.settings?.swedishOcrAgreement;if(profile==='SE'&&seller.bankgiro&&doc.currency==='SEK'&&resolvePaymentProfile(workspace,doc)==='SE'&&agreement?.mode)return ['none','seOcr','iso11649','unstructured'];return generic}
export function sanitizePaymentReferenceSequence(value){const number=Number(value);return Number.isSafeInteger(number)&&number>=PAYMENT_REFERENCE_SEQUENCE_START?number:PAYMENT_REFERENCE_SEQUENCE_START}
export function allocateUniquePaymentReference(workspace,document,scheme){let sequence=sanitizePaymentReferenceSequence(workspace?.paymentReferenceSequence),agreement=document?.paymentReferenceAgreementOverride||workspace?.settings?.swedishOcrAgreement||{};for(let attempt=0;attempt<(workspace?.documents?.length||0)+2;attempt++){if(sequence>=Number.MAX_SAFE_INTEGER)throw Object.assign(new RangeError('The workspace payment-reference sequence has reached its safe limit.'),{code:'sequence-exhausted'});sequence++;const value=generatePaymentReference(scheme,String(sequence),{agreement}),canonical=normalizePaymentReference(scheme,value),collision=workspace?.documents?.some(other=>other.id!==document?.id&&(other.paymentReference?.scheme===scheme||other.paymentReference?.unsupportedScheme===scheme)&&normalizePaymentReference(scheme,other.paymentReference?.value)===canonical);if(!collision)return {value,sequence,base:String(sequence),agreement:scheme==='seOcr'?structuredClone(agreement):undefined}}throw Object.assign(new Error('Could not allocate a unique payment reference after checking existing workspace references.'),{code:'reference-collision'})}
export function sanitizeFieldVisibility(value){const result={};for(const key of DOCUMENT_FIELD_KEYS)if(typeof value?.[key]==='boolean')result[key]=value[key];return result}
export function effectiveDocumentFieldVisibility(doc={},workspace={}){const base={...DOCUMENT_FIELD_DEFAULTS,...sanitizeFieldVisibility(doc.visibilityDefaultsSnapshot||workspace.settings?.documentFieldVisibility)};if(doc.status&&doc.status!=='draft'&&doc.visibilitySnapshot)return {...DOCUMENT_FIELD_DEFAULTS,...sanitizeFieldVisibility(doc.visibilitySnapshot)};return {...base,...sanitizeFieldVisibility(doc.fieldVisibility)}}
export function paymentProfileCode(country){const normalized=String(country||'').trim().toLocaleLowerCase();for(const [code,profile] of Object.entries(PAYMENT_PROFILE_REGISTRY))if(profile.countryNames.includes(normalized))return code;return 'OTHER'}
export function resolvePaymentProfile(workspace={},doc={}){const requested=doc.paymentProfileCountry&&doc.paymentProfileCountry!=='workspace'?doc.paymentProfileCountry:workspace.settings?.paymentProfileCountry||'auto';if(requested==='OTHER'||Object.hasOwn(PAYMENT_PROFILE_REGISTRY,requested))return requested;const accountCode=String(workspace.org?.iban||'').replace(/\s/g,'').slice(0,2).toUpperCase();return Object.hasOwn(PAYMENT_PROFILE_REGISTRY,accountCode)?accountCode:paymentProfileCode(workspace.org?.country)}
export function sanitizePaymentReference(value){const source=value&&typeof value==='object'?value:{},raw=Object.hasOwn(PAYMENT_REFERENCE_SCHEMES,source.scheme)?source.scheme:String(source.scheme||''),scheme=SUPPORTED_PAYMENT_REFERENCE_SCHEMES.includes(raw)?raw:'none';return {scheme,value:normalizePaymentReference(scheme,source.value),unsupportedScheme:source.unsupportedScheme?String(source.unsupportedScheme).slice(0,60):raw&&raw!=='none'&&scheme==='none'?raw:''}}
export function validateUnstructuredPaymentReference(value){const text=String(value??'');if(text.length>140)return 'too-long';if(/[\u0000-\u001f\u007f]/.test(text))return 'control-character';return text.trim()?'valid':'empty'}
export const isSupportedLanguage = code => LANGUAGES.some(language=>language.code===code);
export const validCurrency = c => CURRENCIES.includes(c) ? c : 'EUR';
export const uid = () => (typeof crypto !== 'undefined' && crypto.randomUUID ? crypto.randomUUID() : `${Date.now()}-${Math.random().toString(36).slice(2)}`);
export const today = () => {const n = new Date();return `${n.getFullYear()}-${String(n.getMonth()+1).padStart(2,'0')}-${String(n.getDate()).padStart(2,'0')}`};
export const futureDate = (days=14) => {const d = new Date(); d.setDate(d.getDate()+days);return `${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')}`};
export const num = v => {const n = Number(v); return Number.isFinite(n) ? n : 0};
export const cents = n => Math.round((num(n)+Number.EPSILON)*100);
export const fromCents = n => n/100;
export const limit = (value,min,max) => Math.min(max,Math.max(min,num(value)));
export const formatMoney = (value,currency='EUR',locale='en-GB') => {
 try {return new Intl.NumberFormat(locale,{style:'currency',currency:validCurrency(currency),maximumFractionDigits:2}).format(num(value))}
 catch {return `${num(value).toFixed(2)} ${currency}`}
};
export const formatDate = (d,locale='en-GB') => {if(!d) return '—'; const date = new Date(`${d}T12:00:00`); return Number.isNaN(date.getTime()) ? '—' : new Intl.DateTimeFormat(locale,{day:'numeric',month:'short',year:'numeric'}).format(date)};
export const cleanText = (s,max=500) => String(s??'').trim().slice(0,max);
export const cleanTax = x => limit(x,0,100);
export const isValidEmail = s => /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(String(s??''));
export const emptyClient = () => ({id:uid(),name:'',email:'',address:'',city:'',postalCode:'',country:'',vatId:'',phone:'',reference:''});
export const emptyLine = () => ({id:uid(),description:'',quantity:1,unit:'pcs',price:0,taxRate:0,discount:0});
export const emptyPayrollLine = (label='Salary') => ({id:uid(),description:label,amount:0});
export function calculateDocument(doc){
 if(doc.kind==='payslip'){
   const gross = (doc.earnings||[]).reduce((s,l)=>s+cents(l.amount),0);
   const deductions = (doc.deductions||[]).reduce((s,l)=>s+cents(l.amount),0);
   return {subtotal:fromCents(gross),lineDiscount:0,invoiceDiscount:0,tax:0,shipping:0,total:fromCents(gross-deductions),gross:fromCents(gross),deductions:fromCents(deductions),lines:[],taxGroups:[]};
 }
 const lineData=(doc.lines||[]).map(line=>{
   const original=cents(limit(line.quantity,0,1e9)*limit(line.price,0,1e10));
   const discount=Math.round(original*limit(line.discount,0,100)/100);
   return {id:line.id,description:line.description,quantity:num(line.quantity),price:num(line.price),original,discount,net:original-discount,taxRate:cleanTax(line.taxRate)};
 });
 const subtotal=lineData.reduce((s,l)=>s+l.original,0), lineDiscount=lineData.reduce((s,l)=>s+l.discount,0);
 const netBeforeGlobal=subtotal-lineDiscount;
 const lastEligibleIndex=lineData.map((l,i)=>l.net>0?i:-1).filter(i=>i>=0).at(-1)??-1;
 const globalDiscount=Math.min(netBeforeGlobal,doc.discountType==='fixed'? cents(Math.max(0,num(doc.discountValue))) : Math.round(netBeforeGlobal*limit(doc.discountValue,0,100)/100));
 let allocated=0; const lines=lineData.map((l,i)=>{
   const apportioned = i===lastEligibleIndex ? globalDiscount-allocated : (l.net&&netBeforeGlobal?Math.round(globalDiscount*l.net/netBeforeGlobal):0);
   allocated+=apportioned;
   const taxable=Math.max(0,l.net-apportioned);
   const tax=Math.round(taxable*l.taxRate/100);
   return {...l,apportioned,taxable,tax,total:taxable+tax};
 });
 const taxGroups=Object.values(lines.reduce((acc,l)=>{
   const key=String(l.taxRate); acc[key]??={rate:l.taxRate,taxable:0,tax:0};acc[key].taxable+=l.taxable;acc[key].tax+=l.tax;return acc;
 },{})).sort((a,b)=>a.rate-b.rate).map(x=>({rate:x.rate,taxable:fromCents(x.taxable),tax:fromCents(x.tax)}));
 const tax=lines.reduce((s,l)=>s+l.tax,0), shipping=Math.max(0,cents(doc.shipping));
 const grand=netBeforeGlobal-globalDiscount+tax+shipping;
 return {subtotal:fromCents(subtotal),lineDiscount:fromCents(lineDiscount),invoiceDiscount:fromCents(globalDiscount),tax:fromCents(tax),shipping:fromCents(shipping),total:fromCents(grand),lines:lines.map(l=>({...l,original:fromCents(l.original),discount:fromCents(l.discount),net:fromCents(l.net),apportioned:fromCents(l.apportioned),taxable:fromCents(l.taxable),tax:fromCents(l.tax),total:fromCents(l.total)})),taxGroups};
}
export function documentNumber(ws,kind){const prefix={invoice:'INV',quote:'QTE',credit:'CRN',receipt:'RCP',payslip:'PAY'}[kind]||'DOC';const year=new Date().getFullYear();const list=ws.documents||[];const serial=list.reduce((m,d)=>{if(d.kind!==kind)return m;const match=String(d.number).match(new RegExp(`^${prefix}-${year}-(\\d+)$`));return match?Math.max(m,Number(match[1])):m;},0)+1;return `${prefix}-${year}-${String(serial).padStart(4,'0')}`;}
export function makeDocument(ws,kind='invoice'){
 const documentLanguage=isSupportedLanguage(ws.settings?.defaultDocumentLanguage)?ws.settings.defaultDocumentLanguage:'en';
 const branding=ws.settings?.documentBranding||{};
 const doc={id:uid(),kind,documentLanguage,signature:{enabled:false,position:'dedicated',size:'medium',strokes:[]},brandingSnapshot:{plan:ws.plan,accent:branding.accent||'#7653ec',surface:branding.surface||'#f8f6ff',labelColor:branding.labelColor||'#6e49c9',logoSize:branding.logoSize||'medium',logoPlacement:branding.logoPlacement||'left',layout:branding.layout||'classic',signatureStrokes:[]},number:documentNumber(ws,kind),status:kind==='receipt'?'paid':'draft',issueDate:today(),dueDate:futureDate(14),currency:ws.org.currency||'EUR',clientId:'',client:{...emptyClient()},lines:[emptyLine()],discountType:'percent',discountValue:0,shipping:0,reference:'',paymentReference:{scheme:'none',value:'',unsupportedScheme:''},sepaRemittanceMode:'none',sepaPaymentMessage:'',paymentReferenceFrozen:kind==='receipt',paymentProfileCountry:'workspace',visibilityDefaultsSnapshot:{...DOCUMENT_FIELD_DEFAULTS,...sanitizeFieldVisibility(ws.settings?.documentFieldVisibility)},fieldVisibility:{},visibilitySnapshot:null,terms:t('Payment due within 14 days',documentLanguage),notes:'',additionalInfo:'',createdAt:new Date().toISOString(),updatedAt:new Date().toISOString(),payPeriodStart:today(),payPeriodEnd:today(),employeeName:'',employeeId:'',earnings:[emptyPayrollLine(t('Base pay',documentLanguage))],deductions:[emptyPayrollLine(t('Tax / withholding',documentLanguage))],paidDate:today(),relatedNumber:''};
 if(kind==='payslip') {doc.lines=[];doc.status='draft'}if(doc.status!=='draft')doc.visibilitySnapshot={...doc.visibilityDefaultsSnapshot};
 return doc;
}
function demoData(id,plan,defaultDocumentLanguage='en'){
 const client1={...emptyClient(),id:`${id}-c1`,name:'Northline Studio Ltd',email:'hello@northline.example',address:'18 Willow Street',city:'London',postalCode:'EC2A 4BX',country:'United Kingdom',vatId:'GB 123 4567 89'};
 const client2={...emptyClient(),id:`${id}-c2`,name:'Lumen Works',email:'team@lumen.example',address:'Hallituskatu 12',city:'Helsinki',postalCode:'00100',country:'Finland'};
 const base={id,name:plan==='simple'?'Simple demo workspace':plan==='advanced'?'Advanced demo workspace':'Entrepreneur demo workspace',plan,isDemo:true,createdAt:new Date().toISOString(),updatedAt:new Date().toISOString(),paymentReferenceSequence:PAYMENT_REFERENCE_SEQUENCE_START,org:{name:'Your Studio Ltd',email:'hello@yourstudio.example',address:'42 South Street',city:'Helsinki',postalCode:'00100',country:'Finland',vatId:'FI12345678',registration:'1234567-8',phone:'+358 40 123 4567',website:'yourstudio.example',bank:'',iban:'FI21 1234 5600 0007 85',bic:'',currency:'EUR',logoData:'',accent:'#7554eb'},clients:[client1,client2],catalog:[{id:`${id}-p1`,name:'Design consultation',description:'Professional consulting services',unit:'hours',price:85,taxRate:25.5},{id:`${id}-p2`,name:'Brand identity package',description:'Identity concept and deliverables',unit:'project',price:650,taxRate:25.5}],documents:[],settings:{appearance:'light',locale:'en-GB',defaultTax:25.5,defaultDocumentLanguage:isSupportedLanguage(defaultDocumentLanguage)?defaultDocumentLanguage:'en',documentFieldVisibility:{...DOCUMENT_FIELD_DEFAULTS},paymentProfileCountry:'auto',documentBranding:{accent:'#7653ec',surface:'#f8f6ff',labelColor:'#6e49c9',logoSize:'medium',logoPlacement:'left',layout:'classic',signatureStrokes:[]},workspaceBranding:{accent:'#7653ec',text:'#ffffff'},autoBackupReminder:true,lastBackup:''}};
 const d1=makeDocument(base,'invoice');Object.assign(d1,{id:`${id}-d1`,number:`INV-${new Date().getFullYear()}-0001`,clientId:client1.id,client:{...client1},status:'paid',issueDate:today(),dueDate:futureDate(14),lines:[{id:`${id}-l1`,description:'Brand design workshop',quantity:2,unit:'hours',price:125,taxRate:0,discount:0},{id:`${id}-l2`,description:'Visual identity concept',quantity:1,unit:'project',price:790,taxRate:0,discount:5}]});
 const d2=makeDocument(base,'invoice');Object.assign(d2,{id:`${id}-d2`,number:`INV-${new Date().getFullYear()}-0002`,clientId:client2.id,client:{...client2},status:'sent',issueDate:today(),dueDate:futureDate(14),lines:[{id:`${id}-l3`,description:'Web application consultation',quantity:6,unit:'hours',price:85,taxRate:25.5,discount:0}]});
 const d3=makeDocument(base,'quote');Object.assign(d3,{id:`${id}-d3`,number:`QTE-${new Date().getFullYear()}-0001`,clientId:client2.id,client:{...client2},lines:[{id:`${id}-l4`,description:'Monthly website maintenance',quantity:12,unit:'months',price:45,taxRate:25.5,discount:0}]});
 base.documents=[d2,d1,...(plan!=='simple'?[d3]:[])];return base;
}
export function demoWorkspaces(defaultDocumentLanguage='en'){return [demoData('demo-simple','simple',defaultDocumentLanguage),demoData('demo-advanced','advanced',defaultDocumentLanguage),demoData('demo-entrepreneur','entrepreneur',defaultDocumentLanguage)];}
export function createWorkspace(name='My company',plan='simple',defaultDocumentLanguage='en'){
 const ws=demoData(`local-${uid()}`,plan,defaultDocumentLanguage);ws.name=cleanText(name,80)||'My company';ws.isDemo=false;ws.clients=[];ws.catalog=[];ws.documents=[];ws.org={...ws.org,name:ws.name,email:'',address:'',city:'',postalCode:'',country:'Finland',vatId:'',registration:'',phone:'',website:'',bank:'',bankgiro:'',iban:'',bic:'',logoData:''};return ws;
}
const safeLogoData=value=>typeof value==='string'&&/^data:image\/(png|jpeg|webp);base64,/i.test(value)&&value.length<1_000_000?value:'';
export function sanitizeSignature(value={}){const source=value&&typeof value==='object'?value:{},strokes=Array.isArray(source.strokes)?source.strokes.slice(0,100).map(stroke=>Array.isArray(stroke)?stroke.filter(point=>point&&Number.isFinite(point.x)&&Number.isFinite(point.y)&&point.x>=0&&point.x<=1&&point.y>=0&&point.y<=1).slice(0,600).map(({x,y})=>({x,y})):[]).filter(stroke=>stroke.length>1):[];return {enabled:source.enabled===true,position:['below-notes','seller','dedicated'].includes(source.position)?source.position:'dedicated',size:['small','medium','large'].includes(source.size)?source.size:'medium',strokes}}
function sanitizeBrandingSnapshot(value,plan){const source=value&&typeof value==='object'?value:{};const points=Array.isArray(source.signatureStrokes)?source.signatureStrokes.slice(0,100).map(stroke=>Array.isArray(stroke)?stroke.filter(point=>point&&Number.isFinite(point.x)&&point.x>=0&&point.x<=1&&point.y>=0&&point.y<=1).slice(0,600).map(({x,y})=>({x,y})):[]).filter(stroke=>stroke.length>1):[];return {plan:PLANS[source.plan]?source.plan:plan,accent:/^#[\da-f]{6}$/i.test(source.accent||'')?source.accent:'#7653ec',surface:/^#[\da-f]{6}$/i.test(source.surface||'')?source.surface:'#f8f6ff',labelColor:/^#[\da-f]{6}$/i.test(source.labelColor||'')?source.labelColor:'#6e49c9',logoSize:['small','medium','large'].includes(source.logoSize)?source.logoSize:'medium',logoPlacement:['left','right'].includes(source.logoPlacement)?source.logoPlacement:'left',layout:['classic','modern','compact'].includes(source.layout)?source.layout:'classic',signatureStrokes:points}}
export function sanitizeImportedWorkspace(ws){
 if(!ws||typeof ws!=='object'||!Array.isArray(ws.documents)||!Array.isArray(ws.clients)||!ws.org||typeof ws.org!=='object')throw new Error('Unsupported or damaged workspace');
 if(ws.documents.length>25000||ws.clients.length>25000||(ws.catalog||[]).length>25000)throw new Error('Backup exceeds safety limits');
 const clean={...ws,id:`local-${uid()}`,name:cleanText(ws.name,100)||'Imported workspace',isDemo:false,plan:PLANS[ws.plan]?ws.plan:'simple',createdAt:new Date().toISOString(),updatedAt:new Date().toISOString()};
 clean.paymentReferenceSequence=sanitizePaymentReferenceSequence(ws.paymentReferenceSequence);
 clean.org={...ws.org,name:cleanText(ws.org.name,200),email:cleanText(ws.org.email,250),address:cleanText(ws.org.address,500),city:cleanText(ws.org.city,150),postalCode:cleanText(ws.org.postalCode,40),country:cleanText(ws.org.country,100),vatId:cleanText(ws.org.vatId,100),registration:cleanText(ws.org.registration,100),phone:cleanText(ws.org.phone,100),website:cleanText(ws.org.website,250),bank:cleanText(ws.org.bank,250),bankgiro:cleanText(ws.org.bankgiro,20),iban:cleanText(ws.org.iban,100),bic:cleanText(ws.org.bic,50),currency:validCurrency(ws.org.currency),logoData:safeLogoData(ws.org.logoData)};
 clean.clients=ws.clients.filter(c=>c&&typeof c==='object').map(c=>({...c,id:cleanText(c.id,120)||uid(),name:cleanText(c.name,200)}));
 clean.catalog=(ws.catalog||[]).filter(c=>c&&typeof c==='object');
 clean.documents=ws.documents.filter(d=>d&&typeof d==='object'&&Object.hasOwn(KIND,d.kind)).map(d=>({...d,id:cleanText(d.id,120)||uid(),documentLanguage:isSupportedLanguage(d.documentLanguage)?d.documentLanguage:'en',currency:validCurrency(d.currency),number:cleanText(d.number,100),paymentReference:sanitizePaymentReference(d.paymentReference),sepaRemittanceMode:["none","unstructured"].includes(d.sepaRemittanceMode)?d.sepaRemittanceMode:"none",sepaPaymentMessage:typeof d.sepaPaymentMessage==='string'?d.sepaPaymentMessage:'',paymentReferenceFrozen:d.paymentReferenceFrozen===true||d.status!=='draft',paymentProfileCountry:d.paymentProfileCountry==='workspace'||d.paymentProfileCountry==='OTHER'||Object.hasOwn(PAYMENT_PROFILE_REGISTRY,d.paymentProfileCountry)?d.paymentProfileCountry:'workspace',paymentReferenceAgreementOverride:d.paymentReferenceAgreementOverride?sanitizeSwedishOcrAgreement(d.paymentReferenceAgreementOverride):null,paymentReferenceAgreementSnapshot:d.paymentReferenceAgreementSnapshot?sanitizeSwedishOcrAgreement(d.paymentReferenceAgreementSnapshot):undefined,visibilityDefaultsSnapshot:d.visibilityDefaultsSnapshot&&typeof d.visibilityDefaultsSnapshot==='object'?sanitizeFieldVisibility(d.visibilityDefaultsSnapshot):null,fieldVisibility:sanitizeFieldVisibility(d.fieldVisibility),visibilitySnapshot:d.visibilitySnapshot&&typeof d.visibilitySnapshot==='object'?sanitizeFieldVisibility(d.visibilitySnapshot):null,additionalInfo:String(d.additionalInfo??''),signature:sanitizeSignature(d.signature||{enabled:false,position:'dedicated',size:'medium',strokes:d.brandingSnapshot?.signatureStrokes||[]}),brandingSnapshot:sanitizeBrandingSnapshot(d.brandingSnapshot,clean.plan),sellerSnapshot:d.sellerSnapshot&&typeof d.sellerSnapshot==='object'?{...clean.org,...d.sellerSnapshot,logoData:safeLogoData(d.sellerSnapshot.logoData)}:undefined,lines:Array.isArray(d.lines)?d.lines.slice(0,2000):[],earnings:Array.isArray(d.earnings)?d.earnings.slice(0,2000):[],deductions:Array.isArray(d.deductions)?d.deductions.slice(0,2000):[]}));
 clean.settings={appearance:'light',locale:'en-GB',defaultTax:0,defaultDocumentLanguage:'en',autoBackupReminder:true,...(ws.settings||{})};clean.settings.swedishOcrAgreement=sanitizeSwedishOcrAgreement(clean.settings.swedishOcrAgreement);if(!isSupportedLanguage(clean.settings.defaultDocumentLanguage))clean.settings.defaultDocumentLanguage='en';clean.settings.documentFieldVisibility={...DOCUMENT_FIELD_DEFAULTS,...sanitizeFieldVisibility(clean.settings.documentFieldVisibility)};if(clean.settings.paymentProfileCountry!=='auto'&&clean.settings.paymentProfileCountry!=='OTHER'&&!Object.hasOwn(PAYMENT_PROFILE_REGISTRY,clean.settings.paymentProfileCountry))clean.settings.paymentProfileCountry='auto';clean.settings.documentBranding=sanitizeBrandingSnapshot(ws.settings?.documentBranding,clean.plan);clean.settings.workspaceBranding={accent:'#7653ec',text:'#ffffff',...(ws.settings?.workspaceBranding||{})};if(!/^#[\da-f]{6}$/i.test(clean.settings.workspaceBranding.accent))clean.settings.workspaceBranding.accent='#7653ec';if(!/^#[\da-f]{6}$/i.test(clean.settings.workspaceBranding.text))clean.settings.workspaceBranding.text='#ffffff';for(const doc of clean.documents){doc.visibilityDefaultsSnapshot={...clean.settings.documentFieldVisibility,...sanitizeFieldVisibility(doc.visibilityDefaultsSnapshot)};if(doc.status!=='draft'&&!doc.visibilitySnapshot)doc.visibilitySnapshot={...doc.visibilityDefaultsSnapshot,...doc.fieldVisibility}}return clean;
}
export function validateDocument(doc,org){const errors=[];
 if(!cleanText(org.name)) errors.push('Add your company name in Settings.');
 if(!cleanText(doc.number))errors.push('Enter a document number.');
 if(!doc.issueDate)errors.push('Enter an issue date.');
 if(doc.kind==='payslip'){
   if(!cleanText(doc.employeeName))errors.push('Enter the employee name.');
   if(!doc.payPeriodStart||!doc.payPeriodEnd)errors.push('Set the pay period.');
   if(!doc.earnings?.length)errors.push('Add at least one earnings line.');
 }else{
   if(!cleanText(doc.client?.name))errors.push('Enter the customer name.');
   if(!doc.lines?.length)errors.push('Add at least one line item.');
   if(doc.lines?.some(l=>!cleanText(l.description)))errors.push('Every line must have a description.');
   if(doc.lines?.length>120)errors.push('PDF export currently supports at most 120 line items.');
   if(['invoice','credit'].includes(doc.kind)&&!doc.dueDate)errors.push('Enter a due date.');
 }
 return errors;
}
export function safeFilePart(s){return String(s||'document').replace(/[^a-zA-Z0-9._-]+/g,'-').replace(/-+/g,'-').slice(0,90)};
