"""Catch omitted explicit label:value fields using retained catalog names only.

This does not parse or manufacture values. Extraction repairs still use the
original ticket. Unknown labels remain the scope compiler's responsibility.
"""
import re
from .intake_prompt_scope import filter_columns


def require_named_filters(catalog,text,proposal):
    rows=filter_columns(catalog,text)
    page=proposal.get('page')
    declared=proposal.get('details',{}).get('filters',[])
    supplied={str(f['field']).casefold() for f in declared}
    names={};preferred={}
    for row in rows:
        labels={row['name']}
        for binding in row['slicer_bindings']:
            if binding['page']==page:
                labels.add(binding['label'])
                words=binding['label'].split()
                labels.update(' '.join(words[:i]) for i in range(1,len(words)))
                for label in (binding['label'],*(' '.join(words[:i]) for i in range(1,len(words)))):
                    preferred.setdefault(label.casefold(),set()).update(
                        {row['id'].casefold(),row['name'].casefold(),binding['label'].casefold()})
        for label in labels:
            aliases={row['id'].casefold(),row['name'].casefold(),label.casefold()}
            if row.get('table'):aliases.add((row['table']+'.'+row['name']).casefold())
            names.setdefault(label.casefold(),set()).update(aliases)
    missing=[]
    for label,aliases in names.items():
        # A colon makes this an explicit field statement, not an ordinary
        # mention of a measure, table, or narrative word.
        pattern=r'(?<!\w)'+re.escape(label).replace('_',r'[_\s]+')+r'\s*:'
        if not re.search(pattern,text,re.I):continue
        if label in preferred:aliases=preferred[label]|{label}
        if not supplied & aliases:missing.append(label)
    if missing:
        raise ValueError('EXPLICIT_FILTERS_DROPPED:'+', '.join(sorted(set(missing)))+
                         '; retain the supplied labels and values in details.filters')
