"""Offline, adapter-owned checks for retained Microsoft model bindings."""
import json


def declared(configuration,assets,nodes,edges):
    from .ai_native_catalog import NativeCatalog
    adapters=configuration['installation']['adapters']
    if len(adapters)!=1 or adapters[0]['implementation']!='microsoft':
        raise ValueError('UNSUPPORTED_NATIVE_BINDING_ADAPTER')
    def offline(*args,**kwargs):raise RuntimeError('DISCOVERY_AUDIT_NETWORK_FORBIDDEN')
    native=NativeCatalog(assets=assets,graph_nodes=nodes,
        configuration=adapters[0]['options'],endpoint=offline,sql_read=offline,record=offline)
    return native.declared_continuations({'nodes':nodes,'edges':edges})


def model_defined_table(table,index):
    """Require the exact retained BIM calculated partition, not an external SQL binding.

    Native dependency checks remain required by the calling completeness audit.
    No credentials or live metadata are resolved here.
    """
    parts=table.get('metadata',{}).get('partitions',[])
    if not parts or any(p.get('source',{}).get('type')!='calculated' for p in parts):return False
    definitions=[a for a in index.values()if a.get('parent_id')==table['parent_id']
        and a['kind']=='DefinitionPart'and a.get('name')=='model.bim']
    if len(definitions)!=1:return False
    try:
        tables=json.loads(definitions[0]['metadata']['content'])['model']['tables']
        matches=[t for t in tables if t.get('name')==table['name']]
        return len(matches)==1 and matches[0].get('partitions')==parts and all(
            isinstance(p['source'].get('expression'),(str,list))and bool(p['source']['expression'])for p in parts)
    except (KeyError,TypeError,ValueError):return False
