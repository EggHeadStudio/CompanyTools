"""One exact contextual copy expression; no catalog identity or user-data change."""
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent;APP=HERE.parents[2]
before='<strong><span>${h(t(name,interfaceLanguage))}</span> <span>${h(t(\'test workspace\',interfaceLanguage))}</span></strong>'
after='<strong><span>${h(t(name,interfaceLanguage))}</span> · <span>${h(t(\'test workspace\',interfaceLanguage))}</span></strong>'
p=APP/'src/app.js';s=p.read_text(encoding='utf-8');assert s.count(before)==1
p.write_text(s.replace(before,after),encoding='utf-8')
p=HERE/'app-context-replacements.json';patches=json.loads(p.read_text(encoding='utf-8'));assert len(patches)==5
patches[before]=after;p.write_text(json.dumps(patches,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Separated demo-tier proper labels from the translated workspace descriptor')
