/* Display text only. Never import this configuration into persistence or identity code. */
import {interpolate} from '../../CompanyToolsCore/src/v1/i18n.js';
import {escapeHtml} from '../../CompanyToolsCore/src/v1/ui.js';
export const DISPLAY_BRANDING=Object.freeze({product:'InvoicePico',family:'Company Tools',studio:'EggHeadStudio'});
export function displayMetadata(brand=DISPLAY_BRANDING){
 return Object.freeze({title:`${brand.product} — ${brand.family}`,appTitle:`${brand.product} | ${brand.family}`,shortName:brand.product,description:`${brand.product} — beautiful, private invoices, quotes, receipts and business documents. Built by ${brand.studio} ${brand.family}.`,socialTitle:`${brand.product} | Business documents, beautifully simple`});
}
// Complete, locale-specific templates are explicitly catalogued. No substring replacement,
// user data transformation, mutable preference or second translation lookup is performed.
export function materializeBrandMessages(templates,brand=DISPLAY_BRANDING){
 return Object.fromEntries(Object.entries(templates).map(([locale,messages])=>[locale,Object.fromEntries(Object.entries(messages).map(([key,message])=>[key,interpolate(message,brand)]))]));
}
export function publicRootDisplayDocument(brand=DISPLAY_BRANDING){return `<!doctype html><html lang="en"><meta charset="utf-8"><meta http-equiv="refresh" content="0;url=./InvoicePico/"><title>${escapeHtml(brand.family)}</title><a href="./InvoicePico/">Open ${escapeHtml(brand.product)}</a></html>`}
