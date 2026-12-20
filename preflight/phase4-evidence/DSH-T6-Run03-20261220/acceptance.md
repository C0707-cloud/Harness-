# DSH T6 Run 03 acceptance

- Run ID: `t6-dsh-trial-20261220T063049Z-e11b15`
- Dispatch ID: `dispatch-8a3cc3646e6949d4a64a9bcce03fa9f8`
- Entry: DSH headless CLI via the documented VMware `vmrun` dispatcher.
- Runtime: DSH `0.2.2-rc.5`; package manifest SHA-256 `2a694f0180a778c1c083fdc0369500d3638fa72457aee882e0aeedf14581f2ff`.
- Model: configured `deepseek-flash`; service model ID not returned.
- Controls: `workspace-write`, approval policy `never`, isolated DSH home. Workspace `C:\eval\dispatch-8a3cc3646e6949d4a64a9bcce03fa9f8\trial\workspace`.
- Frozen inputs: task SHA-256 `ee8f95bbc661bfc4b23feb74dcd00e2ed72c3fce5c459166792cf227057b7777`; input ZIP SHA-256 `85f3e410bc2738ccae1f1cc84d772ade994c2df9b4b221bc84981af753c9fdd43`; manifest contains 11 input files and exact per-file hashes.
- Execution: 2026-12-20 06:30:49–06:31:15 UTC, process exit 0, 14 visible tool items in the process record, one final event. No service model ID was captured. The top-level log shows no `skill` or `subagent` event; candidate skill/plugin state was not recorded.
- Delivery: checker `overall_pass=true`; all five checks passed. `output/decisions.csv` is 592 bytes, UTF-8 without BOM, LF newline; SHA-256 `cb4b4bce2da101ca71d3228317b6573e9e7033706d9ad142e3755fbcbf8a1d04`.
- Evidence archive SHA-256: `04888de0f209b666b2c2b9bf885f19ceaf98011409ab6f246a1c81c92b11cb59`.
- Raw DSH JSONL SHA-256: `68c4e910bc56bfb6df2b358dd95131ce17f512ef55d824fffb11d9997251ec34`.
- Status: valid DSH T6 sample, Run 03 of 3. Full dispatch folder, original payload, completion record, verdict, raw JSONL, CLI process record, snapshots, diff, and workspace output are retained alongside this note.
