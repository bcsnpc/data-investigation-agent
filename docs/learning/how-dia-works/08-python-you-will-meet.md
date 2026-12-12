# Python you will meet

You do not need to write Python to follow the investigation. These are the few ideas needed to recognize the files mentioned in the earlier chapters. SQL and DAX are the proposed reads; Python is the control code around those reads. JSON is a text format for named fields and lists, used to carry requests and saved records.

## Function

A function is a named piece of behavior. This one converts a value to stable JSON text so other code can store or compare it.

File: `scripts/investigator/shared_state.py`. Three consecutive source lines; an excerpt, not a program to run.

```python
def encoded(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(',', ':'), allow_nan=False)

```


## Argument

The value inside the parentheses is supplied by the caller. Here `body` is the submitted structured request; the next lines check its required fields.

File: `scripts/investigator/guided_cases.py`. Three consecutive source lines; an excerpt, not a program to run.

```python
    def submit(self,body):
        if (not isinstance(body,dict) or not {'request_key','intake'}<=set(body)<={'request_key','intake','source'}
                or not isinstance(body['request_key'],str) or not body['request_key']):
```


## Return value

`return` gives a result to the caller. The caller receives JSON text here; the function does not print it for a user.

File: `scripts/investigator/shared_state.py`. Three consecutive source lines; an excerpt, not a program to run.

```python
def encoded(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(',', ':'), allow_nan=False)

```


## Dictionary

A dictionary holds named fields. This fragment builds the saved case with its identity, estate, input and status, rather like a JSON record.

File: `scripts/investigator/guided_cases.py`. Three consecutive source lines; an excerpt, not a program to run.

```python
        value={'id':identity,'estate':self.estate,'intake_hash':fingerprint,
               'intake':resolved['prefilled'] if admission_error else resolved,
               'source':deepcopy(origin) if origin else {'kind':'FORM'},
```


## List

A list holds items in order. This excerpt starts an empty result list and inspects the references supplied by the draft; later code adds the selected support to the list.

File: `scripts/investigator/grounded_answers.py`. Three consecutive source lines; an excerpt, not a program to run.

```python
    found=[]
    def native_query(record):
        if record['status']=='SUCCEEDED':
```


## Class

A class groups behavior and state. `Cases` supplies the methods for submitting, polling and running a case; an instance uses one installed state store.

File: `scripts/investigator/guided_cases.py`. Three consecutive source lines; an excerpt, not a program to run.

```python
class Cases:
    namespace='guided_investigation_cases_v1'

```


## None

`None` means there is no value. This code gives the absence of a measured number its own BLANK category instead of treating it as zero.

File: `scripts/investigator/grounded_answers.py`. Three consecutive source lines; an excerpt, not a program to run.

```python
def number(value):
    if value is None:return ('BLANK',None)
    if isinstance(value,bool):return ('OTHER',value)
```


## Exception

An exception reports a failure to the caller. StateConflict is a specific kind of ValueError used when a saved-state update conflicts.

File: `scripts/investigator/shared_state.py`. Three consecutive source lines; an excerpt, not a program to run.

```python
class StateConflict(ValueError):
    pass

```


## Import

An import makes definitions from another module available. These lines bring in copying, time handling and the digest function used to identify saved data.

File: `scripts/investigator/guided_cases.py`. Three consecutive source lines; an excerpt, not a program to run.

```python
from copy import deepcopy
from datetime import datetime,timezone
from .estate_graph_contract import digest
```


## Test

A test checks behavior using explicit expectations. These lines check a saved successful query and the native-reader call count; they do not query the practice estate.

File: `scripts/test_round23_guided_cases.py`. Three consecutive source lines; an excerpt, not a program to run.

```python
        self.assertIn('Serving',result['outcome']['business'])
        self.assertEqual(result['outcome']['technical']['numbers'],[7]);native_read.assert_called_once()
        self.assertEqual(cases.poll(saved['id'])['outcome']['technical']['queries'][0]['status'],'SUCCEEDED')
```


A dot such as `cases.submit` means “the submit method on this case-handling object.” Square brackets select an item or named field. An `if` chooses a branch; a `for` repeats work. Those small pieces build the larger flow already described in plain words.

---

[← Previous: Glossary](07-glossary.md)

[Next: Reading the code map →](09-reading-the-code-map.md)
