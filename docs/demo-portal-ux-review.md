# Ticket portal UX review — 2026-12-01

Scope: presentation and client interactions only. No live investigations, SQL/DAX reads, provider calls, engine changes or image deployments.

Research used:
- https://www.nngroup.com/articles/visibility-system-status/ — show the current action and feedback rather than leaving an apparently idle page.
- https://design-system.service.gov.uk/components/radios/ — clear single-choice options, unselected initially, separated from submission.
- https://design-system.service.gov.uk/components/button/ — explicit primary action and duplicate-submission protection.

Changes:
- One document scroll instead of competing scroll panes; responsive ticket/evidence columns and a single column on mobile.
- Clear new-ticket introduction, readable submitted message, persistent ticket status and current stage.
- Completed event history collapses while all original events and exact evidence remain accessible. Final answer uses a shorter headline with the remaining original text below it.
- Report choice uses radio semantics and arrow-key selection; Send answer is explicit. Free text has a visible label. Errors preserve the selection and allow retry.
- New events follow only while the reader is following the thread; scrolling back exposes a jump-to-latest control. No artificial percentage or synthetic investigation progress.
- Better focus, skip link, touch targets, read-only evidence drawers and long-value wrapping.

Testing uses the isolated replay server (no live runner installed) and mock-runner browser tests. 41 focused tests passed; an additional browser regression passed for preserving scroll position when reading older activity, including keyboard selection, explicit submission, free-text replies, duplicate prevention, late-response races, navigation/reload, interrupted results and desktop/mobile single-scroll layout. Replay screenshots/checks are in .local/demo-kit/ui-screens-v4. A mobile overflow found during replay testing was fixed by wrapping long evidence values.

Worker, API contracts, evaluator, prompts and answer evidence unchanged. Existing fallback and frozen images retained. Draft PR #439 only; no merge/tag.

Final saved-replay validation: 32/32 PASS, raw answers/evidence unchanged, desktop and mobile overflow checks pass, no JavaScript errors. Screenshots refreshed in .local/demo-kit/ui-screens-v4/. Test runs used no live runner and made zero provider calls.
