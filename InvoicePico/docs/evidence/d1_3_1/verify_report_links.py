"""Check every local evidence link in the new closure documentation."""
import re
from pathlib import Path
HERE=Path(__file__).resolve().parent;DOCS=HERE.parents[1]
names=['RELEASE_CLOSURE_D_1_3_1_REPORT.md','INVOICEPICO_TERMINOLOGY_GLOSSARY.md','LOCALIZATION_STYLE_GUIDE.md','D_1_3_LOCALIZATION_REVIEW_PROCESS.md','D_1_3_1_TRANSLATION_CHANGELOG.md','D_1_3_1_LEGAL_WORDING_REGISTER.md']
checked=[]
for name in names:
 for target in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(DOCS/name).read_text(encoding='utf-8')):
  if target.startswith(('https://','http://','#')):continue
  path=(DOCS/target.split('#',1)[0]).resolve();assert path.exists(),(name,target)
  checked.append((name,target))
print('PASS',len(checked),'local closure-document links')
