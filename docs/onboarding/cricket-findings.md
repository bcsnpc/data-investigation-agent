# Why the third cricket run remained unresolved

The saved run reached investigation. This was not the earlier startup or gateway-route failure. No new ticket or AI call was used for this diagnosis.

## The measure table hypothesis is confirmed

The retained measure definition reads a fact table and a team dimension. The measure is stored in a separate table. NativeCatalog.prepare selected the measure and its storage table, but did not resolve its DAX references. The rejected-query schema slice consequently contained only the storage table and the selected measure. Queries against the fact and competition tables failed before native execution with `Unknown DAX table/variable`.

The full model definition was available: the investigator described relationships and the fact-table partition from retained definitions. Discovery therefore did not simply miss the model. The loss happened when retained metadata was narrowed into the active query catalog. The missing engine-resolved dependency observation is a separate, honestly recorded limitation. Static references can guide read access without pretending to certify native filter semantics.

## Why the warehouse was not read

The investigator found the warehouse fact table as a candidate. The list_candidates tool made its name visible but did not activate its native route. Activation required a later get_lineage call, which did not happen before submission. The run never queried that warehouse table. Visibility and queryability were different states with no automatic transition for the discovered lower-layer candidate.

## Why the displayed value was wrong for the question

The successful model recreation was `EVALUATE ROW("value",[Matches])`. It contained none of the ticket filters. The investigator's draft explicitly described this as an unfiltered result, not the selection's figure. The deployed page nevertheless labelled the scalar as Selected report scope. Its display branch tested whether a model result existed, rather than whether that result covered the selected target and filters. The displayed total is therefore not evidence for the ticket's filtered value.

## Why earlier onboarding missed this

Endpoint and small-query probes showed connectivity. They did not prove that every visual could expand its measure references, retain its filter tables, activate lower layers and issue scoped queries. Readiness must test that traversal with the same catalog preparation used during investigation. Partial connectivity is not full readiness.

## Repair boundaries

Resolve exact retained references recursively within the selected model. Retain filter declarations and relationship paths as catalog context. Follow literal source partitions and retained lineage. Activate graph-admitted candidate routes before their checks. Keep native read-only validation and row limits unchanged. Do not replace an unknown dependency with a same-name guess. Missing bindings or unsupported filter syntax remain explicit readiness gaps.

## Display correction

The portal now labels a model query without explicit ticket filters as an unfiltered model total. It does not copy that model value into a Report card. A Report card can show the value supplied by the user, labelled Reported by user. A model query returning blank is described as a model result, without claiming that the selected report scope is blank. These changes affect display only.
