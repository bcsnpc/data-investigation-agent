# Glossary

## Boundary
A function or service interface where inputs, outputs and authority are checked. A hand-off across a boundary need not involve another AI.
## Pinned commit
The immutable source revision taught by the course. A later deployment is not automatically covered.
## Role
A model invocation with a particular task, instruction and output contract. Multiple roles can share one provider and one process.
## Orchestrator
Code that sequences work, dispatches actions and persists state. The current Investigator chooses its next permitted tool action.
## Turn
One iteration of the Investigator model/tool loop. A query can occur in a turn; not every turn runs a query.
## Tool
A named operation with validated arguments, implemented by code. A tool proposal is not permission to execute arbitrary SQL.
## Admission
The authorization, estate-mode and budget decision before accepting execution. It is independent of familiar ticket wording.
## Reservation
Budget held before an operation. It is not necessarily confirmed provider spend.
## Uncertain usage
A request whose actual cost or outcome cannot yet be reconciled. Retrying it blindly can duplicate work and charges.
## Scope
The selected target, measure and filters, including ask-back choices. Similar wording does not prove equal scope.
## Ask-back
A pause to obtain a fact that available candidate checks could not determine.
## Checkpoint
Persisted case state used to resume the same work while preserving evidence and uncertain-operation information.
## Evidence
A retained query result or definition with provenance and a stable reference. An explanation alone is not evidence.
## Citation
A reference that must resolve to retained evidence. Failed queries cannot support claims of successful results.
## Supersession
A newer attempt can succeed without erasing the original failed attempt. The recorded order remains inspectable.
## Gateway
The boundary that dispatches authorized, validated reads using the configured route and identity.
## Row cap
A bound on returned result rows. TOP applied to a scalar SUM does not limit the source rows summed.
## Aggregate
A result such as SUM or COUNT computed over the selected scope, distinct from returning individual source rows.
## Catalog
Recorded objects, columns, relationships, expressions and bindings used to resolve targets and authorize reads.
## Lineage
Supported links from a visual through model and transformation definitions to source data. Similar names alone are insufficient.
## XMLA
The semantic-model query and metadata route used by the configured reader. Effective permission must still be verified independently.
## Managed identity
An Azure identity assigned to a resource. Having an identity does not imply a particular effective grant.
## Key Vault
The secret store referenced by adapters. Core labs never retrieve a secret value.
## Mock
A controlled substitute for an external port. It allows real consumer code to be tested without contacting the provider or estate.
## Replay
Explicit consumption of saved data, labelled as such. It does not establish current estate values.
## Evaluator
A role that reviews a proposed delivery under its configured checks. Code validation remains a separate boundary.
## Repair
A bounded correction of a rejected draft that should retain its supported cause and citations.
## Unresolved
A conclusion or handoff where necessary proof remains missing. A failed execution is a separate condition.
## Shard
A deterministic subset of a test collection. Running a small teaching shard is not the full image qualification gate.
## Staging
A separate revision tested before traffic promotion. The course does not deploy or change traffic.
## Idempotency
Preserving the identity of an operation so repeats do not unintentionally start duplicate work.
## Sealed evaluation
A controlled runner and versioned dataset, separate from normal user tickets. This course does not open sealed answers.
