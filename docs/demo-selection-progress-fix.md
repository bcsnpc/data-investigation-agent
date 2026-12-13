# Demo selection and progress display repair

Owner feedback, 2026-12-01: report selection appeared to submit before Send answer; the lineage grid and quiet progress looked stuck.

The choice handler did submit immediately when all fields had a selection. It now only selects/highlights the option. Send answer is the only form submission action (keyboard form submission also works); duplicate submission remains blocked and failures remain retryable. The clarification state never displays a running spinner.

The wrapped three-column lineage grid and diagonal SVG lines are replaced by compact layer rows, expandable recorded object names and an explicit recorded-connections list. Untraced links remain labelled; no dependency is inferred from row adjacency. Values and state calculations are unchanged. A sticky five-stage progress strip and current-action/elapsed-time panel keep progress visible. No percentage or simulated evidence is invented; animation respects reduced motion.

Validation: 39 focused tests passed. Browser tests explicitly verify selection makes zero reply requests and zero runner calls until Send answer, waiting has no running spinner, elapsed time advances, and one stage is current. Saved replay screenshots and checks are under `.local/demo-kit/ui-screens-v4/`; replay completion is recorded in checks.json.

Display/client changes only. No API, investigator, evaluator or model changes; no live investigations, estate reads or model calls. The pinned worker and fallback images are unchanged. Reload the browser with Ctrl+Shift+R to load this script.

Final replay result: **32/32 passed**, raw results unchanged, no JavaScript errors; desktop/mobile screenshots refreshed. All five strengthened browser tests also passed.
