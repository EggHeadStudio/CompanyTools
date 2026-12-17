import path from 'node:path';
import {pathToFileURL} from 'node:url';
import {checkCommercialReadiness} from './commercial-readiness.mjs';
export async function main(args=process.argv.slice(2)) {
  let mode='commercial',json=false,artifact=null;
  for (let i=0;i<args.length;i++) {
    if (args[i]==='--demo') mode='demo';
    else if (args[i]==='--commercial') mode='commercial';
    else if (args[i]==='--json') json=true;
    else if (args[i]==='--artifact' && args[i+1] && !args[i+1].startsWith('--')) artifact=args[++i];
    else throw new Error('Usage: check-commercial-readiness.mjs [--demo|--commercial] [--json] [--artifact DIRECTORY]');
  }
  const result=await checkCommercialReadiness({artifact});
  process.stdout.write(json?JSON.stringify(result,null,2)+'\n':`Commercial release: ${result.commercialRelease}\nDemo publication safety: ${result.demoSafety}\n${result.reasons.map(reason=>`- ${reason}`).join('\n')}\n`);
  return mode==='demo'?(result.demoSafety==='PASS'?0:1):2;
}
if (process.argv[1] && pathToFileURL(path.resolve(process.argv[1])).href===import.meta.url) {
  try { process.exitCode=await main(); } catch { process.stderr.write('Release preflight failed; commercial activation remains blocked. Check arguments and source/artifact files.\n');process.exitCode=1; }
}
