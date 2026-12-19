"""Two explicit address-consistency corrections found in rendered Estonian UI."""
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent;p=HERE/'translation-review.json';d=json.loads(p.read_text(encoding='utf-8'))
fixes={'0073:et':'Sinu andmed ja vastutus varundamise eest','0163:et':'Sinu PDF luuakse seadmes'}
for e in d['entries']:
 if e['id'] not in fixes:continue
 e.setdefault('contextualAmendments',[]).append({'previousProposal':e['newTranslation'],'newProposal':fixes[e['id']],'reason':'Rendered editor/legal-navigation comparison: retain the informal singular Sinu address throughout application-owned UI.'})
 e.update(newTranslation=fixes[e['id']],proposedReplacement=fixes[e['id']],linguisticDecision='CORRECTED',reason='Rendered context confirms these application-owned labels address the same user as Sinu elsewhere. Use informal singular consistently; no canonical legal body changes.')
 if not e['specialistReviewRequired']:e['status']='CORRECTED'
 e['reviewer']['renderedContextRead']=True
p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
