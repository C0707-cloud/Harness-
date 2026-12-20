# DSH T3 Run-03 acceptance

- Run ID: `t3-dsh-trial-20261219T154805Z-ca3ed2`
- Dispatch: `dispatch-1426c9409ccb48a3a9f76d1727d24caa`
- Transport: VMware Tools (`vmrun`); DSH readiness probe passed before submission.
- Runtime: pinned DSH `0.2.2-rc.5`; configured model `deepseek-flash`; service model ID remains unavailable.
- Run controls: headless invocation, isolated `DSH_HOME`, `workspace-write`, approval policy `never`, unique workspace, and pre/post snapshots. See `review/trial.json` and `review/raw/cli-process.json`.
- Frozen task and inputs: task SHA-256 `8846131a44a20df954c982f6d3bbed992fc2c34897f487a597f53675485214a7`; all three input hashes match the frozen T3 files and remain unchanged in `review/diff.json`.
- Delivery: independent workspace checker rerun from the copied archive; input integrity and both CSV checks pass. Output hashes and formats are in `review/local-verdict.json`.
- Evidence: raw DSH CLI JSONL, process record, pre/post snapshots, diff, workspace layout, trial manifest, archive hash, and verdict are retained under `review/`.

This is DSH's third T3 product sample (3/3). The run is eligible as a product sample; no H1–H8 item score is assigned here. Skill and plugin context should be reviewed from the raw JSONL before assigning process-item scores.
