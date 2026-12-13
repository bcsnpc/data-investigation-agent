"""Reuse captured readability, never values or a result for a different scope.

Qualification probes have an explicit unfiltered CONNECTIVITY_ONLY scope.
Each proof pins the visual, its measures/model definition and reader settings.
It does not assert that a newly compiled query executed or returned any rows.
"""
from dataclasses import dataclass
from urllib.parse import unquote
from ..estate_graph_contract import digest
from .dax_transport import select
from .estate_graph_static import StaticGraph
from types import SimpleNamespace


@dataclass(frozen=True)
class Proof:
    receipt_hash: str
    context_hash: str
    visual: str
    captured_visual: str | None = None


def target(assets,visual_asset):
    by={a['id']:a for a in assets}
    asset=by[visual_asset]
    from .native_catalog_projection import native_parent
    report=visual_asset;seen=set()
    while report in by and by[report]['kind']!='Report':
        if report in seen:raise ValueError('READ_REUSE_CONTAINMENT_CYCLE')
        seen.add(report);report=native_parent(by[report])
    if report not in by:raise ValueError('READ_REUSE_REPORT_NOT_RESOLVED')
    model=StaticGraph.model_for_report(SimpleNamespace(assets=by),report)
    if not model:raise ValueError('READ_REUSE_MODEL_NOT_RESOLVED')
    path=unquote(visual_asset.split('/visual/',1)[1])
    return report,model,path


def fingerprint(assets, configuration, visual_asset):
    report,model,path=target(assets,visual_asset)
    pieces=path.split('/visuals/',1)
    page=pieces[0]+'/page.json' if len(pieces)==2 else None
    definitions=[(a['name'],a['metadata']['content']) for a in assets if a['kind']=='DefinitionPart' and
        ((a['parent_id']==report and a['name'] in (path,page,'definition/report.json','report.json')) or
         (a['parent_id']==model and a['name']=='model.bim'))]
    if not any(name==path for name,_ in definitions) or not any(name=='model.bim' for name,_ in definitions):
        raise ValueError('READ_REUSE_DEFINITIONS_NOT_RETAINED')
    workspace,identity=model.removeprefix('fabric://').split('/')
    fabric=select(configuration['fabric'],workspace,identity)
    reader={k:fabric[k] for k in ('auth','native_reader','sql_reader','dax_transport') if k in fabric}
    physical={'SqlObject','SqlColumn','LakehouseTable','LakehouseColumn','WarehouseTable','WarehouseColumn','NativeSqlModuleMetadata','SourceConnection'}
    basis=[(a['id'],a['kind'],a.get('parent_id'),a['name'],a.get('metadata',{})) for a in assets if
        a['kind'] in physical or a['kind']=='DefinitionPart' and
        (a['name'].endswith(('.py','.sql','.m')) or a['name'] in ('pipeline-content.json','copyjob-content.json'))]
    return digest(dict(visual=visual_asset,model=model,definitions=sorted(definitions),reader=reader,
        physical_and_transformation_basis=sorted(basis,key=lambda row:row[0]),
        sources={k:configuration[k] for k in ('sql','sql_connections','layer_roles') if k in configuration},
        scope={'kind':'CONNECTIVITY_ONLY','filters':[],'ask_back':None}))


class ReadReuse:
    def __init__(self,entries,*,assets,nodes,configuration):
        self.assets,self.configuration=assets,configuration
        self.current={n['id']:n.get('properties',{}).get('asset_id') for n in nodes}
        by_asset={}
        for n in nodes:
            if n.get('kind') in ('VISUAL','SLICER'):
                by_asset.setdefault(n.get('properties',{}).get('asset_id'),[]).append(n['id'])
        self.proofs={}
        for entry in entries:
            receipt=entry['receipt']
            traversal=receipt.get('traversal') or next(
                (s for s in receipt.get('stages',[]) if s['stage']=='traversal'),None)
            if not traversal:raise ValueError('READ_REUSE_CAPTURED_TRAVERSAL_REQUIRED')
            gaps={g['visual'] for g in traversal['coverage']['gaps']}
            probes=traversal.get('probes',[])
            if any(type(p.get('rows')) is not int or p['rows'] not in (0,1) or p.get('scope')!='CONNECTIVITY_ONLY' or
                   p.get('validation')!='allowed' for p in probes):
                raise ValueError('READ_REUSE_SCOPE_OR_ROWS_NOT_ESTABLISHED')
            data={p['visual'] for p in probes if p['layer']=='SEMANTIC'}-gaps
            static={e['visual'] for e in traversal.get('exceptions',[]) if e.get('reason')=='STATIC_PRESENTATION_VISUAL'}-gaps
            passed=data|static
            known={p['visual'] for p in probes}|gaps|static
            coverage=traversal['coverage']
            if len(passed)!=coverage['fully_traversable'] or len(known)!=coverage['visuals']:
                raise ValueError('READ_REUSE_CAPTURE_COVERAGE_INCONSISTENT')
            old={n['id']:n.get('properties',{}).get('asset_id') for n in entry['nodes']}
            for visual in passed:
                if visual not in old:continue
                matches=by_asset.get(old[visual],[])
                if len(matches)!=1:continue
                current_visual=matches[0]
                if visual in static:continue # Existing static path needs no physical probe.
                previous=fingerprint(entry['assets'],entry['configuration'],old[visual])
                current=fingerprint(assets,configuration,self.current[current_visual])
                if previous==current:
                    self.proofs[current_visual]=Proof(digest(receipt),current,current_visual,visual)

    def __call__(self,catalog,visual,plan):
        if (plan.get('probe_scope')!='CONNECTIVITY_ONLY' or
                plan.get('intake')!={'visual':visual} or plan.get('scope_evidence',{}).get('restrictions')):
            return None
        proof=self.proofs.get(visual)
        if proof and proof.context_hash==fingerprint(self.assets,self.configuration,self.current[visual]):return proof
        return None
