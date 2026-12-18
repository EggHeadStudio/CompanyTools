import json
from pathlib import Path
HERE=Path(__file__).resolve().parent;p=HERE/'translation-review.json';d=json.loads(p.read_text(encoding='utf-8'))
e=next(e for e in d['entries'] if e['id']=='0802:fi')
e.setdefault('contextAmendments',[]).append({'previousProposal':e['proposedReplacement'],'reason':'Real credit-note review: the same section is used before and after issue. Use a neutral credit-note-line heading rather than implying pending or completed credit quantities.'})
e.update(proposedReplacement='Hyvityslaskun rivit',reason='Neutral professional heading for the credit note lines in both draft and issued views; includes products and services.',terminologyReferences=['financial-documents/line-item','financial-documents/credit-note'])
for e in d['entries']:
 if e['findings']:
  assert e['id'] in ['0427:fi','0697:fi']
  e['findingDisposition']='Accepted after explicit review: N/A is a legacy technical readiness identifier; the actual UI already renders the translated Not applicable label.' if e['id']=='0427:fi' else 'Accepted after explicit review: Chile is the correct Finnish proper country name and is identical to English.'
p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
