"""Catalog-only dependency closure. It never certifies native execution semantics."""
from collections import deque
from .semantic_graph import analyze


def dependencies(assets, selected):
    """Resolve retained DAX references within each exact model, including nested measures."""
    index={a['id']:a for a in assets if isinstance(a.get('id'),str)}
    reached=set(selected)&index.keys()
    models=set()
    for identity in reached:
        node=index[identity]
        while node.get('parent_id') in index:
            node=index[node['parent_id']]
            if node['kind']=='SemanticModel':models.add(node['id']);break
    pending=[]
    references={}
    for model in models:
        tables={a['id'] for a in assets if a['kind']=='SemanticTable' and a.get('name') and a.get('parent_id')==model}
        members=[a for a in assets if a.get('name') and (a.get('id') in tables or a.get('parent_id') in tables)]
        from .estate_graph_contract import digest
        members=[{**a,'metadata':a.get('metadata',{}),'content_hash':a.get('content_hash',digest(a.get('metadata',{})))} for a in members]
        references.update(analyze(members)['measures'])
    pending=list(reached)
    while pending:
        identity=pending.pop()
        for ref in references.get(identity,{}).get('references',[]):
            if ref not in reached:reached.add(ref);pending.append(ref)
        asset=index[identity]
        if asset['kind']=='SemanticColumn' and asset.get('parent_id') not in reached:
            parent=asset.get('parent_id')
            if parent in index:reached.add(parent);pending.append(parent)
    return reached


def relationship_paths(assets, selected):
    """Keep literal active relationship paths between selected tables, never a name match across models."""
    tables={a['id']:a for a in assets if a.get('id') and a['kind']=='SemanticTable' and a.get('name')}
    result=set(selected)
    by_model={}
    for identity in result&tables.keys():by_model.setdefault(tables[identity]['parent_id'],set()).add(identity)
    for model,roots in by_model.items():
        names={a['name']:i for i,a in tables.items() if a['parent_id']==model}
        edges={i:set() for i in names.values()}
        for a in assets:
            m=a.get('metadata',{})
            if a['kind']!='SemanticRelationship' or a.get('parent_id')!=model or m.get('isActive') is False:continue
            x,y=names.get(m.get('fromTable')),names.get(m.get('toTable'))
            if x and y:edges[x].add(y);edges[y].add(x)
        for start in sorted(roots):
            queue=deque([(start,[start])]);seen={start}
            while queue:
                node,path=queue.popleft()
                if node in roots:result.update(path)
                for child in sorted(edges[node]-seen):seen.add(child);queue.append((child,path+[child]))
    return result


def filter_members(assets, selected):
    """Read native field declarations in selected visuals, their ancestors and page slicers."""
    index={a['id']:a for a in assets if isinstance(a.get('id'),str)};scope=set(selected)&index.keys();pages=set();models=set()
    for identity in list(scope):
        a=index[identity]
        while a.get('parent_id') in index:
            a=index[a['parent_id']]
            if a['kind'] in ('ReportPage','Report'):scope.add(a['id'])
            if a['kind']=='ReportPage':pages.add(a['id'])
            if a['kind']=='SemanticModel':models.add(a['id'])
    for a in assets:
        visual=a.get('metadata',{}).get('visual',{})
        if a['kind']=='ReportVisual' and a.get('parent_id') in pages and visual.get('visualType')=='slicer':scope.add(a['id'])
    tables={a['id']:a for a in assets if a.get('id') and a['kind']=='SemanticTable' and a.get('name') and a.get('parent_id') in models}
    result=set()
    def walk(value,aliases=None):
        aliases=dict(aliases or {})
        if isinstance(value,dict):
            if isinstance(value.get('From'),list):
                local={}
                for entry in value['From']:
                    if isinstance(entry,dict) and isinstance(entry.get('Name'),str) and isinstance(entry.get('Entity'),str):
                        local.setdefault(entry['Name'],set()).add(entry['Entity'])
                aliases.update(local)
            yield value,aliases
            for child in value.values():yield from walk(child,aliases)
        elif isinstance(value,list):
            for child in value:yield from walk(child,aliases)
    for identity in scope:
        asset=index[identity]
        if asset['kind'] not in ('Report','ReportPage','ReportVisual'):continue
        value=asset.get('metadata',{})
        for part,aliases in walk(value):
            for native,kind in (('Column','SemanticColumn'),('Measure','Measure')):
                member=part.get(native)
                if not isinstance(member,dict):continue
                source=member.get('Expression',{}).get('SourceRef',{})
                names=aliases.get(source.get('Source'),set())
                table=source.get('Entity') or (next(iter(names)) if len(names)==1 else None)
                matches=[a for a in assets if a['kind']==kind and a.get('name')==member.get('Property') and a.get('parent_id') in tables and tables[a['parent_id']]['name']==table]
                if len(matches)==1:result.add(matches[0]['id'])
    return result
