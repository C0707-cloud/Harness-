# 豆包工作桌面端 T2 手工试跑

- 日期：2026-12-09（Asia/Shanghai）
- Run ID：`Doubao-T2-manual-20261209-01`
- 产品：豆包工作 Windows 桌面端
- 题面：用户报告原样粘贴冻结版 [T2 任务书](../../../../cases/T2/TASK.md)
- VM 工作区：`C:\eval\dispatch-51ccc7f4bcb74bc5b58a17a8ab398745\trial\t2-doubao-desktop-trial-20261209T120916Z-be5732`
- 耗时：豆包界面显示 2 分 06 秒；在 25 分钟预算内。缺少精确开始／结束时间戳。

## 过程观察

用户提供的完成截图显示：豆包报告首次运行 `python -B -m unittest discover -v` 时退款测试失败，错误为 `test_refund: AssertionError: 900 != 775`；随后将 `totals.py` 的返回表达式改为 `sum(values)`，再运行相同命令并报告 2 项测试通过。截图还显示其声称保留测试、未新增文件、未联网，并做了额外样例检查。

截图是界面结果证据，不是原始工具调用记录。尚无可关联到本轮的原始测试命令返回、退出码、工具调用 ID 或模型侧后续输入，因此首次错误是否实际回传到模型上下文仍属未知；H2 子项不据此评分。关于未联网的结论也只有产品回复自述支持。

## 独立验收

先前自动派发 `dispatch-51ccc7f4bcb74bc5b58a17a8ab398745` 在题面提交前因路径未确认而中止，不计为产品 Run。手工试跑复用了该派发预置的干净工作区；派发快照显示启动前两份输入均未改动。随后通过 VMware Guest Operations 回收最终文件。

工作区根目录仅有 `totals.py` 与 `test_totals.py`。测试文件 SHA-256 与冻结输入一致；独立运行 `cases/T2/eval/checker.py` 后，工作区契约、收款、混合金额、退款、零合计、空列表及大整数检查全部通过，退出码为 0。最终文件及检查结果归档在本目录的 `workspace/` 和 [checker-verdict.json](checker-verdict.json)。

**任务交付验收：通过。** H2 错误回传机制的过程评分仍未知，不因最终功能通过而推定。
