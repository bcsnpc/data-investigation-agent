"""Offline literal inventory; never opens encrypted answers or sealed datasets."""
import ast
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
PATTERN = re.compile(r'\b(?:HN-\d{3}|HNM-\d{2}|DMT-\d{2}|R17-05|1,659|1,420|8,765|7,661|249,575|46,942|202,633|1659|1420|8765|7661|249575|46942|202633)\b|already_graded_texts|saved_intake|qualified_text|ticket_specs')
FORBIDDEN_KEYS = {'already_graded_texts','saved_intake','qualified_text','qualified_blueprints','ticket_specs'}


def runtime(path):
    name = path.as_posix()
    return (name.startswith('scripts/investigator/') or
            name in ('scripts/demo_native_installation.py','scripts/demo_cloud_installation.py') or
            name.startswith('infra/servicenow/web-overlay/') or
            name in ('apps/teams-bot/service.py','apps/teams-bot/ux.py','apps/servicenow-connector/channel.py') or
            name.startswith('config/estates/') or name.startswith('config/deployment/'))


def files():
    if (ROOT/'.git').exists():
        names = subprocess.check_output(['git','ls-files','--cached','--others','--exclude-standard'],cwd=ROOT,text=True).splitlines()
    else:
        names = [p.relative_to(ROOT).as_posix() for folder in ('scripts','apps','config','infra') for p in (ROOT/folder).rglob('*') if p.is_file()]
    for name in sorted(set(names)):
        p=Path(name)
        if name.startswith(('tests/tickets/','devTools/','docs/no-hardcoding-literal-inventory.json')) or p.suffix not in ('.py','.js','.cjs','.json','.md','.yml','.yaml','.ps1'):
            continue
        if (ROOT/p).is_file(): yield p


def violations():
    found=[]
    for p in files():
        if not runtime(p): continue
        text=(ROOT/p).read_text(encoding='utf-8-sig',errors='replace')
        for i,line in enumerate(text.splitlines(),1):
            if PATTERN.search(line): found.append((p.as_posix(),i,'ticket literal or removed bypass'))
        if p.suffix=='.py':
            for node in ast.walk(ast.parse(text)):
                if isinstance(node,ast.Constant) and isinstance(node.value,str):
                    if node.value in FORBIDDEN_KEYS: found.append((p.as_posix(),node.lineno,'content-selected configuration'))
                    if len(node.value)>100 and re.search(r'(?i)\b(inventory health|healthnet operations|healthnet revenue)\b',node.value):
                        found.append((p.as_posix(),node.lineno,'business ticket prose'))
    return found


def inventory():
    hits=[]
    for p in files():
        for i,line in enumerate((ROOT/p).read_text(encoding='utf-8-sig',errors='replace').splitlines(),1):
            matches=PATTERN.findall(line)
            if not matches: continue
            name=p.as_posix()
            reason=('REVIEW: runtime literal' if runtime(p) else
                    'Allowed: audit signature or regression assertion' if p.name.startswith(('test_','audit_')) else
                    'Allowed: explicit example text; cannot select live configuration' if name=='apps/teams-bot/saved-questions.json' else
                    'Allowed: documentation, retained evidence, fixture/build or evaluation tooling; not live admission')
            hits.append({'file':name,'line':i,'matches':matches,'reason':reason})
    return hits


if __name__=='__main__':
    rows=inventory()
    (ROOT/'docs/no-hardcoding-literal-inventory.json').write_text(json.dumps(rows,indent=2)+'\n',encoding='utf8')
    bad=violations()
    print(json.dumps({'hits':len(rows),'runtime_violations':bad}))
    raise SystemExit(bool(bad))


