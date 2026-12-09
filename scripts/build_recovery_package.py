"""Package code, fitted models and audited summaries; exclude external raw data."""
from pathlib import Path
import zipfile,hashlib,json
r=Path(__file__).resolve().parents[1]
o=r.parents[1]/'outputs/Controller_Recovery_20261130'
archive=o/'Recovery_Controller_Code_and_Results.zip'
entries={}
for p in (r/'src').glob('*.py'):entries['code/src/'+p.name]=p
for p in (r/'tests').glob('*.py'):entries['code/tests/'+p.name]=p
for name in ['run_container.sh','archive_recovery.py','build_recovery_report.py','build_recovery_package.py']:
    entries['code/scripts/'+name]=r/'scripts'/name
for name in ['LICENSE','requirements-analysis.txt']:entries['code/'+name]=r/name
for name in ['controller_model_v1.json','recovery_envelope_v2.json','recovery_envelope_v2.npz']:
    entries['code/data/'+name]=r/'data'/name
for p in (r/'results/forecast_v1').rglob('*'):
    if p.suffix in ['.pt','.pth'] or p.name=='manifest.json':
        entries['code/'+str(p.relative_to(r))]=p
for p in (r/'docs').rglob('*'):
    if p.is_file():entries['code/docs/'+str(p.relative_to(r/'docs'))]=p
for p in o.rglob('*'):
    if p.is_file() and p.suffix!='.zip' and p.name!='PACKAGE_SHA256.txt':
        entries['report/'+str(p.relative_to(o))]=p
entries['code/results/recovery_v2/status.json']=r/'results/recovery_v2/status.json'
entries['code/results/environment.json']=r/'results/recovery_evidence_v2_snapshot/results/environment.json'
manifest={name:{'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
          for name,p in sorted(entries.items())}
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED) as z:
    for name,p in sorted(entries.items()):z.write(p,name)
    z.writestr('MANIFEST.json',json.dumps(manifest,indent=2)+'\n')
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    assert len([n for n in z.namelist() if n.endswith('.pt')])==9
    for name,item in manifest.items():assert hashlib.sha256(z.read(name)).hexdigest()==item['sha256']
sha=hashlib.sha256(archive.read_bytes()).hexdigest()
(o/'PACKAGE_SHA256.txt').write_text(sha+'  '+archive.name+'\n')
print(json.dumps({'files_verified':len(manifest),'checkpoints':9,'bytes':archive.stat().st_size,'sha256':sha}))
