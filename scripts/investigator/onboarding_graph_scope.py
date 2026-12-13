"""Plan exact graph IDs from trusted installation metadata, without native I/O.

This is an operator migration plan. Applying it to a deployment and its gateway
policy is separate; it never changes investigation admission or native rights.
"""
import hashlib
from .adapters.estate_graph_static import extract_partitioned


def plan(graph, assets):
    estate=graph['estate']
    def sink(raw):
        digest=hashlib.sha256(raw).hexdigest()
        return {'sha256':digest,'bytes':len(raw),'uri':'offline://definition/'+digest}
    parts=extract_partitioned(estate,assets,sink,observed_at='1970-01-01T00:00:00Z')
    identifiers=sorted({node['id'] for part in parts for node in part['nodes']})
    if not identifiers or len(identifiers)>10000:raise ValueError('GRAPH_SCOPE_MIGRATION_BOUND')
    before=set(graph['allowed_objects']);after=set(identifiers)
    return {'estate':estate,'identity':graph['identity'],'allowed_objects':identifiers,
            'added':len(after-before),'retired':len(before-after),
            'provenance':'INSTALLED_RETAINED_METADATA','native_permissions_changed':False}
