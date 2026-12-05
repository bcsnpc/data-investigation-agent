"""Build a source-pinned, offline architecture explorer. Never imports DIA runtime."""
import argparse
import ast
import datetime as dt
import hashlib
import json
import re
import subprocess
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT = ROOT / 'docs/flow-explorer/flow-map.json'


@lru_cache(maxsize=256)
def git_bytes(commit, path):
    if not re.fullmatch(r'[0-9a-f]{40}', commit):
        raise ValueError('Full commit required')
    if Path(path).is_absolute() or '..' in Path(path).parts:
        raise ValueError('Repository-relative reference required')
    return subprocess.check_output(['git', 'show', f'{commit}:{path}'], cwd=ROOT)


def git_text(commit, path):
    return git_bytes(commit,path).decode('utf8')


def symbols(tree, prefix=''):
    for item in tree.body:
        if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            name = prefix + item.name
            yield name, item
            yield from symbols(item, name + '.')


def secret_check(text):
    patterns = [r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----',
                r'\b(?:sk-ant-|sk-proj-|ghp_|github_pat_)[A-Za-z0-9_-]{16,}',
                r'(?i)AccountKey\s*=\s*[A-Za-z0-9+/]{20,}',
                r'(?i)(?:postgres(?:ql)?|mssql)://[^\s"<>]+:[^\s"<>]+@',
                r'(?i)(?:password|client_secret|api_key|access_token)\s*[=:]\s*[\x22\x27][A-Za-z0-9+/=_!@#$%^&*;:.-]{12,}[\x22\x27]']
    for pattern in patterns:
        if re.search(pattern, text):
            raise ValueError('Possible credential material; refusing artifact (value withheld)')


def snippet(commit, reference, repository):
    file, symbol = reference['file'], reference['symbol']
    source = git_text(commit, file)
    if file.endswith('.py'):
        matches = [item for name, item in symbols(ast.parse(source)) if name == symbol]
        if len(matches) != 1:
            raise ValueError(f'Unresolved/ambiguous symbol: {file}::{symbol}')
        item = matches[0]
        start = min([item.lineno] + [x.lineno for x in item.decorator_list])
        end = item.end_lineno
        # Highlight by AST semantics, never a manually maintained numeric range.
        selector = reference.get('highlight', {}).get('symbol', symbol)
        selected = [x for name, x in symbols(ast.parse(source)) if name == selector]
        if len(selected) != 1: raise ValueError('Highlight symbol does not resolve')
        focus = selected[0]
        highlight = sorted({focus.lineno} | {x.lineno for x in ast.walk(focus)
            if isinstance(x, (ast.Return, ast.Raise)) or isinstance(x, ast.Expr) and isinstance(x.value, ast.Call)})
    elif file.endswith(('.js','.cjs')):
        parsed=subprocess.run(['node',str(ROOT/'scripts/flow-explorer-parser/parse.cjs')],
            input=json.dumps({'source':source,'symbol':symbol}),text=True,encoding='utf8',capture_output=True,check=True)
        loc=json.loads(parsed.stdout);start,end,highlight=loc['start'],loc['end'],loc['highlight']
    else:
        raise ValueError('Language requires an installed parser')
    exact = ''.join(source.splitlines(keepends=True)[start-1:end])
    secret_check(exact)
    return dict(file=file, symbol=symbol, start=start, end=end, text=exact,
                highlight=highlight, note=reference.get('note', ''),
                sha256=hashlib.sha256(exact.encode()).hexdigest(),
                permalink=f'{repository}/blob/{commit}/{file}#L{start}-L{end}')


def resolve(data):
    data = json.loads(json.dumps(data))
    ids = {n['id'] for n in data['nodes']}
    if len(ids) != len(data['nodes']): raise ValueError('Duplicate node ID')
    edge_ids = {e['id'] for e in data['edges']}
    if len(edge_ids) != len(data['edges']): raise ValueError('Duplicate edge ID')
    for n in data['nodes']:
        if n['status'] not in ('verified', 'unverified'): raise ValueError('Invalid verification status')
        if n['status'] == 'unverified' and not n.get('reason'): raise ValueError('Unverified reason required')
        if not n['code_refs'] and not n['record_refs'] and n['status'] != 'unverified':
            raise ValueError('Node lacks source: '+n['id'])
        n['snippets'] = [snippet(data['pinned_commit'], ref, data['repository']) for ref in n['code_refs']]
        n['records'] = []
        for path in n['record_refs']:
            raw = git_bytes(data['pinned_commit'], path)
            n['records'].append(dict(file=path, sha256=hashlib.sha256(raw).hexdigest(),
                permalink=f"{data['repository']}/blob/{data['pinned_commit']}/{path}"))
        if not set(n['failure_edges']) <= edge_ids: raise ValueError('Unknown failure edge')
    for e in data['edges']:
        if e['source'] not in ids or e['target'] not in ids: raise ValueError('Dangling edge')
        if not e.get('refs'):
            e['record_refs'] = next(n['record_refs'] for n in data['nodes'] if n['id']==e['source'])
        if not e.get('refs') and not e.get('record_refs'):
            raise ValueError('Edge lacks provenance')
    used = set()
    for scenario in data['scenarios']:
        if len(scenario['edges']) != len(scenario['nodes'])-1: raise ValueError('Scenario length mismatch')
        for i, identity in enumerate(scenario['edges']):
            edge = next(e for e in data['edges'] if e['id']==identity)
            if [edge['source'],edge['target']] != scenario['nodes'][i:i+2]: raise ValueError('Scenario is not contiguous')
            used.add(identity)
    failures = {e['id'] for e in data['edges'] if e['type'] in ('failure','fallback','ask-back')}
    if failures-used: raise ValueError('Failures missing scenario: '+str(sorted(failures-used)))
    missing = set(data['inventory_ids'])-ids
    if missing: raise ValueError('Inventory nodes omitted')
    data['coverage'] = dict(inventory_items=len(data['inventory_ids']), mapped=len(ids), omitted=[],
        percent=round(100*len(set(data['inventory_ids'])&ids)/len(data['inventory_ids']),2),
        failure_paths=len(failures), failure_paths_in_scenarios=len(failures&used),
        guardrails=sum(len(n['guardrails']) for n in data['nodes']),
        code_references=sum(len(n['code_refs']) for n in data['nodes']),
        unverified=[{'id':n['id'],'reason':n['reason']}for n in data['nodes']if n['status']=='unverified'])
    return data


def build(map_path=DEFAULT, output=None):
    map_path = Path(map_path)
    data = resolve(json.loads(map_path.read_text(encoding='utf8')))
    data['built_at'] = dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds')
    template = (ROOT/'scripts/flow_explorer_template.html').read_text(encoding='utf8')
    payload = json.dumps(data, ensure_ascii=False).replace('<', '\\u003c').replace('>', '\\u003e').replace('&','\\u0026')
    result = template.replace('/*__FLOW_DATA__*/', payload)
    secret_check(result)
    if '/*__FLOW_DATA__*/' in result: raise ValueError('Template not filled')
    output = Path(output or map_path.with_name('dia-flow-explorer.html'))
    output.write_text(result, encoding='utf8')
    map_path.with_name('coverage.json').write_text(json.dumps(data['coverage'],indent=2)+'\n',encoding='utf8')
    return data


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--map', default=str(DEFAULT))
    parser.add_argument('--output')
    args=parser.parse_args()
    data=build(args.map,args.output)
    print(json.dumps(data['coverage'],indent=2))
