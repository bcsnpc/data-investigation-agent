# Glossary

**Admission.** The code decision that a caller, estate and available budget permit a run to start.

**Aggregate.** A result such as SUM or COUNT that summarizes many input rows.

**API.** A structured way for one program to request an action from another.

**Argument.** A value supplied when calling a function.

**As designed.** A conclusion that the measured behavior follows the checked calculation or rule; it does not decide whether the business likes that rule.

**Azure Container App.** A hosted application that runs packaged code in Azure.

**Blob storage.** Storage for named files such as private run captures.

**Blocking check.** A failed check whose installed policy prevents that draft from being delivered.

**Bounded.** Limited in returned rows, time, tool use or another explicitly checked dimension.

**Bronze, Silver and Gold.** Practice data layers: retained input, prepared data and reporting output. Their names alone do not prove how data moved between them.

**Budget observation.** A saved reading of spending used to decide whether more work may start.

**Callback.** A function another part of code calls at an agreed point, such as when evidence is saved.

**Capture.** The retained record of a run, including selected events and private investigation material.

**Case / case file.** The saved question, chosen scope, observations, progress and outcome for an investigation.

**Channel.** The place a user starts and receives an investigation: portal, Teams, ServiceNow or API.

**Class.** A Python definition that groups state and behavior into objects.

**Compiler.** Code that checks a query and produces the bounded form and bindings that a reader may execute.

**Connection.** The installed route used to reach a data service; the model does not choose its credentials.

**Container Apps job.** An Azure workload started as an execution rather than a continuously serving web request.

**DAX.** The calculation and query language used by Power BI semantic models.

**Deviation.** A finding that checked observations differ, with the explanation limited to what the evidence establishes.

**Dictionary.** A Python collection of named fields, similar to a JSON object.

**Direct Lake.** A semantic-model storage mode that reads lake data; an actual model definition is needed to establish that a particular model uses it.

**Draft.** The model's proposed answer before the delivery checks finish.

**Engine.** The Python control flow that holds the case and runs the tool loop and checks.

**Estate.** The configured set of data, models and reports that an investigation may inspect.

**Evaluator.** A separate model call that reviews a draft and its cited evidence.

**Evidence.** A saved observation or definition that can support a specific claim.

**Evidence identity.** The stable reference used to fetch and cite one saved observation.

**Exception.** Python's way to signal a failure to the caller.

**Execution.** One started worker-job attempt; it is not necessarily the same identifier as the user case.

**Fixture.** Controlled inputs and prepared responses used by an automated test.

**Function.** A named piece of Python behavior that receives arguments and can return a value.

**Gateway.** Installed code that controls permitted outbound reads and service requests.

**Grounded.** Supported by cited observations rather than only by the model's statement.

**Handoff.** Saved facts and next steps passed between roles or to a human owner.

**HTTP.** The request-and-response protocol used by web applications; a status such as 200 or 202 describes the response.

**HTTPS.** An encrypted web connection between applications.

**Identity.** The authenticated caller used by an application or person.

**Import.** A Python statement that makes code from another module available.

**Intake.** Interpreting the question and checking its report target and issue details.

**Issue type.** The category of problem, such as a number that looks wrong.

**Join.** A SQL or data-processing operation that combines matching rows; multiple matches can repeat a movement.

**JSON.** A text format for named fields, lists and simple values, used to carry requests and stored observations.

**Key Vault.** The Azure service holding runtime credential material for approved code to retrieve.

**Layer.** A named part of the data path, such as Source, Bronze, Silver, Gold or the semantic model.

**Lineage.** A recorded map of which object depends on which other object.

**List.** An ordered Python collection of items.

**Literal.** A value written directly in a query or answer, rather than a value calculated by an expression.

**Log workspace.** The Azure service retaining structured console events for later inspection.

**Measure.** A named DAX calculation evaluated in the report's current filters.

**Metadata.** Information describing data or objects, such as a column name or a visual title.

**Mock.** A test replacement that records calls and returns prepared values instead of using an external service.

**Model.** Here either the remote AI model or the Power BI semantic model; the surrounding words distinguish them.

**Module.** A Python file whose definitions can be imported.

**None.** Python's value for no value; it is not zero or an empty text string.

**Notebook.** A saved data-processing document whose code can build a layer; DIA reads relevant definitions rather than editing them here.

**Orchestrator.** The code controlling order, saved state, tool dispatch and stopping rules.

**Parameter.** A named input in a function definition or a bound query value, depending on context.

**Parse / syntax tree.** Parsing turns query text into a structured tree so code can inspect what it would do.

**Partition.** A semantic-model definition describing how a table obtains data.

**Path.** The dependencies relevant to the selected report target, not every object in the estate.

**Payload.** The structured content carried in a request or response.

**Prompt.** The instructions and context sent to an AI model.

**Query gate.** The checks and dispatch code between a proposed query and its installed reader.

**Read-only.** Permitted to inspect data without changing estate data.

**Reader.** The installed code that performs a permitted query against a data service.

**Repair.** A correction to a rejected draft using the recorded failure reasons and retained evidence.

**Replay.** An explicitly selected saved run or recorded test path; it is not a new live investigation.

**Return value.** The result a function gives its caller.

**Revision.** A version of a deployed application; traffic can be kept on an earlier version during checks.

**Role.** The job assigned to one model call, such as intake, investigator or evaluator.

**Routing.** Choosing the relevant configured estate and report target.

**Row cap.** The maximum returned result size accepted by a query path.

**Run trace.** A readable projection of saved run events; it does not run the investigation again.

**Scalar.** One value, such as a total, rather than a set of detail rows.

**Schema.** Either the structure of allowed fields or a database namespace; context tells which.

**Scope.** The selected target, measure and filters that define the question.

**Semantic model.** The Power BI tables, relationships and measures that serve report calculations.

**SQL.** The query language used to inspect relational tables.

**State.** The saved values that describe where an investigation is and what it has learned.

**Token.** A small piece of text used by the model for processing and usage accounting.

**Tool / tool loop.** A named action the model may request; the loop sends checked results back for the next proposed action.

**Transport.** The code carrying an authenticated request to a data service and receiving its response.

**Truncated.** A result reached a bound and may not describe the complete underlying set.

**Turn.** One investigator model response and the handling of its requested actions before the next response.

**Unit test.** An automated check using controlled inputs and explicit expected behavior.

**Unresolved.** The investigation could not establish the answer; this differs from proving As designed.

**Validation.** Code checking that an input or proposal obeys the required shape and constraints.

**Verdict.** The delivered classification, such as Deviation, As designed or Unresolved.

**Virtual environment.** A separate Python package installation used for development; no setup is required to read this book.

**Visual.** A report element such as the Movement Units card.

**Workload identity.** The service identity assigned to running code so it can authenticate without the AI supplying credentials.

---

[← Previous: What the AI sees](06-what-the-ai-sees.md)

[Next: Python you will meet →](08-python-you-will-meet.md)
