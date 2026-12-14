"""Versioned, catalog-bound intake. Resolving a target never invents a finding.

The catalog is a projection of admitted graph records, not a hand-maintained
list of fixture names. This module does no network or model calls.
"""

from copy import deepcopy
from urllib.parse import parse_qs, urlsplit
from jsonschema import Draft202012Validator, ValidationError

VERSION = 'IntakeRequest/1'
ISSUES = ('NUMBER_LOOKS_WRONG', 'RECORD_MISSING', 'EXTRA_OR_DUPLICATE_RECORD',
          'DATA_LOOKS_OLD', 'BLANK_ERROR_OR_WONT_LOAD', 'OTHERS_SEE_DIFFERENT_NUMBER',
          'HOW_IS_THIS_CALCULATED', 'SOMETHING_ELSE')
COMPARISONS = ('ANOTHER_REPORT', 'SOURCE_SYSTEM', 'EXPECTED_NUMBER', 'NOTHING')
ID = {'type': 'string', 'minLength': 1}
TARGET = {'type': 'object', 'additionalProperties': False,
          'properties': {k: ID for k in ('report', 'page', 'visual')}, 'required': ['report']}
FIGURE = {'oneOf': [
    {'type': 'object', 'additionalProperties': False, 'properties': {
        'state': {'const': 'EMPTY'}}, 'required': ['state']},
    {'type': 'object', 'additionalProperties': False, 'properties': {
        'state': {'const': 'NUMBER'}, 'value': {'type': 'string', 'pattern': r'^-?\d+(\.\d+)?$'},
        'precision': {'oneOf': [{'const': 'EXACT'}, {'type': 'integer', 'minimum': 0, 'maximum': 100},
                               {'type':'object','properties':{'place':{'type':'integer','minimum':-100,'maximum':100}},
                                'required':['place'],'additionalProperties':False}]}},
     'required': ['state', 'value', 'precision']}]}
SCHEMA = {'$schema': 'https://json-schema.org/draft/2020-12/schema',
          'title': VERSION, 'type': 'object', 'additionalProperties': False,
          'required': ['version', 'issue_type', 'compared_with'],
          'anyOf': [{'required': ['report']}, {'required': ['table']}, {'required': ['measure']}],
          'dependentRequired': {'page': ['report'], 'visual': ['report', 'page']}, 'properties': {
    'version': {'const': VERSION}, 'report': ID, 'page': ID, 'visual': ID,
    'table': ID, 'measure': ID,
    'issue_type': {'enum': list(ISSUES)}, 'description': {'type': 'string'},
    'classified_issue_type': {'enum': list(ISSUES[:-1])},
    'compared_with': {'type': 'object', 'additionalProperties': False,
        'properties': {'kind': {'enum': list(COMPARISONS)}, 'target': TARGET,
                       'source': ID, 'figure': FIGURE}, 'required': ['kind']},
    'reported_figure': FIGURE,
    'details': {'type': 'object', 'additionalProperties': False, 'properties': {
        'record': {'type': 'string', 'minLength': 1}, 'approximate_date': {'type': 'string'},
        'users': {'type': 'array', 'maxItems': 20, 'items': ID},
        'roles': {'type': 'array', 'maxItems': 20, 'items': ID},
        'table': ID, 'measure': ID,
        'date_range': {'type': 'object', 'properties': {'from': ID, 'to': ID},
                       'required': ['from', 'to'], 'additionalProperties': False},
        'filters': {'type': 'array', 'items': {'type': 'object', 'properties': {
            'field': ID, 'value': {}}, 'required': ['field', 'value'], 'additionalProperties': False}},
        'report_url': {'type': 'string'}}},
    # Image bytes never enter this request, public logs or catalog. A private
    # case attachment port resolves the hash when vision is actually needed.
    'screenshot': {'type': 'object', 'additionalProperties': False,
        'properties': {'sha256': {'type': 'string', 'pattern': '^[a-f0-9]{64}$'},
                       'field_names': {'type': 'array', 'items': ID}},
        'required': ['sha256', 'field_names']}}}


class Catalog:
    def __init__(self, graph):
        if graph.get('truncated'):
            raise ValueError('INTAKE_CATALOG_TRUNCATED')
        self.nodes = {n['id']: deepcopy(n) for n in graph.get('nodes', graph.get('candidates', []))}
        self.edges = deepcopy(graph.get('edges', []))

    def snapshot(self):
        """Detached admitted metadata for replay, not another estate read."""
        return {'nodes':deepcopy(list(self.nodes.values())),'edges':deepcopy(self.edges)}

    @classmethod
    def from_graph(cls, graph):
        # Full intake catalog and ticket path have different sizes. Do not use
        # the 200-node investigative slice to silently omit scanned reports.
        return cls(graph.intake_catalog())

    def rows(self, kind):
        return sorted(({'id': n['id'], 'name': n['label']} for n in self.nodes.values()
                       if n['kind'] == kind), key=lambda n: (n['name'].casefold(), n['id']))

    def children(self, parent, kind):
        ids = {e['target'] for e in self.edges if e['source'] == parent and e['kind'] == 'CONTAINS'}
        return [n for n in self.rows(kind) if n['id'] in ids]

    def reports(self): return self.rows('REPORT')
    def sources(self): return self.rows('SOURCE')

    def pages(self, report):
        self.require(report, 'REPORT')
        return self.children(report, 'PAGE')

    def named_pages(self, text, report):
        import re
        # A page explicitly named as a page outranks incidental occurrences
        # inside a visual title. This is native metadata, never estate wording.
        addressed=[p for p in self.pages(report) if re.search(
            r'(?<!\w)["\x27]?'+re.escape(p['name'])+r'["\x27]?\s+page\b',text,re.I)
            or re.search(r'\bpage\s*:\s*'+re.escape(p['name'])+r'(?=\s*[.;\n]|$)',text,re.I)]
        if addressed:
            width=max(len(p['name']) for p in addressed)
            return [p for p in addressed if len(p['name'])==width]
        pages=[p for p in self.ranked(text,'PAGE',within={p['id']for p in self.pages(report)})
               if p['confidence']=='NAMED']
        if pages:
            width=max(len(str(p.get('matched_name')or p['name']))for p in pages)
            pages=[p for p in pages if len(str(p.get('matched_name')or p['name']))==width]
        return pages

    def visuals(self, report, page):
        if page not in {p['id'] for p in self.pages(report)}:
            raise ValueError('PAGE_OUTSIDE_REPORT')
        result = self.children(page, 'VISUAL')
        for visual in result:
            ids = {e['target'] for e in self.edges if e['source'] == visual['id']
                   and e['kind'] == 'COMPUTED_FROM'}
            visual['measures'] = [m for m in self.rows('MEASURE') if m['id'] in ids]
        return result

    def require(self, identity, kind):
        if self.nodes.get(identity, {}).get('kind') != kind:
            raise ValueError('UNKNOWN_' + kind)

    def target(self, target):
        if 'report' not in target:
            if 'table' in target:
                if self.nodes.get(target['table'], {}).get('kind') not in ('TABLE', 'VIEW'):
                    raise ValueError('UNKNOWN_TABLE')
                return []
            self.require(target['measure'], 'MEASURE')
            return [row for row in self.rows('MEASURE') if row['id'] == target['measure']]
        self.require(target['report'], 'REPORT')
        if 'page' in target:
            if target['page'] not in {p['id'] for p in self.pages(target['report'])}:
                raise ValueError('PAGE_OUTSIDE_REPORT')
        if 'visual' in target:
            if 'page' not in target:
                raise ValueError('VISUAL_REQUIRES_PAGE')
            visual = next((v for v in self.visuals(target['report'], target['page'])
                           if v['id'] == target['visual']), None)
            if visual is None: raise ValueError('VISUAL_OUTSIDE_PAGE')
            return visual['measures']
        return []

    def view(self):
        return {'version': VERSION, 'reports': self.reports(), 'source_systems': self.sources(),
                'issue_types': list(ISSUES), 'compared_with': list(COMPARISONS),
                'hints': {'description': 'What did you see, and what did you compare it with?',
                          'record': 'A visible record name is enough to start a lookup.'},
                'example': 'On Daily Sales, the Collections card shows 950; my source app shows 900.'}

    def ranked(self,text,kind,*,within=None):
        import re, unicodedata
        from difflib import SequenceMatcher
        def normalized(value):
            return ' '.join(re.findall(r'[^\W_]+', unicodedata.normalize('NFKC', value).casefold()))
        normalized_text = normalized(text)
        text_words = normalized_text.split()
        words=set(re.findall(r'\w+',text.casefold()));rows=[]
        for node in self.nodes.values():
            if node['kind']!=kind or (within is not None and node['id'] not in within):continue
            names=[node['label'],*node.get('enrichment',{}).get('synonyms',[])]
            literal=next((name for name in names if name and re.search(r'(?<!\w)'+re.escape(name)+r'(?!\w)',text,re.I)),None)
            meaning=node.get('enrichment',{}).get('business_meaning','')
            overlap=len(words & set(re.findall(r'\w+',' '.join([*names,meaning]).casefold())))
            exact_normalized = next((name for name in names if normalized(name) and
                                    re.search(r'(?<!\w)' + re.escape(normalized(name)) + r'(?!\w)', normalized_text)), None)
            fuzzy = 0.0
            for name in names:
                target = normalized(name)
                width = len(target.split())
                if len(target) < 4 or not width:continue
                fuzzy = max(fuzzy, max((SequenceMatcher(None, target, ' '.join(text_words[i:i+width])).ratio()
                                        for i in range(max(0, len(text_words)-width+1))), default=0.0))
            confidence = 'NAMED' if literal else 'NORMALIZED' if exact_normalized else 'FUZZY' if fuzzy >= .86 else 'RELATED_WORDS'
            score = 1.0 if literal else .99 if exact_normalized else fuzzy if fuzzy >= .86 else min(.75, overlap / max(1, len(words)))
            if literal or exact_normalized or fuzzy >= .86 or overlap:
                rows.append({'id':node['id'],'name':node['label'],'confidence':confidence,
                             'matched_name':literal or exact_normalized,'word_matches':overlap,
                             'score':round(score, 6),'basis':'CATALOG_NAME_SYNONYMS_AND_MEANING'})
        return sorted(rows,key=lambda r:(-r['score'],-r['word_matches'],r['name'],r['id']))

    def reports_for(self, identity):
        """Walk actual containment/measure-use edges, never name similarity."""
        seen = {identity}; frontier = [identity]
        while frontier:
            current = frontier.pop()
            for edge in self.edges:
                if edge['target'] != current or edge['kind'] not in ('CONTAINS', 'COMPUTED_FROM'):continue
                parent = edge['source']
                if parent not in seen:
                    seen.add(parent); frontier.append(parent)
        return [row for row in self.reports() if row['id'] in seen]

    def measure_matches(self, text):
        """Scope a named model's measures through native containment only."""
        models = [r for r in self.ranked(text, 'MODEL')
                  if r['confidence'] in ('NAMED', 'NORMALIZED')]
        within = None
        if len(models) == 1:
            within = set()
            frontier = [models[0]['id']]
            while frontier:
                parent = frontier.pop()
                for edge in self.edges:
                    if edge['source'] == parent and edge['kind'] == 'CONTAINS' and edge['target'] not in within:
                        within.add(edge['target'])
                        frontier.append(edge['target'])
        return self.ranked(text, 'MEASURE', within=within)

    def table_matches(self, text):
        """Resolve native container names through retained containment only."""
        direct = [*self.ranked(text, 'TABLE'), *self.ranked(text, 'VIEW')]
        direct.sort(key=lambda r: -r['score'])
        containers = [r for kind in ('MODEL', 'SOURCE') for r in self.ranked(text, kind)
                      if r['confidence'] in ('NAMED', 'NORMALIZED')]
        contained = []
        column_candidates = []
        within = set()
        for parent in containers:
            children = [*self.children(parent['id'], 'TABLE'), *self.children(parent['id'], 'VIEW')]
            within.update(child['id'] for child in children)
            if len(children) == 1:
                child = children[0]
                contained.append({**child, 'score':parent['score'], 'confidence':parent['confidence'],
                    'basis':'NATIVE_CONTAINMENT_OF_NAMED_CONTAINER', 'via':parent['id']})
            elif True:
                import re
                witnesses=[]
                for child in children:
                    columns=self.nodes[child['id']].get('properties',{}).get('column_names',[])
                    matched=[name for name in columns if isinstance(name,str) and name and
                             re.search(r'(?<!\w)'+re.escape(name)+r'(?!\w)',text,re.I)]
                    if matched:witnesses.append((child,matched))
                maximum=max((len(matches) for _,matches in witnesses),default=0)
                for child,matches in witnesses:
                    if len(matches)==maximum:
                        column_candidates.append({**child,'score':parent['score'],'confidence':parent['confidence'],
                            'basis':'NATIVE_CONTAINMENT_AND_NAMED_COLUMNS','via':parent['id'],'matched_columns':matches})
        if containers:
            # A generic table word can also name unrelated semantic tables.
            # Resolve it inside the explicitly named native containers first,
            # just as measure lookup does for a named model. No containment
            # edge means no binding; never escape to a global same-name table.
            scoped = [r for r in direct if r['id'] in within and r['score'] >= .86]
            if scoped:
                return [r for r in scoped if scoped[0]['score']-r['score'] < .08]
            return list({r['id']:r for r in [*contained,*column_candidates]}.values())
        if direct and direct[0]['confidence'] in ('NAMED', 'NORMALIZED'):
            return [r for r in direct if direct[0]['score']-r['score'] < .08]
        return [r for r in direct if r['score'] >= .86 and direct[0]['score']-r['score'] < .08]

    def report_matches(self, text):
        import re
        direct = self.ranked(text, 'REPORT')
        if direct and direct[0]['confidence'] in ('NAMED', 'NORMALIZED'):
            return [r for r in direct if direct[0]['score'] - r['score'] < .08]
        pages = self.ranked(text, 'PAGE')
        page_reports = {r['id'] for page in pages if page['score'] >= .86 and pages[0]['score'] - page['score'] < .08
                        for r in self.reports_for(page['id'])}
        matches = []
        native_container = (not re.search(r'\b(?:report|page|card|chart|visual|dashboard)\b',text,re.I)
            and any(n['kind'] in ('SOURCE','MODEL') and n.get('label')
                    and re.search(r'(?<!\w)'+re.escape(n['label'])+r'(?!\w)',text,re.I)
                    for n in self.nodes.values()))
        def native_visual_name(row):
            import unicodedata
            def characters(value):
                return ''.join(re.findall(r'[^\W_]+',unicodedata.normalize('NFKC',value).casefold()))
            return (row['confidence'] in ('NAMED','NORMALIZED')
                    and characters(row.get('matched_name')or'')==characters(self.nodes[row['id']]['label']))
        for kind in ('VISUAL', 'MEASURE'):
            ranked = self.ranked(text, kind)
            if not ranked or ranked[0]['score'] < .86:continue
            for target in ranked:
                if ranked[0]['score'] - target['score'] >= .08:continue
                if kind=='VISUAL' and native_container and not native_visual_name(target):continue
                for report in self.reports_for(target['id']):
                    matches.append({**report, 'score': target['score'], 'confidence': target['confidence'],
                                    'via': target['id'], 'basis': 'CATALOG_CONTAINMENT_OF_NAMED_' + kind})
        matches = list({r['id']: r for r in matches}.values())
        if page_reports:
            matches = [r for r in matches if r['id'] in page_reports]
            if not matches:
                matches = [{**r, 'score': pages[0]['score'], 'confidence': pages[0]['confidence'],
                            'basis': 'CATALOG_CONTAINMENT_OF_NAMED_PAGE', 'via': pages[0]['id']}
                           for r in self.reports() if r['id'] in page_reports]
        if matches:
            strongest = max(r['score'] for r in matches)
            return [r for r in matches if strongest - r['score'] < .08]
        if direct and direct[0]['score'] >= .86:
            return [r for r in direct if direct[0]['score'] - r['score'] < .08]
        return []


def canonical_target_reference(target, catalog):
    """Recover unknown parent references from exact native containment only.

    A valid explicit parent or an unknown leaf is never replaced. In particular,
    primary and comparison addresses must each prove their own containment.
    """
    result = deepcopy(target)
    changes = []
    visual = result.get('visual')
    page = result.get('page')
    report = result.get('report')
    if visual and catalog.nodes.get(visual, {}).get('kind') != 'VISUAL':
        return result, changes
    if visual:
        parents = {e['source'] for e in catalog.edges
                   if e['kind'] == 'CONTAINS' and e['target'] == visual
                   and catalog.nodes.get(e['source'], {}).get('kind') == 'PAGE'}
        if len(parents) != 1:
            return result, changes
        native_page = next(iter(parents))
        if page and catalog.nodes.get(page, {}).get('kind') == 'PAGE' and page != native_page:
            return result, changes
        if page and catalog.nodes.get(page, {}).get('kind') != 'PAGE':
            changes.append({'field': 'page', 'supplied': page, 'resolved': native_page})
            result['page'] = native_page
        page = native_page
    if page and catalog.nodes.get(page, {}).get('kind') == 'PAGE':
        parents = {e['source'] for e in catalog.edges
                   if e['kind'] == 'CONTAINS' and e['target'] == page
                   and catalog.nodes.get(e['source'], {}).get('kind') == 'REPORT'}
        if len(parents) == 1 and report and catalog.nodes.get(report, {}).get('kind') != 'REPORT':
            native_report = next(iter(parents))
            changes.append({'field': 'report', 'supplied': report, 'resolved': native_report})
            result['report'] = native_report
    return result, changes


def admit(request, catalog):
    from .planner_recording import _safe
    from .estate_graph_contract import canonical
    _safe(canonical(request).encode())
    Draft202012Validator(SCHEMA).validate(request)
    request, primary_changes = canonical_target_reference(request, catalog)
    comparison_changes = []
    if request['compared_with'].get('target'):
        target, comparison_changes = canonical_target_reference(request['compared_with']['target'], catalog)
        request['compared_with']['target'] = target
    result = deepcopy(request)
    if primary_changes or comparison_changes:
        result['parent_reference_resolution'] = {
            'basis': 'UNIQUE_EXACT_NATIVE_CONTAINMENT',
            'primary': primary_changes, 'comparison': comparison_changes}
        result['format_warnings'] = ['Unknown parent references resolved from the explicitly selected native child; visual selections are unchanged.']
    if sum(bool(request.get(k)) for k in ('report', 'table', 'measure')) > 1:
        raise ValueError('CONFLICTING_TARGET_SELECTION')
    result['measure_candidates'] = catalog.target(request)
    comparison = deepcopy(request['compared_with']); kind = comparison['kind']
    expected = {'ANOTHER_REPORT': 'target', 'SOURCE_SYSTEM': 'source', 'EXPECTED_NUMBER': 'figure'}
    required = {'kind'} | ({expected[kind]} if kind in expected else set())
    if kind != 'ANOTHER_REPORT' and 'target' in comparison:
        catalog.target(comparison['target'])
        if any(request.get(k) != v for k, v in comparison['target'].items()):
            raise ValueError('CONFLICTING_COMPARISON_TARGET')
    if not required <= set(comparison):
        result['comparison_context'] = deepcopy(comparison)
        declared = [n for n in catalog.nodes.values() if n['kind'] == 'SOURCE'
                    and n.get('properties', {}).get('system_of_record') is True]
        comparison = ({'kind': 'SOURCE_SYSTEM', 'source': declared[0]['id']}
                      if len(declared) == 1 else {'kind': 'NOTHING'})
        kind = comparison['kind']
        required = set(comparison)
        result.setdefault('format_warnings', []).append(
            'Comparison details are incomplete; using the declared source of truth.'
            if declared and len(declared) == 1 else
            'Comparison details are incomplete; recreation and freshness proceed without a comparison.')
    extras = set(comparison) - required
    # A copied reference to the selected visual is harmless formatting, but a
    # different target is a real competing referent and must not be discarded.
    if 'target' in extras:
        catalog.target(comparison['target'])
        if any(request.get(k) != v for k,v in comparison['target'].items()):
            raise ValueError('CONFLICTING_COMPARISON_TARGET')
    if extras:
        result.setdefault('comparison_context', {}).update({k:deepcopy(comparison[k]) for k in sorted(extras)})
        result.setdefault('format_warnings', []).append('Supporting comparison details retained separately; selected comparison kind preserved.')
        comparison = {k:v for k,v in comparison.items() if k in required}
    if kind == 'ANOTHER_REPORT': catalog.target(comparison['target'])
    if kind == 'SOURCE_SYSTEM':
        supplied = comparison['source']
        if catalog.nodes.get(supplied,{}).get('kind') != 'SOURCE':
            matches = [r for r in catalog.sources() if r['name'].casefold() == supplied.casefold()]
            if len(matches) != 1:raise ValueError('SOURCE_NAME_UNRESOLVED_OR_AMBIGUOUS')
            comparison['source'] = matches[0]['id']
            result['source_resolution'] = {'supplied':supplied,'id':matches[0]['id'],'basis':'UNIQUE_EXACT_CATALOG_NAME'}
        catalog.require(comparison['source'], 'SOURCE')
    result['compared_with'] = comparison
    if request['issue_type'] == 'SOMETHING_ELSE':
        if not request.get('description', '').strip(): raise ValueError('OTHER_REQUIRES_DESCRIPTION')
        if 'classified_issue_type' not in request:
            result['classification_status'] = 'PENDING_INVESTIGATOR'
    elif 'classified_issue_type' in request and request['classified_issue_type'] != request['issue_type']:
        raise ValueError('CLASSIFICATION_ONLY_FOR_OTHER')
    # URL selections are untrusted user scope, not established report state.
    url = request.get('details', {}).get('report_url')
    if url:
        parsed = urlsplit(url)
        if parsed.scheme not in ('http', 'https') or parsed.username or parsed.password:
            raise ValueError('REPORT_URL_INVALID')
        result['url_filters'] = parse_qs(parsed.query).get('filter', [])
    result['status'] = 'READY'
    return result


def admit_investigation_candidate(request, catalog):
    """Preserve a loose comparison label for the bounded investigator.

    Target admission stays strict. This does not resolve the source, select a
    substitute or authorize an endpoint; existing path/query guards still do
    that. The original comparison remains visible beside the admitted target.
    """
    try:
        return admit(request, catalog)
    except ValueError as error:
        if str(error) != 'SOURCE_NAME_UNRESOLVED_OR_AMBIGUOUS':
            raise
        comparison = request.get('compared_with', {})
        supplied = comparison.get('source')
        import re
        if (not isinstance(supplied, str) or supplied in catalog.nodes
                or re.fullmatch(r'[a-fA-F0-9]{64}|[a-fA-F0-9]{8}(?:-[a-fA-F0-9]{4}){3}-[a-fA-F0-9]{12}', supplied)
                or re.match(r'[A-Za-z][A-Za-z0-9+.-]*://', supplied)):
            raise
        pending = deepcopy(request)
        pending['compared_with'] = {'kind': 'NOTHING'}
        result = admit(pending, catalog)
        result['comparison_context'] = deepcopy(comparison)
        result['source_resolution'] = {
            'status': 'PENDING_INVESTIGATOR', 'supplied': supplied,
            'basis': 'SOURCE_LABEL_NOT_EXACT_CATALOG_NAME'}
        result.setdefault('format_warnings', []).append(
            'The source comparison is unresolved, not absent. Check the declared '
            'path and native candidates before answering; do not select a source by name alone.')
        return result


def prefill(text, proposed, catalog, *, provenance=None):
    """Validate model-extracted fields; never manufacture a report or figure.

    Caller supplies a model proposal. No model call is hidden in this function.
    A missing report gets catalog choices; optional page/visual and comparison
    do not block triage. A named target is never replaced by a value match.
    """
    value = deepcopy(proposed)
    value['version'] = VERSION
    value['description']=text
    value.setdefault('compared_with', {'kind': 'NOTHING'})
    if value.get('report') and value.get('measure'):
        # A measure used by the selected report/visual is contextual detail,
        # not a competing primary target. Preserve it with its native link.
        measure=value['measure'];report=value['report']
        if value.get('visual'):
            linked=any(e['source']==value['visual'] and e['target']==measure
                       and e['kind']=='COMPUTED_FROM' for e in catalog.edges)
        elif value.get('page'):
            linked=any(m['id']==measure for v in catalog.visuals(report,value['page']) for m in v.get('measures',[]))
        else:linked=any(r['id']==report for r in catalog.reports_for(measure))
        if linked:
            value.setdefault('details',{})['measure']=value.pop('measure')
    direct_target = None
    for kind, field in (('TABLE', 'table'), ('MEASURE', 'measure')):
        if value.get(field) and not value.get('report'):
            candidates = catalog.table_matches(text) if field == 'table' else catalog.measure_matches(text)
            strongest = max((r['score'] for r in candidates), default=0)
            matched = [r for r in candidates if r['score'] >= .86 and strongest - r['score'] < .08]
            if len(matched) == 1 and matched[0]['id'] == value[field]:direct_target = matched[0]
            else:raise ValueError('DIRECT_TARGET_UNRESOLVED_OR_AMBIGUOUS')
    if not value.get('report') and not any(value.get(k) for k in ('table', 'measure')):
        if not any(r['score'] >= .86 for r in catalog.ranked(text, 'REPORT')):
            tables = catalog.table_matches(text)
            if len(tables) == 1:
                value['table'] = tables[0]['id']; direct_target = tables[0]
    reports=catalog.report_matches(text)
    if value.get('report')and value['report']not in {r['id']for r in reports}:
        raise ValueError('REPORT_REFERENCE_UNRESOLVED_OR_UNSUPPORTED')
    assumption = None
    if len(reports)==1 and not direct_target:
        if value.get('report') and value['report']!=reports[0]['id']:
            raise ValueError('REPORT_REFERENCE_DIFFERS_FROM_TICKET')
        value.setdefault('report',reports[0]['id'])
        if reports[0].get('via') or reports[0]['confidence'] != 'NAMED':
            assumption = {'report': reports[0]['id'], 'name': reports[0]['name'],
                          'basis': reports[0]['basis'], 'matched_node': reports[0].get('via')}
    elif len(reports) > 1 and not direct_target:
        return {'status': 'NEEDS_INPUT', 'prefilled': value, 'question': {
            'text': 'These catalog matches remain close. Which report do you mean?',
            'fields': [{'field': 'report', 'choices': [{'id': r['id'], 'name': r['name']} for r in reports]}]},
            'resolution_candidates': reports}
    ambiguous_pages=[]; ambiguous_visuals=[]
    if value.get('report'):
        if value.get('visual') and not value.get('page'):
            # A selected visual's unique native parent is an address lookup,
            # not a replacement visual or an inferred filter selection.
            parents=[p for p in catalog.pages(value['report'])
                     if any(v['id']==value['visual']for v in catalog.visuals(value['report'],p['id']))]
            if len(parents)==1:value['page']=parents[0]['id']
        pages=catalog.named_pages(text,value['report'])
        if len(pages)>1:ambiguous_pages=pages
        if len(pages)==1:
            if value.get('page') and value['page']!=pages[0]['id']:raise ValueError('PAGE_REFERENCE_DIFFERS_FROM_TICKET')
            value.setdefault('page',pages[0]['id'])
    provenance=deepcopy(provenance or {})
    def source(field):
        from .intake_span_references import tokens
        parts=tokens(text);ref=provenance.get(field)
        if (not isinstance(ref,list) or len(ref)!=2 or any(type(n) is not int for n in ref)
                or not 1<=ref[0]<=ref[1]<=len(parts)):
            raise ValueError('FREE_TEXT_PROVENANCE_REQUIRED:'+field)
        start,end=parts[ref[0]-1]['start'],parts[ref[1]-1]['end']
        return {'start':start,'end':end,'quote':text[start:end]}
    recorded={}
    if 'reported_figure' in value:
        from . import reported_figure
        span=source('reported_figure');figure=value['reported_figure']
        if figure.get('state')=='EMPTY':
            if not reported_figure.empty_result(span['quote']):raise ValueError('EMPTY_PROVENANCE_DIFFERS')
        else:
            number,precision=reported_figure.stated(span['quote'])
            expected='EXACT' if precision['state']=='EXACT' else {'place':precision['place']}
            supplied=figure.get('precision')
            if type(supplied) is int:supplied={'place':-supplied}
            if figure.get('value')!=number or supplied!=expected:raise ValueError('FIGURE_OR_PRECISION_DIFFERS_FROM_TICKET')
        recorded['reported_figure']=span
    if 'visual' in value:
        span=source('visual')
        node=catalog.nodes.get(value['visual'],{})
        names=[node.get('label',''),*node.get('enrichment',{}).get('synonyms',[])]
        exact=any(name and name.casefold() in span['quote'].casefold() for name in names)
        if value.get('report') and value.get('page'):
            from .intake_candidates import explicit_names
            named_target=explicit_names(catalog,text).get('visual')
            if named_target and named_target!=value['visual']:
                raise ValueError('VISUAL_PROVENANCE_DIFFERS_FROM_TARGET')
            named_pages=catalog.named_pages(text,value['report'])
            all_visuals=[v for p in catalog.pages(value['report'])for v in catalog.visuals(value['report'],p['id'])]
            scope=(catalog.visuals(value['report'],named_pages[0]['id']) if len(named_pages)==1 else all_visuals)
            scope_ids={v['id']for v in scope}
            def mentioned(name):return isinstance(name,str) and bool(name) and name.casefold() in span['quote'].casefold()
            # A native title identifies a visual inside the user's page. The
            # same title on a different page is a different catalog address.
            native=[v for v in scope if mentioned(catalog.nodes[v['id']].get('label'))]
            if native:
                width=max(len(catalog.nodes[v['id']]['label']) for v in native)
                native=[v for v in native if len(catalog.nodes[v['id']]['label'])==width]
            elif len(named_pages)==1 and any(
                    v['id'] not in scope_ids and mentioned(catalog.nodes[v['id']].get('label'))
                    for v in all_visuals):
                # No title on the chosen page matched. A different page's
                # exact title cannot be replaced by a same-measure fallback.
                raise ValueError('VISUAL_PROVENANCE_OUTSIDE_NAMED_PAGE')
            aliases=[v for v in scope if any(mentioned(n)for n in catalog.nodes[v['id']].get('enrichment',{}).get('synonyms',[]))]
            matches=native or aliases
            if len(matches)==1 and matches[0]['id']!=value['visual']:
                raise ValueError('VISUAL_PROVENANCE_DIFFERS_FROM_TARGET')
            # A unique enrichment alias does not make a measure-level phrase
            # an explicit visual selection. Other visuals of the same cited
            # measure may have different retained filters and no such alias.
            if not native:
                cited_measures={m['id'] for v in scope for m in v.get('measures',[])
                                if mentioned(catalog.nodes.get(m['id'],{}).get('label'))}
                measure_scopes=[v for v in scope
                                if any(m['id'] in cited_measures for m in v.get('measures',[]))]
                if len(measure_scopes)>1:
                    matches=list({v['id']:v for v in [*aliases,*measure_scopes]}.values())
            if len(matches)==1 and matches[0]['id']!=value['visual']:
                raise ValueError('VISUAL_PROVENANCE_DIFFERS_FROM_TARGET')
            exact=len(matches)==1 and matches[0]['id']==value['visual']
            if len(matches)>1:ambiguous_visuals=matches
        if not exact and value.get('report') and value.get('page'):
            # A model-supplied page is not a user selection. A loose measure
            # span must be unique across the report unless the ticket itself
            # names the page; otherwise it can pick a differently filtered card.
            explicit_pages=catalog.named_pages(text,value['report'])
            visuals=(catalog.visuals(value['report'],value['page'])if len(explicit_pages)==1 else
                     [v for p in catalog.pages(value['report'])for v in catalog.visuals(value['report'],p['id'])])
            scoped_visuals={v['id']for v in visuals}
            named=[r for r in catalog.ranked(text,'VISUAL',within=scoped_visuals)
                   if r['confidence']=='NAMED']
            measures={e['target']for e in catalog.edges if e['source']==value['visual'] and e['kind']=='COMPUTED_FROM'}
            cited={m for m in measures if catalog.nodes.get(m,{}).get('label','') and
                   catalog.nodes[m]['label'].casefold() in span['quote'].casefold()}
            same_measure=[v for v in visuals if any(m['id']in cited for m in v.get('measures',[]))]
            if len(same_measure)>1 and not named:ambiguous_visuals=same_measure
            exact=bool(cited) and len(same_measure)==1 and same_measure[0]['id']==value['visual'] and not named
        if not exact and not ambiguous_visuals:
            raise ValueError('VISUAL_PROVENANCE_DIFFERS_FROM_TARGET')
        recorded['visual']=span
    if ambiguous_pages or ambiguous_visuals:
        # A native name tie is checkable; it is not authority for the model's
        # selected page/visual. The caller can exhaust bounded candidate reads.
        field='page'if ambiguous_pages else'visual'
        rows=ambiguous_pages or ambiguous_visuals
        from .guided_scope_candidates import label
        return {'status':'NEEDS_INPUT','code':'NATIVE_SCOPE_CANDIDATES',
            'prefilled':value,'provenance_references':provenance,
            'question':{'text':'These native scopes need value checks before selection.',
                'fields':[{'field':field,'choices':[{'id':r['id'],'name':label(catalog,r['id'])}for r in rows]}]}}
    missing = [k for k in ('report', 'issue_type') if not value.get(k)
               and not (k == 'report' and (value.get('table') or value.get('measure')))]
    if missing:
        # Check supplied fields even when others are missing.
        partial = deepcopy(SCHEMA); partial['required'] = ['version']
        partial.pop('anyOf', None); partial.pop('dependentRequired', None)
        Draft202012Validator(partial).validate(value)
        if value.get('report'): catalog.require(value['report'], 'REPORT')
        return {'status': 'NEEDS_INPUT', 'prefilled': value, 'provenance_references':provenance,'question': {
            'text': 'Choose the missing details so I can check the report.',
            'fields': [{'field': k, 'choices': catalog.reports() if k == 'report'
                        else [{'id': i, 'name': i.replace('_', ' ').title()} for i in ISSUES]}
                       for k in missing]}}
    result=admit(value, catalog)
    result['provenance']=recorded
    result['provenance_references']=provenance
    if direct_target:
        result['resolution_assumptions']=[{'name': direct_target['name'], 'basis': 'UNIQUE_NAMED_CATALOG_OBJECT', 'object': direct_target['id']}]
    elif assumption:result['resolution_assumptions']=[assumption]
    selected=direct_target or (reports[0] if len(reports)==1 else None)
    result['resolution_confidence']=selected['confidence'] if selected else 'UNVERIFIED'
    return result


def admit_or_question(request, catalog):
    """Public intake boundary: malformed selections ask once, never crash.

    Secret protection runs outside the recoverable-validation handler. No
    explicit visual or valid conflicting parent is replaced. Unknown parent
    references can be recovered only from exact unique native child containment.
    """
    from .planner_recording import _safe
    from .estate_graph_contract import canonical
    _safe(canonical(request).encode())
    value = deepcopy(request)
    warnings = []
    if isinstance(value, dict):
        extra = set(value) - set(SCHEMA['properties'])
        if extra:
            value = {k: v for k, v in value.items() if k in SCHEMA['properties']}
            warnings.append('Unrecognized form fields were ignored; selected target and values are unchanged.')
        value.setdefault('version', VERSION)
        value.setdefault('compared_with', {'kind': 'NOTHING'})
    try:
        result = admit(value, catalog)
        result.setdefault('format_warnings', []).extend(warnings)
        return result
    except (ValidationError, ValueError) as error:
        reason = error.validator if isinstance(error, ValidationError) else str(error)
        selected = value if isinstance(value, dict) else {}
        report = selected.get('report')
        report = report if isinstance(report, str) else None
        fields = []
        physical = selected.get('table') or selected.get('measure')
        physical = physical if isinstance(physical, str) else None
        if report is None and physical and catalog.nodes.get(physical, {}).get('kind') in ('TABLE', 'VIEW', 'MEASURE'):
            pass
        elif catalog.nodes.get(report, {}).get('kind') != 'REPORT':
            fields.append({'field': 'report', 'choices': catalog.reports()})
        else:
            page = selected.get('page')
            valid_pages = catalog.pages(report)
            if page is not None and (not isinstance(page, str) or page not in [p['id'] for p in valid_pages]):
                fields.append({'field': 'page', 'choices': valid_pages})
            elif selected.get('visual') is not None and reason in ('VISUAL_OUTSIDE_PAGE', 'VISUAL_REQUIRES_PAGE', 'UNKNOWN_VISUAL'):
                visuals = catalog.visuals(report, page) if page else [
                    v for p in valid_pages for v in catalog.visuals(report, p['id'])]
                fields.append({'field': 'visual', 'choices': [{'id': v['id'], 'name': v['name']} for v in visuals]})
        if not fields:
            fields.append({'field': 'intake_details', 'choices': [],
                           'needed': 'Confirm the stated figure, issue or comparison; the selected report is retained.'})
        question = {'text': 'Please confirm these details from the catalog choices.', 'fields': fields}
        return {'status': 'NEEDS_INPUT', 'code': 'INTAKE_DETAILS_UNRESOLVED',
                'reason': reason, 'prefilled': value, 'question': question,
                'format_warnings': warnings}
