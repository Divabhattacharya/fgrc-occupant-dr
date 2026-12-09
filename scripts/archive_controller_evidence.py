"""Archive completed groups and source, preserving raw readback and failures."""
import hashlib
import json
from pathlib import Path
import tarfile

root = Path(__file__).resolve().parents[1]
groups = ['benchmark_v1', 'forecast_ablations_v1']
for group in groups:
    status = json.loads((root / 'results' / group / 'status.json').read_text())
    if status['status'] not in ('completed', 'completed_with_failures'):
        raise RuntimeError(f'{group} is not finished: {status["status"]}')
archive = root / 'results/controller_evidence_v1.tgz'
if archive.exists():
    raise FileExistsError('Preserve the existing archive')
keep_names = {'run.json', 'control_trace.csv', 'eplusout.csv', 'eplusout.err',
              'summary.json', 'daily_accounting.csv', 'visit_exposure.csv',
              'building.epJSON', 'status.json', 'model.json', 'validation.json',
              'rollouts.csv'}
paths = []
for group in groups:
    paths.extend(p for p in (root / 'results' / group).rglob('*')
                 if p.is_file() and (p.name in keep_names or p.suffix == '.log'))
paths += list((root / 'src').glob('*.py')) + list((root / 'tests').glob('*.py'))
paths += list((root / 'scripts').glob('*'))
paths += [root / 'results/environment.json', root / 'data/controller_model_v1.json']
manifest = []
with tarfile.open(archive, 'w:gz') as tf:
    for path in sorted(set(paths)):
        if not path.is_file():
            continue
        rel = str(path.relative_to(root))
        tf.add(path, arcname=rel, recursive=False)
        manifest.append({'path': rel, 'bytes': path.stat().st_size,
                         'sha256': hashlib.sha256(path.read_bytes()).hexdigest()})
manifest_path = archive.with_suffix('.manifest.json')
manifest_path.write_text(json.dumps(manifest, indent=2) + '\n')
digest = hashlib.sha256(archive.read_bytes()).hexdigest()
archive.with_suffix('.sha256').write_text(f'{digest}  {archive.name}\n')
print(json.dumps({'archive': str(archive), 'bytes': archive.stat().st_size,
                  'sha256': digest, 'files': len(manifest)}), flush=True)
