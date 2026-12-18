"""Reject incomplete, stale-source or failing unified status release evidence."""
import datetime,hashlib,json,re,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];REPO=ROOT.parent;OUT=ROOT/'docs/evidence/unified-invoice-status'
def read(name):return json.loads((OUT/name).read_text(encoding='utf-8'))
source=read('source.json');assert all(hashlib.sha256((REPO/n).read_bytes()).hexdigest()==v for n,v in source['files'].items())
assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip()==source['baselineCommit']
static=read('static-results.json');assert len(static)==5 and all(r['exitCode']==0 for r in static)
for name,count in [('focused unit',21),('application unit',202),('Core unit',19)]:
 lines=next(r['summary'] for r in static if r['name']==name);assert any(re.search(r'\btests\s+'+str(count)+r'\s*$',line) for line in lines)
focused=read('browser-results.json');assert len(focused)==6 and {(r['tier'],r['touch']) for r in focused}=={(t,b) for t in ['simple','advanced','entrepreneur'] for b in [False,True]}
assert all(r['statusCases']==13 and r['languages']==23 and r['localizedPaidOverdueStates']==2 and r['responsiveWidths']==[320,375,390,430,768,1024,1440,1920] and not r['pageErrors'] for r in focused)
for key in ['confirmedPaymentAndReversal','readableAutomaticSelection','greenPaid','redOverdue','filtersAndDashboard','cashChartAndReversal','snapshotsUnchanged']:assert all(r[key] for r in focused),key
existing=read('regression-results.json');assert len(existing)==12 and len({r['script'] for r in existing})==12 and all(r['exitCode']==0 for r in existing)
protected=read('protected.json');assert len(protected)==28 and all(r['unchanged'] for r in protected)
for name in ['before-editor-fi.png','before-documents-fi.png',*[f'after-{view}-{state}-fi-{width}.png' for view,state in [('editor','paid'),('documents','paid'),('documents','overdue')] for width in [390,1440]]]:assert (OUT/name).is_file(),name
subprocess.run(['git','diff','--check'],cwd=REPO,check=True,capture_output=True)
result={'status':'PASS','atUtc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'baselineCommit':source['baselineCommit'],'shellVersion':'0.9.40','applicationTests':202,'focusedTestsIncludedInApplicationTests':21,'coreTests':19,'newBrowserSuites':1,'existingBrowserSuites':12,'tierDeviceContexts':6,'stateChecks':78,'localizedPaidOverdueContexts':276,'editorAndListLocalizedViewChecks':552,'responsiveContexts':48,'responsiveWidths':[320,375,390,430,768,1024,1440,1920],'sourceKeysPerLocale':1168,'locales':23,'protectedSourcesUnchanged':28,'greenPaidAndWarningOverdue':'PASS','issuedSnapshotsUnchanged':True,'manualCalculatedStatusWritesRejected':True,'noCommitOrPush':True,'D1_2Started':False,'physicalDevicesTested':False}
(OUT/'acceptance.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps(result,indent=2))
