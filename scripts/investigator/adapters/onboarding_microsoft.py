"""Microsoft onboarding ports. Uses the installed gateway, readers and ticket catalog."""
import json
from pathlib import Path
from ..estate_graph_contract import digest


class MicrosoftOnboarding:
    def __init__(self,manifest,spec,assets,*,state,gateway,scan_config=None):
        self.manifest,self.spec,self.assets=manifest,spec,assets
        self.state,self.gateway,self.scan_config=state,gateway,scan_config
        self.configuration=None;self.native=None;self.factory=None;self.meter=None
    def config(self):
        from ..estate_manifest import validate
        from ..installed_usage_preflight import require_policy
        from .estate_installation import configuration
        self.manifest=validate(self.manifest)
        require_policy(self.state,self.manifest)
        self.configuration=configuration(self.manifest)
        ids={a['id'] for a in self.assets}
        declared={a['asset_id'] for a in self.manifest['layers']+self.manifest['resources']}
        if not declared<=ids:return {'status':'FAIL','reason':'CONFIG_DECLARED_ASSET_NOT_IN_RETAINED_SCAN'}
        graph=self.spec['graph']
        if not graph.get('allowed_objects') or not graph.get('identity'):return {'status':'FAIL','reason':'CONFIG_GRAPH_ADMISSION_MISSING'}
        from scan_estate_graph import Meter
        self.meter=Meter(self.state,{'environment':self.manifest['environment']},self.spec['max_requests'],reporting_mirror=False,enforce_limit=True)
        return {'status':'PASS','declared_assets':len(declared)}
    def _metered(self,call):
        from ..physical_reads import scope
        def physical(kind,operation):
            if self.meter.used>=self.spec['max_requests']:raise ValueError('ONBOARDING_PHYSICAL_CAP_REACHED')
            return self.meter(operation)
        with scope(physical):return physical('onboarding-native',call)
    def close(self):
        if self.meter:self.meter.close()
    def gateway_routes(self):
        identity=self.spec['graph']['identity'];checks=[];missing=[]
        def route(method,url,body=None):
            try:self.gateway.http(identity,method,url,body=body)
            except Exception:missing.append({'method':method,'route_hash':digest(url)})
            else:checks.append({'method':method,'route_hash':digest(url)})
        for a in self.assets:
            if a['kind'] not in ('SemanticModel','Report','Lakehouse','Warehouse','DataPipeline','Notebook','CopyJob'):continue
            parts=a['id'].removeprefix('fabric://').split('/')
            if len(parts)!=2:continue
            workspace,item=parts
            base='https://api.fabric.microsoft.com/v1/workspaces/'+workspace
            if a['kind']=='SemanticModel':
                p='https://api.powerbi.com/v1.0/myorg/groups/'+workspace+'/datasets/'+item
                for suffix in ('','/refreshes?$top=20','/refreshSchedule'):route('GET',p+suffix)
                route('POST',base+'/semanticModels/'+item+'/getDefinition')
            elif a['kind']=='Report':
                route('GET','https://api.powerbi.com/v1.0/myorg/groups/'+workspace+'/reports/'+item+'/pages')
                route('POST',base+'/reports/'+item+'/getDefinition')
            elif a['kind'] in ('Lakehouse','Warehouse'):
                plural='lakehouses' if a['kind']=='Lakehouse' else 'warehouses'
                route('GET',base+'/'+plural+'/'+item)
            else:route('GET',base+'/items/'+item+'/jobs/instances')
        return {'status':'FAIL' if missing else 'PASS','checked':len(checks),'missing':missing}
    def _catalog(self):
        if self.native is not None:return
        from cloud_guided_investigator import metadata_tokens
        from metadata_auth import MetadataHttp
        from ..estate_graph_api import GraphAPI
        from ..estate_graph_repository import GraphRepository
        from .ai_native_catalog import NativeCatalog
        from .investigative_native import NativeQueries
        from ..guided_investigator_installation import Factory
        graph_spec=self.spec['graph']
        graph=GraphAPI(GraphRepository(self.state),self.gateway,identity=graph_spec['identity'],estate=graph_spec['estate'],allowed_objects=graph_spec['allowed_objects'],max_nodes=200,max_edges=500,max_bytes=256000)
        http=MetadataHttp(metadata_tokens(self.configuration),meter=self._metered)
        def endpoint(container):
            workspace,item=container['id'].removeprefix('fabric://').split('/')
            plural='lakehouses' if container['kind']=='Lakehouse' else 'warehouses'
            response=http('workspaces/'+workspace+'/'+plural+'/'+item)
            if response['status_code']!=200:raise ValueError('ONBOARDING_ENDPOINT_METADATA_UNAVAILABLE')
            return response['text']
        from fabric_sql_surface import read
        from run_source_diagnostic import transport
        self.native=NativeCatalog.from_graph(graph,assets=self.assets,configuration=self.configuration,endpoint=endpoint,
            sql_read=lambda config,database,query:self._metered(lambda:read(config,database,query)),
            source_read=lambda config,query:self._metered(lambda:transport(config,query)),record=lambda _:None)
        raw_reader=NativeQueries(self.native.routes)
        def reader(*args,**kwargs):return self._metered(lambda:raw_reader(*args,**kwargs))
        reader.routes=raw_reader.routes
        self.reader=reader
        def no_model(*args,**kwargs):raise ValueError('ONBOARDING_AI_FORBIDDEN')
        self.factory=Factory(state=self.state,graph=graph,routes=self.native.routes,native=self.reader,
            context_for=self.native.context,triage_for=no_model,model_for=no_model,reserve=no_model,persist=no_model,
            job_runs=no_model,refresh_history=no_model,prepare_route=self.native.prepare,
            declared_continuations=self.native.declared_continuations,associated_nodes=self.native.associated_nodes)
    def access(self):
        self._catalog()
        from ..investigative_queries import validate
        checks=[]
        for layer in self.manifest['layers']:
            routes=[(i,r) for i,r in self.native.routes.items() if layer['asset_id'] in r['asset_ids']]
            if len(routes)!=1:return {'status':'FAIL','reason':'ACCESS_DECLARED_LAYER_ROUTE_NOT_UNIQUE','layer':layer['role']}
            identity,_=routes[0];nodes=self.native.object_nodes(layer['asset_id'])
            route=self.factory.prepare(identity,nodes)
            if route['dialect']=='DAX':
                table=next((o for o in route['objects'] if o['id']==layer['asset_id']),None)
                if not table:return {'status':'FAIL','reason':'ACCESS_MODEL_TABLE_NOT_OPENED','layer':layer['role']}
                query="EVALUATE TOPN(1,'"+table['name'].replace("'","''")+"')"
            else:
                obj=next(o for o in route['objects'] if o['id']==layer['asset_id']);m=obj['metadata']
                query='SELECT TOP 1 * FROM ['+m['schema_name'].replace(']',']]')+'].['+m['name'].replace(']',']]')+']'
            bound=validate(query,route,rows=1);result=self.reader(identity,bound,timeout_seconds=30)
            count=len(result.get('rows',[]));checks.append({'layer':layer['role'],'rows':count})
            if not count:return {'status':'FAIL','reason':'ACCESS_PROBE_RETURNED_NO_ROWS','checks':checks}
        return {'status':'PASS','checks':checks}
    def scan(self):
        if not self.scan_config:return {'status':'FAIL','reason':'FRESH_SCAN_CONFIGURATION_REQUIRED'}
        from scan_estate_graph import execute
        result=execute(self.scan_config)
        collections=[result,*result.get('sql_collectors',[]),*result.get('container_schema_collectors',[])]
        if any(c.get('listing_complete') is not True or any(o.get('status')=='UNAVAILABLE' for o in c.get('owners',[])) for c in collections):
            return {'status':'FAIL','reason':'FRESH_SCAN_NOT_COMPLETE'}
        from ..graph_asset_catalog import AssetCatalog
        from ..estate_graph_repository import GraphRepository
        from .estate_graph_static import extract_partitioned,asset_owners
        from .blob_artifacts import recording_stores
        from ..graph_definitions import DefinitionSink
        config=self.scan_config
        files,_=recording_stores(config['storage'])
        sink=DefinitionSink(files,config['definition_uri_prefix'],recording_class='EXACT')
        owners={'fabric://'+config['workspace']+'/'+key for key in config['owners']}
        for group in config.get('sql',[]):owners.update(group['objects'])
        inventory=AssetCatalog(GraphRepository(self.state),sink,extract_partitioned,asset_owners,allowed_owners=owners)
        _,self.assets,_,_=inventory.snapshot(config['estate'])
        # Discard the pre-scan route cache. The same admitted graph is loaded again.
        self.native=None;self.factory=None;self._catalog()
        return {'status':'PASS','source':'NATIVE_SCAN','objects':len(self.native.assets)}
    def traversal(self):
        from ..onboarding_traversal import traverse
        def plan(catalog,target):
            reports=catalog.reports_for(target)
            if len(reports)!=1:raise ValueError('ONBOARDING_VISUAL_REPORT_NOT_UNIQUE')
            visuals=[v for p in catalog.pages(reports[0]['id']) for v in catalog.visuals(reports[0]['id'],p['id']) if v['id']==target]
            if len(visuals)!=1 or not visuals[0].get('measures'):raise ValueError('ONBOARDING_VISUAL_MEASURES_ABSENT')
            return [self.native.candidate_query(catalog,target,{'description':'','details':{}},measure_id=m['id'],total=True) for m in visuals[0]['measures']]
        return traverse(self.factory,self.native,self.manifest,self.reader,default_plan=plan)
