"""Read the same retained native relation witnesses used by the live worker."""


def assets(retained):
    if not isinstance(retained,dict):return list(retained)
    result=[*retained['assets'],*retained.get('native_relation_witnesses',[])]
    if retained.get('graph'):
        from .adapters.estate_graph_static import retained_native_relation_assets
        known={a['id'] for a in result}
        result.extend(a for a in retained_native_relation_assets(retained,observed_at=retained.get('created')) if a['id'] not in known)
    return result
