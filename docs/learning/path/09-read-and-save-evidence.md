# 09 — Read and save evidence

**What you will learn**

Follow the bounded request to its installed reader. See how a returned row becomes retained evidence rather than an unchecked model claim.

A compiled query still needs a read reservation and an installed reader. A reservation accounts for an external operation before it is dispatched. In this test the reservation callback is a Mock.

## Reserve, record and execute

File: `scripts/investigator/investigative_queries.py`. Exact excerpt starting at line 141; open the file for the surrounding function.

```python
        self.reserve(layer_id,record['id'])
        self.save({'event':'QUERY_DISPATCH','query':deepcopy(record)})
        started=self.clock()
        try:
            result=self.execute(layer_id,bound,timeout_seconds=self.timeout)
            if not isinstance(result,dict) or not isinstance(result.get('rows'),list):
                raise ValueError('QUERY_RESULT_ROWS_REQUIRED')
            raw_rows=result['rows']
            if len(raw_rows)>bound['max_rows']:raise ValueError('QUERY_RESPONSE_ROW_BOUND')
            record.update(status='SUCCEEDED',row_count=len(raw_rows),result_digest=digest(result),result=result,
                          truncated=len(raw_rows)>=bound['max_rows'])
        except Exception as error:
            from .model_spend import SpendHold
```

The result must be a dictionary containing a rows list. Its size must fit the compiled bound. `len` counts items, and `max` chooses the larger value when timing is recorded elsewhere.

## Check the native route again

File: `scripts/investigator/adapters/investigative_native.py`. Exact excerpt starting at line 32; open the file for the surrounding function.

```python
    def __call__(self,layer,bound,*,timeout_seconds):
        if not self.offline:require_live_window()
        if layer not in self.routes:raise GatewayDenied('QUERY_ROUTE_OUTSIDE_ADMITTED_PATH')
        route=self.routes[layer];kind=route['kind'];config=deepcopy(route['config'])
        if not set(bound['asset_ids'])<=set(route['asset_ids']):raise GatewayDenied('QUERY_OBJECT_OUTSIDE_NATIVE_ROUTE')
        if type(timeout_seconds) is not int or not 1<=timeout_seconds<=30:
            raise ValueError('INSTALLED_STATEMENT_TIMEOUT_AT_MOST_30_SECONDS')
        request=deepcopy(bound)
        request['response_mode']='records'
```

This check refuses a layer or object outside the installed route. For real calls, native readers and the live gateway enforce identity, endpoint and read-only controls too. A valid SELECT does not create new grants.

The test sets offline=True and injects every reader port. Its source Mock returns `{'rows':[{'quantity':7}], 'read_only_verified':True}`. That flag is fixture data here, not a new live identity attestation.

## Preserve the result

The successful record retains proposed text, executed text, layer, result, row count, time, duration and a digest. A digest is a hash of stable serialized content. It checks content identity; it does not prove the business interpretation.

QUERY_DISPATCH and QUERY_RESULT go through the existing save callback. The test stores these events in its local events list. Queries also retains the record in `self.records`, and successful read signatures can be cached.

`record['row_count']` is 1 because SUM returned one row. That is not the number of source rows summed. A returned error or a truncated sample cannot prove a missing-record claim.

## Try it

Pause after execution in Queries.run. Inspect `record['status']`, `record['row_count']`, `record['result']` and `record['id']`. You should see SUCCEEDED, 1, quantity 7 and a saved query identity. The test later cites this exact identity.

## What you know now

You can follow a compiled request into the installed reader and back into a query record. You know the difference between a returned row count, the aggregate value and the evidence identity used to cite it.

---

[← Previous: Validate the SQL](08-validate-the-sql.md)

[Next: Return evidence to the model →](10-return-to-the-model.md)
