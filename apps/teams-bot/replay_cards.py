"""Project saved demo captures only; no API, estate or model calls."""
import argparse
import json
from pathlib import Path
import re
from service import render

def visible(value):
    if isinstance(value,list):return ' '.join(visible(x) for x in value)
    if not isinstance(value,dict):return ''
    return ' '.join(str(v) for k,v in value.items() if k in ('text','title','placeholder','value'))+' '+ ' '.join(visible(v) for k,v in value.items() if k in ('body','actions','card','items','columns','inlines','rows','cells','facts'))

def main():
    p=argparse.ArgumentParser();p.add_argument('manifest',type=Path);p.add_argument('--output',type=Path,required=True);args=p.parse_args()
    manifest=json.loads(args.manifest.read_bytes());projection={}
    if manifest.get('presentation_file'):
        ref=manifest['presentation_file'];projection=json.loads(Path(ref['path']).read_bytes())
    args.output.mkdir(parents=True,exist_ok=True);count=0
    for path in manifest['recordings']:
        record=json.loads(Path(path).read_bytes());result=record['result']
        display=projection.get('recordings',{}).get(record.get('sha256'))
        if display:result['display']=display
        state={'case_id':'saved-replay','mode':'REPLAY','status':'COMPLETED'}
        final=render(state,result,'https://portal.example');text=visible(final)
        if re.search(r'[{}]|\b(?:native|query|case-evidence):|\b(?=[a-f0-9]*[a-f])[a-f0-9]{9,}\b|=\s*(?:true|false)',text,re.I):raise ValueError('Visible internal data in '+Path(path).name)
        if len(json.dumps(final).encode())>24000:raise ValueError('Oversize card')
        (args.output/(Path(path).stem+'.json')).write_text(json.dumps(final,indent=2),encoding='utf8');count+=1
    print(json.dumps({'saved_replays':count,'content_checks':'PASS','model_calls':0}))

if __name__=='__main__':main()
