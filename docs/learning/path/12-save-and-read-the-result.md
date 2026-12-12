# 12 — Save and read the result

**What you will learn**

Follow the accepted answer back to saved case state. Use the final assertions to explain the full path and its limits in your own words.

The investigator's finish method attaches a report, case data and timing. A non-ANSWERED result also gets a handoff describing the stopping point and next checks. A suggested next check is not a query DIA already executed.

## Package the accepted outcome

File: `scripts/investigator/ai_investigation.py`. Exact excerpt starting at line 443; open the file for the surrounding function.

```python
        outcome=deepcopy(self.state['outcome'])
        from .terminal_findings import attach
        outcome=attach(outcome,queries=self.queries.records,context=self.context)
        outcome['case']=self.case_view()
        if outcome['status']!='ANSWERED':
            measured={q['layer'] for q in self.queries.records if q['status']=='SUCCEEDED'}
```

`terminal_findings.attach` in `scripts/investigator/terminal_findings.py` adds the readable investigation report. It uses retained queries and context; it does not invent a new database observation.

## Persist and return the case

File: `scripts/investigator/guided_cases.py`. Exact excerpt starting at line 112; open the file for the surrounding function.

```python
        self.state.put(self.namespace,identity,finished,revision=claim['revision'])
        return deepcopy(finished)
```

The lifecycle layer saves the final outcome under the claimed revision. `poll` reads it later and returns a copy. The final answer is therefore available after engine.run returns.

## Read what the test proves

File: `scripts/test_round23_guided_cases.py`. Exact excerpt starting at line 155; open the file for the surrounding function.

```python
        self.assertIn('Serving',result['outcome']['business'])
        self.assertEqual(result['outcome']['technical']['numbers'],[7]);native_read.assert_called_once()
        self.assertEqual(cases.poll(saved['id'])['outcome']['technical']['queries'][0]['status'],'SUCCEEDED')
```

The earlier assertion also checks ANSWERED. Together these checks establish an answer containing the checked number, one native-reader invocation and a successful saved query record.

They do not establish production permissions, a live model's reasoning, portal behavior, every upstream layer or a real business cause. The graph, model, triage and external readers were controlled fixtures.

## Tell the story

Say this aloud: the form is checked, the case is queued and claimed, the factory installs a bounded path, the model proposes a read, code validates and executes it, the result is saved, the model cites it, code checks the answer, and the case saves the outcome.

The orchestrator is the Python code controlling state and execution across these calls. The model chooses requested actions from offered tools. A gateway, parser, reader permission and budget check each control a different boundary.

## Finish the exercise

Run the page 01 command again. Use breakpoints to show `item`, `claimed`, `calls`, `bound`, `record`, `support` and `outcome` in that order. Expected: one offline test passes again, with no cloud submission.

You have finished the single reading path. `docs/learning/reference/` contains optional lookup material for the full repository map, extra Python examples, DAX, live setup, budget accounting, replay and the project glossary. It is not another required sequence.

## What you know now

You can explain one complete investigation from structured input to saved answer. You also know which stages this offline example replaces or skips, so you can describe its result accurately.

---

[← Previous: Check the answer](11-check-the-answer.md)
