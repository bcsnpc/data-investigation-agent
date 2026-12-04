"""Conservative saved-read scope proof. No estate reads or inferred filters."""
import re
from urllib.parse import unquote


def unfiltered_recreation(case, candidate, query, measure):
    """Only the explicitly unfiltered scalar case is reusable today.

    Filtered, relative-date, record, RLS and unknown scopes keep the existing
    candidate-check path. Never equate two results just because values match.
    """
    intake = case['intake']
    details = intake.get('details') or {}
    if any(v for k, v in details.items() if k != 'measure'):
        return False
    for field in ('report', 'page', 'visual'):
        if candidate.get('intake', {}).get(field) != intake.get(field):
            return False
        chosen = case['context'].get('explicit_target', {}).get(field)
        if chosen and chosen != intake.get(field):
            return False
    text = intake.get('description', '')
    # This recognizes a scope declaration, never ticket identity or admission.
    declaration = r'\b(?:nothing is filtered(?: on the page)?|all (?:page )?filters (?:are )?cleared|no filters (?:are )?applied)\b'
    if not re.search(declaration, text, re.I):
        return False
    rest = re.sub(declaration, '', text, flags=re.I)
    if re.search(r'\b(?:filter(?:s|ed)?|slicer|bookmark|highlight|selected row|between|yesterday|today|last (?:week|month)|date|during)\b|\b\d{4}-\d{2}-\d{2}\b', rest, re.I):
        return False
    context = case['context']
    nodes = {n['id']: n for n in context.get('path', {}).get('nodes', []) + candidate.get('scope_nodes', [])}
    try:
        report_node = nodes[intake['report']]
        report = report_node['properties']['asset_id']
        visual = nodes[intake['visual']]['properties']['asset_id']
        model_id = measure.split('/table/')[0]
        workspace, model = model_id.removeprefix('fabric://').split('/')
        layer = context['layers'][query['layer']]
        parts = [a for a in context['retained_native_definitions']
                 if a['kind'] == 'DefinitionPart' and a['id'].startswith(report + '/part/')]
        visual_path = unquote(visual.split('/visual/', 1)[1])
        targets = [p['id'] for p in parts if p['name'] == visual_path]
        if len(targets) != 1:
            return False
        from .adapters.intake_candidate_scope import compile_scope
        pinned = {'id': model_id, 'workspace': workspace, 'native_id': model,
                  'revision': 0, 'context_id': context.get('route_registry_hash', 'retained'),
                  'context': {'model_assets': layer['objects'], 'reports': [{
                      'report': {'id': report, 'name': report_node['label']},
                      'model_id': model_id, 'binding_status': 'RESOLVED_EXPLICIT_ID',
                      'gaps': [], 'report_definitions': parts}]}}
        compiled = compile_scope(pinned, measure, targets[0])
        # direct_row_measure_column separately proves the native query has no
        # CALCULATE/filter wrapper and projects exactly this measure.
        proof = compiled['scope_evidence']
        return not proof['restrictions'] and not proof['cell']['grouping_columns']
    except (ValueError, KeyError, TypeError, IndexError):
        return False
