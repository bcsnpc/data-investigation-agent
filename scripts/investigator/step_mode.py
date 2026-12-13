"""Opt-in local teaching view of the existing safe console projection."""
import os
import sys

EVENTS = frozenset(('run_start', 'run_end', 'role_start', 'role_end',
    'stage_start', 'stage_end', 'turn_start', 'turn_end', 'query', 'evidence',
    'lineage', 'check', 'repair', 'verdict'))
FIELDS = ('role', 'step', 'turn', 'tools', 'target', 'layer', 'validation',
          'reason', 'status', 'rows', 'evidence_id', 'check', 'attempt', 'action',
          'objects', 'verdict', 'duration_seconds')


def panel(event, *, stream=None, read=None):
    """No prompts, responses, query text, result cells or frame locals here."""
    if os.environ.get('DIA_STEP_MODE') != '1' or event.get('event') not in EVENTS:
        return
    stream = stream or sys.stdout
    print('\n--- DIA step: ' + event['event'].replace('_', ' ') + ' ---', file=stream)
    print('Code: ' + (event.get('code') or 'not recorded'), file=stream)
    for key in FIELDS:
        value = event.get(key)
        if value is not None:
            print(key.replace('_', ' ') + ': ' + str(value), file=stream)
    if event['event'] == 'role_end':
        print('The role returned. Follow the next role-start event; the next role is not inferred.', file=stream)
    if event['event'] == 'evidence':
        print('Written to the case: the evidence reference above. Result cells are hidden.', file=stream)
    stream.flush()
    try:
        (read or input)('Enter to continue… ')
    except EOFError:
        # Headless replay can pipe EOF; it must never wait indefinitely.
        pass
