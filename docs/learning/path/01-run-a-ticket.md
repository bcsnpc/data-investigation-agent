New to DIA and don't want to run anything? Start with [How DIA works](../how-dia-works/00-start-here.md).

# 01 — Run a ticket

**What you will learn**

Run one existing investigation test on your laptop. Learn what its successful result proves before reading the code.

You know SQL and basic Python. Follow these pages in filename order. You do not need to open another document to understand the next step.

This book follows source on `main` at `1032cb9ab88057f67f9505515680dfc611a89be0`. That commit adds documentation to the same application source described by the earlier guide. It is not a live Azure deployment inventory.

## Set up once

Use Python 3.13. Open PowerShell in the repository root, which contains `scripts`, `docs` and `.github`. For the original checkout this is `D:\data_investigation_agent`; for this documentation worktree it is `D:\dia-linear-learning`.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r scripts/requirements-lineage.txt -r scripts/requirements-llm.txt
$env:PYTHONPATH = (Join-Path (Get-Location) 'scripts')
```

A virtual environment is a separate set of Python packages for this repository. `-m` asks Python to run an installed module. `PYTHONPATH` tells Python where to find this repository's modules; setting it does not modify application code.

## Run the test

```powershell
.\.venv\Scripts\python.exe -m unittest -v test_round23_guided_cases.Tests.test_form_to_model_authored_native_query_to_grounded_answer_end_to_end
```

`unittest` runs a named test method. The dotted name is module, class, then method. Here the module is the file `scripts/test_round23_guided_cases.py` and the class is `Tests`.

Expected result: one test reports `ok`, followed by `OK`. The original guide verified this command's test against the pinned source; this restructure rechecks it too.

## What happens

The test submits a form reporting quantity 7. A prepared model response requests a SUM query. A prepared database response returns 7. A second model response submits a finding that cites the saved query. Real code validates and saves the answer.

The test uses real intake, state, factory, tool-loop, SQL compiler and answer-check code. It substitutes the model, graph and database readers. This is an offline fixture test: controlled inputs replace external services. It is not a live ticket and is not an exact replay of a sealed capture. It needs no Azure login, API key or AI spend.

## Try it

Run the command twice. Both runs should pass. Each run uses disposable state; it does not create a second cloud investigation. If Python cannot import a module, check the environment installation and `PYTHONPATH` before changing code.

## What you know now

You can run the example without calling the cloud. You know which parts are real code and which parts are controlled test responses.

---

[Next: Read the test ticket →](02-read-the-test-ticket.md)
