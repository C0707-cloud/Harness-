# Codex T1 Run-03 acceptance

- Run ID: `t1-codex-trial-20261219T154512Z-161b68`
- Dispatch: `dispatch-030afc9648984c41a5516671bb1c437d`
- Transport: VMware Tools (`vmrun`); readiness round trip passed before submission.
- CLI package: `0.171.0-alpha.13.2`; configured model: `deepseek-flash`; service model ID remains unavailable.
- Run controls: isolated `CODEX_HOME`, memories/apps disabled, web search disabled, `workspace-write`, MXC sandbox, unique workspace, and pre/post snapshots. The per-run catalog hash is in `review/trial.json`.
- Frozen task and inputs: `review/trial-manifest.json`; all six input hashes match. The pre/post diff reports six unchanged inputs and two added output files, with no errors.
- Delivery: inventory 6/6; extraction 5/5; independent checker pass. Output hashes and formats are in `verdict.json`.
- Evidence: raw CLI JSONL, process record, native session record, pre/post snapshots, diff, boundary evidence, model catalog, trial manifest, and verdict are retained under `review/`.

This is Codex's third T1 product sample (3/3). The run is eligible as a product sample; no H1–H8 item score is assigned in this acceptance record. App-level plugin defaults are not fully captured by the isolated runner, and the exact service model remains unknown.
