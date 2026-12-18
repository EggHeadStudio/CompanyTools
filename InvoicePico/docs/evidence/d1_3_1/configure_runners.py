"""Keep old runners/evidence intact; execute their complete lists on final source."""
from pathlib import Path
HERE=Path(__file__).resolve().parent;APP=HERE.parents[2]
for name in ['browser_i18n_a2.py','browser_i18n_a3_1.py','browser_i18n_a3_2.py']:
 p=APP/'tests'/name;s=p.read_text(encoding='utf-8');s=s.replace("import('./src/i18n.js')","import('./tests/reviewed_i18n_lookup.mjs')");p.write_text(s,encoding='utf-8')
s=(APP/'tests/run_d1_2_acceptance.py').read_text(encoding='utf-8')
s=s.replace('D.1.2 final-runtime','D.1.3.1 final-runtime').replace("OUT=ROOT/'docs/evidence/d1_2/final'","OUT=ROOT/'docs/evidence/d1_3_1/final'")
s=s.replace('assert len(scripts)==50',"scripts+=['browser_d1_3_1_linguistic_ui.py','browser_d1_3_1_language_switch.py','browser_d1_3_1_document_language.py']\nassert len(scripts)==53")
s=s.replace('/50]', '/53]').replace('len(results)==50','len(results)==53').replace('PASS all 50 browser','PASS all 53 browser')
s=s.replace("'INVOICEPICO_UNIFIED_STATUS_OUTPUT':str(OUT/'unified')","'INVOICEPICO_UNIFIED_STATUS_OUTPUT':str(OUT/'unified'),'INVOICEPICO_UX_OUTPUT':str(OUT/'ux'),'INVOICEPICO_WORKFLOW_OUTPUT':str(OUT/'workflows'),'INVOICEPICO_D131_OUTPUT':str(OUT/'focused')")
s=s.replace("helper_sha=hashlib.sha256((ROOT/'tests/ux_controls.py').read_bytes()).hexdigest()","helper_sha=hashlib.sha256(b''.join((ROOT/'tests'/name).read_bytes() for name in ['ux_controls.py','reviewed_i18n_lookup.mjs','reviewed_translation_expectations.mjs','d1_3_1_browser_support.py'])).hexdigest()")
(APP/'tests/run_d1_3_1_acceptance.py').write_text(s,encoding='utf-8')
s=(APP/'tests/run_d1_2_matrix.py').read_text(encoding='utf-8').replace("OUT=ROOT/'docs/evidence/d1_2/final/matrix'","OUT=ROOT/'docs/evidence/d1_3_1/final/matrix'")
(APP/'tests/run_d1_3_1_matrix.py').write_text(s,encoding='utf-8')
print('Configured 53-suite runner and complete current matrix; no detection exclusions added')
