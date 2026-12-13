"""Bind native Fabric catalog IDs to observed SQL database addresses."""


def roots(assets, identity):
    item=assets.get(identity,{})
    if item.get('kind')not in ('Warehouse','Lakehouse'):return set()
    parts=identity.removeprefix('fabric://').split('/')
    if len(parts)!=2:return set()
    metadata=item.get('metadata',{})
    if (metadata.get('id'),metadata.get('workspaceId'),metadata.get('type'))!=(parts[1],parts[0],item['kind']):return set()
    if metadata.get('displayName')!=item['name']:return set()
    properties=metadata.get('properties',{})
    server=properties.get('connectionString')if item['kind']=='Warehouse'else properties.get('sqlEndpointProperties',{}).get('connectionString')
    if not isinstance(server,str)or not server or any(c in server for c in ';=\r\n'):return set()
    found=set()
    for asset in assets.values():
        if asset['kind']!='SqlDatabase':continue
        reader=asset.get('metadata',{}).get('reader',{})
        if reader.get('provenance')!='TRANSPORT_PERMISSION_CHECK':continue
        if reader.get('server')!=server or reader.get('database')!=item['name']:continue
        if asset['id']=='sql://'+server+'/'+reader['database']:found.add(asset['id'])
    return found
