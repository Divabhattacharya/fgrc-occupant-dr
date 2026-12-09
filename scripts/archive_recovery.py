"""Preserve all v2 configurations, including failures, with per-file hashes."""
import hashlib
import json
from pathlib import Path
import tarfile
root=Path(__file__).resolve().parents[1]
group=root/'results/recovery_v2'
status=json.loads((group/'status.json').read_text())
if status['status'] not in ['completed','completed_with_failures']:
    raise RuntimeError('Experiment is still running')
archive=root/'results/recovery_evidence_v2.tgz'
if archive.exists():raise FileExistsError(archive)
names={'run.json','control_trace.csv','eplusout.csv','eplusout.err','summary.json',
       'daily_accounting.csv','visit_exposure.csv','building.epJSON','status.json'}
paths=[p for p in group.rglob('*') if p.is_file() and (p.name in names or p.suffix=='.log')]
paths+=list((root/'src').glob('*.py'))+list((root/'tests').glob('*.py'))
paths+=[root/'data/recovery_envelope_v2.json',root/'data/recovery_envelope_v2.npz',
        root/'data/controller_model_v1.json',root/'docs/RECOVERY_EXPERIMENT_V2.txt',
        root/'results/environment.json',root/'logs/recovery_v2.log',
        root/'scripts/run_container.sh',Path(__file__)]
manifest=[]
with tarfile.open(archive,'w:gz') as tar:
    for p in sorted(set(paths)):
        rel=str(p.relative_to(root));tar.add(p,arcname=rel,recursive=False)
        manifest.append({'path':rel,'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
archive.with_suffix('.manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
sha=hashlib.sha256(archive.read_bytes()).hexdigest()
archive.with_suffix('.sha256').write_text(sha+'  '+archive.name+'\n')
print(json.dumps({'bytes':archive.stat().st_size,'sha256':sha,'members':len(manifest)}))
