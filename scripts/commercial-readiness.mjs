/* Node-only preflight. It cannot certify legal decisions, authorize users or
 * activate services. D.1 deliberately has no commercial PASS path. */
import {readFile,readdir,lstat} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {COMMERCIAL_STATE,commercialStateReadiness} from '../InvoicePico/src/release-readiness.js';
import {BILLING_CONFIG} from '../InvoicePico/src/stripe.js';
import {INVOICEPICO_CONFIG} from '../InvoicePico/src/app-config.js';
export const ROOT = path.resolve(fileURLToPath(new URL('../',import.meta.url)));
export const PUBLIC_ROOT_DOCUMENT = '<!doctype html><html lang="en"><meta charset="utf-8"><meta http-equiv="refresh" content="0;url=./InvoicePico/"><title>Company Tools</title><a href="./InvoicePico/">Open InvoicePico</a></html>';
export const REQUIRED_RELEASE_DOCUMENTS = Object.freeze(['D_COMMERCIAL_DECISION_REGISTER.md','D_OWNER_DECISIONS_REQUIRED.md','PRODUCT_NAME_CLEARANCE_FRAMEWORK.md','D_MARKET_SCOPE_AND_CLAIMS_MATRIX.md','D_PRODUCTION_ARCHITECTURE_FOUNDATION.md','D_PRODUCTION_SECURITY_DECISIONS.md','D_2_STAGING_IMPLEMENTATION_HANDOFF.md','LEGAL_RELEASE_CHECKLIST.md','PRIVACY_PROCESSING_REGISTER.md','THIRD_PARTY_SERVICES_AND_TRANSFERS.md','COMMERCIAL_RELEASE_BLOCKERS.md']);
const SECRET_PATTERNS = [/\b(?:sk|rk)_(?:live|test)_[a-zA-Z0-9]{12,}/,/\bwhsec_[a-zA-Z0-9]{12,}/,/-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----/,/"private_key"\s*:\s*"[^"\n]*\\n/,/\bAKIA[0-9A-Z]{16}\b/,/\b(?:ghp_|github_pat_)[a-zA-Z0-9_]{20,}/];
export function sensitiveContent(source) { return SECRET_PATTERNS.some(pattern => pattern.test(source)); }
function allowedPublicPath(name) {
  if (/(?:^|\/)(?:docs|tests?|fixtures?|integrations|scripts|release|node_modules|\.git)(?:\/|$)/i.test(name) || /(?:^|\/)(?:\.env(?:\..*)?|wrangler[^/]*|commercial-evidence[^/]*|.*\.(?:ipbackup|pem|key|p12|pfx|map))$/i.test(name)) return false;
  return name === 'index.html' || /^InvoicePico\/(?:index\.html|styles\.css|sw\.js|manifest\.webmanifest)$/.test(name) || /^InvoicePico\/(?:src|assets|locales)\//.test(name) || /^CompanyToolsCore\/src\//.test(name);
}
export async function inspectPublicTree(directory, {artifact = true,sourceRoot = ROOT} = {}) {
  const findings = []; let scannedFiles = 0;
  async function visit(dir) {
    for (const entry of await readdir(dir,{withFileTypes:true})) {
      const file = path.join(dir,entry.name), name = path.relative(directory,file).split(path.sep).join('/');
      if ((await lstat(file)).isSymbolicLink()) { findings.push({code:'symbolic-link',file:name}); continue; }
      if (entry.isDirectory()) { await visit(file); continue; }
      scannedFiles++;
      if (artifact && !allowedPublicPath(name)) findings.push({code:'non-public-file',file:name});
      if (artifact && name === 'index.html' && await readFile(file,'utf8') !== PUBLIC_ROOT_DOCUMENT) findings.push({code:'artifact-source-mismatch',file:name});
      if (artifact && name !== 'index.html' && allowedPublicPath(name)) {
        // Never assess current source flags while publishing different bytes.
        // Compare without importing/executing an artifact's JavaScript.
        try {
          const hash = bytes => createHash('sha256').update(bytes).digest('hex');
          if (hash(await readFile(file)) !== hash(await readFile(path.join(sourceRoot,name)))) findings.push({code:'artifact-source-mismatch',file:name});
        } catch { findings.push({code:'unexpected-artifact-file',file:name}); }
      }
      if (/\.(?:js|mjs|json|jsonc|html|css|svg|txt|xml|webmanifest|ya?ml|env)$/i.test(name) || entry.name === '.env') {
        if (sensitiveContent(await readFile(file,'utf8'))) findings.push({code:'credential-pattern',file:name});
      }
    }
  }
  await visit(directory);
  if (artifact) for (const name of ['index.html','InvoicePico/index.html','InvoicePico/styles.css','InvoicePico/sw.js','InvoicePico/manifest.webmanifest','InvoicePico/src/app-config.js','InvoicePico/src/release-readiness.js','InvoicePico/src/stripe.js','CompanyToolsCore/src/v1/index.js']) {
    try { if (!(await lstat(path.join(directory,name))).isFile()) throw Error(); } catch { findings.push({code:'missing-artifact-file',file:name}); }
  }
  return {findings,scannedFiles};
}
export async function checkCommercialReadiness({root=ROOT,state=COMMERCIAL_STATE,artifact=null} = {}) {
  const readiness = commercialStateReadiness(state), safetyIssues = [], prerequisites = [];
  if (!readiness.demoSafe) safetyIssues.push('invalid-or-unsafe-demo-release-state');
  if (BILLING_CONFIG.enabled || BILLING_CONFIG.firebaseEnabled || BILLING_CONFIG.apiBase) safetyIssues.push('active-integration-in-static-demo');
  const workflow = await readFile(path.join(ROOT,'.github/workflows/deploy.yml'),'utf8');
  if (!/^\s+run: node scripts\/build-static\.mjs publish\s*$/m.test(workflow) || !/^\s+run: node scripts\/check-commercial-readiness\.mjs --demo --artifact publish\s*$/m.test(workflow)) safetyIssues.push('demo-deployment-contract-missing');
  const worker = await readFile(path.join(ROOT,'InvoicePico/sw.js'),'utf8');
  if (!worker.includes(`const CACHE = 'invoicepico-shell-v${INVOICEPICO_CONFIG.version}'`)) safetyIssues.push('shell-config-version-mismatch');
  if (INVOICEPICO_CONFIG.id !== 'invoicepico' || INVOICEPICO_CONFIG.storage.databaseName !== 'invoicepico-local-v1' || INVOICEPICO_CONFIG.storage.schemaVersion !== 1 || INVOICEPICO_CONFIG.backup.format !== 'invoicepico.encrypted-backup' || JSON.stringify(INVOICEPICO_CONFIG.backup.versions) !== '[1,2]') safetyIssues.push('persisted-identity-changed');
  for (const name of REQUIRED_RELEASE_DOCUMENTS) {
    try { if (!(await readFile(path.join(root,'InvoicePico/docs',name),'utf8')).trim()) prerequisites.push(`empty-release-document:${name}`); }
    catch { prerequisites.push(`missing-release-document:${name}`); }
  }
  // Inspect the files that the assembler actually publishes, not all private
  // decision material or a browser preference masquerading as evidence.
  let scannedFiles = 0;
  if (artifact) {
    const scan = await inspectPublicTree(path.resolve(artifact)); scannedFiles += scan.scannedFiles;
    safetyIssues.push(...scan.findings.map(item => `${item.code}:${item.file}`));
  } else {
    for (const name of ['InvoicePico/src','InvoicePico/assets','CompanyToolsCore/src']) {
      const scan = await inspectPublicTree(path.join(root,name),{artifact:false});scannedFiles += scan.scannedFiles;
      safetyIssues.push(...scan.findings.map(item => `${item.code}:${name}/${item.file}`));
    }
    for (const name of ['InvoicePico/index.html','InvoicePico/styles.css','InvoicePico/sw.js','InvoicePico/manifest.webmanifest']) if (sensitiveContent(await readFile(path.join(root,name),'utf8'))) safetyIssues.push(`credential-pattern:${name}`);
  }
  const reasons = [...readiness.reasons,...prerequisites,...safetyIssues];
  return {commercialRelease:'BLOCKED',demoSafety:safetyIssues.length?'FAIL':'PASS',releaseChannel:state?.releaseChannel??'INVALID',commercialReleaseApproved:state?.commercialReleaseApproved===true,productionAuthentication:'NOT_IMPLEMENTED',liveBilling:'DISABLED',productionActivationImplemented:false,reasons,safetyIssues,prerequisites,scannedFiles,scope:'Local source/artifact preflight only; no approval authenticity, Git history, live hosting or external service certification.'};
}
export async function assertDemoPublication(artifact) {
  const result = await checkCommercialReadiness({artifact});
  if (result.demoSafety !== 'PASS') throw new Error(`Unsafe demo publication: ${result.safetyIssues.join(', ')}`);
  return result;
}
