"""Correct only confirmed application-owned labels; retain user-owned fragments."""
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent;APP=HERE.parents[2];p=APP/'src/app.js';s=p.read_text(encoding='utf-8')
patches={
"<label>${h(t('Save as recurring template',interfaceLanguage))}</label><select name=\"sourceDocumentInfo\" disabled><option value=\"\" data-i18n-option=\"Create\">${h(t('Create',interfaceLanguage))}</option>":"<label>${txSpan('Invoice')}</label><select name=\"sourceDocumentInfo\" disabled><option value=\"\" data-i18n-option=\"Not specified\">${h(t('Not specified',interfaceLanguage))}</option>",
"<span class=\"chip\"><span data-no-i18n>${h(PLANS[ws.plan].label)}</span>":"<span class=\"chip\"><span data-i18n-key=\"${h(PLANS[ws.plan].label)}\">${h(t(PLANS[ws.plan].label,interfaceLanguage))}</span>",
"<a class=\"btn btn-secondary\" data-no-i18n href=\"#/app/doc/${h(doc.sourceInvoiceId)}\">${h(t('Original invoice reference',interfaceLanguage))} ? ${h(doc.sourceInvoiceNumber||'')}</a>":"<a class=\"btn btn-secondary\" href=\"#/app/doc/${h(doc.sourceInvoiceId)}\">${txSpan('Original invoice reference')}: <span data-no-i18n>${h(doc.sourceInvoiceNumber||'')}</span></a>",
"<a class=\"btn btn-secondary\" href=\"#/app/doc/${h(doc.sourceQuoteId)}\">${h(t('From quote',interfaceLanguage))} ? ${h(doc.sourceQuoteNumber||'')}</a>":"<a class=\"btn btn-secondary\" href=\"#/app/doc/${h(doc.sourceQuoteId)}\">${txSpan('From quote')}: <span data-no-i18n>${h(doc.sourceQuoteNumber||'')}</span></a>",
"<div class=\"table-sub payment-state\">${h(t(doc.status==='draft'?'Draft':'Credit note',interfaceLanguage))} ? ${txSpan('Applied credit')}: ${h(formatCurrencyMinorUnits(summary.appliedMinorUnits,doc.currency,ws.settings.locale||'en-GB'))}${original?` ? ${h(t('Original invoice reference',interfaceLanguage))} ${h(original.number)}`:''}</div>":"<div class=\"table-sub payment-state\">${txSpan(doc.status==='draft'?'Draft':'Credit note')} · ${txSpan('Applied credit')}: <span data-no-i18n>${h(formatCurrencyMinorUnits(summary.appliedMinorUnits,doc.currency,ws.settings.locale||'en-GB'))}</span>${original?` · ${txSpan('Original invoice reference')}: <span data-no-i18n>${h(original.number)}</span>`:''}</div>"
}
for before,after in patches.items():assert s.count(before)==1,before;s=s.replace(before,after)
assert ' ? '+chr(36)+'{' not in s
p.write_text(s,encoding='utf-8');(HERE/'app-context-replacements.json').write_text(json.dumps(patches,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('Corrected five exact context/ownership expressions; no financial operation changed')
