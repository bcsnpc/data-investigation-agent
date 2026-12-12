# The big picture

Think of DIA as a careful analyst working with a controlled read desk. The analyst can request a query. The desk decides whether it is permitted, runs it with the installed identity and records the answer.

An **estate** is the configured collection of reports, models and data systems DIA may inspect. This guide uses only synthetic practice data. **Lineage** is the recorded dependency map: for example, a report visual uses a measure, and that measure reads a table built from earlier tables.

| Part | Job in plain words | Everyday comparison | Where it runs |
| --- | --- | --- | --- |
| Portal | Collects a question and displays progress and results. | An enquiry form. | Browser plus the web app. |
| Teams | Converts chat actions into the same investigation requests. | A chat reception desk. | Teams plus the bot app. |
| ServiceNow | Connects an incident and its replies to an investigation. | A case-management desk. | ServiceNow plus the connector app. |
| API | Accepts structured requests from approved callers. | A form submitted by another program. | The web app. |
| Web app | Checks the caller, routes to a configured estate and retains the case. | Reception with an access list. | An Azure Container App. |
| Worker | Loads the installed configuration and runs an admitted investigation attempt. | A worker assigned one case. | The worker job in Azure Container Apps. |
| Engine | Holds the case, offers tools, dispatches requests and decides when to stop. | The procedure the worker follows. | Python inside the worker job. |
| Estate map | Records known objects and their dependencies. | A map of pipes between systems. | The database, read by the worker. |
| Query gate | Parses proposed SQL or DAX, checks its scope and bounds, then calls an installed reader. | A controlled read desk. | The worker and its read gateway. |
| Practice data | Supplies actual read results. | The records being checked. | Azure SQL, Fabric and the Power BI semantic service. |
| Evidence store | Retains results and definitions under identities that drafts can cite. | An indexed case folder. | Case state in the database and private captures in blob storage. |
| Checks | Test the draft's structure, references, numbers and response to the question. | A checking checklist plus a reviewer. | Worker code and a separate AI review call. |
| AI model | Reads bounded context and proposes tools or a finding. | The analyst, who still needs checked observations. | Anthropic's external API, called from Azure. |
| Key vault | Supplies runtime credentials to approved identities. | A locked credential cupboard. | The key vault in Azure. |
| Log workspace | Retains structured progress events for diagnosis. | A timestamped activity book. | Azure Log Analytics. |

**Admission** means permission to start: the user must be authorized, the estate enabled and budgets available. Ticket wording does not grant permission. **Routing** means finding the estate and report from configured catalog entries. Ambiguous names can lead to a question before the worker starts.

The worker normally handles one ticket attempt; report-choice replies and retries mean one user case can have more than one attempt record. Do not equate a case identity with a container execution identity.

The AI roles are jobs for model calls, not independent Azure applications. Intake interprets the question. The investigator proposes checks. The evaluator reviews a draft. A repair, when required, starts from a rejected draft and its feedback. Python passes the saved case between them; the AI does not transfer control directly to another AI.

This book describes the saved deployed behavior. Some portal and evaluator files are on the deployment branch rather than this documentation checkout's main branch. Chapter 09 identifies that distinction so the reader does not mistake a code map for proof of a current deployment.

---

[← Previous: Start here](00-start-here.md)

[Next: Life of a ticket →](02-life-of-a-ticket.md)
