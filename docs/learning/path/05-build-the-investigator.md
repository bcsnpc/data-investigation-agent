# 05 — Build the investigator

**What you will learn**

See how the selected target becomes an investigator with bounded tools. Understand dependency injection as ordinary objects and functions supplied by the caller.

A factory constructs another object. Here `Factory.__call__` assembles the target path, query manager, read tools, triage and model for one claimed case. The double-underscore method `__call__` lets an instance be called like a function.

## Choose the target path

File: `scripts/investigator/guided_investigator_installation.py`. Exact excerpt starting at line 71; open the file for the surrounding function.

```python
        if intake.get('visual'):return associated(self.graph.path_to_source(intake['visual']))
        # A named measure is its own target. Do not resend every sibling
        # visual's calculation path merely because the visual is optional.
```

`dict.get` reads a key with an optional default; it differs from bracket access, which fails if the key is missing. The test supplies a visual, so this branch asks the graph for its upstream path.

The graph is the recorded map of objects and their dependencies. This test's graph API is a Mock with a declared path. It does not scan a workspace here. A lineage edge says one object depends on another; it does not prove their numbers match.

## Install reads and read tools

File: `scripts/investigator/guided_investigator_installation.py`. Exact excerpt starting at line 200; open the file for the surrounding function.

```python
        queries=Queries(layers,execute=self.native,reserve=lambda layer,key:self.reserve(case['id'],layer,key),save=save,
                        available_layers=available,restored=initial_queries)
```

A callback is a function supplied to another component. `execute` tells Queries how to read; `reserve` accounts for a read; `save` retains events. `lambda` defines a short function. In this test the native reader and reservation are injected test replacements.

ReadTools supplies definitions, lineage and other read operations. Its registry describes only the actions available for the admitted path. An available tool does not grant a new connection or identity.

## Construct the loop

File: `scripts/investigator/guided_investigator_installation.py`. Exact excerpt starting at line 239; open the file for the surrounding function.

```python
        engine=Investigator(queries=queries,model=model,read_tools=registry,
            checkpoint=self.checkpoint_for(case['id']),case_id=case['id'],context=context,triage=triage,initial_tools_used=len(initial_queries))
```

Keyword arguments such as `queries=...` name each dependency explicitly. The constructor keeps these objects on the investigator instance. In the test `checkpoint_for` returns MemoryCheckpoint, an in-memory saved-state object.

The live entry point `scripts/cloud_guided_investigator.py` builds this installation from approved configuration. It is outside this offline test. The optional references explain that composition, live identities and graph access.

## Try it

Pause before the Investigator constructor. Inspect `layers`, `context`, `triage` and `model`. You should find the Serving route, fixture facts and a Mock model, rather than credentials or a ticket-selected endpoint.

## What you know now

You know which objects are assembled before the first model turn. You can explain dependency injection as supplying approved implementations rather than hiding a new engine inside the test.

---

[← Previous: Claim the case once](04-claim-the-case.md)

[Next: Follow the first model turn →](06-follow-the-first-model-turn.md)
