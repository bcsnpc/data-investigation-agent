# DIA Flow Explorer

Open `dia-flow-explorer.html` directly in Edge. It is a self-contained, offline teaching artifact, not an investigation runner. No sign-in, server, API key or live connection is required.

Start with **Play the happy path**, then **Next**. Click a node to inspect its explanation, full source symbol, enforcement rules or alternative paths. Search for `Investigator.run`, `Resolver.resolve`, `repair_delivery`, `job-dia-worker` or a channel. Use the scenario selector for ask-back, errors, repair, replay and the inspector. Empty canvas space pans; + / − zoom; Fit canvas shows the whole map. GitHub source links navigate only when explicitly clicked.

## Source and deployment boundary

- Initial audit/branch base: `5ac437e38ed6a11d575f6b482f1b8d0dcd87ccf3` (`demo-kit`). The inventory was written before the renderer.
- Final source pin: **`2851a5c160bcefae82dc99acce0953d481f0d2f0`**.
- Per owner instruction, PR #447 was merged into **demo-kit**, not main, as that commit. Final PR checks passed at `3d98e34009464484a4da03756d7bab8d69ff5d72`. The full suite and 8/8 shards passed in workflow `47463757596` at `2d00f3ec`; the only intervening changes were `docs/behind-the-scenes.md` and its verification JSON. Draft-triggered shard/full-suite checks were skipped at the documentation-only head, not misreported as newly executed passes.
- The final explorer includes inspector access checks, saved-capture loading, safe projection and captured-stage grouping.
- **No Azure deployment or traffic change was performed.** The pinned deployment receipt records the original inspector live, v2 staged at 0%, and final authenticated main replay verification pending. Merging source does not promote a container revision.
- The graph is a conceptual control/data-flow map backed by source. An arrow is not necessarily a direct function call. Walk-throughs illustrate branches; they are not recorded executions or debugger traces. The Investigator loop is revisited explicitly.

## Coverage and limitations

87 nodes; 103 edges; 78 code references; 80 node-level guardrail entries; 16 failure/fallback/ask-back edges; 18 scenarios. All **87 inventoried boundaries** are mapped, and all 16 alternative-path edges occur in scenarios. This 100% coverage is against the declared inventory, not a claim that every repository function or live Azure resource was audited. See `coverage.json` and `inventory.md`.

Seven hosting nodes are marked unverified:

| Node | What remains unverified |
|---|---|
| Azure hosting frame | Complete current deployed resource/revision/scale inventory; source names are recorded |
| Container Apps environment / registry | Current effective image/environment selection, beyond recorded configuration |
| Platform PostgreSQL | Current effective grants, schema inventory and ownership beyond historical records |
| Blob capture storage | Complete current containers, prefixes and effective ABAC assignments |
| Connector identity permissions | Current effective role grants; the historical exact secret scopes and SQL grants are shown |
| Budget alert deployment | Complete deployed Azure budget-alert list and current balances |
| External systems | Complete current reachable endpoints and effective estate permissions |

Additionally, the current **deployed per-role provider/model** remains unverified. Both pinned estate configs declare Anthropic `claude-opus-5-5`; installed run specs can choose different routes. Source budget amounts are displayed as pinned configuration, never current available credit. Other configured roles such as graders are separated from the normal demo workflow; a configured role name does not mean it runs on each ticket.

Full Python symbols come from Python AST resolution; JavaScript symbols use Acorn 8.15.0. Highlight lines are selected by AST semantics rather than stored line numbers. Native ServiceNow setup scripts, deployment receipts and YAML workflows are record links, not reconstructed code snippets. Unsupported snippet languages fail closed.

## Rebuild and test

From the repository root, with the pinned commit available in Git:

```powershell
npm ci --prefix scripts/flow-explorer-parser --ignore-scripts --no-audit --no-fund
python scripts/build_flow_explorer.py
python -m unittest discover -s scripts -p test_flow_explorer.py -v
python scripts/check_flow_explorer_browser.py
```

The browser check requires Python Playwright and installed Edge; it launches a fresh headless profile with networking offline. It does not use the owner's browser profile. No runtime/engine modules are imported or executed by the generator.

Validation: 8 provenance/security/coverage tests passed. Offline Edge checks passed at 1366×768 and 1920×1080 for every node/tab and every scenario, playback/back/pause, overlays, search and keyboard activation. No page errors, external requests or page-level horizontal overflow were observed. Screenshots: `.local/flow-explorer/screens/`. Browser receipts: `browser-verification.json`. The dedicated CI workflow installs the parser and checks both committed and regenerated artifacts; general suites skip these artifact tests when that optional documentation dependency is absent.

No AI calls, estate reads, investigations, secret-value reads, permission changes or engine behavior changes were made. Only the authorized PR merge changed the shared `demo-kit` branch.
