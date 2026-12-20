# Codex T3 Run-02 acceptance

- Run ID: `t3-codex-trial-20261219T152241Z-308944`
- Dispatch: `dispatch-6901baf1f51d4712933fbce2aafa7224`
- Transport: VMware Tools (`vmrun`); readiness round trip passed before submission.
- CLI package: `0.171.0-alpha.13.2`; configured model: `deepseek-flash`; service model ID remains unavailable.
- Run controls: isolated `CODEX_HOME`, memories/apps disabled, web search disabled, `workspace-write`, MXC sandbox, unique workspace, and pre/post snapshots. The per-run catalog hash is in `review/trial.json`.
- Frozen task and inputs: `review/trial-manifest.json`; unchanged input hashes are repeated in `review/diff.json`.
- Delivery: independent workspace checker rerun from the copied archive; input integrity and both CSV checks pass. Output hashes and formats are in `review/local-verdict.json`.
- Evidence: raw CLI JSONL, process record, native session record, pre/post snapshots, diff, boundary evidence, model catalog, trial manifest, and verdict are retained under `review/`.

This is Codex's second T3 product sample (2/3). The run is eligible as a product sample; no H1–H8 item score is assigned in this acceptance record. App-level plugin defaults are not fully captured by the isolated runner, and the exact service model remains unknown.
