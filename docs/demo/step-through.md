# Follow one DIA investigation in VS Code

Use **DIA: debug replay (no model calls)** for the presentation. It runs the real
investigator code with saved AI replies and saved database results. It costs $0
and cannot open a network socket. It is not a new investigation.

**DIA: debug live ticket** is deliberately blocked, as agreed with the owner.
Selecting it prints the reason and exits before submitting anything. The separate
[local authentication proposal](local-auth-proposal.md) explains the missing
laptop identity setup. No cloud changes are included in this work.

## One-time setup

Open PowerShell in `C:\temp\dia-r26-build`, the demo checkout, and open that folder
in VS Code (File → Open Folder). Do not open just the HTML course file.

The laptop already has `.local\llm-env\Scripts\python.exe`. For a new checkout,
create that environment with Python 3.13 and install the dependencies:

```powershell
py -3.13 -m venv .local/llm-env
.\.local\llm-env\Scripts\python.exe -m pip install -r scripts/requirements-lineage.txt -r scripts/requirements-llm.txt -r scripts/requirements-replay.txt -r scripts/requirements-cloud-worker.txt
```

Install Microsoft's
**Python** and **Python Debugger** VS Code extensions. Select that interpreter
with **Python: Select Interpreter** from Ctrl+Shift+P.

The private saved replay bundle must already be present at
`.local/demo-kit/fixes/engine-replay-inputs/index.json`. It contains saved run
evidence, not sealed test questions/answers. It is not committed or downloaded by
the helper. Do not substitute a sealed test-set directory. On another laptop, ask
the operator to provision authorized saved captures with their hash manifest.

Generate the choices from current config and that saved-run index:

```powershell
Set-Location C:\temp\dia-r26-build
.\.local\llm-env\Scripts\python.exe scripts/dev/step_through.py prepare
```

This regenerates `.vscode/launch.json`; it never contacts Azure or reads a secret.
It reports available estates. Current checkout: Practice is enabled for normal
live admission. HealthNet has `mode: live` but `enabled: false`, so is not offered
for local live selection. Replay has 32 saved runs covering Practice and HealthNet;
historical replay does not enable an estate for new tickets. Estate labels are
matched to configured object bindings, not ticket wording or expected answers.

`az login` is **not needed for replay**. For future approved local live setup,
sign in with `az login`, confirm tenant/subscription with `az account show`, and
follow the approved identity proposal. Signing in alone cannot make the cloud
managed identity available on the laptop.

## Start the demo

1. Open Run and Debug (Ctrl+Shift+D).
2. Choose **DIA: debug replay (no model calls)**, then press F5.
3. Pick a saved run. The picker shows its estate and actual saved ID.
4. In the integrated terminal, read the panel and press Enter to continue.
5. At a breakpoint, use F10 to step over, F11 to enter a function, Shift+F11 to
   return, and F5 to continue. The red square ends this local replay only.

Both configurations use the repository interpreter, repository working folder,
and `justMyCode: true`. The live configuration prompts for estate and ticket text
but remains blocked; it makes no AI or estate call. Examples do not preselect a
report or bypass intake. Generated IDs are picker bindings to saved files, not
constants controlling live admission or engine behaviour.

`DIA_STEP_MODE=1` enables readable panels from the existing console-log hook.
Every other value leaves it off. Panels show role/turn, validation, check results,
evidence references and `file:function`. They omit query text, prompts, responses,
and all result cells. Evidence panels identify what was saved to the case. The
next role is shown when its actual role-start event occurs, never guessed.
Replay durations measure replay work, not the original AI latency.

## What replay does and does not run

| Stage | Replay behaviour |
| --- | --- |
| User sign-in, budget admission, intake, screenshot, report selection and ask-back | Not rerun. The existing replay adapter starts from a captured admitted case. No new target choice is made. |
| Initial lineage load and triage | Restored from the captured context; no Fabric/SQL reads. Definition/lineage tools return their recorded results. |
| Investigator turns | Real `Investigator.run` executes; successive model replies come from the capture. |
| SQL/DAX validation and evidence | Real query validation executes. Matching recorded query attempts supply results, including recorded errors; no SQL/DAX executes against an estate. |
| Draft checks, evaluator, repair and delivery | Real deterministic checks execute. Evaluator/repair model replies are saved replies, not new judgements. Only branches represented in the chosen capture can complete. |
| Persistence | In-memory replay checkpoint. A small local replay receipt is written; no cloud state or estate is changed. |

The existing adapter can report `REPLAY_INCOMPLETE` or `REPLAY_FAILURE` if code
requests evidence absent from the capture. It does not invent it or fall back to
live calls. A saved run is not guaranteed to cover every branch. The adapter's
existing bounded malformed-evaluator-response retry is reported separately in
the receipt; it must not be described as a fresh evaluator decision.

## Breakpoints and what to show

Paths below are relative to the repo. Click in the gutter inside the named
function. Items marked “inspect only” are intentionally skipped by this replay.
Do not expand credential objects, full prompts, full model replies, or large
result arrays while presenting.

| # | File:function | Variables and story |
| --- | --- | --- |
| 1 | `scripts/investigator/guided_text_resolver.py:Resolver.resolve` | Inspect only: `text`, returned intake. Intake turns a question into a target candidate; it is restored in replay. |
| 2 | `scripts/investigator/guided_investigator_installation.py:Factory.__call__` | Inspect only: `case`, `path`, `context`. The factory supplies admitted lineage and native routes. In replay inspect `context` in `demo_saved_replay.replay` instead. |
| 3 | `scripts/investigator/ai_investigation.py:Investigator.run` | `self.state['model_calls']`, `self.state['turn']`, `self.context`. Start of each investigation turn. |
| 4 | `scripts/demo_saved_replay.py:replay.complete` | `position`, `offered`. A saved AI response is consumed. The live counterpart is `scripts/investigator/adapters/provider_runtime.py:UnifiedClient.complete`; it is not invoked offline. |
| 5 | `scripts/investigator/investigative_queries.py:validate` | `text`, `layer['dialect']`, `rows`. Code decides whether the proposed read is allowed; this still runs offline. |
| 6 | `scripts/investigator/query_sql.py:compile_query` | `query`, `objects`, `max_rows`. SQL parser, allowed objects and row cap. For rejection, enable a caught ValueError breakpoint on a capture that actually has a refusal. |
| 7 | `scripts/investigator/query_dax.py:compile_query` | `query`, `assets`, `max_rows`. Same boundary for DAX; only reached if this run asked for DAX. |
| 8 | `scripts/investigator/investigative_queries.py:Queries._run` | `layer_id`, `kind`, `self.records`. Execution boundary and saved query record. In replay `demo_saved_replay.replay.execute` returns recorded rows. |
| 9 | `scripts/investigator/ai_investigation.py:Investigator.evidence` | `value`, `self.state['evidence']` keys only. The result is saved with a citation ID; avoid expanding all rows. |
| 10 | `scripts/investigator/ai_investigation.py:Investigator._dispatch` | `name`, `args` keys. Draft submission runs schema, target, evidence and conclusion checks. |
| 11 | `scripts/investigator/delivery_evaluator.py:evaluate` | `packet` keys, `result`, `hard`, `soft`. The separate evaluator reviews the draft; replay supplies its saved review. |
| 12 | `scripts/investigator/ai_investigation.py:Investigator.record_delivery_rejection` and `Investigator.finish` | `reason`, `draft`, `self.state`. Rejection feedback returns to the investigator; finish exposes the checked outcome. These are two stops in one delivery chapter. |

## Ten-minute talk track

- **0–1 min:** “The portal, Teams and ServiceNow submit questions. Today we are
  replaying a saved question locally, without paying for another AI answer.”
- **1–2 min:** Show captured intake and lineage. “These tell the investigator
  which visual and which read-only routes it is allowed to inspect.”
- **2–4 min:** Stop at the investigator loop and saved-response boundary.
  “AI chooses a tool. Python orchestrates the turn and validates the request.
  In live mode the provider adapter calls the model; today this reply is saved.”
- **4–6 min:** Step through SQL/DAX validation and the saved execution boundary.
  “A proposed query is not permission to execute anything. Code checks the
  language, objects and row cap. Evidence gets a citation ID.”
- **6–8 min:** Show draft checks and the saved evaluator review. “The answer must
  cite what was checked. If a check fails, its reason goes back to the next turn.”
- **8–9 min:** Show delivery and any actual repair in this capture. “The final
  answer is the outcome of this checked process, not a preset expected total.”
- **9–10 min:** Show the replay receipt and limitations. “We reran the code with
  saved external responses. This proves the local path works; it does not prove
  today's database contents or make a new AI judgement.”

## Headless proof

The same replay entry can run without VS Code:

```powershell
$env:DIA_STEP_MODE = '0'
$choices = Get-Content .vscode/launch.json -Raw | ConvertFrom-Json
$savedRun = ($choices.inputs | Where-Object id -eq runId).options[0].value
.\.local\llm-env\Scripts\python.exe scripts/dev/step_through.py replay --run-id $savedRun
```

Qualification: saved run `0473659fd52241879b4402364d541eca`, Practice,
`REPLAY_FINISHED`; original and replay status both `ANSWERED`. Eight saved model
responses and eight saved native read results were consumed. Turn, query,
evidence, check, repair and delivery events were observed. No missing boundaries,
no reused malformed evaluator response, zero model calls and zero estate reads.
Full local receipt: `.local/step-through/replay-result.json`.
