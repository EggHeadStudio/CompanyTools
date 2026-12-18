"""Join rendered control occurrences with final-runtime activation traces.

Traces are observational. This report never equates an event or source selector
with functional success: assertions in named passing suites supply outcomes.
Unactivated controls retain an explicit NOT TESTED disposition.
"""
import collections, csv, hashlib, io, json, re, zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'docs/evidence/d1_1'
runtime={n:hashlib.sha256((ROOT/'src'/n).read_bytes()).hexdigest() for n in ['app.js','i18n.js','i18n-a3-2.js']}
traces=[]
for folder in ['control-traces-final','journey-traces','control-actions-traces','focused-traces-final']:
 directory=OUT/folder
 candidates=[(str(p.relative_to(OUT)),p.read_text(encoding='utf-8')) for p in directory.glob('*.json')]
 archive=OUT/(folder+'.zip')
 if archive.exists():
  with zipfile.ZipFile(archive) as z:candidates += [(archive.name+'!'+n,z.read(n).decode('utf-8')) for n in z.namelist() if n.endswith('.json')]
 for name,source in candidates:
  data=json.loads(source)
  # Update coverage intentionally serves an older build; the concatenated
  # in-memory harness and independent Core consumer are not native InvoicePico
  # control-activation evidence. They still remain required regression suites.
  if isinstance(data,dict) and data.get('runtime')==runtime and data.get('script') not in ['browser_c4_update.py','browser_in_memory.py','browser_c3_core_integration.py']:traces.append((name,data))
events=[];rendered=[]
for filename,data in traces:
 for page in data['pages']:
  for e in page['events']:events.append({'trace':filename,'suite':data['script'],**e})
  rendered.extend(page['controls'])
def signature(c):
 if c.get('action'):
  extra=c.get('data',{}).get('kind') or c.get('data',{}).get('viewer') or ''
  return 'action:'+c['action']+(':'+extra if extra else '')
 if c.get('href'):return 'link:'+re.sub(r'(#/app/doc/)[^/]+',r'\1:id',c['href'])
 data=c.get('data',{});key=c.get('name') or c.get('id') or next((k+':'+str(v) for k,v in data.items() if k not in ['noI18n']),c.get('label','')[:65])
 return c.get('tag','')+':'+c.get('type','')+':'+key
activity=collections.defaultdict(list)
for e in events:
 if e.get('event') in ['click','change','submit','pointerdown']:activity[signature(e)].append(e)
source=ROOT/'src/app.js';text=source.read_text(encoding='utf-8');dispatch=text[text.index('async function handleAction'):text.index('async function handleSubmit')]
handlers=sorted(set(re.findall(r"case '([a-z0-9-]+)'",dispatch))|set(re.findall(r'data-action="([a-z0-9-]+)"',text))|{'start-demo','switch-demo-plan','skip-content','record-local-ack'})
inventory=json.loads((OUT/'control-inventory-raw.json').read_text(encoding='utf-8'));rows=[]
asserted={
 'print-doc':('browser_d1_1_product_audit.py','Actual PDF popup request/document ID; true/false blocked branch'),
 'close-modal':('browser_d1_1_product_audit.py','Seven dialogs, keyboard cycles/Escape/return focus; no accidental operation'),
 'dismiss-modal':('browser_i18n_a3_1.py','Backdrop activation closes the actual customer/item dialog'),
 'export-session-backup':('browser_c2_export_safety.py','Actual downloaded/decrypted session recovery has the correct scope and excludes unsubmitted form fields'),
}
for state in inventory:
 for i,c in enumerate(state['controls']):
  key=signature(c);hits=activity.get(key,[]);action=c.get('action','');disabled=c.get('disabled',False)
  if hits:status='ACTIVATED; see outcome assertions';reason='Representative operation kind/state; repeated occurrences inventoried individually'
  elif action in asserted:status='ASSERTED in focused real browser';reason=asserted[action][1]
  elif disabled:status='NOT TESTED in this state';reason='Disabled state/prerequisite or existing tier capability; no forced activation'
  elif c.get('type')=='file':status='NOT TESTED per occurrence';reason='Actual file paths covered by C.2/OCR workflow; native picker UI/hardware cannot be certified here'
  elif action in ['capture-camera','stop-camera','retake-scan']:status='NOT TESTED positive physical-camera path';reason='Physical camera unavailable; distinguish browser synthetic-camera coverage from actual hardware'
  elif c.get('href','') and str(c['href']).startswith(('https:','mailto:')):status='NOT TESTED external destination';reason='External service or canonical legal reference, beyond local product workflow; no message sent'
  else:status='NOT TESTED per occurrence';reason='No captured activation for this exact control signature; consult dedicated suite assertions before assigning PASS'
  examples=[]
  for hit in hits:
   example={k:hit[k] for k in ['suite','trace','event','route','after'] if k in hit}
   if example not in examples:examples.append(example)
   if len(examples)>=3:break
  if action in ['delete-workspace','delete-doc','delete-client','delete-item']:prereq='Disposable record, confirmation and existing financial-link/deletion guards'
  elif action in ['open-payment','create-credit-note','create-payment-reminder','reverse-payment','open-credit-allocation','reverse-credit-allocation']:prereq='Eligible issued document and current persisted balance/history; explicit confirmation where implemented'
  elif action in ['preview-page','preview-zoom']:prereq='Rendered document; additional page or zoom range required for enabled control'
  elif c.get('form'):prereq='Valid '+c['form']+' form; local committed write required for persistence'
  else:prereq='Active workspace for app controls; current tier/status as captured'
  rows.append({'id':f'D11-C-{len(rows)+1:05d}','tier':state['tier'],'routeOrState':state['state'],'viewport':state['width'],'signature':key,'tag':c['tag'],'label':c.get('title') or c.get('label',''),'intent':(action.replace('-',' ') if action else 'Navigate to '+c['href'] if c.get('href') else 'Edit/select '+(c.get('name') or c.get('id') or c.get('label',''))),'prerequisite':prereq,'disabled':disabled,'classification':'Application-owned control; customer/document values and standard identifiers are not translated','duplicate':'Same operation may appear in header/footer/row; compare signature within screen. Repeated row controls are necessary per-record actions.','necessity':'Existing route, business operation or preference; proposed presentation reductions in D.1.2','intuition':'See D.1.2/D.1.4 for repeated CTA and payment/default scope findings','result':status,'resultScope':reason,'evidence':examples,'data':c.get('data',{}),'form':c.get('form','')})
observed_actions={e.get('action') for e in events if e.get('event')=='click' and e.get('action')}
dynamic={}
for c in rendered:
 key=(signature(c),re.sub(r'(#/app/doc/)[^/]+',r'\1:id',c.get('route','')),c.get('form',''),c.get('dialog',False),c.get('label',''))
 if key not in dynamic:
  hits=activity.get(key[0],[]);action=c.get('action','')
  dynamic[key]={'signature':key[0],'route':key[1],'form':key[2],'dialog':key[3],'label':key[4],'observations':0,'tag':c.get('tag'),'disabled':c.get('disabled',False),'tierContext':c.get('plan',''),'viewport':c.get('width'),'intent':action.replace('-',' ') if action else 'Navigate to '+c['href'] if c.get('href') else 'Edit/select '+(c.get('name') or c.get('id') or key[4]),'prerequisite':'Current eligible record/tier and valid local form; captured disabled state must not be forced','classification':'Application-owned interaction; values can be user data or stable technical identifiers','necessity':'Existing operation or preference; presentation simplification is specified in D.1.2','duplicate':'Repeated row/route operations share a signature; occurrence is retained in raw trace','intuition':'See D.1.2/D.1.4 for navigation and advanced-payment scope findings','result':'ACTIVATED; see named assertion scope' if hits else 'NOT TESTED per occurrence','resultScope':'Events prove activation only; passing functional suites supply independent outcomes. Physical/native/provider limitations remain separate.','evidence':[{'suite':h['suite'],'trace':h['trace'],'event':h['event']} for h in hits[:3]]}
 dynamic[key]['observations']+=1
rendered_actions={c.get('action') for c in rendered}|{c.get('action') for state in inventory for c in state['controls']}
handler_coverage=[]
for action in handlers:
 hits=[e for e in events if e.get('event')=='click' and e.get('action')==action]
 status='ACTIVATED; independent outcome assertions required' if hits else 'ASSERTED by named real-browser suite' if action in asserted else 'NOT TESTED rendered conditional control' if action in rendered_actions else 'NOT RENDERED in recorded states; source-only/conditional alias'
 handler_coverage.append({'action':action,'rendered':action in rendered_actions,'result':status,'prerequisite':'Existing tier/status, valid form, available API or conditional recovery state','intent':action.replace('-',' '),'evidence':[{'suite':e['suite'],'trace':e['trace']} for e in hits[:3]],'assertionScope':asserted[action] if action in asserted else 'Consult the named passing functional suite; event alone is not PASS'})
summary={'rawRenderedOccurrences':len(rows),'renderedTierStateWidths':len(inventory),'distinctRenderedStates':len({s['state'] for s in inventory}),'sourceActionHandlers':handlers,'handlerCoverage':handler_coverage,'activatedActionKinds':sorted(observed_actions),'unactivatedHandlers':sorted(set(handlers)-observed_actions),'rawEventObservations':len(events),'eventCountScope':'Includes buffered outcome and close snapshots; not a unique user-action count','additionalDynamicDescriptors':len(dynamic),'runtime':runtime,'excludedActivationProvenance':['older-build update context','concatenated in-memory harness','independent Core consumer'],'outcomeBoundary':'Activation is not functional PASS. Observations may include preliminary attempts on identical runtime. Verify named successful suite assertions and focused behavior reports. Disabled/hardware/external/per-occurrence gaps remain explicit.','statusCounts':dict(collections.Counter(r['result'] for r in rows))}
(OUT/'control-inventory.json').write_text(json.dumps({'summary':summary,'controls':rows,'additionalObservedDynamicControls':list(dynamic.values())},ensure_ascii=False,indent=2),encoding='utf-8')
with (OUT/'control-inventory.csv').open('w',encoding='utf-8-sig',newline='') as f:
 fields=['id','tier','routeOrState','viewport','signature','tag','label','intent','prerequisite','disabled','result','resultScope'];writer=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');writer.writeheader();writer.writerows(rows)
(OUT/'control-coverage-summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({k:v for k,v in summary.items() if k not in ['sourceActionHandlers','runtime']},ensure_ascii=False,indent=2))
