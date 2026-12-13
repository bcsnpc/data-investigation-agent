"""Validate a completed native scan receipt from trusted shared state."""
from datetime import datetime, timezone
from .shared_state import sha


def matches(result, run_id, estate, config, snapshot, *, now=None, maximum_age=600):
    now = now or datetime.now(timezone.utc)
    try:
        observed = datetime.fromisoformat(result['observed_at'].replace('Z', '+00:00'))
        # Older scanner receipts remain bounded by their observation timestamp.
        # New receipts record completion only after every collection has finished.
        completed = datetime.fromisoformat(result.get('completed_at', result['observed_at']).replace('Z', '+00:00'))
        if observed.tzinfo is None or completed.tzinfo is None:
            return False
        age = (now - completed).total_seconds()
        return (observed <= completed <= now and age >= 0 and (maximum_age is None or age <= maximum_age)
                and result.get('status') != 'FAILED'
                and result.get('run_id') == run_id
                and result.get('estate') == estate == config['estate']
                and result.get('config_hash') == sha(config)
                and result.get('graph_snapshot_hash') == sha(snapshot))
    except (KeyError, TypeError, ValueError):
        return False
