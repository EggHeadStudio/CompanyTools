"""Update historical expectations only for explicitly reviewed catalog changes."""
import json,subprocess,tempfile,zipfile
from pathlib import Path
HERE=Path(__file__).resolve().parent;APP=HERE.parents[2]
if not (HERE/'baseline/all-locale-values.json').exists():
 with tempfile.TemporaryDirectory(prefix='d131-baseline-catalog-') as name:
  directory=Path(name).resolve()
  with zipfile.ZipFile(HERE/'baseline/source.zip') as archive:
   assert all((directory/x.filename).resolve().is_relative_to(directory) for x in archive.infolist());archive.extractall(directory)
  # Node recognises the source snapshot's ES modules using this temporary marker.
  (directory/'package.json').write_text('{"type":"module"}',encoding='utf-8')
  module=(directory/'InvoicePico/src/i18n.js').as_uri()
  script="import * as m from "+json.dumps(module)+";const out={};for(const {code} of m.LANGUAGES){out[code]={};for(const key of m.TRANSLATION_SOURCE_KEYS)out[code][key]=m.t(key,code)}console.log(JSON.stringify(out))"
  output=subprocess.check_output(['node','--input-type=module','-e',script],encoding='utf-8')
  (HERE/'baseline/all-locale-values.json').write_text(output,encoding='utf-8')
for name,source in [('c1_storage_health.test.mjs','C1_TRANSLATIONS'),('c2_encrypted_backup.test.mjs','C2_TRANSLATIONS')]:
 p=APP/'tests'/name;s=p.read_text(encoding='utf-8')
 before='assert.equal(t(key,code),'+source+'[code][key])';after='assert.equal(t(key,code),reviewedExpectation(key,code,'+source+'[code][key]))'
 assert s.count(before)==1;s=s.replace(before,after);s="import {reviewedExpectation} from './reviewed_translation_expectations.mjs';\n"+s;p.write_text(s,encoding='utf-8')
p=APP/'tests/d1_1_product_quality.test.mjs';s=p.read_text(encoding='utf-8');s="import {reviewedExpectation} from './reviewed_translation_expectations.mjs';\n"+s;s=s.replace('1171','1173').replace('assert.equal(t(key,locale),expected,','assert.equal(t(key,locale),reviewedExpectation(key,locale,expected),').replace("assert.equal(t(key,'en'),key)","assert.equal(t(key,'en'),reviewedExpectation(key,'en',key))");p.write_text(s,encoding='utf-8')
for name in ['c3_core_integration.test.mjs','browser_c4_update.py']:
 p=APP/'tests'/name;s=p.read_text(encoding='utf-8');assert '1171' in s;p.write_text(s.replace('1171','1173'),encoding='utf-8')
p=APP/'tests/browser_i18n_a3_1.py';s=p.read_text(encoding='utf-8');s=s.replace("trim()==='Clients'","trim()==='Customers'");p.write_text(s,encoding='utf-8')
print('Saved full original 23-locale values and updated explicit superseded expectations')
