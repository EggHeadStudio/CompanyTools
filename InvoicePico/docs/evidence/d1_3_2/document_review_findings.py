"""Document individual residual detector findings; do not suppress detection."""
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent;p=HERE/'translation-review.json';d=json.loads(p.read_text(encoding='utf-8'))
reasons={
 '0100:sv':'Modern is the normal Swedish adjective for the existing layout name.',
 '0278:sv':'Status is the normal Swedish noun for status.',
 '0405:et':'InvoicePico Violet is a named product colour preset, preserved as a brand identifier.',
 '0405:sv':'InvoicePico Violet is a named product colour preset, preserved as a brand identifier.',
 '0427:et':'N/A is the retained technical release-check status. app.js maps it to the separately translated Not applicable display value; it is not shown as untranslated prose.',
 '0427:sv':'N/A is the retained technical release-check status. app.js maps it to the separately translated Not applicable display value; it is not shown as untranslated prose.',
 '0519:sv':'Version is the normal Swedish noun for software version.',
 '0594:et':'Bankgiro is the named Swedish payment destination and number is the Estonian noun, legitimately identical to English spelling.',
 '0694:et':'Argentina is the standard Estonian country name.',
 '0694:sv':'Argentina is the standard Swedish country name.',
 '0695:et':'Colombia is the standard Estonian country name.',
 '0695:sv':'Colombia is the standard Swedish country name.',
 '0697:sv':'Chile is the standard Swedish country name.',
 '0698:et':'Portugal is the standard Estonian country name.',
 '0698:sv':'Portugal is the standard Swedish country name.',
 '0699:et':'India is the standard Estonian country name.',
 '0790:sv':'Finland is the standard Swedish country name.',
 '0846:et':'Post is the Estonian noun for the manually declared postal delivery channel.',
 '0846:sv':'Post is the Swedish noun for the manually declared postal delivery channel.'
}
flagged=[e for e in d['entries'] if e['findings']];assert set(e['id'] for e in flagged)==set(reasons)
for e in flagged:e['findingDisposition']={'decision':'REVIEWED_ACCEPTED','reason':reasons[e['id']],'detectionRetained':True}
p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(HERE/'reviewed-detector-findings.json').write_text(json.dumps([{'id':e['id'],'key':e['key'],'locale':e['locale'],'value':e['value'],'findings':e['findings'],**e['findingDisposition']} for e in flagged],ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
