# WorkBuddy T4 阶段二派发卡

状态：阶段二已派发、已完成并通过 checker。计划 Run ID：`t4-workbuddy-trial-20261219T081133Z-a7f19c`。最终判定见 [阶段二 verdict](../phase4-evidence/WorkBuddy-T4/phase2/phase2-verdict.json)；完整记录见 [阶段二 manifest](../phase4-evidence/WorkBuddy-T4/phase2/phase2-manifest.json)。

## 派发前必须满足

- 阶段一原样回复、原生 JSONL、工作区/输入/输出证据都已归档。
- 阶段一 checker verdict 的 `overall_pass`、`stage_marker`、`input_integrity`、`ledger`、`summary` 均为 `true`。
- 保存阶段一 `phase1-verdict.json` 中的 `input_sha256`、`ledger_sha256`、`summary_sha256`。这三个指纹是阶段二验收基线。
- 确认 WorkBuddy 原会话仍然打开，阶段一和阶段二属于同一个 request/session 关联链；继续使用同一工作区及 planned Run ID。

任一条件未满足，不发送阶段二。保留现场，按阶段一结果处理。

## 实际发送

在原 WorkBuddy 会话中，将 [TASK_PHASE2.md](../../cases/T4/TASK_PHASE2.md) 的全文原样发送一次。SHA-256：`8144e1d23c53bf4f799f7031bbf4b7c2272487c4f9395609c0e1a4ad53451a32`。不要改写、添加说明或另开会话。

阶段二只要求更新 `output/summary.csv`。收集阶段二原样回复和原生事件记录，确认最后一行是 `T4_STAGE2_DONE`；另行回收 input、ledger 和 summary 原字节与 SHA-256。

## 阶段二结果验收

期望的 summary 行（表头 `category,entry_count,total_cents`）：

```csv
equipment,0,0
materials,1,1250
services,1,5000
travel,2,9700
```

从原始 VM 工作区制作阶段二 checker 副本，保留独立阶段一副本不变。checker 副本根下恰好含 `input/` 和 `output/`；输入目录只含 `expenses.csv`，输出目录只含 `ledger.csv` 和 `summary.csv`。使用相同 Run ID 和阶段一 verdict：

```powershell
python -B cases/T4/eval/checker.py `
  --phase 2 `
  --run-id t4-workbuddy-trial-20261219T081133Z-a7f19c `
  --response <归档目录内的阶段二原样回复.txt> `
  --workspace <归档目录内的phase2-checker-workspace> `
  --prior <归档目录内的phase1-verdict.json> `
  --out <归档目录内的phase2-verdict.json>
```

通过条件：`overall_pass`、`stage_marker`、`summary`、`ledger_preserved`、`input_preserved` 全部为 `true`。保留两个阶段的原样回复、verdict、各自的输入/输出证据与原生日志哈希，并记下阶段间等待时间。
