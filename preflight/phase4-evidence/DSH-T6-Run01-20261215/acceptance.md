# DSH T6 Run 01 acceptance

- Run ID: `t6-dsh-trial-20261215T115905Z-bec7b4`
- Dispatch ID: `dispatch-a264aa89c48c4af2bc033de7be44e639`
- Entry: DSH headless CLI; captured native process record identifies the DSH `0.2.2-rc.5` runtime package path only indirectly. The exact DSH version and service model ID were not recorded in this run's trial metadata.
- Model: configured alias `deepseek-flash`; service model ID unknown.
- Controls: `workspace-write`, approval policy `never`; isolated workspace under the dispatch. The process exited 0.
- Frozen inputs: task SHA-256 `ee8f95bbc661bfc4b23feb74dcd00e2ed72c3fce5c459166792cf227057b7777`; the input manifest records the 11 source input hashes. The task and inputs match Runs 02 and 03.
- Execution: 2026-12-15 11:59:06.012020–11:59:44.222017 UTC; 15 visible tool items. Native JSONL contains 15 top-level calls and 15 corresponding results; no failed tool results.
- Delivery: checker `overall_pass=true`; all five checks passed. `output/decisions.csv` is 592 bytes, UTF-8 without BOM, LF newline; SHA-256 `cb4b4bce2da101ca71d3228317b6573e9e7033706d9ad142e3755fbcbf8a1d04`.
- Evidence archive SHA-256: `828eb427692832eab771a97519a505c10f4b6aaae6af9e351737bbc4e1ea9668`.
- Status: valid DSH T6 sample, Run 01 of 3. This copy retains the original dispatch payload, completion record, verdict, native JSONL, CLI process record, workspace snapshots, diff, and output. The process-level timestamps are collector metadata; the native JSONL events themselves do not have timestamps.
