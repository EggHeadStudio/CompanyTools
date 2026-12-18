"""Opt-in observational control trace for isolated D.1.1 browser regressions.

No app APIs, handlers, requests, clock or test assertions are replaced. Events
prove activation only; successful suite assertions remain the outcome evidence.
Passwords, file contents and field values are deliberately not collected.
"""
import atexit, hashlib, json, os, sys
from pathlib import Path
if os.environ.get('D11_CONTROL_TRACE'):
 from playwright.sync_api import Browser, BrowserContext
 RUNTIME=Path(__file__).resolve().parents[2]/'src'
 SOURCE_AT_START={name:hashlib.sha256((RUNTIME/name).read_bytes()).hexdigest() for name in ['app.js','i18n.js','i18n-a3-2.js']}
 SCRIPT=r"""(() => {
 const records=new Map(),events=[];
 const describe=e=>({route:location.hash,tag:e.tagName,type:e.getAttribute('type')||'',id:e.id,name:e.name||'',action:e.dataset.action||'',href:e.getAttribute('href'),data:{...e.dataset},form:e.closest('form')?.dataset.form||'',dialog:!!e.closest('[role=dialog]'),label:e.getAttribute('aria-label')||e.innerText?.trim().slice(0,200)||e.labels?.[0]?.innerText||'',disabled:!!e.disabled,plan:document.querySelector('.user-pill small')?.textContent||'',width:innerWidth});
 const send=(kind,value)=>{window.__d11Record?.({kind,value}).catch(()=>{})};
 const collect=()=>{const added=[];for(const e of document.querySelectorAll('a,button,input,select,textarea,summary,[role=button]'))if(e.getClientRects().length){const d=describe(e),key=JSON.stringify(d);if(!records.has(key)){records.set(key,d);added.push(d)}}if(added.length)send('controls',added)};
 window.__d11Trace={records,events,collect};
 for(const event of ['click','change','submit','pointerdown'])document.addEventListener(event,e=>{const target=e.target.closest('a,button,input,select,textarea,summary,form,canvas');if(!target)return;collect();const entry={event,...describe(target)};events.push(entry);send('event',entry);setTimeout(()=>{entry.after={route:location.hash,dialog:document.querySelector('[role=dialog] h2')?.textContent||'',status:[...document.querySelectorAll('.toast,[data-save-state],[data-backup-status]')].map(e=>e.innerText).join(' | ')};send('outcome',entry);collect()},100)},true);
 document.addEventListener('DOMContentLoaded',collect);
 window.addEventListener('hashchange',()=>setTimeout(collect,100));
 })();"""
 _new=Browser.new_context;_close=BrowserContext.close;_browser_close=Browser.close;contexts=[];saved=set();buffers={}
 def new(self,*args,**kwargs):
  context=_new(self,*args,**kwargs);buffers[id(context)]={}
  def receive(source,payload):
   target=buffers[id(context)].setdefault(id(source['page']),{'controls':[],'events':[]})
   if payload['kind']=='controls':target['controls'].extend(payload['value'])
   else:target['controls' if payload['kind']=='control' else 'events'].append(payload['value'])
  context.expose_binding('__d11Record',receive);context.add_init_script(SCRIPT);contexts.append(context);return context
 def save(context):
  if id(context) in saved:return
  saved.add(id(context));pages=list(buffers.get(id(context),{}).values())
  for page in context.pages:
   try:
    value=page.evaluate('()=>{const t=window.__d11Trace;if(!t)return null;t.collect();return {controls:[...t.records.values()],events:t.events}}')
    if value:pages.append(value)
   except Exception:pass
  if pages:
   path=Path(os.environ['D11_CONTROL_TRACE']);path.mkdir(parents=True,exist_ok=True)
   report={'script':Path(sys.argv[0]).name,'observationalOnly':True,'runtime':SOURCE_AT_START,'pages':pages}
   (path/f'{os.getpid()}-{len(saved):03d}.json').write_text(json.dumps(report,ensure_ascii=False),encoding='utf-8')
 def close(self,*args,**kwargs):save(self);return _close(self,*args,**kwargs)
 def browser_close(self,*args,**kwargs):
  for context in self.contexts:save(context)
  return _browser_close(self,*args,**kwargs)
 def final():
  for context in contexts:save(context)
 Browser.new_context=new;BrowserContext.close=close;Browser.close=browser_close;atexit.register(final)
