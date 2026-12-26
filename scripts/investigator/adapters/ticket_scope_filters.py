"""Typed ticket predicates, bound only to retained model/report definitions."""
from datetime import date, timedelta
import json
import re


def date_column(model, target):
    from .report_predicates import member
    from ..model_context import assets
    from .intake_candidate_scope import FilterColumnNeedsInput
    columns = [a for a in assets(model['context']) if a['kind'] == 'SemanticColumn']
    candidates = {}
    for report in model['context']['reports']:
        chosen = next((p for p in report['report_definitions'] if p['id'] == target), None)
        if not chosen:
            continue
        page = chosen['name'].split('/visuals/', 1)[0] + '/visuals/'
        for part in report['report_definitions']:
            if not part['name'].startswith(page) or not part['name'].endswith('/visual.json'):
                continue
            visual = json.loads(part['metadata']['content']).get('visual', {})
            for state in visual.get('query', {}).get('queryState', {}).values():
                for projection in state.get('projections', []):
                    if 'Column' not in projection.get('field', {}):
                        continue
                    column = member(model, projection['field'], 'Column')
                    typ = column.get('metadata', {}).get('dataType', '').lower()
                    caption = projection.get('displayName', '')
                    if typ in ('date', 'datetime') or re.search(r'\bdate\b', caption, re.I):
                        candidates[column['id']] = column
    if not candidates:
        candidates = {a['id']: a for a in columns
                      if a.get('metadata', {}).get('dataType', '').lower() in ('date', 'datetime')}
    if len(candidates) != 1:
        tables={a['id']:a['name'] for a in assets(model['context']) if a['kind']=='SemanticTable'}
        raise FilterColumnNeedsInput('Date', [{'id': a['id'], 'name': tables.get(a.get('parent_id'),'')+'.'+a['name']}
                                              for a in candidates.values()])
    return next(iter(candidates))


def relative_range(value):
    """Rolling window includes its supplied saved anchor, never the wall clock."""
    if not isinstance(value,dict) or set(value) != {'anchor', 'unit', 'count', 'direction'}:
        raise ValueError('CANDIDATE_RELATIVE_DATE_REQUIRES_SAVED_ANCHOR_UNIT_COUNT_DIRECTION')
    anchor = date.fromisoformat(value['anchor'])
    count = value['count']
    if type(count) is not int or not 1 <= count <= 3660:
        raise ValueError('CANDIDATE_RELATIVE_DATE_COUNT')
    if value['unit'] not in ('day','week','month','year') or value['direction'] not in ('past', 'future'):
        raise ValueError('CANDIDATE_RELATIVE_DATE_UNIT_OR_DIRECTION_UNSUPPORTED')
    past=value['direction']=='past'
    if value['unit'] in ('day','week'):
        days=count*(7 if value['unit']=='week' else 1)
        other=anchor+timedelta(days=(days-1)*(-1 if past else 1))
        lower,upper=min(anchor,other),max(anchor,other)
    else:
        from calendar import monthrange
        def shift(day,months):
            year,month=divmod(day.year*12+day.month-1+months,12)
            return date(year,month+1,min(day.day,monthrange(year,month+1)[1]))
        months=count*(12 if value['unit']=='year' else 1)
        lower,upper=(shift(anchor+timedelta(days=1),-months),anchor) if past else (anchor,shift(anchor,months)-timedelta(days=1))
    return {'from':lower.isoformat(),'to':upper.isoformat()}


def predicate(column, value, *, calendar=False):
    if isinstance(value, dict):
        if set(value) == {'relative_date'}:
            value = relative_range(value['relative_date']); calendar = True
        if set(value) == {'between'}:
            bounds = value['between']
        elif set(value) == {'from', 'to'}:
            bounds = [value['from'], value['to']]
        else:
            raise ValueError('CANDIDATE_FILTER_SHAPE_UNSUPPORTED')
        if not isinstance(bounds, list) or len(bounds) != 2:
            raise ValueError('CANDIDATE_BETWEEN_REQUIRES_TWO_BOUNDS')
        calendar=calendar or all(isinstance(v,str) and re.fullmatch(r'\d{4}-\d{2}-\d{2}',v) for v in bounds)
        if calendar:
            bounds = [date.fromisoformat(v).isoformat() for v in bounds]
        numeric=all(type(v) in (int,float) for v in bounds)
        from math import isfinite
        if (any(type(v) not in (int,float,str) for v in bounds)
                or not numeric and type(bounds[0])!=type(bounds[1])
                or numeric and not all(isfinite(v) for v in bounds) or bounds[0]>bounds[1]):
            raise ValueError('CANDIDATE_RANGE_INVALID')
        return {'field_id': column, 'operator': 'DATE_RANGE' if calendar else 'BETWEEN', 'values': bounds}
    return {'field_id': column, 'operator': 'IN', 'values': value if isinstance(value, list) else [value]}


def compose(restrictions):
    """Conjoin ranges with intersected enumerations, including on the same column."""
    from ..declared_reproduction import compose as enumerated
    if len(restrictions) > 32:
        raise ValueError('Declared restrictions require a bounded list')
    ranges = [r for r in restrictions if r.get('operator') in ('BETWEEN', 'DATE_RANGE')]
    for r in ranges:
        if set(r) != {'field_id', 'operator', 'values'} or len(r['values']) != 2:
            raise ValueError('CANDIDATE_RANGE_INVALID')
    return enumerated([r for r in restrictions if r not in ranges]) + sorted(
        ranges, key=lambda r: json.dumps(r, sort_keys=True))
