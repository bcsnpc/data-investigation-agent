"""Exercise native report/page/title intake without a model or data query."""
from .guided_intake import prefill, VERSION
from .intake_span_references import tokens


def check(catalog, assets=None):
    assets={a['id']:a for a in assets} if isinstance(assets,list) else (assets or {})
    results=[]
    for report in catalog.reports():
        for page in catalog.pages(report['id']):
            for visual in catalog.visuals(report['id'],page['id']):
                node=catalog.nodes[visual['id']]
                asset=assets.get(node.get('properties',{}).get('asset_id'),{})
                kind=asset.get('metadata',{}).get('visual',{}).get('visualType')
                if kind in ('textbox','slicer','image','shape'):
                    continue
                if not kind and not any(e['source']==visual['id'] and e['kind']=='COMPUTED_FROM' for e in catalog.edges):
                    continue
                text=f'In the "{report["name"]}" report, on the "{page["name"]}" page, how is the "{visual["name"]}" visual calculated?'
                parts=tokens(text)
                start=text.rfind('"'+visual['name']+'"')+1
                end=start+len(visual['name'])
                selected=[i+1 for i,p in enumerate(parts) if p['start']<end and p['end']>start]
                proposal={'version':VERSION,'report':report['id'],'page':page['id'],'visual':visual['id'],
                          'issue_type':'HOW_IS_THIS_CALCULATED','compared_with':{'kind':'NOTHING'}}
                row={'report':report['id'],'page':page['id'],'visual':visual['id'],'title':visual['name']}
                import re
                if not visual['name'] or re.fullmatch(r'[a-fA-F0-9-]{12,}',visual['name']):
                    row.update(status='NEEDS_INPUT',reason='VISUAL_TITLE_NOT_RECORDED')
                    results.append(row)
                    continue
                try:
                    value=prefill(text,proposal,catalog,provenance={'visual':[selected[0],selected[-1]]})
                    resolved=value.get('intake',value.get('prefilled',value))
                    ok=value.get('status')!='NEEDS_INPUT' and resolved.get('visual')==visual['id']
                    row.update(status='PASS' if ok else 'NEEDS_INPUT',reason=None if ok else value.get('code','TARGET_NOT_UNIQUE'))
                except (ValueError,IndexError) as error:
                    row.update(status='FAIL',reason=str(error))
                results.append(row)
    return {'status':'PASS' if results and all(r['status']=='PASS' for r in results) else 'FAIL',
            'checked':len(results),'resolved':sum(r['status']=='PASS' for r in results),
            'results':results,'physical_requests':0,'model_calls':0}
