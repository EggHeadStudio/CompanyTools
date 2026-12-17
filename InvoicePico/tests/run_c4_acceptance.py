"""Run scoped C.3/C.2/C.1 and relevant A/B browser regressions on isolated browser profiles."""
import json, os, subprocess, sys, time
from pathlib import Path
PROJECT=Path(__file__).resolve().parents[1]
SCRIPTS=['browser_c2_backup_recovery.py','browser_c2_origin_migration.py','browser_c2_atomic_performance.py','browser_c2_localized_states.py','browser_c1_storage_reliability.py','browser_c1_localized_states.py','browser_i18n_a1.py','browser_i18n_a2.py','browser_i18n_a3_1.py','browser_i18n_a3_2.py','browser_i18n_a4_pdf.py','browser_b1_invoice_fields.py','browser_b2_1_payment_references.py','browser_b2_2_swedish_ocr.py','browser_b3_1_finnish_barcode.py','browser_b3_2_epc_qr.py','browser_b3_3_1_searchable_pdf.py','browser_b3_3_2_country_regulatory.py','browser_b4_1.py','browser_b4_1_pagination.py','browser_b4_2_payments.py','browser_b4_3_1_credit_notes.py','browser_b4_3_2_reminders.py','browser_b4_4_1_recurring.py','browser_b4_4_2_pdf_layout.py','browser_batch_004_1.py','browser_in_memory.py','browser_smoke.py','run_a4_offline_github_path.py','browser_c2_export_safety.py','browser_c3_core_integration.py','browser_c3_measure.py','browser_c4_reliability.py','browser_c4_full_recovery.py','browser_c4_update.py','browser_c4_performance.py']
results=[]
start_index=SCRIPTS.index(sys.argv[1]) if len(sys.argv)>1 else 0
env=os.environ.copy();env['C3_MEASURE_LABEL']='current';env['C3_MEASURE_OUTPUT']='docs/evidence/c4';env.setdefault('INVOICEPICO_TEST_URL','http://127.0.0.1:8766/InvoicePico/')
out=PROJECT/'docs'/'evidence'/'c4';out.mkdir(parents=True,exist_ok=True)
if start_index:
    prior=json.loads((out/'regression-results.json').read_text(encoding='utf-8'))
    results=[item for item in prior if item['exitCode']==0 and item['script'] in SCRIPTS[:start_index]]
    if len(results)!=start_index:raise SystemExit('Cannot resume: preceding acceptance results are incomplete')
for index,script in enumerate(SCRIPTS[start_index:],start_index+1):
    print(f'[{index}/{len(SCRIPTS)}] START {script}',flush=True);started=time.perf_counter()
    result=subprocess.run([sys.executable,'-X','utf8','-u',str(PROJECT/'tests'/script)],cwd=PROJECT,env=env,capture_output=True,text=True,encoding='utf-8',errors='replace')
    entry={'script':script,'exitCode':result.returncode,'seconds':round(time.perf_counter()-started,1)};results.append(entry)
    (out/'regression-results.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
    print(f'[{index}/{len(SCRIPTS)}] {"PASS" if result.returncode==0 else "FAIL"} {script} ({entry["seconds"]} s)',flush=True)
    lines=(result.stdout+'\n'+result.stderr).splitlines()
    for line in (lines if result.returncode else lines[-12:]):print(line,flush=True)
    if result.returncode:raise SystemExit(result.returncode)
print(f'PASS all {len(SCRIPTS)} C.4/C.3/C.2/C.1/A/B browser regression scripts',flush=True)
