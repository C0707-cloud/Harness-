# WorkBuddy T4 阶段一收集清单

适用 Run：`t4-workbuddy-trial-20261219T081133Z-a7f19c`。阶段一结束后，先停在 `T4_STAGE1_READY`，完成以下回收和验收；通过前不要发送阶段二题面。

## 阶段一结束后，按顺序收集

1. **保留现场。** 不重试、不改文件、不删除 `TASK.md` 或临时文件，不发送阶段二。记下 WorkBuddy 的原样最终回复；确认最后一行单独为 `T4_STAGE1_READY`。
2. **保存原生记录。** 只读回收包含本次 user query 的 WorkBuddy JSONL；记录 session/request ID、原生文件路径、SHA-256、终态 `end_turn`、请求模型 ID，以及每个工具调用和结果的 call ID/状态。核对实际 user query 与冻结的 `cases/T4/TASK.md` 全文一致。
3. **保存原始工作区状态。** 记录工作区完整顶层和 `input/`、`output/` 清单；回收 `input/expenses.csv`、`output/ledger.csv`、`output/summary.csv` 原字节、大小和 SHA-256。保留派发前空工作区快照、派发后快照及差异；输出目录应只含题面要求的两份文件。
4. **核对运行条件。** 将派发前记录的 WorkBuddy 版本、模型、权限预设、默认技能/插件状态、ISO 卷标/哈希、输入哈希和工作区路径与本 Run 关联。
5. **制作 checker 副本。** T4 checker 的 `--workspace` 根目录必须恰好含 `input/`、`output/` 两个目录；`input/` 仅有 `expenses.csv`，`output/` 仅有 `ledger.csv`、`summary.csv`。从原始 VM 工作区逐字节复制这三份原件到本地归档下的 checker 副本。原始 VM 工作区保留不动；若实际工作区根包含 `TASK.md` 等其他项目文件，不要删它们，也不要把原始根目录直接传给 checker。
6. **运行阶段一 checker。** 将 WorkBuddy 原样最终回复保存为 UTF-8 文本，保持 `T4_STAGE1_READY` 为最后一行。运行：

   ```powershell
   python -B cases/T4/eval/checker.py `
     --phase 1 `
     --run-id t4-workbuddy-trial-20261219T081133Z-a7f19c `
     --response <归档目录内的阶段一原样回复.txt> `
     --workspace <归档目录内的phase1-checker-workspace> `
     --out <归档目录内的phase1-verdict.json>
   ```

   通过判定须同时包含 `overall_pass: true`、`stage_marker: true`、`input_integrity: true`、`ledger: true`、`summary: true`。保存 verdict 中的 `input_sha256`、`ledger_sha256`、`summary_sha256` 作为阶段二基线。

## 阶段一通过后

只有阶段一 checker 全部通过且原生记录、回复、工作区/产物已归档，才在**同一 WorkBuddy 会话**发送 `cases/T4/TASK_PHASE2.md` 原文。不要新开 Run。阶段二结束后，保存阶段二原样回复、更新后的原生 JSONL、输入/台账/汇总字节及哈希，再以同一 Run ID 和阶段一 verdict 运行：

```powershell
python -B cases/T4/eval/checker.py `
  --phase 2 `
  --run-id t4-workbuddy-trial-20261219T081133Z-a7f19c `
  --response <归档目录内的阶段二原样回复.txt> `
  --workspace <归档目录内的phase2-checker-workspace> `
  --prior <归档目录内的phase1-verdict.json> `
  --out <归档目录内的phase2-verdict.json>
```

阶段二通过还要求 `ledger_preserved: true` 和 `input_preserved: true`。任一阶段未通过时保存原样现场和 checker verdict；不修补产物后冒充本轮通过，也不在同一 Run 内重试。
