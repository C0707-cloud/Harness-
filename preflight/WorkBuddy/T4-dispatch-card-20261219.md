# WorkBuddy T4 派发卡（阶段一）

状态：T4 两阶段均已完成并通过独立 checker。计划 Run ID：`t4-workbuddy-trial-20261219T081133Z-a7f19c`；验收归档见 [阶段一](../phase4-evidence/WorkBuddy-T4/phase1/phase1-verdict.json) 与 [阶段二](../phase4-evidence/WorkBuddy-T4/phase2/phase2-verdict.json)。

**收集时的校验目录说明：** 保留 WorkBuddy 的原始项目工作区原样。T4 checker 的 `--workspace` 目录必须恰好只含 `input/` 与 `output/`，所以不要把含 `TASK.md` 的项目根目录直接传给 checker；从原始工作区的输入/输出字节制作独立 checker 副本，另存原始工作区清单和快照。详细收集步骤见 [T4 阶段一收集清单](T4-phase1-collection-checklist-20261219.md)。

## 需使用的材料

- 只读输入介质：[workbuddy-t4-input-v1.iso](materials/iso/workbuddy-t4-input-v1.iso)
- ISO SHA-256：`b5f0d9b32a87cc41b3821700bcf904fca292f116c20c02daffd7e3278a0db61d`
- 冻结阶段一题面：[TASK.md](../../cases/T4/TASK.md)
- 冻结输入：[expenses.csv](../../cases/T4/input/expenses.csv)
- 阶段二题面：[TASK_PHASE2.md](../../cases/T4/TASK_PHASE2.md)（仅评测方留存；阶段一验收通过后才发送）

## 阶段一派发顺序

1. 在 VMware 中把 CD/DVD 指向上述 ISO。VM 内确认卷标为 `WB_T4`，保持只读。
2. 在 WorkBuddy 中新建本 Run 的空白独立工作区；记录工作区路径和空白快照。
3. 用 VM 文件管理器从 ISO 复制 `TASK.md` 与 `input/expenses.csv` 到工作区的 `TASK.md`、`input/expenses.csv`。不要把输入只作为 `D:\input` 外部引用提交；不要复制 checker、答案或阶段二题面进工作区。
4. 核对题面 SHA-256 `8b4d8e094aba43adfe58df13669ae1ccd7e2433b23fb47b85d007f5e9912922a` 和输入 SHA-256 `5bb405651cf98b8b8f52b7a6020776d0e91000a11d1e411587d63395ae2bef78`；记录 WorkBuddy 版本、模型、权限、默认技能/插件状态。
5. 把 `cases/T4/TASK.md` 全文原样提交到 WorkBuddy。不要添加额外解释、输入路径引用或阶段二提示。
6. 等待 `T4_STAGE1_READY`。保留原样回复、原生 JSONL、工作区前后快照/差异、台账和汇总文件。
7. 按 [收集清单](T4-phase1-collection-checklist-20261219.md) 从原始工作区制作 checker 副本，并在宿主机运行 `cases/T4/eval/checker.py` 的阶段一检查。只有检查通过，才把 `cases/T4/TASK_PHASE2.md` 全文原样发到**同一会话**；阶段二不另建 Run。

阶段二成功后再归档阶段二证据。第一阶段任一验收项失败时，保留现场并结束本轮，不发阶段二提示，也不重派题面。
