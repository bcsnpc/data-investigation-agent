# 08 — Validate the SQL

**What you will learn**

Follow the proposed SQL through layer checks and compilation. Understand why parsing, object binding and row bounds happen before a read.

The input to Queries.run is layer gold, SQL text and purpose recreate. It looks up the installed layer before parsing the statement.

## Check the declared route

File: `scripts/investigator/investigative_queries.py`. Exact excerpt starting at line 103; open the file for the surrounding function.

```python
        layer=self.layers.get(layer_id)
        if layer is None:raise ValueError('LAYER_OUTSIDE_TICKET_PATH')
        if kind not in ('sql','dax') or (kind=='dax')!=(layer['dialect']=='DAX'):
            raise ValueError('QUERY_DIALECT_DIFFERS')
        if purpose not in ('recreate','compare','record','lookup','security','different_question','history'):
            raise ValueError('QUERY_PURPOSE_REQUIRED')
        key=(layer_id,purpose)
        try:bound=validate(text,layer)
```

`!=` means not equal. The Boolean expression checks whether the requested kind matches the layer's dialect. A valid SQL statement can still be invalid for a DAX route or for this ticket's path.

## Compile against the known columns

The fixture catalog declares dbo.Items with id and quantity columns. The query is:

```sql
SELECT SUM(quantity) AS quantity FROM dbo.Items
```

`validate` in `scripts/investigator/investigative_queries.py` selects the SQL or DAX compiler. The SQL compiler lives in `scripts/investigator/query_sql.py` and calls SQLGlot, a parser that builds a syntax tree. Code inspects actual operations and references; it does not rely on searching for dangerous words alone.

File: `scripts/investigator/investigative_queries.py`. Exact excerpt starting at line 110; open the file for the surrounding function.

```python
        try:bound=validate(text,layer)
        except Exception as error:
            if self.attempts.get(key,0)>=3:
                return {'status':'ERROR','error':'QUERY_CORRECTION_LIMIT','layer':layer_id,'purpose':purpose,'corrections_allowed':2}
            # Preserve the direct refusal contract for obvious write proposals.
```

`bound` is the compiled request. It contains executable text, bound object IDs, parameters and a result bound. The proposed text and executed text can differ because code qualifies identifiers or adds a limit. A small extra row can detect truncation; it is not permission to send full tables to the model.

The compiler restricts statement forms, operations and objects. A correct grammar is not enough: dbo.Unknown is refused against the Items-only catalog. DELETE is refused before transport. DAX has its own compiler in `scripts/investigator/query_dax.py`; this SQL test does not take that branch.

## Try it without a database

In a Python terminal with PYTHONPATH set:

```python
from investigator.query_sql import compile_query
from test_round23_intake_queries import sql_objects
bound = compile_query(
    "SELECT SUM(quantity) AS quantity FROM dbo.Items", sql_objects()
)
print(bound['asset_ids'])
```

Expected: `['table']`. This scratch example calls the existing compiler; it performs no query. Compile `DELETE FROM dbo.Items` or a SELECT from dbo.Unknown against the same catalog; both should raise a rejection.

## What you know now

You know why a proposed SELECT must be parsed and bound before dispatch. You can inspect the difference between requested SQL and a bounded compiled read without contacting a database.

---

[← Previous: Dispatch the tool](07-dispatch-the-tool.md)

[Next: Read and save evidence →](09-read-and-save-evidence.md)
