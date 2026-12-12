# 06 — Follow the first model turn

**What you will learn**

Watch the investigator ask the model for its next action. Separate the model-facing conversation from code that can execute a query.

`Investigator.run` owns the loop. A `while` loop repeats while its condition holds. Counters and a deadline bound this loop; it does not continue indefinitely.

## Save the request state first

File: `scripts/investigator/ai_investigation.py`. Exact excerpt starting at line 357; open the file for the surrounding function.

```python
                    self.state['messages'].append({'role':'user','content':canonical({'current_state':recitation})})
                    self.state['pending']={'kind':'MODEL','step':self.state['model_calls']+1};self.save()
                    model_started=self.clock()
                    try:response=self.presentation.complete(self.model,system=self.stable,messages=self.state['messages'],tools=self.tools)
                    finally:self.model_seconds+=max(0,self.clock()-model_started)
                    self.state['model_calls']+=1;self.state['pending']=None
                    self.evidence({'kind':'MODEL_RESPONSE','response':response})
                    content=response.get('content',[])
                    if not isinstance(content,list):content=[]
                    calls=[b for b in content if isinstance(b,dict) and b.get('type')=='tool_use']
                    if not calls or any(not isinstance(b.get('id'),str) or not b.get('id') for b in calls):
```

`append` adds an item to a list. Messages are ordered conversation records. `canonical` turns a nested value into stable JSON text; JSON is a data format, not executable Python.

`pending` records that a model request is about to happen. A checkpoint saves the current state. If a previous external request has unknown completion, resumption handles that uncertainty rather than silently repeating it.

The `finally` block records elapsed time whether the model call returns or raises an error. The injected clock measures duration; it is different from a UTC event timestamp.

## Prepare a model-facing representation

`Presentation.complete` in `scripts/investigator/model_case_presentation.py` shortens opaque identifiers and restores them afterward. An alias is another address for the same object. Literal SQL, definitions and values stay literal.

File: `scripts/investigator/model_case_presentation.py`. Exact excerpt starting at line 111; open the file for the surrounding function.

```python
        response=model.complete(system=wire_system,messages=wire_messages,tools=self.project(tools))
        restored=deepcopy(response)
        for block in restored.get('content',[]):
            if block.get('type')=='tool_use':block['input']=self.restore(block.get('input'))
        return restored
```

The model receives instructions, messages and tool descriptions. In a live installation a provider adapter implements complete. In this test a Mock invokes the following callback instead:

File: `scripts/test_round23_guided_cases.py`. Exact excerpt starting at line 141; open the file for the surrounding function.

```python
            if step[0]==1:return tool('run_sql',{'layer':'gold','query':'SELECT SUM(quantity) AS quantity FROM dbo.Items','purpose':'recreate'})
```

This response asks for a tool action. It has not executed SQL. The next page follows the code that accepts or rejects that request.

## Try it

Pause at the response in Investigator.run. Inspect `calls`: its first entry should request run_sql on gold with purpose recreate. Inspect the offered tool schemas separately from the returned tool arguments; one describes allowed input, the other proposes actual input.

## What you know now

You can identify one model turn and its requested action. You know that the model response is a proposal and that Python still controls execution.

---

[← Previous: Build the investigator](05-build-the-investigator.md)

[Next: Dispatch the tool →](07-dispatch-the-tool.md)
