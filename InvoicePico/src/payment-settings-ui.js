/* Move existing controls without rebuilding them or changing their values/validation. */
import {disclosure} from './workspace-ux.js';
export function organizePaymentSettings(form,label,message){
 const body=form?.querySelector('[data-ux-section="payment"] > .ux-disclosure-body');
 if(!body||body.dataset.paymentOrganized)return;
 body.dataset.paymentOrganized='true';
 const intro=document.createElement('p');intro.className='helptext full';intro.dataset.i18nKey=message.account;intro.textContent=label(message.account).text;body.prepend(intro);
 const profile=form.querySelector('[name="paymentProfileCountry"]')?.closest('.field');
 if(profile){const text=document.createElement('span');text.className='helptext';text.dataset.i18nKey=message.profile;text.textContent=label(message.profile).text;profile.append(text)}
 const agreement=form.querySelector('[data-ux-section="swedish-agreement"]');
 if(agreement){
  agreement.classList.add('full');
  const destination=form.querySelector('[name="bankgiro"]')?.closest('.field');
  const warning=[...body.querySelectorAll(':scope > .helptext')].find(e=>e!==intro);
  if(destination)agreement.querySelector('.ux-disclosure-body').prepend(destination);
  if(warning)agreement.querySelector('.ux-disclosure-body').append(warning);
  const hint=document.createElement('p');hint.className='helptext full';hint.dataset.i18nKey='Swedish OCR is available only with the SE profile, a Bankgiro destination, SEK currency and configured agreement.';hint.textContent=label(hint.dataset.i18nKey).text;agreement.querySelector('.ux-disclosure-body').prepend(hint);
  const refresh=()=>{const profileValue=form.querySelector('[name="paymentProfileCountry"]')?.value;
   // A selected Swedish profile offers the relevant controls immediately. Never close
   // a section on profile changes: it may contain focus or partially entered values.
   if(profileValue==='SE')agreement.open=true;
  };form.addEventListener('change',refresh);refresh();
 }
 const references=disclosure('reference-help',label('Payment reference'));
 for(const key of [message.references,message.documents]){const p=document.createElement('p');p.className='helptext';p.dataset.i18nKey=key;p.textContent=label(key).text;references.body.append(p)}
 references.section.classList.add('full');body.append(references.section);
 const reset=form.querySelector('[data-action="reset-payment-settings"]')?.closest('.field');if(reset)body.append(reset);
}
export function organizeDocumentPayments(form,label,message){
 const card=form?.querySelector('.payment-reference-card');if(!card||card.dataset.paymentOrganized)return;card.dataset.paymentOrganized='true';
 const note=document.createElement('p');note.className='helptext';note.dataset.i18nKey=message.references;note.textContent=label(message.references).text;card.querySelector('.editor-card-head')?.after(note);
 const grid=card.querySelector('.form-grid'),profile=card.querySelector('[data-payment-profile-field]')?.closest('.field');if(grid&&profile)grid.prepend(profile);
 const mode=card.querySelector('[data-se-ocr-mode]')?.closest('.field');
 if(mode){const advanced=disclosure('document-swedish-agreement',label('Bankgirot OCR agreement'));advanced.section.classList.add('full');grid.append(advanced.section);advanced.body.append(mode)}
 for(const node of [...form.querySelectorAll('.finnish-payment-code-card,.epc-qr-card')]){
  if(node.parentElement.matches('.ux-disclosure-body')&&node.parentElement.parentElement.dataset.uxSection!=='payment')continue;
  const key=node.classList.contains('finnish-payment-code-card')?'Finnish payment codes':'EPC SEPA payment QR',group=disclosure(node.classList.contains('finnish-payment-code-card')?'finnish-codes':'epc-code',label(key));node.before(group.section);group.body.append(node);
 }
}
