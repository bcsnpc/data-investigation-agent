# 07 — Dispatch the tool

**What you will learn**

Follow the run_sql request through the tool dispatcher. Learn how schemas, state and exceptions control which actions may run.

The investigator extracts tool_use blocks from the response. A list comprehension is a compact loop that builds a list. Read its `for` clause, then its `if` filter, then the expression it keeps.

File: `scripts/investigator/ai_investigation.py`. Exact excerpt starting at line 366; open the file for the surrounding function.

```python
                    calls=[b for b in content if isinstance(b,dict) and b.get('type')=='tool_use']
```

## Validate before dispatch

File: `scripts/investigator/ai_investigation.py`. Exact excerpt starting at line 185; open the file for the surrounding function.

```python
    def dispatch(self,name,args):
        self.refresh_tools()
        if name not in self.schemas:raise ValueError('UNKNOWN_TOOL')
        self.schemas[name].validate(args)
        known=set(self.state['evidence'])|{q['id'] for q in self.queries.records}
        if name in ('submit_finding','ask_user_choice'):
            if not set(args['evidence_ids'])<=known:raise ValueError('UNKNOWN_EVIDENCE_REFERENCE')
```

The schema describes the allowed argument shape. JSON Schema validation checks the actual dictionary at runtime; a Python type hint alone would not do that. The tool name must be in the installed menu.

`known` is the union of retained evidence IDs and query IDs. It matters when the model later submits an answer: an arbitrary invented citation cannot pass simply because it looks like an ID.

## Route the query action

File: `scripts/investigator/ai_investigation.py`. Exact excerpt starting at line 209; open the file for the surrounding function.

```python
        if name in ('run_sql','run_dax'):
            return self.queries.run(args['layer'],args['query'],kind=name[4:],purpose=args['purpose'])
```

The dispatcher chooses a query-manager call, not a connection string. The model supplies a layer ID, query text and purpose. Installed objects determine the reader and identity later.

Other tool names use ReadTools callbacks. Examples include get_definition, get_lineage and get_evidence. Those tools inspect admitted code, graph paths or retained evidence. This ticket requests only run_sql and then submit_finding.

## Handle a refusal

The loop records a rejected tool with a reason and an error flag, then returns that information to the model. It also has separate stop paths for spending and gateway refusals. A refused request is not converted into successful evidence.

Repeated successful identical tool requests can reuse retained evidence. Reuse is scoped; a read from one layer does not prove the value on another layer.

## Try it

Pause in dispatch and inspect `name`, `args` and `self.schemas[name]`. The request should pass its schema and call Queries.run. Do not call a native reader directly to avoid these checks.

## What you know now

You know how a named model request becomes a specific Python call. You can point to the argument schema and distinguish a refusal from a successful tool result.

---

[← Previous: Follow the first model turn](06-follow-the-first-model-turn.md)

[Next: Validate the SQL →](08-validate-the-sql.md)
