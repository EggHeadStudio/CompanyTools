/* One-time, reviewable source edit. Not shipped. Existing catalog values are preserved. */
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
const HERE=path.dirname(fileURLToPath(import.meta.url)),APP=path.resolve(HERE,'../../..');
const read=n=>fs.readFileSync(path.join(APP,n),'utf8'),write=(n,s)=>fs.writeFileSync(path.join(APP,n),s);
const baseline=JSON.parse(read('docs/evidence/d1_4_1/baseline/all-locale-values.json'));
const brandKeys=Object.keys(baseline.en).filter(k=>/InvoicePico|EggHeadStudio|Company Tools/.test(k));
const brandTemplates=Object.fromEntries(Object.entries(baseline).map(([locale,entries])=>[locale,Object.fromEntries(brandKeys.map(key=>[key,entries[key].replaceAll('InvoicePico','{product}').replaceAll('EggHeadStudio','{studio}').replaceAll('Company Tools','{family}')]))]));
write('src/i18n-display-branding.js','/* Explicit complete-message templates. Stable source keys and shipped wording retained. */\nexport const DISPLAY_BRAND_MESSAGES='+JSON.stringify(brandTemplates,null,2)+';\n');
let src=read('src/i18n.js');src="import {DISPLAY_BRAND_MESSAGES} from './i18n-display-branding.js';\nimport {materializeBrandMessages} from './display-branding.js';\nimport {D1_4_1_TRANSLATIONS} from './i18n-d1-4-1.js';\n"+src;
src=src.replace('const REVERSE=','for(const [locale,entries] of Object.entries(D1_4_1_TRANSLATIONS))Object.assign(COMMON[locale],entries);\nfor(const [locale,entries] of Object.entries(materializeBrandMessages(DISPLAY_BRAND_MESSAGES)))Object.assign(COMMON[locale],entries);\nconst REVERSE=');write('src/i18n.js',src);
src=read('src/app.js');src="import {DISPLAY_BRANDING,displayMetadata} from './display-branding.js';\nimport {DEMO_TIER_PRESENTATION} from './tier-presentation.js';\nimport {organizePaymentSettings,organizeDocumentPayments} from './payment-settings-ui.js';\nimport {PAYMENT_EXPLANATIONS} from './i18n-d1-4-1.js';\n"+src;
const start=src.indexOf('const plans=[['),end=src.indexOf('\nfunction priceCard',start);if(start<0||end<0)throw Error('Missing tier declaration');src=src.slice(0,start)+'const plans=DEMO_TIER_PRESENTATION;'+src.slice(end);
src=src.replace('data-no-i18n>InvoicePico<span','data-no-i18n>${h(DISPLAY_BRANDING.product)}<span').replaceAll('data-no-i18n>Company Tools &middot; EggHeadStudio','data-no-i18n>${h(DISPLAY_BRANDING.family)} &middot; ${h(DISPLAY_BRANDING.studio)}').replaceAll('data-no-i18n>InvoicePico &middot; Company Tools','data-no-i18n>${h(DISPLAY_BRANDING.product)} &middot; ${h(DISPLAY_BRANDING.family)}').replaceAll('data-no-i18n>EggHeadStudio.</span>','data-no-i18n>${h(DISPLAY_BRANDING.studio)}.</span>').replaceAll('data-no-i18n>EggHeadStudio Company Tools','data-no-i18n>${h(DISPLAY_BRANDING.studio)} ${h(DISPLAY_BRANDING.family)}').replaceAll('data-no-i18n>InvoicePico</span>','data-no-i18n>${h(DISPLAY_BRANDING.product)}</span>').replaceAll('data-no-i18n>INVOICEPICO / </span>','data-no-i18n>${h(DISPLAY_BRANDING.product.toUpperCase())} / </span>').replaceAll('INVOICEPICO / COMPANY TOOLS','${h(DISPLAY_BRANDING.product.toUpperCase())} / ${h(DISPLAY_BRANDING.family.toUpperCase())}');
src=src.replace("}InvoicePico | Company Tools`","}${displayMetadata().appTitle}`");
// Reuse existing selectors/handlers; grouping only moves the original nodes.
src=src.replace("  const danger=document.querySelector('[data-action=\"delete-workspace\"]')", "  organizePaymentSettings(form,uxLabel,PAYMENT_EXPLANATIONS);\n  const danger=document.querySelector('[data-action=\"delete-workspace\"]')");
src=src.replace("  const visibility=form.querySelector('.document-field-visibility');", "  organizeDocumentPayments(form,uxLabel,PAYMENT_EXPLANATIONS);\n  const visibility=form.querySelector('.document-field-visibility');");
// Refreshes replace just the reference card: reapply presentation to that new card.
src=src.replace("card.outerHTML=paymentReferenceFields(doc);const epcCard", "card.outerHTML=paymentReferenceFields(doc);organizeDocumentPayments(document.querySelector('.editor-form'),uxLabel,PAYMENT_EXPLANATIONS);associateFieldLabels(root);const epcCard");
// Keep demo choice descriptions tied to the same actual distinguishing features.
src=src.replace('plans.map(([id,name,desc])=>`<button class="demo-card"','plans.map(([id,name,desc,...features])=>`<button class="demo-card"');
src=src.replace("${txSpan(desc)} &middot; ${txSpan('demo only, no purchase price')}","${features.slice(0,id==='simple'?2:3).map(txSpan).join(' · ')} &middot; ${txSpan('demo only, no purchase price')}");
write('src/app.js',src);
src=read('src/app-config.js').replace("version:'0.9.44'","version:'0.9.45'").replace("import {defineAppConfig}","import {DISPLAY_BRANDING} from './display-branding.js';\nimport {defineAppConfig}").replace("displayName:'InvoicePico'","displayName:DISPLAY_BRANDING.product");write('src/app-config.js',src);
src=read('sw.js').replaceAll('0.9.44','0.9.45').replace("'./src/app-config.js'","'./src/display-branding.js','./src/i18n-display-branding.js','./src/tier-presentation.js','./src/payment-settings-ui.js','./src/i18n-d1-4-1.js','./src/app-config.js'");write('sw.js',src);
const pkg=JSON.parse(read('package.json'));pkg.scripts.check='node --check src/display-branding.js && node --check src/i18n-display-branding.js && node --check src/tier-presentation.js && node --check src/payment-settings-ui.js && node --check src/i18n-d1-4-1.js && '+pkg.scripts.check;write('package.json',JSON.stringify(pkg,null,2)+'\n');
console.log('Implemented explicit branding templates:',brandKeys.length,'sources ×',Object.keys(baseline).length,'locales; grouped existing payment controls; corrected tier presentation.');
