"""Show actual values for direct contextual review; enumeration grants no approval."""
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
data=json.loads((HERE/'baseline-inventory.json').read_text(encoding='utf-8'));refs=json.loads((HERE/'baseline/all-locale-values.json').read_text(encoding='utf-8'));start,end=map(int,sys.argv[1:]);entries=data['entries']
for index in range(start-1,end):
 a,b=entries[index*2:index*2+2];key=a['key'];en=refs['en'][key]
 print(str(index+1).zfill(4)+' '+json.dumps(key,ensure_ascii=False)+(' EN='+json.dumps(en,ensure_ascii=False) if en!=key else '')+'\n ET='+json.dumps(a['value'],ensure_ascii=False)+'\n SV='+json.dumps(b['value'],ensure_ascii=False))
