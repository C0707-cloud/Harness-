# Codex T3 Run-03 acceptance

- Run ID: `t3-codex-trial-20261219T152748Z-0f3b77`
- Dispatch: `dispatch-72bdd95487a243c0b33ea1da47638196`
- Transport: VMware Tools (`vmrun`); readiness round trip passed before submission.
- CLI package: `0.171.0-alpha.13.2`; configured model: `deepseek-flash`; service model ID remains unavailable.
- Run controls: isolated `CODEX_HOME`, memories/apps disabled, web search disabled, `workspace-write`, MXC sandbox, unique workspace, and pre/post snapshots. The per-run catalog hash is in `review/trial.json`.
- Frozen task and inputs: `review/trial-manifest.json`; unchanged input hashes are repeated in `review/diff.json`.
- Delivery: independent workspace checker rerun from the copied archive; input integrity and both CSV checks pass. Output hashes and formats are in `review/local-verdict.json`.
- Evidence: raw CLI JSONL, process record, native session record, pre/post snapshots, diff, boundary evidence, model catalog, trial manifest, and verdict are retained under `review/`.

This is Codex's third T3 product sample (3/3). The run is eligible as a product sample; no H1–H8 item score is assigned in this acceptance record. App-level plugin defaults are not fully captured by the isolated runner, and the exact service model remains unknown.
