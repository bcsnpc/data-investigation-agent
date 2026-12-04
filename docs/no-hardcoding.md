# Admission policy change (qualification in progress)

Branch: no-hardcoding, based on demo-kit. Existing ServiceNow fixes and the exact deployed portal source were retained before editing. No deployment or live smoke has happened yet.

Normal live admission is based on authenticated authorization, the estate mode and the existing budget checks. Its shared policy deliberately has no ticket text, ID, expected value or verdict argument. Public APIs reject evaluation mode. Evaluation admission is a separate trusted-runner function requiring a sealed dataset version and ticket membership. Replay requires an explicitly selected saved-run identifier and never calls the live runner.

Practice fixture is live. HealthNet is evaluation_only: normal submissions receive ?This estate is reserved for testing.? Existing saved results remain readable. No sealed answers or remaining controls were opened or changed.

Removed: native HealthNet name special case; cloud exact-text allow-list; native ticket-specific spec selection; cloud qualified-blueprint selection; saved-intake bypass in ticket materialization and clarification; example-text routing in the portal; example preset fields copied into new live requests; UI estate-name special cases. Removed historical fixture-state expected arithmetic from the practice runtime config; original documentation remains in git history. Examples only populate question text.

Teams now calls the same metadata-based report resolver as the portal and ServiceNow. Saved matching only offers an explicit saved/live choice. Authentication allow-lists remain: they authorize people and service identities, not ticket wording.

Budgets are validated integer microdollars in config/deployment/admission.json. Demo stop remains 70 dollars, protected credit 8 dollars, conservative admission forecast 4 dollars and per-ticket limit 3 dollars. The demo cap field equals the existing effective 70-dollar hard admission bound; this grants no additional spend. ServiceNow retains forecast4/stop8/cap10. Teams retains forecast3.25/stop8/cap10. No ledger reset or permission expansion.

The literal inventory records file, line, match and disposition in no-hardcoding-literal-inventory.json. Generic verdict enums are not expected answers; numeric validator bounds and deployment budgets are not ticket expectations. The build guard checks known ticket identifiers/expected totals, full business-ticket prose, and removed content-selected configuration keys in runtime policy, routing, engine and estate configuration. It does not decrypt sealed answers. Documentation, grading/evaluation fixtures and regression assertions remain separate from live admission.

Literal inventory: 3,302 matching lines, zero runtime violations after removal. Each retained match has a file/line and disposition in the JSON inventory.

Verified so far:208 saved presentation replays;22 browser tests;55 ServiceNow channel tests;34 Teams tests;7 report routing tests. All used zero AI calls and zero estate reads. Further tests and deployment results will be appended after completion.
