"""Write only explicit reviewed corrections; never fill pending entries or change keys."""
import collections,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;APP=HERE.parents[2]
review=json.loads((HERE/'translation-review.json').read_text(encoding='utf-8'));pack={locale:{e['key']:e['newTranslation'] for e in review['entries'] if e['locale']==locale and e['status']!='PENDING' and e['linguisticDecision']=='CORRECTED'} for locale in ['et','sv']}
(APP/'src/i18n-d1-3-2.js').write_text('/* Explicit contextual ET/SV review. Stable source keys; no runtime repairs. */\nexport const D1_3_2_TRANSLATIONS='+json.dumps(pack,ensure_ascii=False,indent=2)+';\n',encoding='utf-8')
print('Applied explicit corrections', {locale:len(values) for locale,values in pack.items()})
