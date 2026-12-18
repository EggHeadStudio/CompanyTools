"""Independent final attestation: rejects stale, missing or failed release evidence."""
import hashlib,json,re,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];REPO=ROOT.parent;OUT=ROOT/'docs/evidence/d1_2/final'
def read(name):return json.loads((OUT/name).read_text(encoding='utf-8'))
source=read('final-source.json');assert source['baselineCommit']=='465a9f968c8c8c0f8f8f17b0e9e42d8b57d2cef3'
assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip()==source['baselineCommit'],'Unexpected commit'
for name,digest in source['files'].items():assert hashlib.sha256((REPO/name).read_bytes()).hexdigest()==digest,name
static=read('unit-static-results.json');assert len(static)==4 and all(x['exitCode']==0 for x in static)
def count(log):
 text=(OUT/log).read_text(encoding='utf-8');tests=re.search(r'\btests\s+(\d+)',text);passed=re.search(r'\bpass\s+(\d+)',text);assert tests and passed and tests[1]==passed[1];return int(tests[1])
assert count('application-unit.log')==209 and count('Core-unit.log')==19
regression=read('regression-results.json');assert len(regression)==50 and len({r['script'] for r in regression})==50 and all(r['exitCode']==0 for r in regression)
helper_sha=hashlib.sha256((ROOT/'tests/ux_controls.py').read_bytes()).hexdigest()
for row in regression:
 assert row['testSha256']==hashlib.sha256((ROOT/'tests'/row['script']).read_bytes()).hexdigest(),row['script']
 assert row['helperSha256']==helper_sha,row['script']
matrix=read('matrix/acceptance.json');assert matrix['result']=='PASS' and matrix['states']==55 and matrix['actualCombinations']==10120
for name,digest in read('matrix/source.json').items():assert hashlib.sha256((REPO/name).read_bytes()).hexdigest()==digest,name
assert len(matrix['keysPerLocale'])==23 and set(matrix['keysPerLocale'].values())=={1171}
protected=read('protected-source.json');assert len(protected)==28
assert len([p for p in protected if p['unchanged']])==27
assert [p['file'] for p in protected if p['presentationOnlySeparator']]==['InvoicePico/src/pdf.js']
assert all(p['unchanged'] or p['presentationOnlySeparator'] for p in protected)
unified=read('unified/browser-results.json');assert len(unified)==6 and sum(x['statusCases'] for x in unified)==78
assert all(x['confirmedPaymentAndReversal'] and x['snapshotsUnchanged'] and x['languages']==23 and x['greenPaid'] and x['cashChartAndReversal'] for x in unified)
payment=read('payment/focused-browser.json');assert payment[-1]['staleTwoTabReviewRejected'] and payment[-1]['retryExactlyOneEvent']
ux=read('ux/results.json');assert len(ux)==2 and all(not x['pageErrors'] for x in ux)
workflows=read('workflows/results.json');baseline=json.loads((OUT.parent/'baseline/workflows/results.json').read_text(encoding='utf-8'))
assert len(workflows)==len(baseline)==4
for before,after in zip(baseline,workflows):
 assert (before['tier'],before['touch'])==(after['tier'],after['touch'])
 assert before['workflows'][1]['interactions']==7 and after['workflows'][1]['interactions']==6
 assert not after['errors']
separator=read('pdf/separator.json');assert separator['invoiceUnchanged'] and separator['pdfSearchable'] and separator['exactIbanAndBic'] and separator['A4']
performance=read('performance-d1_2.json');assert len(performance['runs'])==3 and all(r['documentDomRetainedOnLanguageChange'] for r in performance['runs'])
gates=read('release-gates.json');assert gates['commercial']['exitCode']==2 and gates['demo']['exitCode']==gates['artifact']['exitCode']==0
assert gates['artifact']['fileCount']==98
review=read('visual-review.json');assert len(review)>=8
for row in review:assert row['reviewed'] and hashlib.sha256((OUT/row['file']).read_bytes()).hexdigest()==row['sha256']
python=subprocess.run(['python','-X','utf8','-m','compileall','-q',str(ROOT/'tests')],cwd=REPO,capture_output=True,text=True,encoding='utf-8');assert python.returncode==0,python.stderr
(OUT/'python-syntax.log').write_text(python.stdout+'\n'+python.stderr,encoding='utf-8')
diff=subprocess.run(['git','diff','--check'],cwd=REPO,capture_output=True,text=True);assert diff.returncode==0,diff.stdout+diff.stderr
result={'result':'PASS','baselineCommit':source['baselineCommit'],'appTests':209,'coreTests':19,'browserSuites':50,'matrixStates':55,'locales':23,'widths':matrix['widths'],'matrixCombinations':10120,'optionTranslationChecks':matrix['optionTranslationChecks'],'protectedUnchanged':27,'exactPresentationOnlyPdfChange':True,'returningActionsBefore':7,'returningActionsAfter':6,'visualArtifactsReviewed':len(review),'commercial':'BLOCKED (expected exit 2)','artifactFiles':98,'gitDiffCheck':'PASS','pythonSyntax':'PASS','physicalDevices':'NOT TESTED','commitPushPublication':'NONE'}
(OUT/'acceptance.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps(result,indent=2))
