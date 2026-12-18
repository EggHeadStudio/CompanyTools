/* UI state only. No financial calculations, persisted workspace fields or schema changes. */
const LINE_KEYS=['id','description','quantity','unit','price','taxRate','discount'];
export const initialLineSnapshot=line=>Object.fromEntries(LINE_KEYS.map(key=>[key,line?.[key]]));
export function canReplaceInitialLine(lines,marker){
 return !!marker?.line&&typeof marker.line==='object'&&!marker.edited&&lines?.length===1&&LINE_KEYS.every(key=>lines[0][key]===marker.line[key]);
}
const markerKey=(id,scope)=>'invoicepico.initial-line.'+scope+'.'+id;
export function rememberInitialLine(doc,storage,scope=''){
 try{(storage??globalThis.sessionStorage).setItem(markerKey(doc.id,scope),JSON.stringify({line:initialLineSnapshot(doc.lines[0]),edited:false}))}catch{/* Unavailable UI storage must conservatively preserve rows. */}
}
export function readInitialLine(doc,storage,scope=''){
 try{return JSON.parse((storage??globalThis.sessionStorage).getItem(markerKey(doc.id,scope))||'null')}catch{return null}
}
export function markInitialLineEdited(doc,storage,scope=''){
 try{storage??=globalThis.sessionStorage;const marker=readInitialLine(doc,storage,scope);if(marker){marker.edited=true;storage.setItem(markerKey(doc.id,scope),JSON.stringify(marker))}}catch{}
}
export function forgetInitialLine(doc,storage,scope=''){try{(storage??globalThis.sessionStorage).removeItem(markerKey(doc.id,scope))}catch{}}

export function disclosure(key,label,open=false){
 const section=document.createElement('details');section.className='ux-disclosure';section.dataset.uxSection=key;section.open=open;
 const summary=document.createElement('summary');summary.dataset.i18nKey=label.key;summary.textContent=label.text;section.append(summary);
 const body=document.createElement('div');body.className='ux-disclosure-body';section.append(body);return {section,body};
}
export function groupSettingsForm(form,labels){
 if(!form||form.querySelector('[data-ux-section]'))return;
 const groups={};
 for(const key of ['company','payment','appearance','region','advanced']){
  groups[key]=disclosure(key,labels[key],key==='company');groups[key].body.classList.add('form-grid');
 }
 const payment=new Set(['bank','bankgiro','iban','bic','paymentProfileCountry','swedishOcrMode','swedishOcrLengths']);
 const region=new Set(['currency','locale','defaultDocumentLanguage']);
 const company=new Set(['name','email','address','postalCode','city','country','vatId','registration','phone','website','defaultTax']);
 const advanced=new Set(['taxJurisdiction']);
 const fields=[...form.querySelectorAll('.field')].filter(el=>!el.parentElement.closest('.field'));
 for(const node of fields){
  const control=node.querySelector('input,select,textarea'),name=control?.name;
  const key=payment.has(name)||node.querySelector('[data-action="reset-payment-settings"]')?'payment':region.has(name)?'region':company.has(name)?'company':advanced.has(name)||!control?'advanced':'appearance';
  if(node.querySelector('[data-action="reset-payment-settings"]'))node.classList.add('full');
  groups[key].body.append(node);
 }
 const logo=form.querySelector('.logo-upload');if(logo){logo.classList.add('full');groups.appearance.body.prepend(logo)}
 // Keep payment explanations beside their original controls, with no second form.
 for(const el of [...form.querySelectorAll('.helptext.full')])if(!el.closest('[data-ux-section]'))groups.payment.body.append(el);
 const visibility=form.querySelector('.document-field-visibility');if(visibility){visibility.classList.add('full');groups.appearance.body.append(visibility)}
 for(const node of form.querySelectorAll('.field-group-title'))node.remove();
 const anchor=form.querySelector('.panel-head');
 for(const key of Object.keys(groups)){anchor.before(groups[key].section)}
 anchor.remove();
 for(const grid of [...form.querySelectorAll(':scope > .form-grid')])if(!grid.children.length)grid.remove();
}

export function wrapEditorSection(node,key,label,open=false){
 if(!node||node.closest(`[data-ux-section="${key}"]`))return;
 const group=disclosure(key,label,open);node.before(group.section);group.body.append(node);return group;
}
