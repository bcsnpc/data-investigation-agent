# 10 — Return evidence to the model

**What you will learn**

Follow the tool result into the conversation and next model turn. See how a second proposal uses retained evidence to draft an answer.

The loop wraps a tool result with the ID of the tool request it answers. The ID links the request and response; it is not the quantity being investigated.

## Save the tool result

File: `scripts/investigator/ai_investigation.py`. Exact excerpt starting at line 421; open the file for the surrounding function.

```python
                    results.append({'type':'tool_result','tool_use_id':call['id'],
                                    'content':canonical(result),'is_error':is_error})
                    self.save()
                    if self.state['outcome']:break
                self.state['messages'].append({'role':'user','content':deepcopy(results)})
                self.state['turn']=None;self.save()
                if self.state['outcome']:break
```

The loop adds the result to messages and clears the active turn. `break` exits a loop; here a completed outcome stops further turns. A checkpoint saves messages, evidence, active layers and query history so the next step has the current case.

The next iteration can request another read, fetch a definition, ask a grounded question or submit a finding. The next action depends on the model response and the remaining limits. This test supplies the next response deterministically.

## Build the draft from the saved query

File: `scripts/test_round23_guided_cases.py`. Exact excerpt starting at line 142; open the file for the surrounding function.

```python
            q=next(event['query'] for _,event in events if event['event']=='QUERY_RESULT')
            return tool('submit_finding',{'verdict':'observed value','cause':'The native quantity is 7.',
                'numbers':[7],'checked':['gold'],'evidence_ids':[q['id']]})
```

`next` takes the first matching item from a generator expression. A generator produces items as needed rather than building a complete list first. `_` is an ordinary name used by convention for a value the code ignores; here the pair's case identifier is not needed.

The draft says the native quantity is 7, identifies the checked layer and cites `q['id']`. It does not cite the model's own response as proof. Its `numbers` list and cause are still proposals until checked.

## What would happen after a rejection

If argument or answer checks reject a proposal, the loop can return the rejection reason as an error tool_result. A later model turn can correct it within existing limits. Budget, gateway and unknown-completion stops are handled separately; the loop does not have an unlimited retry allowance.

This successful fixture does not take a repair path. It uses two model calls and two tool actions: run_sql and submit_finding. Do not infer that every ticket has that count.

## Try it

Pause at the second call to the test's nested `complete` function. Inspect the QUERY_RESULT event used to select q, then inspect the submit_finding arguments. The citation should point to the retained successful query, and the proposed number should be 7.

## What you know now

You understand the feedback loop from executed tool to model to next action. You can distinguish an evidence-backed draft from an accepted final answer.

---

[← Previous: Read and save evidence](09-read-and-save-evidence.md)

[Next: Check the answer →](11-check-the-answer.md)
