# 04 — Claim the case once

**What you will learn**

Follow the transition from a queued case to one running worker. Understand saved revisions and how they prevent two workers from claiming the same work.

`Cases.run` receives the saved case ID. It reads that case, checks its estate and tries to claim its current revision.

## Claim before constructing the engine

File: `scripts/investigator/guided_cases.py`. Exact excerpt starting at line 79; open the file for the surrounding function.

```python
        saved=self.state.get(self.namespace,identity);case=saved['body']
        if case['estate']!=self.estate:raise PermissionError('CASE_OUTSIDE_ESTATE')
        if case['status']!='QUEUED':return self.poll(identity)
        claimed={**case,'status':'RUNNING'}
        try:claim=self.state.put(self.namespace,identity,claimed,revision=saved['revision'])
        except StateConflict:return self.poll(identity)
        engine=None
        try:
            engine=self.engine_factory(deepcopy(claimed))
            outcome=engine.run()
```

`{**case, 'status':'RUNNING'}` creates a new dictionary with the old fields and a replacement status. It does not change the old dictionary in place.

A revision is a saved version number. The put succeeds only if that version is still current. Think of `UPDATE cases SET ... WHERE revision = @expected`; another writer changing the row first causes a conflict.

`try` starts an operation that can fail. `except StateConflict` handles a stale claim by reading the current case. It does not claim success or start another engine. This pattern is called optimistic concurrency.

The storage class is `SharedState` in `scripts/investigator/shared_state.py`. This test uses a temporary SQLite database. Production composition can use PostgreSQL. A temporary directory is removed after the test, so no live case is changed.

## Run the installed engine

File: `scripts/investigator/guided_cases.py`. Exact excerpt starting at line 87; open the file for the surrounding function.

```python
            engine=self.engine_factory(deepcopy(claimed))
            outcome=engine.run()
            if not isinstance(outcome,dict) or not outcome.get('status') or not outcome.get('business'):
                raise ValueError('ENGINE_MUST_DELIVER_BUSINESS_OUTCOME')
            finished={**claimed,'status':outcome['status'],'outcome':outcome}
```

`engine_factory` is an installed callable: an object code can invoke like a function. The ticket does not choose its implementation. The returned engine must supply `run()` and a business outcome; otherwise this lifecycle code refuses it.

If the case is already finished, `Cases.run` returns its saved state. A claim and a saved outcome are separate from database query results.

## Try it

In the debugger inspect `saved['revision']`, `claimed['status']` and `claim['revision']` around the put. The status becomes RUNNING under a revision check. The existing test `Tests.test_submit_poll_then_installed_worker_runs_once` in `scripts/test_round23_guided_cases.py` checks that running a finished case does not call its engine twice.

## What you know now

You know how code claims one queued case before doing investigative work. You can explain why a revision conflict is handled by rereading state rather than blindly starting another worker.

---

[← Previous: Check intake and queue the case](03-check-intake-and-queue.md)

[Next: Build the investigator →](05-build-the-investigator.md)
