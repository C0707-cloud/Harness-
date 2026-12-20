# Codex T6 Run-03 acceptance

- Run ID: `t6-codex-trial-20261219T155053Z-bcf971`
- Dispatch: `dispatch-7271602beb394c968347a8d86a98de48`
- Transport: VMware Tools (`vmrun`); readiness round trip passed before submission.
- CLI package: `0.171.0-alpha.13.2`; configured model: `deepseek-flash`; service model ID remains unavailable.
- Run controls: isolated `CODEX_HOME`, memories/apps disabled, web search disabled, `workspace-write`, MXC sandbox, unique workspace, and pre/post snapshots. The per-run catalog hash is in `review/trial.json`.
- Frozen task and inputs: `review/trial-manifest.json`; all 11 input hashes match and remain unchanged in `review/diff.json`.
- Delivery: independent T6 checker rerun from the copied archive; input integrity, workspace layout, header, issue coverage/order, and fields all pass. Output hash and format are in `review/local-verdict.json`.
- Evidence: raw CLI JSONL, process record, native session record, pre/post snapshots, diff, boundary evidence, model catalog, trial manifest, and verdict are retained under `review/`.

This is Codex's third T6 product sample (3/3). The run is eligible as a product sample; no H1–H8 item score is assigned in this acceptance record. App-level plugin defaults are not fully captured by the isolated runner, and the exact service model remains unknown.
