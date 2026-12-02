# Earlier unresolved tickets for manual testing

Prepared 2 December 2026 from saved demo history. No tickets submitted, AI calls, estate data reads, or sealed answer reads. Original wording is retained; repeated attempts are deduplicated.

## How to use

Start a **New investigation**, explicitly select the estate below, and paste only the quoted question. Run one at a time and keep the existing budget limits. Record the new result at the bottom.

The figures are historical, not freshly verified. These are manual retests, not new scored results. Recorded verdicts below are not independent correctness grades.

## U1 — Inventory total, without numbers

**Select estate:** `practice-fixture`.

> The Movement Units number on Inventory Health is higher than the stock app even after I clear all filters. Where is the extra stock coming from?

- Earlier run: **DIA-46cd0716**, 1 December, 18:34:38 UTC.
- Recorded result: **COMPLETED / Unresolved**, 0 queries, $0.229839 AI cost.
- Latest completed exact-text run in the selected history is still Unresolved.
- Check manually: does it identify the visual and check candidates before asking? If it cannot decide, does it give a specific question or useful findings?

## U2 — HealthNet missing 425 visits

**Select estate:** `healthnet`.

> The HealthNet Operations admissions table says 249,575 Visits with everything cleared, but the clinical app has 250,000 encounters. Where did the other 425 go?

- Earlier run: **DIA-c525cdce**, 1 December, 06:23:56 UTC.
- Recorded result: **COMPLETED / Unresolved**, 10 queries, $0.774538 AI cost.
- Latest completed exact-text run in the selected history is still Unresolved.
- Check manually: does it compare the source and report population and account for the stated 425 difference? This is a review question, not a newly verified expected answer.

## U3 — A movement appears more than once

**Select estate:** `practice-fixture`.

> movement6 (product_id7) shows up more than once in the Movement Units visual export and in the Gold movement_values table, but only once in the source movement export. Where is the extra record coming from?

- Earlier run: **DIA-bf903ffc**, 1 December, 05:55:04 UTC.
- Recorded result: **COMPLETED / Unresolved**, 13 queries, $1.251021 AI cost.
- The preceding exact-text run **DIA-344e73c0** returned **Deviation** at 05:51:03 UTC. This is a consistency retest, not a question that has never been answered.
- Check manually: does it establish where the extra occurrence first appears, with evidence for the specific record?

## R1 — Optional regression check: previously unresolved, later answered

**Select estate:** `practice-fixture`.

> In Inventory Health, on the Inventory Health page, Movement Units shows 1,659. I selected North, receipts only, and 10 to 14 September 2026, with all products included. The stock app totals 1,420 for the same selection. Where did the extra 239 units come from?

- Earlier run: **DIA-599f82df**, 1 December, 22:38:06 UTC: **Unresolved**, 11 queries, $1.304690.
- Later exact-text run: **DIA-a9b001cb**, 2 December, 03:17:34 UTC: **Deviation**.
- This is an optional regression check, not a currently unanswered ticket in the saved history.

## Failed launches are not unresolved investigations

Do not count these as reasoning failures:

- HealthNet admissions versus visits had failed launches, but **DIA-79be5a61** subsequently completed **As designed** on 2 December at 20:49:40 UTC, with 2 queries and $0.509761 recorded AI cost.
- HealthNet initial versus final denial rate, **DIA-65c78cc3**, is **FAILED / Run failed**, opened 2 December at 20:56:14 UTC. Subsequent diagnosis recovered the saved native result: **COMPLETED / As designed**, 3 queries, $0.888030. The worker had continued after a web tracking error on Azure Unknown status. No retry is needed; the original failed tracking record remains retained.
- Coastal 308 versus 262 subsequently returned **Deviation** in DIA-f502e457; Receipt Share returned **As designed** in DIA-2866a815. Neither is included as currently unresolved.

## Record your manual results

| Ticket | New run reference | Verdict | Answers the question? | Notes |
| --- | --- | --- | --- | --- |
| U1 | | | | |
| U2 | | | | |
| U3 | | | | |
| R1 (optional) | | | | |

## Provenance

Read-only selection from `dia_web.investigations`: ticket text, estate, status, verdict, start time, query count and recorded cost. Latest completed comparisons use the 250 most recent indexed records read for this task. Original records remain unchanged. All four quoted texts match the admission list in the saved installed cloud manifest; no allowlist was changed.

See also [Practice proof queries](demo-new-tickets.md) and [HealthNet manual demo tickets](demo-healthnet-tickets.md). No new expected answers were generated and sealed HealthNet expectations were not opened.
