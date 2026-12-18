"""Keep the old simulated-DB bundle's explicit module list current."""
from pathlib import Path
HERE=Path(__file__).resolve().parent;p=HERE.parents[2]/'tests/browser_in_memory.py';s=p.read_text(encoding='utf-8')
for before,after in [("'i18n-d1-2','i18n'","'i18n-d1-2','i18n-d1-3-1','i18n'"),("'workspace-ux','i18n-d1-2','i18n-payment-ux'","'workspace-ux','i18n-d1-2','i18n-d1-3-1','i18n-payment-ux'")]:
 assert s.count(before)==1;s=s.replace(before,after)
p.write_text(s,encoding='utf-8')
