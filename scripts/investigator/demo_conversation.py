"""Catalog-only demo clarification. No model, estate read or inferred identity."""
from copy import deepcopy
import hashlib
import re


def word_match(name, text):
    words = lambda s: ' '.join(re.findall(r'[^\W_]+', s.casefold()))
    name, text = words(name), words(text)
    return bool(name and re.search(r'(?<!\w)' + re.escape(name) + r'(?!\w)', text))


def named(rows, text):
    exact = [r for r in rows if word_match(r['name'], text)]
    if exact:
        width = max(len(r['name']) for r in exact)
        return [r for r in exact if len(r['name']) == width]
    # Native fixture suffixes distinguish real copies; never choose one silently.
    return [r for r in rows if word_match(re.sub(r' [0-9a-f]{6,8}$', '', r['name']), text)]


def asset_catalog(assets):
    """Only names and exact native containment cross the portal boundary."""
    result = []
    for a in assets:
        kind = {'Report': 'report', 'ReportPage': 'page', 'ReportVisual': 'visual'}.get(a.get('kind'))
        if not kind or a.get('availability', 'CURRENT') != 'CURRENT': continue
        name = a.get('name', '')
        if kind == 'visual':
            visual = a.get('metadata', {}).get('visual', {})
            if visual.get('visualType') in ('textbox', 'slicer', 'image', 'shape'): continue
            title = visual.get('visualContainerObjects', {}).get('title', [])
            name = next((x.get('properties', {}).get('text', {}).get('expr', {}).get('Literal', {}).get('Value', '').strip("'") for x in title), '')
        if not name or re.fullmatch('[0-9a-f]{16,}', name): continue
        result.append({'id': a['id'], 'parent': a.get('parent_id'), 'kind': kind, 'name': name})
    return result


class CatalogQuestions:
    def __init__(self, catalogs): self.catalogs = deepcopy(catalogs)

    def __call__(self, request):
        rows = self.catalogs.get(request['estate_id'], [])
        if not rows: return None
        parent = None
        text = request['text']
        for kind in ('report', 'page', 'visual'):
            candidates = [r for r in rows if r['kind'] == kind and (kind == 'report' or r['parent'] == parent)]
            if not candidates: return None
            if request.get(kind):
                selected = [r for r in candidates if r['name'] == request[kind]]
                if len(selected) != 1: raise ValueError('SELECTED_TARGET_OUTSIDE_CATALOG')
            else:
                selected = named(candidates, text)
                if not selected and len(candidates) == 1: selected = candidates
            if len(selected) != 1:
                choices = selected or candidates
                return {'text': 'Which ' + kind + ' do you mean?', 'fields': [{
                    'field': kind, 'choices': [{'id': hashlib.sha256(r['id'].encode()).hexdigest(), 'name': r['name']} for r in choices]}]}
            parent = selected[0]['id']
        return None


def worker_text(request):
    """Carry explicit user replies into the unchanged text intake, without inventing facts."""
    selections = [k + ': ' + request[k] for k in ('report', 'page', 'visual') if request.get(k)]
    return request['text'] + ('\n\nUser-confirmed selection: ' + '; '.join(selections) + '.' if selections else '')
