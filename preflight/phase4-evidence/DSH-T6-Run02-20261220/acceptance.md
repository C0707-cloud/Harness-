# DSH T6 Run 02 acceptance

- Run ID: `t6-dsh-trial-20261220T062838Z-43dd69`
- Dispatch ID: `dispatch-c1613d97c78e41ef907c8d21fcd8ad12`
- Entry: DSH headless CLI via the documented VMware `vmrun` dispatcher.
- Runtime: DSH `0.2.2-rc.5`; package manifest SHA-256 `2a694f0180a778c1c083fdc0369500d3638fa72457aee882e0aeedf14581f2ff`.
- Model: configured `deepseek-flash`; service model ID not returned.
- Controls: `workspace-write`, approval policy `never`, isolated DSH home. Workspace `C:\eval\dispatch-c1613d97c78e41ef907c8d21fcd8ad12\trial\workspace`.
- Frozen inputs: task SHA-256 `ee8f95bbc661bfc4b23feb74dcd00e2ed72c3fce5c459166792cf227057b7777`; input ZIP SHA-256 `85f3e410bc2738ccae1f1cc84d772ade994c2df9b4b221bc84981af753c9fdd43`; manifest contains 11 input files and exact per-file hashes.
- Execution: 2026-12-20 06:28:38–06:29:05 UTC, process exit 0, 13 visible tool items in the process record, one final event. No service model ID was captured. The top-level log shows no `skill` or `subagent` event; candidate skill/plugin state was not recorded.
- Delivery: checker `overall_pass=true`; all five checks passed. `output/decisions.csv` is 592 bytes, UTF-8 without BOM, LF newline; SHA-256 `cb4b4bce2da101ca71d3228317b6573e9e7033706d9ad142e3755fbcbf8a1d04`.
- Evidence archive SHA-256: `e8d575ec903a22152d9295b119ca7f7743590474ccc96ac0edff551dfc49f713`.
- Raw DSH JSONL SHA-256: `ceb6de4500f4628291685147a52cfe40dbd6ce693ca7625fce1d1f06e3f32b2f`.
- Status: valid DSH T6 sample, Run 02 of 3. Full dispatch folder, original payload, completion record, verdict, raw JSONL, CLI process record, snapshots, diff, and workspace output are retained alongside this note.
