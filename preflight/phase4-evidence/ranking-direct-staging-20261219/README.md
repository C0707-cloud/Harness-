# 排名补跑文件索引

VM 文件根目录：`C:\eval`。按“题目 → 产品 → 轮次”查找，例如 `C:\eval\T3\WorkBuddy\Run-02`。本批文件已直接复制进 VM，未挂载 ISO。

每个 Run 目录包含冻结 `TASK.md`、原始 `input.zip`、展开的 `input\` 文件和空 `output\`。T4 另含 `TASK_PHASE2.md`；只在该 Run 阶段一通过后，再于同一产品会话提交该文件。

## 已备槽位

| 题目 | 产品及轮次 |
| --- | --- |
| T1 | Codex Run-02/03；DSH Run-02/03；Yuanbao Run-02/03 |
| T3 | Codex Run-02/03；DSH Run-02/03；WorkBuddy Run-02/03；Doubao Run-02/03；Yuanbao Run-02/03 |
| T4 | Codex Run-02/03；DSH Run-02/03；Doubao Run-02/03；Yuanbao Run-02/03 |
| T6 | Codex Run-02/03；DSH Run-02/03；Doubao Run-02/03；Yuanbao Run-02/03 |

共 32 个独立 Run 目录、234 个文件。Codex、DSH、WorkBuddy 是本地 Harness 主排名产品；豆包、元宝用于单列的整体产品观察。每个适用的产品×题目目标为 3 轮，已经计数的轮次没有重复准备。已有轮数来自阶段四台账、豆包与元宝既有记录；失败结果在输入符合协议时仍计入样本。WorkBuddy T3 的历史可比性备注仍沿用原台账。

## 核验

每个 Run 的 VMware Guest Operations 文件复制调用均成功。VM 侧只读 SHA-256 抽查了 T1/T3/T4/T6 的题面和 ZIP，以及 T4 阶段二题面，共 9 项，均与冻结源匹配。完整复制路径、源哈希和每轮清单见同目录下的批次 JSON。
