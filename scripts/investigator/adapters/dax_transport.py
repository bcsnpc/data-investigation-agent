"""Explicit, model-scoped transports. Never infer or retry with another identity."""
from copy import deepcopy
from uuid import UUID


def validate_overrides(fabric):
    overrides = fabric.get('dax_transport_overrides', {})
    if not isinstance(overrides, dict) or len(overrides) > 50:
        raise ValueError('Bounded model transport overrides required')
    from .xmla_query import validate
    from ..native_identity import allows
    for model, binding in overrides.items():
        UUID(model)
        validate(binding)
        if (binding['workspace_id'] != fabric['workspace_id'] or
                set(binding['models']) != {model} or
                not allows(fabric.get('native_reader', {}), fabric['workspace_id'], model)):
            raise ValueError('Model transport override outside configured reader scope')


def select(fabric, workspace, model):
    validate_overrides(fabric)
    result = deepcopy(fabric)
    overrides = result.pop('dax_transport_overrides', {})
    if model in overrides:
        binding = overrides[model]
        if binding['workspace_id'] != workspace:
            raise ValueError('Model transport workspace differs')
        result['dax_transport'] = binding
    return result
