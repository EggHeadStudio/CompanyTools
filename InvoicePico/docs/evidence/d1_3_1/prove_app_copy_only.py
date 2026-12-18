"""Exact whole-app comparison: two paragraphs and six contextual labels differ."""
import hashlib,json,zipfile
from pathlib import Path
HERE=Path(__file__).resolve().parent;APP=HERE.parents[2]
with zipfile.ZipFile(HERE/'baseline/source.zip') as archive:before=archive.read('InvoicePico/src/app.js').decode('utf-8').replace('\r\n','\n')
current=(APP/'src/app.js').read_text(encoding='utf-8');expected=before
old=[ '<p>Paid invoices · last seven months · ${h(ws.org.currency)}</p>', '<p>Currently exploring the <strong>${h(t(PLANS[ws.plan].label,interfaceLanguage))}</strong> demo level. No trial, purchase price, payment, renewal or subscription is available. Switching below changes local demo features only.</p>' ]
keys=['Recorded payments · last seven months · {currency}',next(iter(json.loads((HERE/'new-messages.json').read_text(encoding='utf-8'))))];patches=[]
for original,key in zip(old,keys):
 assert expected.count(original)==1
 prefix='<p data-i18n-key="'+key+'"';assert current.count(prefix)==1;start=current.index(prefix);end=current.index('</p>',start)+4;replacement=current[start:end];expected=expected.replace(original,replacement);patches.append({'before':original,'after':replacement})
context_patches=json.loads((HERE/'app-context-replacements.json').read_text(encoding='utf-8'))
assert len(context_patches)==6
for original,replacement in context_patches.items():assert expected.count(original)==1;expected=expected.replace(original,replacement)
assert current==expected,'Unexpected app change outside reviewed labels/message bindings'
(HERE/'final/app-copy-only-proof.json').write_text(json.dumps({'result':'PASS','baselineWholeFileSha256':hashlib.sha256(before.encode()).hexdigest(),'finalWholeFileSha256':hashlib.sha256(current.encode()).hexdigest(),'exactParagraphReplacements':patches,'exactContextReplacements':context_patches,'inlineFinancialLogicUnchanged':True},ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('PASS whole app differs only by two messages and six exact context/ownership expressions')
