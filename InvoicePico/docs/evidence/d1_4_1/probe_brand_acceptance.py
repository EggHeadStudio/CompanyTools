"""Run the identical focused branding section without repeating the layout sweep."""
import os,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];sys.path.insert(0,str(ROOT/'tests'));test=ROOT/'tests/browser_d1_4_1_product_ux.py';source=test.read_text(encoding='utf-8');prefix=source[:source.index('with sync_playwright() as p:')];start=source.index(" ctx=browser.new_context(viewport={'width':1440,'height':1000},reduced_motion='reduce',accept_downloads=True,service_workers='block')");end=source.index(" (OUT/'acceptance.json')",start)
os.environ['INVOICEPICO_D141_OUTPUT']=str(HERE/'brand-only-probe');program=prefix+"with sync_playwright() as p:\n browser=p.chromium.launch(headless=True);results={}\n"+source[start:end]+" print('PASS identical synthetic-brand acceptance section',flush=True)\n";exec(compile(program,str(test),'exec'),{'__file__':str(test)})
