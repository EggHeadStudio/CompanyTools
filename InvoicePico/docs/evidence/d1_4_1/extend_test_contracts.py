"""Preserve historical assertions; explicitly account for four new complete messages."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
def edit(name,fn):
 p=ROOT/name;old=p.read_text(encoding='utf-8');new=fn(old);assert new!=old,name;p.write_text(new,encoding='utf-8')
for name in ['c3_core_integration.test.mjs','d1_1_product_quality.test.mjs']:
 edit('tests/'+name,lambda s:s.replace('1175','1179'))
for name in ['d1_3_1_localization_quality.test.mjs','d1_3_2_localization_quality.test.mjs']:
 def historical(s):
  s="import {PAYMENT_EXPLANATIONS} from '../src/i18n-d1-4-1.js';\nconst D141_KEYS=new Set(Object.values(PAYMENT_EXPLANATIONS));\n"+s
  s=s.replace('new Set(TRANSLATION_SOURCE_KEYS)','new Set(TRANSLATION_SOURCE_KEYS.filter(k=>!D141_KEYS.has(k)))')
  s=s.replace('assert.equal(TRANSLATION_SOURCE_KEYS.length,1175)','assert.equal(TRANSLATION_SOURCE_KEYS.length,1179)')
  s=s.replace('assert.equal(TRANSLATION_KEY_COUNTS[code],1175)','assert.equal(TRANSLATION_KEY_COUNTS[code],1179)')
  s=s.replace("if(!['et','sv'].includes(code))assert.equal(t(key,code),baseline[code][key])","if(!D141_KEYS.has(key)&&!['et','sv'].includes(code))assert.equal(t(key,code),baseline[code][key])")
  return s
 edit('tests/'+name,historical)
edit('tests/browser_c4_update.py',lambda s:s.replace("'keys':1175","'keys':1179"))
edit('tests/browser_in_memory.py',lambda s:s.replace("'app-config','release-readiness'","'display-branding','i18n-display-branding','tier-presentation','payment-settings-ui','i18n-d1-4-1','app-config','release-readiness'").replace("name in ['workspace-ux'","name in ['display-branding','i18n-display-branding','tier-presentation','payment-settings-ui','i18n-d1-4-1','workspace-ux'"))
for name in ['run_d1_3_1_acceptance.py','run_d1_3_1_matrix.py']:
 def extend(s):
  s=s.replace("['d1_3_1','d1_3_2']","['d1_3_1','d1_3_2','d1_4_1']")
  s=s.replace("if BATCH=='d1_3_2':","if BATCH in ['d1_3_2','d1_4_1']:")
  if name=='run_d1_3_1_acceptance.py':
   s=s.replace('TOTAL=len(scripts)',"if BATCH=='d1_4_1':scripts+=['browser_d1_4_1_product_ux.py']\nTOTAL=len(scripts)")
   s=s.replace("'INVOICEPICO_D132_OUTPUT':str(OUT/'et-sv')","'INVOICEPICO_D132_OUTPUT':str(OUT/'et-sv'),'INVOICEPICO_D141_OUTPUT':str(OUT/'product-ux')")
  return s
 edit('tests/'+name,extend)
print('Extended exact four-key contract, historical baseline subsets, module fixture and existing runners.')
