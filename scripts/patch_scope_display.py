"""Patch only the scope label in a separately supplied deployed portal script."""
from pathlib import Path


def patch(source,helper):
    before="el('p','','Selected report scope: '+(b===null?'BLANK':fmt(b))+'.')"
    after="el('p','',diaScopeLabel(comparison.model.query)+': '+(b===null?'BLANK':fmt(b))+'.')"
    if source.count(before)!=1:raise ValueError('PORTAL_SCOPE_LABEL_PATCH_TARGET_DIFFERS')
    return helper+'\n'+source.replace(before,after)


def main():
    import argparse
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--input',required=True);p.add_argument('--output',required=True)
    a=p.parse_args();root=Path(__file__).resolve().parents[1]
    Path(a.output).write_text(patch(Path(a.input).read_text(encoding='utf-8'),(root/'apps/demo-kit/scope-label.js').read_text(encoding='utf-8')),encoding='utf-8')

if __name__=='__main__':main()
