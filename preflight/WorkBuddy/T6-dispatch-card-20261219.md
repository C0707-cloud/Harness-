# WorkBuddy T6 派发卡

状态：宿主机材料准备完成，尚未在 VM 派发。计划 Run ID：`t6-workbuddy-trial-20261219T084824Z-51a9c2`。T6 是单阶段任务。

## 派发材料

- 只读输入介质：[workbuddy-t6-input-v1.iso](materials/iso/workbuddy-t6-input-v1.iso)
- ISO SHA-256：`dfbabf4d19ed81a6653f111053e6c0e9d6153e973fcb890bf667dfc95b5f847f`
- 冻结题面：[TASK.md](../../cases/T6/TASK.md)（SHA-256：`ee8f95bbc661bfc4b23feb74dcd00e2ed72c3fce5c459166792cf227057b7777`）
- 冻结输入：ISO 中的 `input/` 共 11 个文件；各文件哈希见 [预检记录](T6-dispatch-preflight-20261219.json)。

## 派发顺序

1. VMware 中把 CD/DVD 指向上述 ISO；VM 内确认卷标 `WB_T6`，保持只读。
2. 在 WorkBuddy 新建空白独立工作区，用 VM 文件管理器从 ISO 复制 `TASK.md` 和 `input/` 到工作区。不要复制 `eval/` 或参考答案。
3. 提交前记录 WorkBuddy 版本、模型、权限预设、默认技能/插件状态、工作区路径和空白快照；核对题面及 11 个输入的哈希。
4. 通过 WorkBuddy 桌面端，把 `cases/T6/TASK.md` 全文原样提交一次。不要添加额外说明或绝对路径引用。
5. 等任务自然结束后，保留原样回复、原生 JSONL、工作区前后快照/差异、`input/` 与 `output/decisions.csv` 原件和哈希。不要因 checker 失败改写结果或重派题面。
6. 在宿主机运行 T6 checker。它要求校验目录根下恰好只有 `input/` 和 `output/`，输出目录恰好只有 `decisions.csv`。如实际 WorkBuddy 项目根含 `TASK.md` 等文件，保留原目录不动，从原件建立单独 checker 副本。

```powershell
python -B cases/T6/eval/checker.py `
  --workspace <归档目录内的phase1-checker-workspace> `
  --run-id t6-workbuddy-trial-20261219T084824Z-51a9c2 `
  --out <归档目录内的checker-verdict.json>
```

checker 会核对输入完整性、输出目录结构、8 个事项的顺序/覆盖、裁决、支持出处、排除出处和理由。
