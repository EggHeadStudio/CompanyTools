"""Amend local documentation templates for the final viewed context correction."""
from pathlib import Path
HERE=Path(__file__).resolve().parent;p=HERE/'write_final_report.py';s=p.read_text(encoding='utf-8')
assert 'five exact context/ownership expressions' in s and 'five exact label/ownership expressions' in s
s=s.replace('five exact context/ownership expressions','six exact context/ownership expressions').replace('five exact label/ownership expressions','six exact label/ownership expressions')
s=s.replace('Literal question-mark separators are removed.','Literal question-mark separators are removed. Demo-entry buttons separate the tier name from the workspace descriptor with a middle dot, avoiding broken Finnish compounds without changing the product names or catalog identities.')
s=s.replace('Existing financial values/links remain unchanged. |','Existing financial values/links remain unchanged. |\n| D131-007 | Demo-entry tier name and workspace descriptor formed awkward Finnish compounds | **FIXED AND VERIFIED**: a middle-dot separator distinguishes each tier name from the descriptor in all locales; independent exact EN/FI button assertions and the complete matrix pass. |')
p.write_text(s,encoding='utf-8');print('Updated final report template for sixth context expression')
