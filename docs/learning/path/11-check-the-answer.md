# 11 — Check the answer

**What you will learn**

Follow submit_finding through the default answer validator. Understand what citation and number checks establish, and what they do not establish.

The dispatcher checks cited IDs against retained evidence. It then calls the installed answer validator. In this main version the default is `grounded_answers.finding`, not a separate AI evaluator call.

## Require a checked business answer

File: `scripts/investigator/ai_investigation.py`. Exact excerpt starting at line 193; open the file for the surrounding function.

```python
                answer=self.validate_finding(deepcopy(args),self.case_view())
                if not isinstance(answer,dict) or not answer.get('business'):
                    raise ValueError('VALIDATOR_MUST_RETURN_BUSINESS_ANSWER')
                self.state['outcome']={'status':'ANSWERED',**answer}
                return answer
```

The validator receives the proposed finding and a case view. It must return a dictionary with business text. Only then does the state become ANSWERED.

## Resolve citations to support

`cited` in `scripts/investigator/grounded_answers.py` resolves IDs to retained native support. It rejects model output being offered as proof of itself.

File: `scripts/investigator/grounded_answers.py`. Exact excerpt starting at line 45; open the file for the surrounding function.

```python
        if record.get('kind')=='MODEL_RESPONSE' or record.get('rejected_tool'):
            raise ValueError('MODEL_OUTPUT_IS_NOT_NATIVE_SUPPORT')
```

## Check literal numbers

File: `scripts/investigator/grounded_answers.py`. Exact excerpt starting at line 148; open the file for the surrounding function.

```python
    actual={number(v) for record in support for v in leaves(record)}
    reported=case['intake'].get('reported_figure')
    if reported:
        actual.add(number(None if reported['state']=='EMPTY' else reported['value']))
    for value in args['numbers']:
        if isinstance(value,(dict,list)) or number(value) not in actual:
            raise ValueError('NUMBER_NOT_IN_CITED_RESULTS_OR_REPORTED_INPUT:'+str(value))
    path=case['context'].get('path',{})
```

A set comprehension collects normalized values. `leaves` walks nested dictionaries and lists; it calls itself until it reaches a simple value. That is recursion. `number` uses Decimal for exact decimal comparisons, avoiding ordinary binary float surprises.

The code keeps reported input separate in the technical output. A user-reported number can be repeated as a reported number; it is not automatically a native observation. The current fixture's 7 is also in the successful native result.

Some conclusions require more support. For example, a source-consistency claim needs the relevant comparisons, and As designed requires retained definition support. This fixture submits an observed value; it is not a full source-to-report causal proof.

The validator explicitly limits its scope to citations and literal values. It cannot prove the meaning of arbitrary model-written SQL or all causal prose. Independent grading is a separate activity.

## Try it

Pause in finding and inspect `support`, `args['numbers']` and `reported`. Follow the actual return path in this fixture. It should produce business text mentioning Serving and technical numbers `[7]` without an extra model call.

## What you know now

You know why a draft is checked before it becomes an answer. You can explain the limits of a passing code validator without claiming that it proves every business conclusion.

---

[← Previous: Return evidence to the model](10-return-to-the-model.md)

[Next: Save and read the result →](12-save-and-read-the-result.md)
