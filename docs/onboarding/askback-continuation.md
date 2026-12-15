# Ask-back continuation and scope checks

Work branch: `fix/askback-budget-continuation`, based on main `ca6d939fe542801334dafcb04801f9d2519d78e8`.

## Root causes

The demo launcher required the entire original ticket allowance. It rejected a
reply after intake had spent any of that allowance. Restoring a saved question
also discarded the link to the logical worker case. Merely accepting a smaller
number would have let a new worker identity reset its other counters.

Intake retained filter labels and values, but the scope compiler accepted only
bound native column IDs. The initial intake catalog did not include filter
columns. A binding failure was then presented as a vague request for filters
and a selected cell, even when both had already been supplied.

## Continuation contract

The portal builds an internal continuation envelope from the verified saved
capture. Public API callers cannot submit this envelope. It includes the
original logical request key, exact saved-question hash, used setup and
investigation request counts, active-work time and the user's answer.

A stopped container needs a new physical job execution to run code again. This
is a continuation of the original investigation, not a new ticket or allowance.
It keeps the same logical case and model-ledger identity. An active worker can
instead receive the answer through the existing mailbox.

The worker claims a saved pause with compare-and-swap. Duplicate answers and
unknown interruptions fail closed. Request counters begin at their previous
values. The model ledger retains previous charges and recorded token usage;
continuation reservations must fit the original remaining dollar ceiling.
Existing per-call token bounds remain in force. There is no separate aggregate
per-ticket token ceiling in the current deployment policy; the shared dollar
ledger bounds token spend. Active work uses the original deadline. Waiting for
a person neither resets nor consumes that clock.

An investigator checkpoint retains its evidence, query cache, turns, original
context and triage. A question before the investigator starts re-admits the
clarified intake under the original logical case. A timeout does not select a
choice on the user's behalf.

## Filter binding

The intake name index includes visible native semantic columns. The scope
compiler resolves a supplied filter ID directly, or a display label through the
selected page's native slicer declaration. An unambiguous abbreviated slicer
label can use that same native binding. Qualified native column names remain
available. Literal filter values are preserved; values are never guessed or
translated to keys.

Retained projection captions and column display names, captions and synonyms
are also aliases. A caption on another page cannot override the selected page.
Unknown labels list the page's bound columns; ambiguous labels list all matching
columns. The CRK-01 wording is an offline regression only, never a routing rule.

Native model-culture linguistic schemas also supply synonyms. Each accepted term
must bind explicitly to that table and column. Suggested and deleted terms do
not grant a match. Both native JSON binding shapes are supported, following
[the native synonym reader](https://github.com/TabularEditor/TabularEditor/blob/master/TOMWrapper/TOMWrapper/SynonymHelper.cs).

Ambiguous fields ask a specific question. Missing cell coordinates ask for the
cell. Unsupported retained definitions produce a setup blocker rather than
repeatedly asking the user for facts already supplied. Read-only enforcement,
query validation, row caps and graph scope remain mandatory.

## Permanent offline checks

`offline_portal_flow.check` uses the actual portal API, intake resolver, case
store, worker factory, investigator, query validator, evaluator, delivery checks
and answer projection. Its external responses are synthetic protocol examples,
not recordings of actual tickets. No deployed ticket is submitted and no estate
is queried. This smoke check alone does not establish live-ticket readiness.

Each estate's onboarding includes a `ticket_flow` stage using its qualified
native catalog, routes and a compilable visual. It checks direct completion,
ask-back followed by continuation, and an explicit page/visual/filter scope
that must not ask again. CI also runs the protocol check with synthetic native
metadata for every configured estate. These are lifecycle checks, not proof
that the recorded synthetic query result is a real estate value.

Release qualification, revision names and rollback points are recorded after
the final image has passed staging. Until that evidence exists, this work does
not declare either blocked ticket ready to resume.

## Follow-up: extraction omitted the filter list

A later user check exposed a gap in the first regression. The native graph's
ordinary intake projection excluded column nodes. Its filter-column index was
therefore empty, despite the scope compiler supporting display labels. The
recorded extractor kept the target and number but omitted the stated filters.
The regression had supplied a complete proposal and did not exercise that loss.

The graph now projects admitted, visible semantic-column names and their
page-scoped slicer bindings. It does not include query values or hidden/source
columns. An explicit catalog field followed by a colon cannot silently vanish
from the proposed filter list. Code rejects the omission and asks the extractor
to repair it from the original ticket. Repeated extraction failure is an
internal blocker, rather than another request for facts the person supplied.

The synthetic protocol regression deliberately omits filters on the first
extraction. Its manufactured repair tests the protocol, not the actual model's
ability to repair. Separate encrypted fixtures retain the unedited actual intake
responses and their hashes. The real omitted-filter response must fail the
completeness check; the actual response retaining filters must pass it.

A second gap affected the reply itself. The portal retained an interim live
mailbox key after the worker finished with a durable NEEDS_INPUT capture. It
sent the answer to a mailbox with no running consumer, then showed the saved
question again. Durable pauses now clear that key, including when replying to
an older saved case. The offline flows publish an interim mailbox question
before returning the saved pause, so every estate tests this transition too.

## Actual-capture coverage and remaining gap

The job execution history contains actual intake responses for both failed
CRK-01 attempts, but no CRK-01 investigator responses. A separate regression uses
the actual saved CRK-01 pause: it waits until the worker has finished, posts a
reply through the portal API, and proves a new running worker receives it with
the original logical request and request counters. It does not manufacture a
final answer at the end of that missing recording.

Ticket 13 supplies eight actual investigator responses, seven query attempts
and one evaluator response. Today's real loop can consume these offline.
However, the normal capture is projected and partial, rather than a byte-exact
replay tape. Its retained evidence identifiers do not all reproduce under a
fresh replay. The check explicitly records the unresolved evidence-reference
boundary instead of changing citations or inventing repair output.

Consequently these tests cannot establish full actual-response end-to-end
readiness for either blocked run. That remains an explicit release limitation.
The fixture is encrypted to keep private synthetic-estate answer material out
of the public repository. CI supplies the decryption key from its secret store;
tests must never print decrypted packets, responses or the key.
