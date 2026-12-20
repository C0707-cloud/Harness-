# DSH T3 Run-02 acceptance

- Run ID: `t3-dsh-trial-20261219T153609Z-20a503`
- Dispatch: `dispatch-76d072d189cb4ef3a59ac61ab6c1bb75`
- Transport: VMware Tools (`vmrun`); DSH readiness probe passed before submission. The earlier relay rejection did not dispatch a task and is retained separately.
- Runtime: pinned DSH `0.2.2-rc.5`; configured model `deepseek-flash`; service model ID remains unavailable.
- Run controls: headless invocation, isolated `DSH_HOME`, `workspace-write`, approval policy `never`, unique workspace, and pre/post snapshots. See `review/trial.json` and `review/raw/cli-process.json`.
- Frozen task and inputs: task SHA-256 `8846131a44a20df954c982f6d3bbed992fc2c34897f487a597f53675485214a7`; all three input hashes match the frozen T3 files and remain unchanged in `review/diff.json`.
- Delivery: independent workspace checker rerun from the copied archive; input integrity and both CSV checks pass. Output hashes and formats are in `review/local-verdict.json`.
- Evidence: raw DSH CLI JSONL, process record, pre/post snapshots, diff, workspace layout, trial manifest, archive hash, and verdict are retained under `review/`.

This is DSH's second T3 product sample (2/3). The run is eligible as a product sample; no H1–H8 item score is assigned here. Skill and plugin context should be reviewed from the raw JSONL before assigning process-item scores.
