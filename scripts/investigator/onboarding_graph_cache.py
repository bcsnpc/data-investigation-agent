"""Phase-local metadata memoization; never cache estate query results here.

The onboarding runtime pins the graph snapshot and rechecks it before accepting
readiness. A scan creates a new GraphAPI instance and therefore a new cache.
Copies prevent Factory's local path expansion from changing retained results.
"""
from copy import deepcopy


def memoize(graph):
    for name in ('intake_catalog','native_index','path_to_source','calculation_path'):
        operation=getattr(graph,name)
        def wrap(call):
            saved={}
            def read(*args,**kwargs):
                key=(args,tuple(sorted(kwargs.items())))
                if key not in saved:saved[key]=deepcopy(call(*args,**kwargs))
                return deepcopy(saved[key])
            return read
        setattr(graph,name,wrap(operation))
    return graph
