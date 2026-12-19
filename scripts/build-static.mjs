/* One static artifact assembler for CI and browser simulations. No runtime bundler. */
import {cp,mkdir,readdir,readFile,writeFile,lstat} from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath,pathToFileURL} from 'node:url';
import {assertDemoPublication,PUBLIC_ROOT_DOCUMENT} from './commercial-readiness.mjs';
import {brandedStaticDocuments,brandedServiceWorker} from './display-metadata.mjs';
export const REPOSITORY=path.resolve(fileURLToPath(new URL('../',import.meta.url)));
async function assertNoSymlinks(directory){for(const entry of await readdir(directory,{withFileTypes:true})){const full=path.join(directory,entry.name);if((await lstat(full)).isSymbolicLink())throw Error('Static input contains a symbolic link');if(entry.isDirectory())await assertNoSymlinks(full);}}
export async function buildStatic(destination){
  const out=path.resolve(destination);
  // Never delete/replace an existing directory. Callers provide an empty artifact location.
  await mkdir(out,{recursive:true});if((await readdir(out)).length)throw Error('Static destination must be empty');
  const app=path.join(REPOSITORY,'InvoicePico'),target=path.join(out,'InvoicePico');await mkdir(target);
  for(const name of ['src','assets']){await assertNoSymlinks(path.join(app,name));await cp(path.join(app,name),path.join(target,name),{recursive:true});}
  for(const name of ['index.html','styles.css','sw.js','manifest.webmanifest'])await cp(path.join(app,name),path.join(target,name));
  const branded=brandedStaticDocuments(await readFile(path.join(target,'index.html'),'utf8'),JSON.parse(await readFile(path.join(target,'manifest.webmanifest'),'utf8')));
  await writeFile(path.join(target,'index.html'),branded.html);await writeFile(path.join(target,'manifest.webmanifest'),JSON.stringify(branded.manifest,null,2)+'\n');
  await writeFile(path.join(target,'sw.js'),brandedServiceWorker(await readFile(path.join(target,'sw.js'),'utf8')));
  try{await lstat(path.join(app,'locales'));await assertNoSymlinks(path.join(app,'locales'));await cp(path.join(app,'locales'),path.join(target,'locales'),{recursive:true});}catch(error){if(error.code!=='ENOENT')throw error;}
  const core=path.join(REPOSITORY,'CompanyToolsCore','src');await assertNoSymlinks(core);await cp(core,path.join(out,'CompanyToolsCore','src'),{recursive:true});
  await writeFile(path.join(out,'index.html'),PUBLIC_ROOT_DOCUMENT);
  const inspect=async directory=>{for(const entry of await readdir(directory,{withFileTypes:true})){const full=path.join(directory,entry.name);if(entry.isDirectory()){await inspect(full);continue;}if(!entry.name.endsWith('.js')||full.includes(path.sep+'vendor'+path.sep))continue;const source=await readFile(full,'utf8');for(const match of source.matchAll(/(?:^\s*(?:import|export)\s+[^;\n]*?\sfrom\s*|^\s*import\s*)['"]([^'"]+)['"]/gm)){const specifier=match[1];if(!specifier.startsWith('.'))throw Error(`Non-local module import in artifact: ${specifier} in ${full}`);const resolved=path.resolve(path.dirname(full),specifier);if(!resolved.startsWith(out+path.sep))throw Error('Import escapes artifact');await lstat(resolved);}}};
  await inspect(out);await assertDemoPublication(out);return out;
}
if(process.argv[1]&&pathToFileURL(path.resolve(process.argv[1])).href===import.meta.url){const result=await buildStatic(process.argv[2]||path.join(REPOSITORY,'publish'));process.stdout.write(`Static artifact ready: ${result}\n`);}
