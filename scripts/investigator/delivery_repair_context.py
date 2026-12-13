"""Keep rejected delivery drafts available for bounded, targeted repair."""
from copy import deepcopy

TARGET_RULES = ('CHECK_TARGET_CANDIDATES_BEFORE_CONCLUSION',
                'TARGET_NOT_A_UNIQUE_OBSERVED_MATCH')


def repair_context(draft, reason):
    return {'draft': deepcopy(draft), 'reason': reason,
            'instruction': 'Repair this draft, not a replacement summary. Fix only the flagged issue. Preserve its cause and cited evidence unless the rejection explicitly challenges them. All validation still applies.',
            'validated': False}


def protect_target_repair(repaired, previous):
    if not previous or previous['reason'] not in TARGET_RULES:
        return
    original = previous['draft']
    # Candidate identity failures do not license deleting the causal analysis.
    # The unchanged evaluator still decides whether that analysis is supported.
    if (repaired.get('cause') != original.get('cause')
            or not set(original.get('evidence_ids', [])) <= set(repaired.get('evidence_ids', []))):
        raise ValueError('TARGET_REPAIR_MUST_PRESERVE_CAUSE_AND_CITATIONS')


def pending_handoff(outcome, previous):
    result = deepcopy(outcome)
    if previous and result.get('status') == 'UNRESOLVED':
        result['rejected_delivery'] = deepcopy(previous)
        if result.get('stop') in (None, 'TOOL_OR_TIME_LIMIT'):
            result['stop'] = 'DELIVERY_NOT_VALIDATED: ' + previous['reason']
        result['business'] = ('The drafted explanation could not be validated. The original cause and cited evidence are retained for review; they are not a validated answer. Blocking check: ' + previous['reason'])
    return result
