"""Losslessly archive only this task's untracked trace files after writers finish."""
import hashlib,json,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];REPO=ROOT.parent;OUT=(ROOT/'docs/evidence/d1_1').resolve();manifest=[]
assert OUT.is_relative_to(REPO.resolve()) and OUT.name=='d1_1'
for name in ['control-traces','control-traces-final','journey-traces','control-actions-traces','focused-traces-final']:
 folder=(OUT/name).resolve();assert folder.parent==OUT
 files=list(folder.glob('*.json'))
 if not files:continue
 archive=(OUT/(name+'.zip')).resolve();temporary=archive.with_suffix('.new.zip');assert archive.parent==OUT and temporary.parent==OUT
 data={}
 if archive.exists():
  with zipfile.ZipFile(archive) as previous:data.update({n:previous.read(n) for n in previous.namelist()})
 for file in files:
  assert file.resolve().parent==folder
  tracked=subprocess.check_output(['git','ls-files','--',str(file.relative_to(REPO))],cwd=REPO,text=True);assert not tracked.strip(),'Never remove tracked evidence'
  data[file.name]=file.read_bytes()
 with zipfile.ZipFile(temporary,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as target:
  for key,value in data.items():target.writestr(key,value)
 with zipfile.ZipFile(temporary) as verified:
  assert verified.testzip() is None
  assert all(verified.read(key)==value for key,value in data.items())
 temporary.replace(archive)
 for file in files:
  assert file.read_bytes()==data[file.name];file.unlink()
 manifest.append({'archive':archive.name,'entries':len(data),'originalBytes':sum(map(len,data.values())),'archiveBytes':archive.stat().st_size,'sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),'roundTripVerified':True})
(OUT/'trace-archives.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8');print(json.dumps(manifest,indent=2))
