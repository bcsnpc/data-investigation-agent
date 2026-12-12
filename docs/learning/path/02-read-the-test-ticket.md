# 02 — Read the test ticket

**What you will learn**

Read the input and setup for the same test you just ran. Understand dictionaries, functions, classes and test replacements as they first appear.

## The input is a structured form

A dictionary is a record with named keys. A function is reusable code declared with `def`; calling it returns a value. Here `request()` returns the form. Think of its dictionary as one row with nested JSON fields.

File: `scripts/test_round23_intake_queries.py`. Exact excerpt starting at line 22; open the file for the surrounding function.

```python
def request():
    return {'version':VERSION,'report':'report','page':'page','visual':'card',
            'issue_type':'NUMBER_LOOKS_WRONG','compared_with':{'kind':'NOTHING'},
            'reported_figure':{'state':'NUMBER','value':'950','precision':'EXACT'}}

```

The fields identify a report, page and visual in a tiny fixture catalog. `reported_figure` describes what the user says they saw. It is not yet a measured database value. The fixture default is 950; the walkthrough changes it to 7.

## The test installs safe replacements

A class groups values and functions. An instance is one object made from a class. A method is a function attached to that object; `self` means the current instance.

`Mock` is a test object that records calls and supplies prepared results. It does not contact a service. A list, written with square brackets, holds ordered items; here it holds one result row.

File: `scripts/test_round23_guided_cases.py`. Exact excerpt starting at line 132; open the file for the surrounding function.

```python
        events=[];native_read=Mock(return_value={'rows':[{'quantity':7}],'read_only_verified':True})
        path=graph();path['nodes'].append({'id':'table-node','kind':'TABLE','label':'Items'})
        self.graph.allowed={n['id'] for n in path['nodes']};self.graph.path_to_source.return_value=path
        route={'kind':'SOURCE_SQL','config':{},'objects':sql_objects(),'asset_ids':['table'],
               'path_nodes':['table-node'],'label':'Serving','dialect':'T-SQL'}
        native=NativeQueries({'gold':route},source=native_read,fabric=Mock(),dax=Mock(),offline=True)
        model=Mock();step=[0]
```

`gold` is a route identifier. `Serving` is its label. `SOURCE_SQL` is the installed reader kind. Those fields have different jobs; this test is not connecting to a real Gold database.

## The form enters the engine

File: `scripts/test_round23_guided_cases.py`. Exact excerpt starting at line 152; open the file for the surrounding function.

```python
        saved=cases.submit({'request_key':'end-to-end','intake':item})
        result=cases.run(saved['id'])
        self.assertEqual(result['status'],'ANSWERED')
        self.assertIn('Serving',result['outcome']['business'])
        self.assertEqual(result['outcome']['technical']['numbers'],[7]);native_read.assert_called_once()
        self.assertEqual(cases.poll(saved['id'])['outcome']['technical']['queries'][0]['status'],'SUCCEEDED')
```

The preceding line in the test sets `item['reported_figure']['value']='7'`. An assignment changes a value. The square-bracket expressions select dictionary fields, including nested fields.

`self.assertEqual` checks an expected value and fails the test if it differs. The final assertions require an ANSWERED case, business text containing Serving, technical numbers `[7]`, one native reader call and a SUCCEEDED query record.

## Try it

Find the line that changes the reported figure in your editor. Set a breakpoint there and run the test with the Python debugger. Inspect `item` before and after that line; only the reported figure changes. Do not edit the application or replace the Mock with a live provider.

## What you know now

You can identify the form, query route and controlled database result. You can read the test assertions as specific checks rather than a promise that the whole cloud system works.

---

[← Previous: Run a ticket](01-run-a-ticket.md)

[Next: Check intake and queue the case →](03-check-intake-and-queue.md)
