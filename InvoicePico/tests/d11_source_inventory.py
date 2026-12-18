"""Reproducible display/copy/capability inventory; no source mutations."""
import collections, json, re, subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'docs/evidence/d1_1';OUT.mkdir(parents=True,exist_ok=True)
code="import * as m from './src/model.js';import * as r from './src/release-readiness.js';import {t,LANGUAGES,TRANSLATION_SOURCE_KEYS as K} from './src/i18n.js';console.log(JSON.stringify({plans:m.PLANS,paymentProfiles:m.PAYMENT_PROFILE_REGISTRY,layouts:m.COUNTRY_LAYOUTS,commercial:r.commercialStateReadiness(),catalogs:Object.fromEntries(LANGUAGES.map(({code})=>[code,Object.fromEntries(K.map(k=>[k,t(k,code)]))]))}));"
data=json.loads(subprocess.check_output(['node','--input-type=module','-e',code],cwd=ROOT,text=True,encoding='utf-8'))
(OUT/'implemented-capabilities.json').write_text(json.dumps({k:v for k,v in data.items() if k!='catalogs'},ensure_ascii=False,indent=2),encoding='utf-8')
old=json.loads((OUT/'baseline-catalogs.json').read_text(encoding='utf-8'));changes=[]
for locale,catalog in data['catalogs'].items():
 for key,value in catalog.items():
  if old[locale].get(key)!=value:
   context='backup/storage/recovery' if re.search('backup|storage|passphrase|device',key,re.I) else 'settings/native option' if re.search('color|size|United|Finland|Germany|France|Sweden|workspace',key,re.I) else 'document/customer/catalog/business control'
   changes.append({'locale':locale,'source':key,'before':old[locale].get(key),'after':value,'context':context,'rationale':'New localized tier-requirement message' if key not in old[locale] else 'Explicit malformed value repair / contextual terminology review','confidence':'high engineering confidence for textual defect; not professional approval','review':'FI/ET/SV contextual pilot; other locales targeted technical repair only'})
(OUT/'translation-changes.json').write_text(json.dumps(changes,ensure_ascii=False,indent=2),encoding='utf-8')
keys=[k for k in data['catalogs']['en'] if re.search(r'demo|demonstration|test workspace|test profile|evaluation build|validation (?:build|environment)|preview access',k,re.I)]
copies=[{'source':k,'class':'A','classification':'Necessary evaluation/demo disclosure; retain until a truthful reviewed environment-specific replacement exists','locales':{l:c[k] for l,c in data['catalogs'].items()},'productionMigration':'Central content configuration; never global string replacement'} for k in keys]
(OUT/'demo-copy-catalog-inventory.json').write_text(json.dumps(copies,ensure_ascii=False,indent=2),encoding='utf-8')
concepts=['Invoice','Quote','Credit note','Receipt','Payroll statement','Interface language','Document language','Payment reference','Outstanding balance','Payments recorded','Recurring invoices','Encrypted .ipbackup file','Backup passphrase','Customer','Client','Tax percentage']
glossaries={locale:{'status':'Engineering contextual pilot; native/specialist approval pending' if locale in ['en','fi','et','sv'] else 'Existing catalog starting glossary; contextual/native approval NOT COMPLETE','terms':{key:catalog[key] for key in concepts if key in catalog},'protected':'Do not rewrite user data, issued snapshots, legal clauses or bank reference values from this glossary'} for locale,catalog in data['catalogs'].items()}
(OUT/'localization-working-glossaries.json').write_text(json.dumps(glossaries,ensure_ascii=False,indent=2),encoding='utf-8')
for name,pattern in [('demo-copy-source',r'demo|demonstration|test workspace|test profile|evaluation build'),('branding-source',r'InvoicePico|EggHeadStudio|CompanyToolsCore|invoicepico[-_a-z0-9]*')]:
 rows=[]
 for path in list((ROOT/'src').glob('*.js'))+[ROOT/'index.html',ROOT/'manifest.webmanifest',ROOT/'sw.js']:
  source=path.read_text(encoding='utf-8')
  for match in re.finditer(pattern,source,re.I if name.startswith('demo') else 0):
   context=source[max(0,match.start()-65):match.end()+100]
   row={'file':str(path.relative_to(ROOT.parent)).replace('\\','/'),'line':source.count('\n',0,match.start())+1,'column':match.start()-source.rfind('\n',0,match.start()),'match':match.group(),'context':context}
   if name.startswith('demo'):
    row.update({'class':'B' if re.search(r'demoWorkspaces|data-plan|isDemo|open-demo|switch-demo',context) else 'E' if path.name=='legal.js' else 'D' if path.name=='model.js' else 'A','guidance':'Preserve truthful limits and identifiers. Class C presentation consolidation needs per-screen review.'})
   else:
    technical=match.group().startswith('invoicepico') and (path.name in ['db.js','sw.js','app-config.js'] or 'backup' in path.name)
    row.update({'kind':'PRESERVE technical identity / compatibility review required' if technical else 'Display/copy or source identifier: classify exact literal before replacement','futureOwner':'Display-only brand configuration; stable identities remain separate'})
   rows.append(row)
 (OUT/(name+'-inventory.json')).write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'changedTranslations':len(changes),'perLocale':dict(collections.Counter(x['locale'] for x in changes)),'demoCatalogKeys':len(keys)},indent=2))
