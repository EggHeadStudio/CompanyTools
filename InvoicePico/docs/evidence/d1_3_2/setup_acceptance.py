"""Wire the new static pack into existing release and acceptance infrastructure."""
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
def edit(name,before,after):
 p=ROOT/name;s=p.read_text(encoding='utf-8');assert before in s,name;p.write_text(s.replace(before,after),encoding='utf-8')
edit('src/app-config.js',"version:'0.9.43'","version:'0.9.44'")
edit('sw.js','invoicepico-shell-v0.9.43','invoicepico-shell-v0.9.44')
edit('sw.js','const SHELL = [',"const SHELL = ['./src/i18n-d1-3-2.js',")
edit('package.json','node --check src/i18n-d1-3-1.js','node --check src/i18n-d1-3-2.js && node --check src/i18n-d1-3-1.js')
edit('tests/browser_in_memory.py',"'i18n-d1-3-1',","'i18n-d1-3-1','i18n-d1-3-2',")
# Reuse the full runner; keep its historical default and exact 53-suite set.
edit('tests/run_d1_3_1_acceptance.py',"OUT=ROOT/'docs/evidence/d1_3_1/final'","BATCH=os.environ.get('INVOICEPICO_ACCEPTANCE_BATCH','d1_3_1');assert BATCH in ['d1_3_1','d1_3_2'];OUT=ROOT/f'docs/evidence/{BATCH}/final'")
edit('tests/run_d1_3_1_acceptance.py','assert len(scripts)==53',"assert len(scripts)==53\nif BATCH=='d1_3_2':scripts+=['browser_d1_3_2_linguistic_ui.py','browser_d1_3_2_language_switch.py','browser_d1_3_2_document_language.py']\nTOTAL=len(scripts)")
edit('tests/run_d1_3_1_acceptance.py',"'INVOICEPICO_D131_OUTPUT':str(OUT/'focused')","'INVOICEPICO_D131_OUTPUT':str(OUT/'focused'),'INVOICEPICO_D132_OUTPUT':str(OUT/'et-sv')")
edit('tests/run_d1_3_1_acceptance.py','/53]', '/{TOTAL}]')
edit('tests/run_d1_3_1_acceptance.py','len(results)==53','len(results)==TOTAL')
edit('tests/run_d1_3_1_acceptance.py',"print('PASS all 53 browser suites, units/syntax, protected files and safe publication gates',flush=True)","print(f'PASS all {TOTAL} browser suites, units/syntax, protected files and safe publication gates',flush=True)")
edit('tests/run_d1_3_1_matrix.py',"OUT=ROOT/'docs/evidence/d1_3_1/final/matrix'","BATCH=os.environ.get('INVOICEPICO_ACCEPTANCE_BATCH','d1_3_1');assert BATCH in ['d1_3_1','d1_3_2'];OUT=ROOT/f'docs/evidence/{BATCH}/final/matrix'")
(HERE/'final').mkdir(exist_ok=True)
(HERE/'final/matrix-routes.json').write_bytes((ROOT/'docs/evidence/d1_3_1/final/matrix-routes.json').read_bytes())
