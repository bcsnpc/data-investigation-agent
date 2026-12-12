# Reading the code map

This table is optional. “Open” means inspect a file if you are curious, not perform a setup step. The earlier chapters explain the behavior without requiring code reading.

The deployed saved-run sources are separate from the public main checkout used for these documents. The older trace records source commit `243dbe4f`; the new run trace records source commit `9ba7b8ed`. The portal also reports that latter prefix as its configured image tag. Image tags and source commits are distinct observations: a tag alone is not proof of every function inside the running image. The trace's retained code excerpts are the stronger per-run source references.

Portal, logging and evaluator composition may be present on the deployment branch rather than main. Do not use a missing file in main to conclude the recorded portal never called it. Likewise, a newer main implementation is not proof that an older saved run used that version.

| If you want to understand | File | Function or class |
| --- | --- | --- |
| Sign-in and channel access | scripts/investigator/demo_cloud_auth.py | cloud_facade |
| Identity and access list | scripts/investigator/adapters/demo_cloud_identity.py | EntraIdentity.resolve |
| Estate and report routing | scripts/investigator/demo_report_routing.py | resolve |
| Admission without wording rules | scripts/investigator/admission_policy.py | normal |
| Budget observations | scripts/investigator/demo_cloud_budget.py | Budget.admit |
| Submit the case and ask for report choice | scripts/investigator/demo_service.py | DemoService and presentation service methods |
| Launch or reconcile the worker attempt | scripts/investigator/demo_cloud_runs.py | CloudHarnessRunner |
| Load the worker ticket and call intake | scripts/cloud_guided_investigator.py | _run |
| Interpret free text using the catalog | scripts/investigator/guided_text_resolver.py | Resolver.resolve |
| Check structured input and target relationships | scripts/investigator/guided_intake.py | admit |
| Queue, claim and save a case | scripts/investigator/guided_cases.py | Cases.submit / Cases.run |
| Load the path and install readers | scripts/investigator/guided_investigator_installation.py | Factory.__call__ |
| Follow recorded dependencies | scripts/investigator/estate_graph_api.py | GraphAPI.path_to_source |
| Begin each investigator turn | scripts/investigator/ai_investigation.py | Investigator.run |
| Call the external model | scripts/investigator/adapters/reasoning_anthropic.py | Client.complete |
| Validate and dispatch a tool | scripts/investigator/ai_investigation.py | Investigator._dispatch |
| Check SQL / DAX | scripts/investigator/query_sql.py; scripts/investigator/query_dax.py | compile_query |
| Execute and retain a read | scripts/investigator/investigative_queries.py | Queries._run |
| Check references and numeric support | scripts/investigator/grounded_answers.py | cited / finding |
| Review and repair delivery | scripts/investigator/delivery_evaluator.py; scripts/investigator/ai_investigation.py | evaluate / Investigator.record_delivery_rejection |
| Record readable step metadata | scripts/investigator/worker_console.py | ConsoleSteps.emit |
| Build the visible answer | scripts/investigator/demo_projection.py; scripts/investigator/demo_service.py | presentation / present |

The important boundary is `Investigator._dispatch`: a proposed action becomes checked work there. The other important boundary is delivery: a proposed finding is still a draft until the installed checks have handled it. The exact live sequence and evidence references are in chapter 02; the repaired saved sequence is in chapter 03.

## Verification notes

This book uses retained run records, step events and the Run trace, plus source inspection. It does not infer hidden model reasoning, simultaneous snapshots or unrecorded browser filter state. Query durations describe individual attempts; summed query time and end-to-end elapsed time have different meanings.

The author checks public-content filtering, source excerpts, image layout and links before committing. All ten chapters and four SVG files passed the public-content scan. The scan found no account addresses, infrastructure identities, connection details or actual Azure resource names. The only matches for the generic word key describe the key vault by role. Raw captures and private verification files remain outside this public guide. Any further missing observations from the new run are listed in chapter 02 rather than filled in from the older result.

---

[← Previous: Python you will meet](08-python-you-will-meet.md)
