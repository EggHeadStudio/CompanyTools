from pathlib import Path
import json,sys
root=Path(__file__).resolve().parent
j=json.loads((root/'baseline/inventory.json').read_text(encoding='utf-8'));es=j['entries'];start,end=map(int,sys.argv[1:])
for i in range((start-1)*2,end*2,2):
 a,b=es[i:i+2];line=a['id'][:4]+' '+json.dumps(a['key'],ensure_ascii=False)
 if a['value']!=a['key']:line+=' | EN '+json.dumps(a['value'],ensure_ascii=False)
 line+=' | FI '+json.dumps(b['value'],ensure_ascii=False)
 line+=' | '+b['category']+' '+','.join(b['contexts']['catalogModules'])
 print(line)
