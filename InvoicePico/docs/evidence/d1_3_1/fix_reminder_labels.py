"""Three exact presentation corrections from the viewed reminder PDF."""
import json,zipfile
from pathlib import Path
HERE=Path(__file__).resolve().parent;APP=HERE.parents[2]
p=APP/'src/pdf.js';s=p.read_text(encoding='utf-8')
replacements={"line('Applied credits')":"line('Applied credit')","text(ctx,line('PAYMENT DETAILS'),84,cursor,16,accent,'700');cursor=flow(destination":"text(ctx,line('PAYMENT DETAILS'),84,cursor,16,accent,'700');cursor+=28;cursor=flow(destination","text(ctx,line('Payment reference'),84,cursor,16,accent,'700');cursor=flow(reminder.paymentReferenceSnapshot.value":"text(ctx,line('Payment reference'),84,cursor,16,accent,'700');cursor+=28;cursor=flow(reminder.paymentReferenceSnapshot.value"}
with zipfile.ZipFile(HERE/'baseline/source.zip') as archive:(HERE/'baseline/pdf-source.js.txt').write_bytes(archive.read('InvoicePico/src/pdf.js'))
for before,after in replacements.items():assert s.count(before)==1,before;s=s.replace(before,after)
p.write_text(s,encoding='utf-8')
(HERE/'pdf-presentation-replacements.json').write_text(json.dumps(replacements,indent=2)+'\n',encoding='utf-8')
# Keep previous exact bank-separator proof, with only the newly documented
# reminder heading binding/spacing expressions admitted by its source guard.
p=APP/'tests/browser_d1_2_pdf_separator.py';s=p.read_text(encoding='utf-8');before='new=(ROOT/\'src/pdf.js\').read_text(encoding=\'utf-8\');assert new==old.replace("join(\' ? \')","join(\' · \')")'
after='new=(ROOT/\'src/pdf.js\').read_text(encoding=\'utf-8\');expected=old.replace("join(\' ? \')","join(\' · \')")\nfor before,after in json.loads((ROOT/\'docs/evidence/d1_3_1/pdf-presentation-replacements.json\').read_text(encoding=\'utf-8\')).items():expected=expected.replace(before,after)\nassert new==expected'
assert s.count(before)==1;s=s.replace(before,after);p.write_text(s,encoding='utf-8')
p=APP/'tests/run_d1_3_1_acceptance.py';s=p.read_text(encoding='utf-8')
before='allowed=name==\'InvoicePico/src/pdf.js\' and current==old.replace(b"join(\' ? \')","join(\' · \')".encode())'
after='expected=old.replace(b"join(\' ? \')","join(\' · \')".encode())\n for before,after in json.loads((ROOT/\'docs/evidence/d1_3_1/pdf-presentation-replacements.json\').read_text(encoding=\'utf-8\')).items():expected=expected.replace(before.encode(),after.encode())\n allowed=name==\'InvoicePico/src/pdf.js\' and current==expected'
assert s.count(before)==1;s=s.replace(before,after).replace('presentationOnlySeparator','presentationOnlyPdfFix');p.write_text(s,encoding='utf-8')
for name in ['browser_b3_2_epc_qr.py','browser_b4_1_pagination.py','browser_b4_4_2_pdf_layout.py']:
 p=APP/'tests'/name;s=p.read_text(encoding='utf-8');assert 'Virtual payment code' in s;p.write_text(s.replace('Virtual payment code','Virtual bank barcode'),encoding='utf-8')
print('Applied only existing-key reminder label binding and two 28px heading gaps; preserved exact source guards')
