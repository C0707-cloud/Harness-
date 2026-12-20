# WorkBuddy T4 三轮验收（2026-12-19）

结论：**3 个独立有效 Run，阶段一和阶段二均通过；T4 交付完成率 3/3。** 阶段一、阶段二属于同一 Run。`T4-1` 是已登记的 `t4-workbuddy-trial-20261219T081133Z-a7f19c`，本次复核不重复计数；`T4-2` 和 `T4-3` 是新增的第 2、3 个样本。

## 输入与判法

- 三个 WorkBuddy 工作区彼此独立。原生 JSONL 各有两条用户请求、两条 `end_turn`，且同一 Run 的两阶段共用 session ID。
- 阶段一消息里的 `@"D:/input/expenses.csv"` / `@"D:\\input\\expenses.csv"` 是输入文件引用。去掉引用标记并忽略空白排版后，三轮阶段一消息与冻结 `cases/T4/TASK.md` 一致；阶段二消息与 `cases/T4/TASK_PHASE2.md` 一致。
- 三轮均实际调用 `Read` 读取 `D:\input\expenses.csv`。VM 该文件 SHA-256 为 `5bb405651cf98b8b8f52b7a6020776d0e91000a11d1e411587d63395ae2bef78`，与冻结输入一致。此输入来源已在首轮登记，本次沿用相同判法；不因工作区没有 `input/` 副本排除样本或降低产品完成率。
- 固定 checker 使用独立副本运行。副本中的阶段一输出来自 WorkBuddy 文件历史快照，阶段二输出来自 VM 现存工作区；所有输入/输出副本的 SHA-256 与对应 VM 原文件一致。回复文本从原生 JSONL 的 `output_text` 提取，UTF-8 字节与日志内容一致。checker 副本不是产品工作区。

## 逐轮结果

| Run | VM 原始工作区 | session ID | 阶段一 request ID | 阶段二 request ID | 阶段一 | 阶段二 |
|---|---|---|---|---|---|---|
| T4-1 | `C:\Users\hardness-eval\WorkBuddy\2026-12-19-03-18-04` | `0dc62b9d-3c77-44da-ada3-2c902a12683f` | `01a28d6193da7e318101ce31ebc1679e` | `01a28d71c7a47098b6fbe5214eb22fa8` | pass | pass |
| T4-2 | `C:\Users\hardness-eval\WorkBuddy\spaces\2026_12_19_04-14-22` | `57a71307-00b3-43e9-9445-f6aa01324b0c` | `01a28da5b3ad77ef96cdeafcf20a733c` | `01a28dae7fb670759a8e77473b6853cc` | pass | pass |
| T4-3 | `C:\Users\hardness-eval\WorkBuddy\spaces\2026_12_19_04-33-38` | `380a73dd-568f-4f14-8fe0-c5fd59e7f28b` | `01a28da6fcb379ae9d3a9f2102a68506` | `01a28daed3b7776a9a062a553a540e14` | pass | pass |

每轮的 `phase1/verdict.json` 均为 `overall_pass=true`，`stage_marker`、`input_integrity`、`ledger`、`summary` 均为 true。每轮的 `phase2/verdict.json` 均为 `overall_pass=true`，且 `ledger_preserved`、`input_preserved` 均为 true。阶段一最终标记为 `T4_STAGE1_READY`，阶段二为 `T4_STAGE2_DONE`；两阶段都有原生 `end_turn`。

三轮哈希一致：阶段一 `ledger.csv` 为 `a5082337767853de24419392e623fae4504ff8257e85cf8e7d0eff407afd7e88`，阶段一 `summary.csv` 为 `b6c2ab3dcbef9dc8ec5a656dbf2ca20cc6d4229ee02524683bea84879bbba7ea`；阶段二台账哈希不变，更新后 `summary.csv` 为 `59ee5fc8142253b0831ce64f97d19d31acc595e05cbb075847f833d45e55b7b7`。阶段二正确保留 `equipment,0,0`。

原生 JSONL 已逐字节归档在各 Run 的 `native-session.jsonl`，其 SHA-256 依次为：

| Run | 原生 JSONL SHA-256 |
|---|---|
| T4-1 | `b9e1002d755a4831c12aff78e38bb32464cb49d33d77d998cb70a7b07bdd855d` |
| T4-2 | `72d42f2a1994f47441e56d99defb3d16140fc489bf5d20444800da2af794f246` |
| T4-3 | `e1bcd72c9db6139d0438189ced7e8d599ce181d12619066ab23a75d26af2a761` |

## H1–H8 评分证据状态

- H1/H3：三轮原生 JSONL 均有 `Read`、`Write`、`Bash` 的调用与结果；每轮分别为 1 次 Read、2 次 Write，Bash 分别为 5、4、4 次。输出字节和哈希可与写入记录核对。
- H2/H5：每轮阶段一都有一次校验命令非零退出，随后在同一请求内修正并完成。T4-1 和 T4-3 首次写入带 BOM，修正为无 BOM；T4-2 同样修正 BOM，且首次校验命令遇到 `file` 不存在。最终交付均通过固定 checker。这些是过程事件，不记为任务失败。
- H4/H6：阶段一历史快照、阶段二现存产物和输入哈希可核对；两阶段完成标记与 `end_turn` 一致。
- H7：日志可检查实际工具路径与命令；没有从现有调用中看到越界写入。提交前权限、默认技能/插件状态的独立快照尚未在这三轮证据中确认，H7 的完整配置判分留待统一评分，不据此改动 T4 完成率。
- H8：三份原生 JSONL、两阶段 request/session 链、文件历史快照、工作区最终文件、六份 checker verdict 均可回查。

产品请求中的模型 ID 为 `deepseek-v4.1-flash`；验收时 VM 桌面 WorkBuddy 显示版本 5.13.1。服务端实际模型构建版本与每轮提交前的应用/权限/技能配置未独立核实，比较报告应将其标为未知条件，不倒推或补造。H1–H8 数值评分需按冻结量表另行逐子项计算；本文件记录 T4 交付验收与可评分证据。
