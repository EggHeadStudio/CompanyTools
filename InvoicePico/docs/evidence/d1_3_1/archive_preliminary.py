"""Preserve pre-correction attempts; never count them as final-source acceptance."""
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;OUT=HERE/(sys.argv[1] if len(sys.argv)>1 else 'preliminary-before-reminder-fix');assert OUT.resolve().is_relative_to(HERE.resolve());OUT.mkdir(exist_ok=True)
paths=['full-run.log','full-resume.log','matrix-run.log','final/final-source.json','final/regression-results.json','final/unit-static-results.json','final/matrix/source.json','final/matrix/results.json','final/matrix/acceptance.json']
for group in range(3):paths.extend(f'final/matrix/group-{group}/'+name for name in ['I18N_SOURCE_AUDIT.json','result.json','browser.log'])
for name in paths:
 p=HERE/name
 if p.is_file():target=OUT/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(p.read_bytes())
stop=HERE/'final/stop-requested';assert stop.resolve().is_relative_to(HERE.resolve());stop.unlink()
(OUT/'README.txt').write_text('Preliminary attempts only, superseded by subsequent viewed PDF label/spacing corrections. Interrupted or runtime-invalidated matrix results are not final acceptance. Retained failures include obsolete display-label expectations; no detector was disabled.\n',encoding='utf-8')
print('Archived preliminary attempts; final full run must execute every suite and matrix group again')
