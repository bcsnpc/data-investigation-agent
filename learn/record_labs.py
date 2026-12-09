"""Maintainer-only receipt writer. Child labs are offline and cannot write files."""
import json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
for exercise,name in [(False,'lab-results'),(True,'exercise-results')]:
    child=subprocess.run([sys.executable,'-B','learn/labs/run.py','--all','--json']+(['--exercise'] if exercise else []),cwd=ROOT,capture_output=True,text=True,timeout=180)
    if child.returncode:raise RuntimeError(child.stdout+child.stderr)
    result=json.loads(child.stdout)
    assert len(result['labs'])==68 and all(r['status']=='PASS' for r in result['labs'])
    (ROOT/'learn/data'/f'{name}.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(name+': 68 passed; no network or file writes in child labs')
