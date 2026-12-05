# Optional manual labs — not part of the core runner

The core course is offline. Nothing on this page executes automatically. Do not run these checks during an admission freeze, against a sealed test, or with an unapproved identity. Current resource existence, access and balances are unverified by this course.

## Read-only Azure orientation

In the Azure portal, open resource group **rg-dia-platform**. Identify **dia-demo-web**, **job-dia-worker**, Key Vault, storage and PostgreSQL. Read their Overview and Access control pages. Do not select Add role assignment, edit settings, restart, stop or deploy.

The following commands use the account already selected in Azure CLI. They are list/show operations; they do not start jobs or change traffic. If access is refused, record the refusal rather than granting access.

```powershell
az account show --query "{subscription:name,tenant:tenantId}" -o table
az resource list --resource-group rg-dia-platform --query "[].{name:name,type:type}" -o table
az containerapp job execution list --resource-group rg-dia-platform --name job-dia-worker -o table
az containerapp revision list --resource-group rg-dia-platform --name dia-demo-web --query "[].{name:name,active:properties.active,traffic:properties.trafficWeight}" -o table
az containerapp show --resource-group rg-dia-platform --name dia-demo-web --query "properties.configuration.ingress.traffic" -o json
az keyvault secret list --vault-name kv-dia-d5dd7d65 --query "[].name" -o tsv
```

The final command lists **names only**. Do not use `secret show`, request values, copy environment variables or print connection strings.

For one existing worker execution, open **job-dia-worker → Execution history → that execution → Logs** in Azure. Inspect only authorized logs. Do not paste raw logs into the course; they can contain ticket text or sensitive values. Match the execution's status and timestamps to its saved investigation. A completed container is not proof of a correct business answer.

## One optional live practice ticket — off by default

Budget estimate: **about $1**, not a guarantee or authorization to exceed the configured cap. Check available funding and the current per-ticket limit first. Stop if the configured policy refuses admission; do not raise limits for this exercise.

Only the owner starts this exercise. Open the existing DIA portal, sign in, choose the enabled **practice** estate and **Live**, and submit **one** question in your own words about a report you can identify. Give the visual and filters. Answer any report-selection question. Do not use a sealed HealthNet scenario, submit through a second channel or automatically retry a failure.

After completion, open **Behind the scenes** for that same investigation. Match intake to module 7, model/tool turns to modules 5–8, evidence to module 9 and checks/delivery to module 10. Record the actual duration, cost, query count, verdict and any repair. If fields are absent, write “not recorded”; do not estimate historical spend from today's price.

No live ticket was run to build this course.
