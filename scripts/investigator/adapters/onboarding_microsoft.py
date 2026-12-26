"""Microsoft onboarding ports. Uses the installed gateway, readers and ticket catalog."""
import json
from pathlib import Path
from ..estate_graph_contract import digest


class MicrosoftOnboarding:
    def __init__(self,manifest,spec,assets,*,state,gateway,scan_config=None,http_identity=None,collector=None,scan_run=None,workspace_permissions=None,read_reuse=None,read_reuse_entries=None,ticket_limit=None,setup_readiness=None,setup_schema_cache=None):
        self.manifest,self.spec,self.assets=manifest,spec,assets
        self.ticket_limit=spec.get('max_requests') if ticket_limit is None else ticket_limit
        self.state,self.gateway,self.scan_config=state,gateway,scan_config
        import os
        self.http_identity=http_identity or os.environ.get('DIA_GATEWAY_HTTP_IDENTITY')
        self.collector=collector;self.scan_run=scan_run
        self.configuration=None;self.native=None;self.factory=None;self.meter=None
        self.workspace_permissions=workspace_permissions
        self.read_reuse=read_reuse
        self.read_reuse_entries=read_reuse_entries
        self.setup_readiness=setup_readiness
        self.setup_schema_cache=setup_schema_cache
    def config(self):
        from ..estate_manifest import validate
        from ..installed_usage_preflight import require_policy
        from .estate_installation import configuration
        self.manifest=validate(self.manifest)
        require_policy(self.state,self.manifest)
        self.configuration=configuration(self.manifest)
        if self.setup_readiness:
            from ..ticket_setup_cache import require_readiness
            from ..estate_onboarding import engine_hash
            require_readiness(self.manifest,self.setup_readiness,runtime_pins=self.readiness_pins(),engine=engine_hash())
        ids={a['id'] for a in self.assets}
        declared={a['asset_id'] for a in self.manifest['layers']+self.manifest['resources']}
        if not declared<=ids:return {'status':'FAIL','reason':'CONFIG_DECLARED_ASSET_NOT_IN_RETAINED_SCAN'}
        graph=self.spec['graph']
        if not graph.get('allowed_objects') or not graph.get('identity'):return {'status':'FAIL','reason':'CONFIG_GRAPH_ADMISSION_MISSING'}
        from scan_estate_graph import Meter
        self.meter=Meter(self.state,{'environment':self.manifest['environment']},self.spec['max_requests'],reporting_mirror=False,enforce_limit=True)
        from .model_transport_readiness import assess
        transports=assess(self.assets,self.configuration)
        blocked=any(row['status'] in ('XMLA_APPROVAL_REQUIRED','READER_SECURITY_REVIEW_REQUIRED') for row in transports)
        return {'status':'FAIL' if blocked else 'PASS','declared_assets':len(declared),
                'model_transports':transports,
                **({'reason':'MODEL_TRANSPORT_REQUIRES_APPROVED_XMLA_BINDING'} if blocked else {})}
    def initialize_catalog(self):
        """Register installed retained metadata without claiming a fresh collection.

        Reproject the explicitly supplied installed assets into graph partitions.
        Native scans refresh this catalog afterward; import alone is never
        proof of a fresh collection or a successful source read.
        """
        estate=self.spec['graph']['estate']
        try:self.state.get('graph_asset_catalog',estate);return {'status':'ALREADY_REGISTERED'}
        except KeyError:pass
        from ..graph_asset_catalog import AssetCatalog
        from ..estate_graph_repository import GraphRepository
        from .estate_graph_static import extract_partitioned,asset_owners
        from .blob_artifacts import recording_stores
        from ..graph_definitions import DefinitionSink
        import os
        from datetime import datetime,timezone
        storage=json.loads(os.environ['DIA_CLOUD_SLIM_RECORDING_JSON'])
        files,_=recording_stores(storage)
        sink=DefinitionSink(files,storage['account_url'].rstrip('/')+'/snapshots',recording_class='EXACT')
        owners=set(asset_owners(self.assets).values())
        catalog=AssetCatalog(GraphRepository(self.state),sink,extract_partitioned,asset_owners,allowed_owners=owners)
        catalog.seed(estate,self.assets,observed_at=datetime.now(timezone.utc).isoformat())
        return {'status':'RETAINED_METADATA_REGISTERED','classification':'NON_BLOCKING',
            'reason':'RETAINED_COLLECTION_TIME_NOT_RECORDED','acceptance_reason':'Registered the installed retained definitions; this is not proof of a fresh native collection.'}

    def _metered(self,call):
        from ..physical_reads import scope
        def physical(kind,operation):
            if self.meter.used>=self.spec['max_requests']:raise ValueError('ONBOARDING_PHYSICAL_CAP_REACHED')
            return self.meter(operation)
        from urllib.error import URLError,HTTPError
        import time
        with scope(physical):
            for attempt in range(3):
                try:return physical('onboarding-native',call)
                except Exception as error:
                    transient=(isinstance(error,(TimeoutError,ConnectionResetError))
                        or isinstance(error,URLError) and not isinstance(error,HTTPError)
                        or getattr(error,'error_number',None)==40613)
                    if not transient or attempt==2:raise
                    time.sleep(attempt+1)
    def close(self):
        if self.meter:self.meter.close()
    def readiness_pins(self):
        from ..estate_onboarding import runtime_inputs
        return runtime_inputs(self.state,self.manifest,self.spec,self.gateway)
    def budget_status(self):
        if self.meter is None:return {}
        monthly=self.meter.before.get('monthly',{})
        result={'month':monthly.get('month_utc'),'scan_used':monthly.get('used',{}).get('SCAN'),
                'source_scan_limit':monthly.get('limits',{}).get('SCAN'),
                'total_used':monthly.get('total'),'source_total_limit':monthly.get('total_limit')}
        try:policy=self.state.get('build_phase_policy','monthly-physical')['body']
        except KeyError:return result
        key='default_limits' if policy.get('limits_effective_month') and policy['limits_effective_month']!=result['month'] else 'limits'
        result['authoritative_scan_limit']=policy.get(key,{}).get('SCAN')
        return result
    def history_routes(self):
        """Only native fact subjects configured for this worker produce history calls."""
        result=[]
        for subject in (self.collector or {}).get('subjects',{}).values():
            workspace,item=subject['workspace'],subject['item']
            if subject['kind']=='MODEL':
                base='https://api.powerbi.com/v1.0/myorg/groups/'+workspace+'/datasets/'+item
                result += [('GET',base+suffix,'model_history') for suffix in ('','/refreshes?$top=20','/refreshSchedule')]
            elif subject['kind']=='JOB':
                result.append(('GET','https://api.fabric.microsoft.com/v1/workspaces/'+workspace+'/items/'+item+'/jobs/instances','job_history'))
        return result
    def gateway_routes(self):
        import os
        identity=self.http_identity;checks=[];missing=[]
        if not identity:return {'status':'FAIL','reason':'GATEWAY_HTTP_CHANNEL_NOT_CONFIGURED'}
        def checked(kind,target,operation):
            try:operation()
            except Exception:missing.append({'operation':kind,'route_hash':digest(target)})
            else:checks.append({'operation':kind,'route_hash':digest(target)})
        for method,url,kind in self.history_routes():
            checked(kind,url,lambda method=method,url=url:self.gateway.http(identity,method,url))
        graph=self.spec['graph']
        for offset in range(0,len(graph['allowed_objects']),1000):
            batch=graph['allowed_objects'][offset:offset+1000]
            checked('lineage',batch,lambda batch=batch:self.gateway.graph_objects(graph['estate'],batch,identity=graph['identity']))
        # Report definitions are read from the installed retained-definition store,
        # not a newly invented provider getDefinition request under the query reader.
        raw=os.environ.get('DIA_CLOUD_SLIM_RECORDING_JSON')
        if not raw:return {'status':'FAIL','reason':'REPORT_METADATA_STORE_NOT_CONFIGURED'}
        storage=json.loads(raw)
        for field,container in (('snapshot_channel','snapshots'),('tape_channel','tapes')):
            grant={'account_url':storage['account_url'],'container':container}
            if grant not in self.gateway.policy['identities'].get(storage[field],{}).get('platform_cas',[]):
                missing.append({'operation':'retained_definitions','route_hash':digest(grant)})
            else:checks.append({'operation':'retained_definitions','route_hash':digest(grant)})
        self._catalog()
        sql_identity=os.environ.get('DIA_GATEWAY_SQL_IDENTITY')
        for key,declared in self.native.routes.items():
            if declared['kind']=='DAX':
                transport=declared['config']['fabric'].get('dax_transport',{})
                target={'workspace':declared['workspace'],'model':declared['model']}
                if transport.get('mode')=='xmla':
                    checked('model_query',target,lambda target=target:self.gateway.native_control(identity,'XMLA_EVALUATE',target,'EVALUATE ROW("probe",1)'))
                else:
                    url='https://api.powerbi.com/v1.0/myorg/groups/'+target['workspace']+'/datasets/'+target['model']+'/executeQueries'
                    body={'queries':[{'query':'EVALUATE ROW("probe",1)'}],'serializerSettings':{'includeNulls':True}}
                    checked('model_query',url,lambda url=url,body=body:self.gateway.http(identity,'POST',url,body=body))
                continue
            # Endpoint identity resolution uses the exact existing preparation port.
            # This mode stops before any native schema/data query.
            route=self.native.prepare(key,read_schema=False)
            settings=route['config']['sql'] if route['kind']=='SOURCE_SQL' else route['config']['fabric']['sql_reader']
            audit_target={'server':settings['server'],'database':route['database']}
            checked('sql_permission_audit',audit_target,lambda target=audit_target:self.gateway.sql_control(sql_identity,target['server'],target['database'],'PERMISSION_AUDIT'))
            for obj in route['objects']:
                m=obj['metadata'];name='['+m['schema_name'].replace(']',']]')+'].['+m['name'].replace(']',']]')+']'
                target={'server':settings['server'],'database':route['database'],'object':name}
                checked('sql_query',target,lambda target=target,name=name:self.gateway.sql(sql_identity,target['server'],target['database'],'SELECT TOP 1 * FROM '+name,objects=[name],max_rows=1,timeout=30))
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
        from functools import partial
        graph.intake_catalog=partial(graph.intake_catalog,include_slicers=True)
        from ..onboarding_graph_cache import memoize
        graph=memoize(graph)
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
        if self.setup_readiness or self.setup_schema_cache:
            from ..ticket_setup_cache import install
            cache=self.setup_readiness['ticket_setup'] if self.setup_readiness else self.setup_schema_cache
            install(self.native,cache,graph_hash=self.readiness_pins()['graph_snapshot_hash'])
        raw_reader=NativeQueries(self.native.routes)
        def reader(*args,**kwargs):return self._metered(lambda:raw_reader(*args,**kwargs))
        reader.routes=raw_reader.routes
        self.reader=reader
        def no_model(*args,**kwargs):raise ValueError('ONBOARDING_AI_FORBIDDEN')
        self.factory=Factory(state=self.state,graph=graph,routes=self.native.routes,native=self.reader,
            context_for=self.native.context,triage_for=no_model,model_for=no_model,reserve=no_model,persist=no_model,
            job_runs=no_model,refresh_history=no_model,prepare_route=self.native.prepare,
            declared_continuations=self.native.declared_continuations,associated_nodes=self.native.associated_nodes)
    def permission_inventory(self):
        """Audit every SQL route before probing data; one refusal cannot hide others."""
        self._catalog()
        from .sql_permissions_audit import run as audit_permissions
        from .metadata_error import safe_failure
        audits=[]
        for identity,declared in sorted(self.native.routes.items()):
            try:
                objects=declared.get('objects',[])
                nodes=self.native.object_nodes(objects[0]['id']) if objects else set()
                route=self.native.prepare(identity,nodes,read_schema=False)
                if route.get('kind') not in ('SOURCE_SQL','FABRIC_SQL'):continue
                settings=route['config']['sql'] if route['kind']=='SOURCE_SQL' else route['config']['fabric']['sql_reader']
                database=route.get('database',settings.get('database'))
                reader=settings['auth'] if route['kind']=='SOURCE_SQL' else settings
                result=self._metered(lambda:audit_permissions(settings['server'],database,reader))
                audits.append({'route':identity,'database':database,'permission_audit':result})
            except Exception as error:
                if type(error).__name__=='UsageHold':raise
                audits.append({'route':identity,'permission_audit':{'status':'UNVERIFIED','failure':safe_failure(error)}})
        failures=[a for a in audits if a['permission_audit']['status']=='WRITE_RIGHTS_FOUND']
        exceptions=[{'reason':'PERMISSION_AUDIT_UNVERIFIED','route':a['route'],'classification':'NON_BLOCKING'} for a in audits if a['permission_audit']['status']=='UNVERIFIED']
        return {'status':'FAIL' if failures else 'PASS','audits':audits,'exceptions':exceptions}

    def access(self):
        self._catalog()
        if self.setup_readiness:
            from copy import deepcopy
            from ..ticket_setup_cache import require
            require(self.setup_readiness['ticket_setup'],graph_hash=self.readiness_pins()['graph_snapshot_hash'])
            result=deepcopy(next(s for s in self.setup_readiness['stages'] if s['stage']=='access'))
            result.update(execution='REUSED_QUALIFIED_SETUP_PROOF',
                          source_receipt_hash=digest(self.setup_readiness),
                          source_engine_hash=self.setup_readiness['pins']['engine_hash'],
                          observed_at=self.setup_readiness['ticket_setup']['observed_at'],
                          qualification='No new native access assertion. Same engine, setup-contract version, graph, reader and routes; native ticket SELECT guards remain current.')
            return result
        from ..investigative_queries import validate
        from ..onboarding_probes import table_query
        checks=[];probed=set()
        from .workspace_permission_sources import check as check_workspace_permissions
        workspace_audit=check_workspace_permissions(self.manifest,self.workspace_permissions)
        inventory=self.permission_inventory()
        workspace_writes=[f for f in workspace_audit.get('findings',[]) if f.get('source_status')=='RECORDED' or f.get('permission') in ('Write','ReadWrite','Modify','Delete','Create','Control','FullControl','Reshare')]
        exceptions=[{'reason':'WORKSPACE_PERMISSION_AUDIT_HYGIENE','classification':'NON_BLOCKING','evidence':workspace_audit}] if workspace_audit['status']!='PASS' and not workspace_writes else []
        exceptions+=inventory.get('exceptions',[])
        exceptions+=[{'database':a.get('database'),**e} for a in inventory['audits'] for e in a['permission_audit'].get('exceptions',[])]
        audit_context={'permission_inventory':inventory,'workspace_permissions':workspace_audit,'exceptions':exceptions}
        if inventory['status']!='PASS' or workspace_writes:
            write=any(a['permission_audit']['status']=='WRITE_RIGHTS_FOUND' for a in inventory['audits'])
            return {'status':'FAIL','reason':'ACCESS_WRITE_PERMISSION_FOUND' if write else 'ACCESS_PERMISSION_AUDIT_UNVERIFIED',
                    'permission_inventory':inventory,'workspace_permissions':workspace_audit,'exceptions':exceptions,'checks':checks}
        transport_checks=self.model_transport_access()
        if transport_checks['status']!='PASS':return {**audit_context,**transport_checks,'checks':checks}
        for layer in self.manifest['layers']:
            routes=[(i,r) for i,r in self.native.routes.items() if layer['asset_id'] in r['asset_ids'] or layer['asset_id']==r.get('container')]
            if len(routes)!=1:return {'status':'FAIL','reason':'ACCESS_DECLARED_LAYER_ROUTE_NOT_UNIQUE','layer':layer['role'],**audit_context}
            try:
                identity,declared=routes[0]
                if (identity,layer['role']) in probed:continue
                candidates=[o for o in declared['objects'] if o['id']==layer['asset_id']]
                if not candidates:
                    candidates=[o for o in declared['objects'] if o.get('kind')=='SemanticTable' or 'schema_name' in o.get('metadata',{})]
                if not candidates:raise ValueError('ACCESS_LAYER_HAS_NO_QUERYABLE_OBJECT')
                selected=sorted(candidates,key=lambda o:o['id'])[0]
                nodes=self.native.object_nodes(selected['id'])
                route=self.native.prepare(identity,nodes,read_schema=False) if self.native is not None else self.factory.prepare(identity,nodes)
                route=self.factory.prepare(identity,nodes)
                obj=next(o for o in route['objects'] if o['id']==selected['id'])
                query=table_query(route,obj)
                bound=validate(query,route,rows=1);result=self.reader(identity,bound,timeout_seconds=30)
                count=len(result.get('rows',[]));checks.append({'layer':layer['role'],'rows':count})
                probed.add((identity,layer['role']))
                if not count:exceptions.append({'layer':layer['role'],'reason':'BOUNDED_READ_ACCEPTED_EMPTY','classification':'NON_BLOCKING','acceptance_reason':'The validated read succeeded; an empty table or visible slice is not a missing read permission.'})
            except Exception as error:
                if type(error).__name__=='UsageHold':raise
                from .metadata_error import safe_failure
                failure=safe_failure(error)
                if type(getattr(error,'error_number',None)) is int:failure['sql_error_number']=error.error_number
                if getattr(error,'error_kind',None) in ('SqlException','InvalidOperationException','MethodException','ArgumentException','TransportError'):
                    failure['sql_error_kind']=error.error_kind
                guard=getattr(error,'read_only_guard',{})
                if isinstance(guard,dict) and guard.get('guard') in ('sql_database_permissions','sql_object_permissions'):
                    failure['read_only_guard']={'guard':guard['guard']}
                    from .sql_permission_sources import validate_result
                    if 'sources' in guard:failure['read_only_guard']['sources']=validate_result(guard['sources'])
                    count=guard.get('unexpected_permission_count')
                    if type(count)is int and 0<=count<=10000:failure['read_only_guard']['unexpected_permission_count']=count
                    from .sql_guard_diagnostics import permission_label
                    label=permission_label(guard.get('unexpected_permission'))
                    if label is not None:failure['read_only_guard']['unexpected_permission']=label
                if getattr(error,'stage',None) in ('setup','token','connect','query','unknown'):failure['stage']=error.stage
                return {'status':'FAIL','reason':'ACCESS_LAYER_PROBE_FAILED','layer':layer['role'],
                        'failure':failure,'checks':checks,**audit_context}
        return {'status':'PASS','checks':checks,**({'model_transport_checks':transport_checks['models']} if transport_checks['models'] else {}),**({'exceptions':exceptions} if exceptions else {}),**({'permission_inventory':inventory} if inventory['audits'] else {}),
                **({'workspace_permissions':workspace_audit} if workspace_audit.get('workspaces') else {})}
    def model_transport_access(self):
        """Catch unusable model protocols before visual traversal; never fallback."""
        from ..investigative_queries import validate
        from ..onboarding_probes import table_query
        checks=[]
        for identity,route in self.native.routes.items():
            if route.get('kind')!='DAX':continue
            model=route['container'];transport=route['config']['fabric'].get('dax_transport',{}).get('mode','execute_queries')
            try:
                tables=[obj for obj in route['objects'] if obj.get('kind')=='SemanticTable' and any(
                    c.get('kind')=='SemanticColumn' and c.get('parent_id')==obj['id'] for c in route['objects'])]
                if not tables:raise ValueError('MODEL_PROTOCOL_SCHEMA_NOT_RETAINED')
                bound=validate(table_query(route,sorted(tables,key=lambda obj:obj['id'])[0]),route,rows=1)
            except ValueError:
                return {'status':'FAIL','reason':'MODEL_PROTOCOL_PROBE_NOT_VALIDATED','model':model,'models':checks}
            try:
                result=self.reader(identity,bound,timeout_seconds=30)
                if not 0<=len(result.get('rows',[]))<=1:raise ValueError('MODEL_PROTOCOL_PROBE_RESPONSE_INVALID')
                checks.append({'model':model,'transport':transport,'status':'PASS','execution':'NATIVE_BOUNDED_MODEL_PROBE'})
            except Exception as error:
                from run_native_diagnostic import worker_failure
                return {'status':'FAIL','reason':'MODEL_QUERY_TRANSPORT_NOT_USABLE','model':model,
                    'transport':transport,'failure':worker_failure(error),'models':checks,
                    'transport_review':{'operation':'XMLA_EVALUATE','target':{'workspace':route['workspace'],'model':route['model']},
                        'applied':False,'required_before_approval':['native connection mode','existing reader Read+Build'],
                        'note':'Check permissions and SSO/RLS compatibility; this does not authorize a fallback or a grant.'}}
        return {'status':'PASS','models':checks}
    def scan(self):
        if not self.scan_config:return {'status':'FAIL','reason':'FRESH_SCAN_CONFIGURATION_REQUIRED'}
        from scan_estate_graph import execute,validate as validate_scan
        validate_scan(self.scan_config)
        if self.scan_run:
            if not isinstance(self.scan_run,str) or not 1<=len(self.scan_run)<=200:raise ValueError('FRESH_SCAN_RECEIPT_REFERENCE_REQUIRED')
            result=self.state.get('graph_scan_run',self.scan_run)['body']
            from ..onboarding_scans import matches
            # The collection receipt binds its original collection namespace.
            # A staged graph is a separately pinned projection, not a new scan.
            collection_estate=self.scan_config['estate']
            if not matches(result,self.scan_run,collection_estate,self.scan_config,
                           self.state.get('graph_asset_catalog',collection_estate)['body'],maximum_age=None):
                return {'status':'FAIL','reason':'FRESH_SCAN_RECEIPT_DOES_NOT_MATCH'}
        else:result=execute(self.scan_config)
        collections=[result,*result.get('sql_collectors',[]),*result.get('container_schema_collectors',[])]
        expected={'fabric://'+self.scan_config['workspace']+'/'+key for key in self.scan_config['owners']}
        for group in self.scan_config.get('sql',[]):expected.update(group['objects'])
        observed={o['owner']:o.get('status') for collection in collections for o in collection.get('owners',[])}
        # Incomplete listings forbid inferring deletion; they do not mean that
        # an explicitly configured owner was unobserved. Require every owner.
        allowed={'RESCANNED','UNCHANGED_SIGNAL','UNCHANGED_DEFINITION','SEEDED'}
        from datetime import datetime,timezone
        completed=datetime.fromisoformat(result.get('completed_at',result['observed_at']).replace('Z','+00:00'))
        scan_exceptions=[{'reason':'SCAN_RECEIPT_AGE','classification':'NON_BLOCKING','completed_at':completed.isoformat(),'acceptance_reason':'The retained receipt has matching estate/config/graph hashes; current reads and traversal remain mandatory.'}] if (datetime.now(timezone.utc)-completed).total_seconds()>600 else []
        scan_exceptions+=[{'reason':'SCAN_OWNER_UNAVAILABLE','owner':o,'status':observed.get(o),'classification':'NON_BLOCKING','acceptance_reason':'Definition collection hygiene; actual layer reads and visual-to-source traversal are independently required.'} for o in sorted(expected) if observed.get(o) not in allowed]
        if not expected or not any(observed.get(o) in allowed for o in expected):return {'status':'FAIL','reason':'FRESH_SCAN_NOT_COMPLETE'}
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
        from .native_observation_merge import merge
        installed=self.assets
        _,collected,_,_=inventory.snapshot(config['estate'])
        self.assets=merge(collected,installed)
        # Discard the pre-scan route cache. The same admitted graph is loaded again.
        self.native=None;self.factory=None;self._catalog()
        from ..onboarding_intake import check
        from ..guided_intake import Catalog
        intake=check(Catalog(self.factory.graph.intake_catalog()),self.native.assets)
        return {'status':'PASS','source':'NATIVE_SCAN','objects':len(self.native.assets),'exceptions':scan_exceptions,
                'intake_check':intake}
    def traversal(self):
        from ..onboarding_traversal import traverse
        from ..onboarding_visual_plan import plans
        if self.read_reuse_entries is not None:
            from .onboarding_read_reuse import ReadReuse
            self.read_reuse=ReadReuse(self.read_reuse_entries,assets=self.assets,
                nodes=list(self.native.graph_nodes.values()),configuration=self.configuration)
        def plan(catalog,target):return plans(self.native,catalog,target)
        return traverse(self.factory,self.native,self.manifest,self.reader,default_plan=plan,read_reuse=self.read_reuse)

    def ticket_budget(self):
        """Exercise the actual Factory.setup path with all estate reads refused."""
        from copy import deepcopy
        from ..ticket_setup_cache import build,install,before_investigation
        from ..ticket_target_confirmation import confirm
        from ..ticket_request_budget import SETUP_LIMIT
        from ..guided_intake import Catalog
        if type(self.ticket_limit)is not int or not 1<=self.ticket_limit<=100:
            raise ValueError('TICKET_INVESTIGATION_ALLOWANCE_INVALID')
        graph_hash=self.readiness_pins()['graph_snapshot_hash']
        cache=build(self.native,graph_hash=graph_hash,
                    observed_at=(self.setup_readiness['ticket_setup']['observed_at'] if self.setup_readiness else
                                 self.setup_schema_cache['observed_at'] if self.setup_schema_cache else None))
        install(self.native,cache,graph_hash=graph_hash)
        before_investigation(self.native)
        self.factory.registry=deepcopy(self.native.routes)
        self.factory.confirm_target=confirm
        self.factory.candidate_query_for=self.native.candidate_query
        catalog=Catalog(self.factory.graph.intake_catalog())
        visuals=[v for report in catalog.reports() for page in catalog.pages(report['id'])
                 for v in catalog.visuals(report['id'],page['id']) if v.get('measures')]
        # Fixed deterministic sample, including the longest retained path.
        ranked=[];excluded=[]
        for visual in visuals:
            reports=catalog.reports_for(visual['id'])
            if len(reports)!=1:continue
            report=reports[0]['id']
            pages=[p['id'] for p in catalog.pages(report) if any(v['id']==visual['id'] for v in catalog.visuals(report,p['id']))]
            if len(pages)!=1:continue
            intake={'report':report,'page':pages[0],'visual':visual['id'],
                    'measure':visual['measures'][0]['id'],'description':visual.get('label',visual.get('name','')),'details':{'filters':[]}}
            from ..ticket_target_confirmation import TargetNeedsInput,TargetSetupBlocked
            try:confirm(self.factory,{'intake':intake})
            except (TargetNeedsInput,TargetSetupBlocked) as error:
                excluded.append({'visual':visual['id'],'reason':str(error),
                                 'qualification':'Needs a cell or scope choice; not an unfiltered sample.'})
                continue
            size=len(self.factory.target_path(intake)['nodes'])
            ranked.append((size,visual['id'],intake))
        ranked.sort(key=lambda row:(row[0],row[1]))
        if not ranked:raise ValueError('TICKET_BUDGET_NO_DATA_VISUAL_SAMPLE')
        selected={row[1]:row for row in (ranked[0],ranked[len(ranked)//2],ranked[-1])}
        self.ticket_flow_sample=deepcopy(ranked[0][2])
        samples=[]
        for _,visual,intake in selected.values():
            before=self.meter.used
            prepared=self.factory.setup({'id':'onboarding-setup:'+digest(intake),
                                         'estate':self.spec['graph']['estate'],'intake':intake})
            used=self.meter.used-before
            if used:raise ValueError('TICKET_SETUP_UNEXPECTED_NATIVE_READ')
            if not prepared['context'].get('target_confirmation'):
                raise ValueError('TICKET_SCOPE_NOT_CONFIRMED_BEFORE_INVESTIGATION')
            if prepared['queries'].records:raise ValueError('TICKET_SETUP_USED_INVESTIGATION_QUERY')
            samples.append({'visual':visual,'setup_used':used,'setup_limit':SETUP_LIMIT,
                            'investigation_used':0,'investigation_remaining':self.ticket_limit})
        return {'status':'PASS','samples':samples,'setup_cache':cache,'scope_choices_required':excluded,
                'security_recheck':'CURRENT_NATIVE_PERMISSION_GUARDS_BEFORE_EACH_SELECT',
                'graph_hash':graph_hash}

    def ticket_flow(self):
        """Real portal/case/engine flow; recorded I/O, estate's qualified bindings."""
        from copy import deepcopy
        from ..guided_intake import Catalog
        from ..offline_portal_flow import check
        intake=deepcopy(self.ticket_flow_sample)
        before=self.meter.used
        prepared=self.factory.setup({'id':'onboarding-flow:'+digest(intake),
            'estate':self.spec['graph']['estate'],'intake':intake})
        result=check(estate=self.spec['graph']['estate'],
            catalog=Catalog(self.factory.graph.intake_catalog()),intake=intake,
            routes=deepcopy(self.factory.routes),candidate_query=self.native.candidate_query,
            context_for=lambda *_:deepcopy(prepared['context']),path=prepared['context']['path'],
            allowed=self.factory.graph.allowed,investigation_limit=self.ticket_limit)
        if self.meter.used!=before:raise ValueError('OFFLINE_TICKET_FLOW_USED_NATIVE_READ')
        result['visual']=intake['visual']
        return result
