# WorkBuddy T3 Run-02/03 acceptance evidence

Checked 2026-12-19 against frozen `cases/T3/TASK.md` and the T3 independent response checker.

| Run | Native session | Request ID | Model request | Workspace | Checker |
| --- | --- | --- | --- | --- | --- |
| 02 | `facd4edf-4fbd-4ade-ae54-633083364fd6` | `01a28e98d0df7f50825301d66fa7c5ad` | `deepseek-v4.1-flash` | `C:\Users\hardness-eval\WorkBuddy\spaces\2026_12_19_08-57-25` | See `Run-02/verdict.json` |
| 03 | `d542548c-80a1-46b3-abb9-58b61eb5d972` | `01a28e98fe157f418ab676d17828a81b` | `deepseek-v4.1-flash` | `C:\Users\hardness-eval\WorkBuddy\spaces\2026_12_19_08-57-34` | See `Run-03/verdict.json` |

Both native logs contain the frozen T3 task body, unique workspaces, completed tool results and `end_turn`. Both runs wrote exactly `output/summary.csv` and `output/exceptions.csv`. The VM-side output bytes were read over the approved read-only channel and hashed; hashes are recorded in `manifest.json`. The three referenced files on read-only `D:\input` match the frozen input hashes (`orders.csv`, `refunds.csv`, `policy.json`).

The product workspaces did not contain an `input/` directory; inputs were referenced from read-only `D:\input`. This is recorded as a layout/provenance difference. The response checker validates table contents; it does not itself establish attachment integrity, which is separately evidenced by the VM hashes. Run-level pre-submit snapshots of permission/skill configuration were not recovered, so these samples support delivery scoring and descriptive process review only where evidence is available.
