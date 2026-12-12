# 03 — Check intake and queue the case

**What you will learn**

Follow the form through target checks and case creation. Learn how input validation differs from investigating the number.

The test calls `Cases.submit`. Its input is a dictionary with `request_key` and `intake`. Its output is a saved case, normally in QUEUED state.

## Check the request shape

`if` runs a branch only when its condition is true. `isinstance` checks the kind of an object. `raise` stops the normal path with an exception, which is an error another function may handle.

File: `scripts/investigator/guided_cases.py`. Exact excerpt starting at line 24; open the file for the surrounding function.

```python
        if (not isinstance(body,dict) or not {'request_key','intake'}<=set(body)<={'request_key','intake','source'}
                or not isinstance(body['request_key'],str) or not body['request_key']):
            raise ValueError('GUIDED_REQUEST_KEY_AND_INTAKE_REQUIRED')
        catalog=Catalog.from_graph(self.graph)
        admission_error=None
        origin=body.get('source')
```

A set contains unique members. Here `set(body)` collects dictionary keys, and `<=` checks that required keys are present. The second comparison refuses unexpected keys. This is like checking required columns before accepting an input row.

## Check the target

The catalog contains known reports, pages and visuals. `Catalog.from_graph` creates that view from the installed graph. The form path calls `admit_or_question`; it verifies the selected fields against that catalog.

File: `scripts/investigator/guided_cases.py`. Exact excerpt starting at line 41; open the file for the surrounding function.

```python
            resolved=admit_or_question(body['intake'],catalog)
            if resolved.get('status') == 'NEEDS_INPUT':
                admission_error=resolved.get('reason',resolved['code'])
        identity='guided:'+digest([self.estate,body['request_key']]);fingerprint=digest([body['intake'],origin])
```

This walkthrough supplies a valid report/page/visual, so it continues. If a target is unknown, code saves a question instead of running an investigator. A question is a result state, not a failed SQL query.

Free-text tickets take an extra path through `guided_text_resolver.py`. That code proposes and checks structured fields before this form admission. The current test already has those fields, so it skips free-text extraction and screenshots.

## Save a queued case

File: `scripts/investigator/guided_cases.py`. Exact excerpt starting at line 50; open the file for the surrounding function.

```python
        value={'id':identity,'estate':self.estate,'intake_hash':fingerprint,
               'intake':resolved['prefilled'] if admission_error else resolved,
               'source':deepcopy(origin) if origin else {'kind':'FORM'},
               'status':'QUEUED','outcome':None,'created_at':datetime.now(timezone.utc).isoformat()}
```

`None` means no value has been supplied. It is not zero. `deepcopy` makes a separate nested copy so later changes to caller input cannot silently change the saved case.

The case ID uses the estate and request key. A fingerprint is a hash of the input. Repeating the same key and input returns the existing case; changing the input under that key is refused. In SQL terms, this combines a unique operation key with a payload hash.

## Try it

Pause just after `cases.submit` in the test. Inspect `saved['status']`: it should be QUEUED. No model or database read has executed yet.

## What you know now

You know why the target must be checked before a model plans queries. You can distinguish the user-reported value from a queued case and from a measured result.

---

[← Previous: Read the test ticket](02-read-the-test-ticket.md)

[Next: Claim the case once →](04-claim-the-case.md)
