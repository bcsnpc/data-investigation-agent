# Python concepts, explained through this repository

Read the walkthrough first. You do not need to learn all of Python before following one ticket.

The entries below are ordered by counted source occurrences, most to least. Counts come from the Python syntax tree at the guide commit, including tests. They overlap: a dictionary access inside a comprehension counts in both categories. Counts measure written syntax, not execution frequency or importance. Text stored inside strings is not parsed again as Python.

## Dictionaries and key access — 90,368 occurrences

A dictionary maps keys to values. case["status"] reads one field; get() can supply a default for a missing key.

SQL analogy: Like a named row or JSON object. Missing keys and SQL NULL are different ideas.

Real excerpt from [scripts/investigator/query_dax.py](../../scripts/investigator/query_dax.py), starting at line 23. Excerpts may show only the opening lines; open the file for the complete block.

```python
    return {'tool':'bounded_dax','validator_version':VERSION,'mode':'READ_ONLY_EVALUATE',
            'supported_functions':sorted(FUNCTIONS),'max_result_rows':250,
            'prerequisites':['Approved discovered model','Isolated native reader'],
            'experiments':['Native cardinality','Measure components','Dimension sensitivity','Date sensitivity'],
            'limits':'Power BI executes expressions. Observed behavior does not establish intended additivity, visual filters or RLS equivalence.'}
```

## Names and assignment — 48,446 occurrences

A name holds a reference to a value. Reassigning it changes what the name refers to.

SQL analogy: Like DECLARE/SET, but Python values can be lists, functions or objects.

Real excerpt from [scripts/investigator/query_dax.py](../../scripts/investigator/query_dax.py), starting at line 9. Excerpts may show only the opening lines; open the file for the complete block.

```python
VERSION='bounded-dax-v1'
```

## Comparisons and Boolean logic — 35,609 occurrences

== compares values. is checks object identity. and/or short-circuit, so later expressions may not execute.

SQL analogy: Like predicates, with important differences: Python has truthy/falsy values and SQL has three-valued NULL logic.

Real excerpt from [scripts/investigator/query_dax.py](../../scripts/investigator/query_dax.py), starting at line 206. Excerpts may show only the opening lines; open the file for the complete block.

```python
    if type(max_rows) is not int or not 1<=max_rows<=limits.QUERY_ROWS:raise ValueError('Invalid row budget')
```

## Lists and tuples — 26,142 occurrences

A list is an ordered, changeable collection. A tuple is an ordered grouping that cannot have its slots reassigned.

SQL analogy: Like an ordered set of rows. SQL result ordering needs ORDER BY; Python list ordering is explicit.

Real excerpt from [scripts/investigator/query_dax.py](../../scripts/investigator/query_dax.py), starting at line 25. Excerpts may show only the opening lines; open the file for the complete block.

```python
            'prerequisites':['Approved discovered model','Isolated native reader'],
```

## Function calls and return values — 20,318 occurrences

def defines a function. Calling it runs its body. return sends a value back and stops that call.

SQL analogy: Like a function or procedure, but a Python function can return any object.

Real excerpt from [scripts/investigator/query_dax.py](../../scripts/investigator/query_dax.py), starting at line 22. Excerpts may show only the opening lines; open the file for the complete block.

```python
def capabilities():
    return {'tool':'bounded_dax','validator_version':VERSION,'mode':'READ_ONLY_EVALUATE',
            'supported_functions':sorted(FUNCTIONS),'max_result_rows':250,
            'prerequisites':['Approved discovered model','Isolated native reader'],
            'experiments':['Native cardinality','Measure components','Dimension sensitivity','Date sensitivity'],
            'limits':'Power BI executes expressions. Observed behavior does not establish intended additivity, visual filters or RLS equivalence.'}
```

## If branches and conditional expressions — 19,132 occurrences

An if block runs only when its condition is true. x if condition else y chooses one value.

SQL analogy: Like IF or CASE; an if block can also run several statements.

Real excerpt from [scripts/investigator/query_dax.py](../../scripts/investigator/query_dax.py), starting at line 206. Excerpts may show only the opening lines; open the file for the complete block.

```python
    if type(max_rows) is not int or not 1<=max_rows<=limits.QUERY_ROWS:raise ValueError('Invalid row budget')
```

## Imports, modules and packages — 13,594 occurrences

A module is usually one .py file. A package groups modules. Relative imports beginning with a dot refer to that package.

SQL analogy: Similar to using qualified schemas to find reusable routines; importing can also execute top-level code.

Real excerpt from [scripts/investigator/query_dax.py](../../scripts/investigator/query_dax.py), starting at line 6. Excerpts may show only the opening lines; open the file for the complete block.

```python
from . import proposal_limits as limits
```

## Exceptions: raise, try and except — 9,416 occurrences

raise interrupts normal execution. except handles a matching error. finally runs for cleanup whether the body succeeds or fails.

SQL analogy: Like THROW and TRY/CATCH. Catching an error does not mean an operation succeeded.

Real excerpt from [scripts/investigator/query_dax.py](../../scripts/investigator/query_dax.py), starting at line 206. Excerpts may show only the opening lines; open the file for the complete block.

```python
    if type(max_rows) is not int or not 1<=max_rows<=limits.QUERY_ROWS:raise ValueError('Invalid row budget')
```

## Comprehensions — 7,395 occurrences

A compact loop builds or filters a collection. Read the for clause first, then the filter, then the output expression.

SQL analogy: Close to SELECT expression FROM items WHERE condition; it runs in Python memory.

Real excerpt from [scripts/investigator/query_dax.py](../../scripts/investigator/query_dax.py), starting at line 45. Excerpts may show only the opening lines; open the file for the complete block.

```python
        self.tables={a['name'].casefold():a for a in assets if a['kind']=='SemanticTable'}
```

## Context managers and with — 6,058 occurrences

with enters a resource scope and runs its exit cleanup even after an error. A transaction context may commit or roll back.

SQL analogy: Like a transaction scope with guaranteed cleanup; read that particular manager to know its behavior.

Real excerpt from [scripts/cloud_guided_investigator.py](../../scripts/cloud_guided_investigator.py), starting at line 56. Excerpts may show only the opening lines; open the file for the complete block.

```python
    with operating_mode(category='INVESTIGATION'),normal_context(context,plan.get('run_id','guided')) as audit:
        timed=GuidedTiming(audit)
        return timed.finish(run(plan,timed))
```

## For loops — 4,307 occurrences

for visits values from an iterable. break exits the loop; continue skips to the next item.

SQL analogy: Like iterating a cursor. Set-based SQL is often better for database work; orchestration still needs ordered steps.

Real excerpt from [scripts/investigator/query_dax.py](../../scripts/investigator/query_dax.py), starting at line 85. Excerpts may show only the opening lines; open the file for the complete block.

```python
        for expression in SCALARS:
            expected,_=tokenize(expression)
            candidate=self.tokens[self.i:self.i+len(expected)]
            if [(k,v.upper() if k=='name' else v) for k,v in candidate]==[(k,v.upper() if k=='name' else v) for k,v in expected]:
                self.i+=len(expected)
                # Preserve the expression in the compiled fingerprint rather
                # than erasing it or disabling existing scope deduplication.
```

## Lambda and callbacks — 2,114 occurrences

lambda creates a short function. A callback is passed into another component so that component can call it later.

SQL analogy: Like passing a chosen operation into a reusable workflow; SQL has no exact general equivalent.

Real excerpt from [scripts/cloud_guided_investigator.py](../../scripts/cloud_guided_investigator.py), starting at line 179. Excerpts may show only the opening lines; open the file for the complete block.

```python
        return metered(lambda:read(settings,database,request))
```

## Set operations — 1,891 occurrences

A set keeps unique members. Membership, subset and union checks help enforce allowed identities.

SQL analogy: Like DISTINCT, UNION and checking that no requested object is outside an allowed relation.

Real excerpt from [scripts/investigator/query_dax.py](../../scripts/investigator/query_dax.py), starting at line 10. Excerpts may show only the opening lines; open the file for the complete block.

```python
TABLE_FUNCTIONS={'ROW','SUMMARIZECOLUMNS','SUMMARIZE','SELECTCOLUMNS','ADDCOLUMNS','FILTER',
                 'CALCULATETABLE','VALUES','DISTINCT','ALL','ALLSELECTED','TOPN','TREATAS',
                 'DATESBETWEEN','DATESINPERIOD','DATEADD','SAMEPERIODLASTYEAR','EXCEPT','INTERSECT','UNION','KEEPFILTERS','REMOVEFILTERS','RELATEDTABLE'}
```

## Classes, instances and methods — 1,353 occurrences

A class groups state and behavior. self is the current instance. __init__ initializes it; __call__ lets the instance be invoked like a function.

SQL analogy: Think of a procedure collection plus its own working state; it is not a SQL table.

Real excerpt from [scripts/investigator/query_dax.py](../../scripts/investigator/query_dax.py), starting at line 30. Excerpts may show only the opening lines; open the file for the complete block.

```python
class Parser:
    def __init__(self,query,assets,*,identity=False,strict_forms=False,allow_define=False,bind_catalog=True):
        self.identity=identity;self.volatile=False;self.strict_forms=strict_forms
        self.allow_define=allow_define
        self.bind_catalog=bind_catalog
        if not isinstance(query,str) or not 1<=len(query)<=limits.QUERY_TEXT:raise ValueError('DAX text budget exceeded')
        tokens,gaps=tokenize(query)
```

## Unpacking and dictionary expansion — 1,325 occurrences

* expands an iterable. ** expands a dictionary. Later dictionary entries can replace earlier keys.

SQL analogy: Like constructing a new record from existing fields with explicit overrides.

Real excerpt from [scripts/cloud_guided_investigator.py](../../scripts/cloud_guided_investigator.py), starting at line 298. Excerpts may show only the opening lines; open the file for the complete block.

```python
        output={**outcome,'ticket':submitted['intake'],'case_id':queued['id'],
                'intake_resolution':intake_resolution,'ai_step_costs':step_costs(ai_usage),
                'physical_requests':meter.used,'budget_before':meter.before,'budget_after':meter.usage.snapshot(),
                'cost':budget(case_id).status(),'timing':{**outcome.get('timing',{}),'wall_seconds':time.monotonic()-started,'phases':phases},
                'outputs':{'business':outcome['business'],'technical':json.dumps(outcome.get('technical',outcome.get('handoff',{})),ensure_ascii=False)}}
```

## Keyword-only and variable arguments — 1,120 occurrences

A bare * makes later parameters keyword-only. *args gathers positional values; **kwargs gathers named values.

SQL analogy: Like named procedure parameters, with optional variable collections.

Real excerpt from [scripts/investigator/query_dax.py](../../scripts/investigator/query_dax.py), starting at line 205. Excerpts may show only the opening lines; open the file for the complete block.

```python
def compile_query(query,assets,*,max_rows=limits.QUERY_ROWS,allow_define=False):
    if type(max_rows) is not int or not 1<=max_rows<=limits.QUERY_ROWS:raise ValueError('Invalid row budget')
    parser=Parser(query,assets,allow_define=allow_define);expression=parser.parse()
    identity=Parser(query,assets,identity=True,allow_define=allow_define);bound=identity.parse()
    prefix=('DEFINE '+' '.join(parser.definitions)+'\n') if parser.definitions else ''
    identity_prefix=('DEFINE '+' '.join(identity.definitions)+'\n') if identity.definitions else ''
    return {'query':prefix+'EVALUATE TOPN('+str(max_rows+1)+','+expression+')',
```

## Inheritance — 977 occurrences

A class can inherit methods from a base class. Overrides replace selected behavior; super() calls base behavior.

SQL analogy: No direct SQL equivalent. Layered views are only a loose analogy.

Real excerpt from [scripts/investigator/query_sql.py](../../scripts/investigator/query_sql.py), starting at line 20. Excerpts may show only the opening lines; open the file for the complete block.

```python
class QueryRejection(ValueError):
    def __init__(self, message, **feedback):
        super().__init__(message)
        self.feedback=feedback
```

## Nested functions and closures — 874 occurrences

An inner function can remember names from its enclosing function. That remembered environment is a closure.

SQL analogy: Like a routine using values from an enclosing execution scope, without a separate table.

Real excerpt from [scripts/cloud_guided_investigator.py](../../scripts/cloud_guided_investigator.py), starting at line 61. Excerpts may show only the opening lines; open the file for the complete block.

```python
def run(plan,context):
    from investigator.shared_state import configured_state
    from investigator.estate_manifest import load
    from investigator.adapters.estate_installation import configuration
    from investigator.estate_graph_api import GraphAPI
    from investigator.estate_graph_repository import GraphRepository
    from investigator.live_gateway import current
```

## Formatted strings — 574 occurrences

An f-string inserts expressions into text. Never confuse formatting text with safe SQL parameter binding.

SQL analogy: Similar to concatenation; parameterized SQL still needs bound parameters.

Real excerpt from [scripts/investigator/query_sql.py](../../scripts/investigator/query_sql.py), starting at line 163. Excerpts may show only the opening lines; open the file for the complete block.

```python
        raise QueryRejection(f'Relational complexity budget exceeded: SELECT nodes {selects}/{max_selects}, joins {joins}/{max_joins}. Propose a smaller diagnostic; no query executed.',
```

## Decorators — 253 occurrences

An @ line applies a wrapper or transformation when a function/class is defined. Read the decorator to learn what changes.

SQL analogy: No exact SQL equivalent; a wrapper procedure is a partial analogy.

Real excerpt from [scripts/investigator/live_gateway.py](../../scripts/investigator/live_gateway.py), starting at line 90. Excerpts may show only the opening lines; open the file for the complete block.

```python
@dataclass(frozen=True)
class Gateway:
    """Policy is trusted operator configuration, never an operation's request."""
    policy: dict

    def graph_objects(self,estate,object_ids,*,identity):
        """Read-only graph authority is an exact caller-independent object slice."""
```

## Assertions and test expectations — 213 occurrences

assert checks a developer expectation and raises AssertionError if false. unittest assert methods also check expected behavior.

SQL analogy: Like test assertions around a query. Security must not depend only on assert, which Python can disable.

Real excerpt from [scripts/generate_orders.py](../../scripts/generate_orders.py), starting at line 51. Excerpts may show only the opening lines; open the file for the complete block.

```python
 assert sum(result) == total
```

## Generators and yield — 191 occurrences

yield produces values one at a time and pauses the function. yield from forwards values from another generator.

SQL analogy: Like a streaming row source; it need not build the full result first.

Real excerpt from [scripts/investigator/live_gateway.py](../../scripts/investigator/live_gateway.py), starting at line 425. Excerpts may show only the opening lines; open the file for the complete block.

```python
    try:yield ACTIVE.get()
```

## While loops — 125 occurrences

while repeats until its condition becomes false or a break/exception exits. Check counters and deadlines beside it.

SQL analogy: Like a WHILE loop in a stored procedure.

Real excerpt from [scripts/investigator/query_dax.py](../../scripts/investigator/query_dax.py), starting at line 40. Excerpts may show only the opening lines; open the file for the complete block.

```python
        while i<len(tokens):
            if i+1<len(tokens) and tokens[i][0]==tokens[i+1][0]=='operator' and tokens[i][1]+tokens[i+1][1] in OPS:
                self.tokens.append(('operator',tokens[i][1]+tokens[i+1][1]));i+=2
            else:self.tokens.append(tokens[i]);i+=1
```

## Type hints — 92 occurrences

Annotations describe intended types. Python does not automatically validate data just because a hint is present.

SQL analogy: Like documenting a column type, but runtime schema checks still need explicit code.

Real excerpt from [scripts/investigator/live_gateway.py](../../scripts/investigator/live_gateway.py), starting at line 93. Excerpts may show only the opening lines; open the file for the complete block.

```python
    policy: dict
```

## Global and nonlocal state — 42 occurrences

global assigns a module-level name. nonlocal assigns a name in an enclosing function. Both make state sharing less local.

SQL analogy: Like working with session variables, though Python modules and closures have different lifetimes.

Real excerpt from [scripts/generate_orders.py](../../scripts/generate_orders.py), starting at line 115. Excerpts may show only the opening lines; open the file for the complete block.

```python
  nonlocal event_number
```

## Dataclasses — 14 occurrences

@dataclass generates common record methods from declared fields. frozen=True restricts reassignment.

SQL analogy: Like defining a record type with named columns; it is not persistence by itself.

Real excerpt from [scripts/investigator/live_gateway.py](../../scripts/investigator/live_gateway.py), starting at line 90. Excerpts may show only the opening lines; open the file for the complete block.

```python
@dataclass(frozen=True)
class Gateway:
    """Policy is trusted operator configuration, never an operation's request."""
    policy: dict

    def graph_objects(self,estate,object_ids,*,identity):
        """Read-only graph authority is an exact caller-independent object slice."""
```

## Assignment expressions — 10 occurrences

:= binds a name while evaluating an expression. Read it as assign, then test/use.

SQL analogy: No direct ordinary SELECT equivalent; a named intermediate expression is a loose analogy.

Real excerpt from [scripts/cloud_replay_bootstrap.py](../../scripts/cloud_replay_bootstrap.py), starting at line 52. Excerpts may show only the opening lines; open the file for the complete block.

```python
        while block := stream.read(1024 * 1024):
```

## Strings, bytes and JSON

Strings are text; bytes are encoded data. JSON serializes plain nested values for storage or transport. Encoding and hashing require stable bytes.

SQL analogy: Like JSON_VALUE/JSON_QUERY plus an explicit text encoding; a JSON string is not a SQL parameter.

Real excerpt from [scripts/investigator/estate_graph_contract.py](../../scripts/investigator/estate_graph_contract.py), `canonical`:

```python
def canonical(value):return json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False)
```

## Decimal and money

Decimal keeps decimal arithmetic explicit. float is binary floating point and may not represent decimal cents exactly. None, blank and zero must remain distinct.

SQL analogy: Like DECIMAL versus FLOAT, with separate handling for NULL.

Real excerpt from [scripts/investigator/grounded_answers.py](../../scripts/investigator/grounded_answers.py), `number`:

```python
def number(value):
    if value is None:return ('BLANK',None)
    if isinstance(value,bool):return ('OTHER',value)
    try:
        result=Decimal(str(value))
        if result.is_finite():return ('NUMBER',result)
```

## Copying and mutable objects

Two names can point to the same dictionary. deepcopy makes independent nested copies so a caller cannot change retained state accidentally.

SQL analogy: Like the difference between updating the same working table and copying rows into a separate temporary table.

Real excerpt from [scripts/investigator/guided_cases.py](../../scripts/investigator/guided_cases.py), `Cases.poll`:

```python
    def poll(self,identity):
        saved=self.state.get(self.namespace,identity)
        value=saved['body']
        if value['estate']!=self.estate:raise PermissionError('CASE_OUTSIDE_ESTATE')
        return deepcopy(value)
```

## Dependency injection and duck typing

The caller supplies a reader or model object. The engine uses the methods it needs, rather than choosing an arbitrary implementation itself.

SQL analogy: Like supplying a connection or known procedure implementation to a reusable job.

Real excerpt from [scripts/investigator/adapters/investigative_native.py](../../scripts/investigator/adapters/investigative_native.py), `NativeQueries.__init__`:

```python
    def __init__(self,routes,*,source=None,fabric=None,dax=None,offline=False):
        if not isinstance(routes,dict) or not routes:raise ValueError('NATIVE_QUERY_ROUTES_REQUIRED')
        self.routes=deepcopy(routes);self.source,self.fabric,self.dax=source,fabric,dax
        if offline and any(port is None for port in (source,fabric,dax)):
            raise ValueError('OFFLINE_NATIVE_PORTS_MUST_ALL_BE_FIXTURES')
        self.offline=offline
```

## Mocks and side effects in tests

Mock records calls and can return prepared values. side_effect can run a function or raise an error. A passing mock test is not proof of real service access.

SQL analogy: Like a test double for a linked server or procedure, returning controlled rows.

Real excerpt from [scripts/test_round23_guided_cases.py](../../scripts/test_round23_guided_cases.py), `Tests.test_form_to_model_authored_native_query_to_grounded_answer_end_to_end`:

```python
    def test_form_to_model_authored_native_query_to_grounded_answer_end_to_end(self):
        from investigator.guided_investigator_installation import Factory
        from types import SimpleNamespace
        from investigator.adapters.investigative_native import NativeQueries
        from test_round23_reasoning import MemoryCheckpoint,tool
        events=[];native_read=Mock(return_value={'rows':[{'quantity':7}],'read_only_verified':True})
```

## Files and pathlib

Path builds file paths and reads/writes bytes or text. Temporary directories make offline tests disposable.

SQL analogy: Like reading an external file, rather than querying a database table.

Real excerpt from [scripts/investigator/process_tape.py](../../scripts/investigator/process_tape.py), `Tape.__init__`:

```python
    def __init__(self,path,bootstrap=None):
        recording_class=bootstrap
        for field in ('config','_estate','recording','tape_class'):
            recording_class=recording_class.get(field) if isinstance(recording_class,dict) else None
        if recording_class=='PRIVACY_PROJECTED':
            raise TapeError('PRIVACY_PROJECTED_CANNOT_USE_EXACT_CAPTURE')
```

## Transactions and optimistic concurrency

A transaction groups state changes. A revision check refuses stale writers. A context manager alone is not automatically a distributed lock.

SQL analogy: Like UPDATE WHERE revision = expected, then checking whether a row changed.

Real excerpt from [scripts/investigator/shared_state.py](../../scripts/investigator/shared_state.py), `SharedState.put`:

```python
    def put(self, namespace, identity, body, *, revision=None):
        # Prepare immutable bytes before opening a connection or writer lock.
        # CAS only needs the previous revision, not its potentially huge body.
        serialized = encoded(body)
        body_hash = hashlib.sha256(serialized.encode()).hexdigest()
        with self.transaction() as db:
```

## Hashing and content identities

A digest identifies serialized content. Matching a hash checks bytes, not whether a business conclusion is true.

SQL analogy: Like HASHBYTES over a canonical representation.

Real excerpt from [scripts/investigator/estate_graph_contract.py](../../scripts/investigator/estate_graph_contract.py), `digest`:

```python
def digest(value):return hashlib.sha256(canonical(value).encode()).hexdigest()
```

## Context variables and temporary role context

ContextVar carries a value for the current execution context. A token restores the old value after the scope exits.

SQL analogy: Similar to session context, but scoped by Python execution context.

Real excerpt from [scripts/investigator/reasoning_budget.py](../../scripts/investigator/reasoning_budget.py), `ai_step`:

```python
def ai_step(name):
    token=PURPOSE.set(name)
    try:yield
    finally:PURPOSE.reset(token)
```

## AST parsing instead of string matching

A parser turns query text into structured nodes. Code can then inspect actual operations and object references.

SQL analogy: Like a SQL parser/query compiler, not searching for the word DELETE with LIKE.

Real excerpt from [scripts/investigator/query_sql.py](../../scripts/investigator/query_sql.py), `compile_query`:

```python
def compile_query(query, objects, *, max_rows=limits.QUERY_ROWS, allow_views=False,
                  allow_computed=False,allow_set_operations=False,allow_temporal_all=False,allow_convert=False,
                  max_joins=MAX_JOINS,max_selects=MAX_SELECTS,literal_limit=200):
    if not isinstance(query,str) or not 1<=len(query)<=limits.QUERY_TEXT:raise ValueError('SQL text budget exceeded')
    if type(max_rows) is not int or not 1<=max_rows<=limits.QUERY_ROWS:raise ValueError('Invalid row budget')
    for name,value,upper in [('joins',max_joins,32),('selects',max_selects,32),('literal',literal_limit,4000)]:
```

## Library and execution patterns

These are APIs built on the syntax above. Their ordering is a reading order, not an AST count.

### Regular expressions

re.compile builds a reusable pattern. fullmatch requires the whole string to match.

SQL analogy: Like a regular-expression predicate; it does not bind SQL object names.

[scripts/investigator/model_case_presentation.py](../../scripts/investigator/model_case_presentation.py), line 11:

```python

OPAQUE=re.compile(r'(?:[a-f0-9]{64}|native:[a-f0-9]{20}|(?:case-evidence|native-query):[a-f0-9]{64}|query:[a-f0-9]{64}:\d+|[a-zA-Z][a-zA-Z0-9+.-]*://\S+)\Z')
LITERAL_FIELDS={'query','text','executed_text','content','expression','definition','literal_expression','rows','rows_sample','reported_figure','parameters','description'}

```

### Runtime JSON Schema validation

This validates the actual dictionary at runtime. It can raise an error before dispatch.

SQL analogy: Like checking a row against a declared contract before calling a procedure.

[scripts/investigator/ai_investigation.py](../../scripts/investigator/ai_investigation.py), line 188:

```python
        if name not in self.schemas:raise ValueError('UNKNOWN_TOOL')
        self.schemas[name].validate(args)
        known=set(self.state['evidence'])|{q['id'] for q in self.queries.records}
        if name in ('submit_finding','ask_user_choice'):
```

### HTTP requests

An HTTP request crosses a process boundary. Headers, body, endpoint policy and timeout all matter.

SQL analogy: Like calling an external service from an integration procedure.

[scripts/investigator/adapters/reasoning_anthropic.py](../../scripts/investigator/adapters/reasoning_anthropic.py), line 115:

```python
        key=(self.key_reader or secret)(self.reference,gateway_identity=self.identity)
        request=Request(url,data=raw,method=method,headers={'x-api-key':key,
            'anthropic-version':'2023-06-01','Content-Type':'application/json'})
        try:
```

### Threads, locks and futures

A thread pool can run independent callbacks concurrently. A future represents a pending result. Local concurrency does not establish one shared database snapshot.

SQL analogy: Like independent sessions running separate queries concurrently.

[scripts/investigator/ai_investigation.py](../../scripts/investigator/ai_investigation.py), line 255:

```python
            return self.queries.run(args['layer'],args['query'],kind=call['name'][4:],purpose=args['purpose'])
        with ThreadPoolExecutor(max_workers=len(calls))as pool:
            work=[pool.submit(copy_context().run,execute,call)for call in calls]
            for call,future in zip(calls,work):
```

### SQLite/PostgreSQL parameter binding

The storage adapter translates parameter markers for each database driver. Values remain separate from SQL text.

SQL analogy: Like sp_executesql with bound parameters rather than concatenating user values.

[scripts/investigator/shared_state.py](../../scripts/investigator/shared_state.py), line 147:

```python
        # parameter binding, never translation of caller-provided SQL.
        return db.execute(query.replace('?', '%s') if self.backend == 'postgresql' else query, args)

    def sqlmany(self, db, query, rows):
```

### UTC dates and elapsed clocks

This injected clock measures elapsed work. Timestamp values elsewhere label wall-clock observations.

SQL analogy: Like separating an event timestamp from a measured duration.

[scripts/investigator/ai_investigation.py](../../scripts/investigator/ai_investigation.py), line 316:

```python
    def run(self):
        started=self.clock();self._started=started;pins=digest([self.case_id,self.context,self.triage])
        saved=self.checkpoint.load()
        if saved:
```

### Properties

A property exposes a method through attribute access. Read its getter to know whether it computes a value.

SQL analogy: Like a computed column, but evaluated by Python code.

[scripts/investigator/agent_ticket.py](../../scripts/investigator/agent_ticket.py), line 33:

```python
    # form/chat submission. These are aliases, not a second intake contract.
    @property
    def configuration(self): return self.workspace.smart_intake.configuration
    @property
```

### Static and class methods

A classmethod receives the class as cls. A staticmethod has no implicit instance or class parameter.

SQL analogy: Like a constructor/helper routine independent of one working record.

[scripts/investigator/guided_intake.py](../../scripts/investigator/guided_intake.py), line 65:

```python

    @classmethod
    def from_graph(cls, graph):
        # Full intake catalog and ticket path have different sizes. Do not use
```

### Protocols

A Protocol states the methods a compatible object should have. It is an interface description, not a database permission grant.

SQL analogy: Like a documented procedure contract shared by interchangeable implementations.

[scripts/metadata_connectors.py](../../scripts/metadata_connectors.py), line 10:

```python

class MetadataConnector(Protocol):
    capabilities: frozenset[str]
    def discover_assets(self): ...
```

### Recursion

The function calls itself on smaller nested values until it reaches a leaf.

SQL analogy: Like recursively walking a tree, with a terminating leaf case.

[scripts/investigator/grounded_answers.py](../../scripts/investigator/grounded_answers.py), line 14:

```python
    if isinstance(value,dict):
        for child in value.values():yield from leaves(child)
    elif isinstance(value,list):
        for child in value:yield from leaves(child)
```

### Command-line arguments and entry points

argparse turns command-line flags into an options object. A __main__ block controls program entry when the file is executed directly.

SQL analogy: Like explicit parameters supplied to a job or stored procedure.

[scripts/scan_estate_graph.py](../../scripts/scan_estate_graph.py), line 367:

```python
def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', type=Path, required=True)
    parser.add_argument('--apply', action='store_true')
```

### Retry and idempotency

A stable request key plus an input fingerprint prevents changed input from silently reusing an operation.

SQL analogy: Like a unique idempotency key with a payload hash.

[scripts/investigator/guided_cases.py](../../scripts/investigator/guided_cases.py), line 66:

```python
            prior=self.state.get(self.namespace,identity)['body']
            if prior['intake_hash']!=fingerprint:raise
        return self.poll(identity)

```

## Concepts that are not used here as claimed frameworks

The scanned Python source has no `async def` or `await`, and no Pydantic imports. Do not describe this codebase as an async/Pydantic application. The HTTP/client dependencies may use those internally; that is different from this repository using them in its own source. Runtime tool validation here uses JSON Schema. Dataclasses do occur and are illustrated above.

## Reading checklist

Find the function parameters, then its callers. Identify plain case data, installed callbacks and external effects. Follow each return and exception. Ask whether a value is a user claim, a model proposal, a query result or a validated finding. Those four origins must not be confused.
