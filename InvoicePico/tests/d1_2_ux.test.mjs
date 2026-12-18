import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {LANGUAGES,hasTranslation,t} from '../src/i18n.js';
import {initialLineSnapshot,canReplaceInitialLine,rememberInitialLine,readInitialLine,markInitialLineEdited,forgetInitialLine} from '../src/workspace-ux.js';
const line=()=>({id:'original',description:'',quantity:1,unit:'pcs',price:0,taxRate:25.5,discount:0});
test('only the exact initialized untouched single line can be replaced',()=>{
 const original=line(),marker={line:initialLineSnapshot(original),edited:false};
 assert.equal(canReplaceInitialLine([original],marker),true);
 for(const [key,value] of Object.entries({id:'different',description:'Free service',quantity:0,unit:'hours',price:5,taxRate:0,discount:10})){
  assert.equal(canReplaceInitialLine([{...original,[key]:value}],marker),false,key);
 }
 assert.equal(canReplaceInitialLine([original,line()],marker),false);
 assert.equal(canReplaceInitialLine([original],null),false);
 assert.equal(canReplaceInitialLine([original],{}),false);
 assert.equal(canReplaceInitialLine([original],{...marker,edited:true}),false);
});
test('restored workspace copies never inherit an original workspace initial-row marker',()=>{
 const entries=new Map(),storage={getItem:k=>entries.get(k),setItem:(k,v)=>entries.set(k,v),removeItem:k=>entries.delete(k)};
 const doc={id:'preserved-document-id',lines:[line()]};rememberInitialLine(doc,storage,'original-workspace');
 assert.equal(canReplaceInitialLine(doc.lines,readInitialLine(doc,storage,'original-workspace')),true);
 assert.equal(readInitialLine(doc,storage,'restored-workspace'),null);
});
test('explicit zero edits remain intentional through UI reload and language changes',()=>{
 const entries=new Map(),storage={getItem:k=>entries.get(k),setItem:(k,v)=>entries.set(k,v),removeItem:k=>entries.delete(k)};
 const doc={id:'draft',lines:[line()]};rememberInitialLine(doc,storage);
 assert.equal(canReplaceInitialLine(doc.lines,readInitialLine(doc,storage)),true);
 markInitialLineEdited(doc,storage);const reopened=JSON.parse(JSON.stringify(doc));
 assert.equal(canReplaceInitialLine(reopened.lines,readInitialLine(reopened,storage)),false);
 forgetInitialLine(doc,storage);assert.equal(readInitialLine(doc,storage),null);
});
test('unavailable or malformed UI storage never permits destructive replacement',()=>{
 const doc={id:'draft',lines:[line()]},blocked={getItem(){throw Error('blocked')},setItem(){throw Error('blocked')},removeItem(){throw Error('blocked')}};
 assert.doesNotThrow(()=>rememberInitialLine(doc,blocked));assert.equal(readInitialLine(doc,blocked),null);
 assert.doesNotThrow(()=>markInitialLineEdited(doc,blocked));assert.doesNotThrow(()=>forgetInitialLine(doc,blocked));
 assert.equal(readInitialLine(doc,{getItem:()=>'{broken'}),null);
});
test('a blocked sessionStorage getter cannot prevent invoice creation or later editing',()=>{
 const descriptor=Object.getOwnPropertyDescriptor(globalThis,'sessionStorage'),doc={id:'blocked-origin',lines:[line()]};
 Object.defineProperty(globalThis,'sessionStorage',{configurable:true,get(){throw new DOMException('Storage blocked','SecurityError')}});
 try{
  assert.doesNotThrow(()=>rememberInitialLine(doc));assert.equal(readInitialLine(doc),null);
  assert.doesNotThrow(()=>markInitialLineEdited(doc));assert.doesNotThrow(()=>forgetInitialLine(doc));
 }finally{if(descriptor)Object.defineProperty(globalThis,'sessionStorage',descriptor);else delete globalThis.sessionStorage}
});
test('all new section headings are translated in all 23 supported interface languages',()=>{
 assert.equal(LANGUAGES.length,23);
 for(const {code} of LANGUAGES)for(const key of ['Payment settings','Document appearance','Advanced settings']){
  assert.ok(hasTranslation(key,code),`${code}: ${key}`);assert.ok(t(key,code).trim());
  if(code!=='en')assert.notEqual(t(key,code),key,`${code}: English filler`);
 }
 assert.equal(t('Use the invoice currency','lt'),'Naudokite sąskaitos valiutą');
 assert.equal(t('Use the invoice currency','lv'),'Izmantojiet rēķina valūtu');
});
test('legacy canvas bank separator uses the same supported middle dot as searchable export',()=>{
 const source=readFileSync(new URL('../src/pdf.js',import.meta.url),'utf8');
 assert.ok(!source.includes("join(' ? ')"));
 assert.match(source,/org\.bic\?`BIC: \$\{org\.bic\}`:''\]\.filter\(Boolean\)\.join\(' · '\)/u);
});
