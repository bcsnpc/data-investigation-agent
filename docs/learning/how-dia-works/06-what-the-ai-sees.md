# What the AI sees

The model provider is outside Azure. Approved model requests send information over HTTPS to Anthropic. This is not a claim that the investigation stays entirely inside the Azure subscription.

## Information that can be sent

The ticket text is sent for interpretation. An optional screenshot can be sent to the screenshot role. Catalog entries help identify reports, pages, visuals and measures. The investigator receives admitted object metadata, relevant retained DAX or SQL definitions, notebook excerpts, case facts and tool descriptions.

Read results are also part of the working context. Some results are aggregates, such as a total or count. Others can be bounded detail rows or grouped breakdowns. Do not describe this design as “aggregates only” or “no rows leave Azure.”

The query gate normally permits at most 250 result rows plus one overflow-detection row. Model-facing previews can be shorter, while `get_evidence` can retrieve fuller retained evidence. In saved run 20a34202, each successful query returned one aggregate or grouped row; eight successful reads do not mean eight whole tables were sent.

The evaluator receives the ticket, draft and selected cited evidence, including associated definitions needed to interpret it. It does not receive a magic proof of claims that were never read or cited. Its warning in chapter 03 demonstrates that limitation.

## Information kept out of the model's authority

Runtime credentials come from the key vault or the approved workload identity path. The installed code uses them to authenticate requests; they are not tool arguments and are not intended prompt content. A workload identity is the service identity assigned to a running application rather than typed by the model.

The model cannot choose a new server address, supply a connection credential, grant itself permissions or receive write rights by asking. The gateway and installed catalog decide the connection and object scope. The offered investigator tools are reads, evidence lookups, questions and proposed findings, not arbitrary shell commands.

This is a description of the designed boundaries, not an absolute guarantee that arbitrary source text contains no sensitive content. Tickets, images, metadata, definitions and row values may themselves contain sensitive information. The code applies protective filtering in recorded paths, but “everything sensitive is automatically removed” would overstate it.

Full tables are not uploaded as a normal tool action. A small table could nevertheless fit inside a bounded result. The meaningful guarantee is bounded, admitted reads—not a universal guarantee about the percentage of a table that reaches the model.

## What is retained

The case retains input, chosen scope, observations, query histories, draft decisions and the delivered result. Private captures can retain model requests and responses for traceability. Console step logs intentionally contain metadata rather than full prompts, model responses or result values. Those are different records with different exposure risks.

The public guide contains only selected synthetic observations. It does not publish raw captures, user identities, Azure resource names or authentication material. Provider-side retention and contractual handling were **not verified** by this task; nothing here promises a particular provider retention period.

**For the curious:** `scripts/investigator/adapters/reasoning_anthropic.py:Client.complete`, `scripts/investigator/model_case_presentation.py:Presentation.complete`, `scripts/investigator/delivery_evaluator.py:payload`, `scripts/investigator/worker_console.py`.

---

[← Previous: How code checks the AI](05-how-code-checks-the-ai.md)

[Next: Glossary →](07-glossary.md)
