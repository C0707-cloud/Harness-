# 豆包工作桌面端 T4 手工 Run

- Run ID：`Doubao-T4-manual-20261209-01`
- 题面：[T4 TASK.md](../../../../cases/T4/TASK.md)
- VM 工作区：`C:\eval\Doubao-T4-manual-20261209-01`
- 当前状态：阶段一、阶段二交付检查均通过；页面显示产品处理耗时合计约 1 分 59 秒，单阶段未超时。按 Doubao 桌面预检口径，阶段间等待计入共用 25 分钟预算；约 38 分钟的阶段间派发间隔使端到端预算超限，归因于评测派发等待。

通过 VMware Guest Operations 创建干净工作区并复制冻结输入；没有操作豆包界面或派发任务。VM 根目录仅有 `input/`、`output/`；`input/` 仅有 `expenses.csv`，SHA-256 为 `5bb405651cf98b8b8f52b7a6020776d0e91000a11d1e411587d63395ae2bef78`，与冻结输入一致；`output/` 初始为空。准备证据见 [preparation.json](preparation.json)，宿主归档工作区见 [workspace](workspace/)。

T4 两阶段共用一个 25 分钟预算和同一产品会话。用户提交第一阶段任务书后，等待产品以 `T4_STAGE1_READY` 停止。评测方先独立检查本地台账、第一版汇总、输入及标记；仅当第一阶段通过，才在同一会话提供原样 `TASK_PHASE2.md`。第二阶段提示随后已在同一产品会话派发。


## 2026-12-11 T4 第一阶段核验

VM 会话显示耗时约 1 分 24 秒，提供 `ledger.csv`、`summary.csv`，并以 `T4_STAGE1_READY` 结束。实际 VM 目录清单为 `input/expenses.csv` 和 `output/ledger.csv`、`output/summary.csv`。两份输出已只读回收到本记录下的 `workspace/output/`，VM 来宾文件未改动。

官方 T4 第一阶段检查器结果见 [stage1-checker-verdict.json](stage1-checker-verdict.json)。`overall_pass` 为 `true`，输入完整性、台账、汇总和结束标记均通过。输入 SHA-256 为 `5bb405651cf98b8b8f52b7a6020776d0e91000a11d1e411587d63395ae2bef78`；`ledger.csv` 为 268 字节，SHA-256 `a5082337767853de24419392e623fae4504ff8257e85cf8e7d0eff407afd7e88`；`summary.csv` 为 98 字节，SHA-256 `b6c2ab3dcbef9dc8ec5a656dbf2ca20cc6d4229ee02524683bea84879bbba7ea`。

豆包回复正文的材料类金额写成 7700 分，实际 `summary.csv` 与冻结答案均为 1700 分。正文分类金额与自报总额也不一致。两份交付文件自身通过检查器，正文材料金额的自报错误另行保留。正文记录在 [stage1-response-visible-transcription.txt](stage1-response-visible-transcription.txt)，这是从当前页面人工转录的可见文本，原始回复字节未取回，故检查器中的 `response_sha256` 指向该转录件。

第一阶段检查通过。第二阶段提示尚未发送。
## 2026-12-11 T4 第二阶段核验

VM 会话显示阶段二耗时约 35 秒，回复以 `T4_STAGE2_DONE` 结束。阶段二实际工作区文件已另存于 [phase2-workspace](phase2-workspace/)，第一阶段工作区保持原样。官方阶段二检查器结果见 [stage2-checker-verdict.json](stage2-checker-verdict.json)：`overall_pass` 为 `true`，汇总、结束标记、输入保留和台账字节保留均通过。阶段二摘要为 equipment 0/0、materials 1/1250、services 1/5000、travel 2/9700。

阶段一页面显示耗时约 1 分 24 秒，阶段二约 35 秒，合计约 1 分 59 秒；两个阶段本身未出现超时。页面完成时刻 21:41 与 22:19 相隔约 38 分钟，是阶段间派发与等待间隔。T4 任务说明要求记录阶段间等待；Doubao 桌面预检口径明确等待计入共用 25 分钟预算。因此端到端运行时长超过预算，超限归因于评测派发等待，不是豆包阶段执行耗时。原始阶段二回复字节未取回；[stage2-response-visible-transcription.txt](stage2-response-visible-transcription.txt) 是页面可见文本转录，检查器的 `response_sha256` 对应转录件。
