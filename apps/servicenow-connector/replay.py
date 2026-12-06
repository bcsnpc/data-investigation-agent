"""Explicit saved-case files only. No API, ServiceNow, estate or provider calls."""
import argparse
import hashlib
import json
from pathlib import Path
import re
from renderer import Renderer


def check(paths):
    renderer = Renderer(); results=[]
    for path in paths:
        value=json.loads(Path(path).read_bytes())
        if not isinstance(value,dict) or not isinstance(value.get('result'),dict):continue
        result=dict(value['result'])
        if isinstance(value.get('display'),dict):result['display']=value['display']
        projected=renderer.final({'mode':'REPLAY','elapsed_seconds':value.get('elapsed_seconds')},
                                 result,'https://portal.example.test/')
        for field in ('customer','engineer'):
            text=projected[field]
            if re.search(r'[{}]|\b(?:native|query|case-evidence):|\b(?=[a-f0-9]*[a-f])[a-f0-9]{9,}\b|=\s*(?:true|false)',text,re.I):
                raise ValueError('INTERNAL_CONTENT: '+Path(path).name)
            if len(text)>12000:raise ValueError('JOURNAL_BOUND')
        results.append({'file':Path(path).name,'sha256':hashlib.sha256(Path(path).read_bytes()).hexdigest(),
                        'customer_chars':len(projected['customer']),'engineer_chars':len(projected['engineer'])})
    return {'checked':len(results),'content_checks':'PASS','model_calls':0,'estate_reads':0,'records':results}


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--manifest',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    args=p.parse_args();report=check(json.loads(args.manifest.read_text(encoding='utf-8-sig')));args.output.write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
    print(json.dumps({k:v for k,v in report.items() if k!='records'}))
