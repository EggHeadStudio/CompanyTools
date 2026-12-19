/* Only named display metadata fields. Routes, manifest identity and artwork are untouched. */
import {readFile,writeFile} from 'node:fs/promises';
import {fileURLToPath,pathToFileURL} from 'node:url';
import path from 'node:path';
import {DISPLAY_BRANDING,displayMetadata} from '../InvoicePico/src/display-branding.js';
import {escapeHtml} from '../CompanyToolsCore/src/v1/ui.js';
export function brandedStaticDocuments(html,manifest,brand=DISPLAY_BRANDING){
 const meta=displayMetadata(brand),tag=(name,value)=>{
  const expression=new RegExp(`(<meta (?:name|property)="${name}" content=")[^"]*("\\s*\\/?>)`);
  if(!expression.test(html))throw Error('Missing display metadata field '+name);html=html.replace(expression,(_,a,b)=>a+escapeHtml(value)+b);
 };
 tag('apple-mobile-web-app-title',meta.shortName);tag('description',meta.description);tag('og:title',meta.socialTitle);
 html=html.replace(/<title>[^<]*<\/title>/u,()=>`<title>${escapeHtml(meta.title)}</title>`);
 html=html.replace(/(<span data-boot-brand>)[^<]*(<\/span>)/u,(_,a,b)=>a+escapeHtml(brand.product)+b);
 html=html.replace(/(<div class="noscript">)[^<]*(<\/div>)/u,(_,a,b)=>a+escapeHtml(`${brand.product} needs JavaScript to run. Your data remains in your browser.`)+b);
 return {html,manifest:{...manifest,name:meta.title,short_name:meta.shortName}};
}
export function brandedServiceWorker(source,brand=DISPLAY_BRANDING){
 if(!/^const OFFLINE_PRODUCT_NAME = .+;$/mu.test(source))throw Error('Missing offline display field');
 return source.replace(/^const OFFLINE_PRODUCT_NAME = .+;$/mu,()=>`const OFFLINE_PRODUCT_NAME = ${JSON.stringify(brand.product)};`);
}
if(process.argv[1]&&pathToFileURL(path.resolve(process.argv[1])).href===import.meta.url){
 const app=fileURLToPath(new URL('../InvoicePico/',import.meta.url)),file=n=>path.join(app,n),result=brandedStaticDocuments(await readFile(file('index.html'),'utf8'),JSON.parse(await readFile(file('manifest.webmanifest'),'utf8')));
 await writeFile(file('index.html'),result.html);await writeFile(file('manifest.webmanifest'),JSON.stringify(result.manifest,null,2)+'\n');await writeFile(file('sw.js'),brandedServiceWorker(await readFile(file('sw.js'),'utf8')));
}
