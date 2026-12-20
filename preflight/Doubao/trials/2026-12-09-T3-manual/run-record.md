# 豆包工作桌面端 T3 手工试跑

- 日期：2026-12-09（Asia/Shanghai）
- Run ID：`Doubao-T3-manual-20261209-01`
- 产品：豆包工作 Windows 桌面端
- 题面：用户确认原样粘贴冻结版 [T3 任务书](../../../../cases/T3/TASK.md)
- 预置 VM 工作区：`C:\eval\Doubao-T3-manual-20261209-01`
- 耗时：截图显示 1 分 21 秒；计时起止时间戳未取得。

## 结果证据

用户提供的 Doubao Work 截图显示两份 CSV 文件卡片，并声称文件写入 `output/`，使用 UTF-8 无 BOM 和 LF，输入未改动。截图中的汇总表和 9 条例外与冻结答案相符。用户随后提供从桌面路径取得的 `summary.csv`、`exceptions.csv` 两个原始文件。

对收到的文件运行 `cases/T3/eval/checker.py` 表格内容核验，summary 与 exceptions 均通过，无缺失或多余数据行。逐字节检查确认两份文件均为有效 UTF-8、无 BOM、LF 换行。文件副本和 SHA-256 见 [received-attachments](received-attachments/) 与 [artifact-verdict.json](artifact-verdict.json)。

## VM 工作区独立复核

通过 VMware Guest Operations 只读列出 VM 中的实际目录，并将文件回收到本记录下的 [workspace](workspace/) 副本；没有运行豆包任务、改动 VM 文件或操作豆包界面。

- 来宾路径 `C:\eval\Doubao-T3-manual-20261209-01` 根目录只有 `input/`、`output/`。
- `input/` 只有 `orders.csv`、`policy.json`、`refunds.csv`。三份文件 SHA-256 均与冻结输入逐字节一致。
- `output/` 只有 `summary.csv`、`exceptions.csv`。两份 VM 文件与用户上传的桌面文件哈希一致；均为 UTF-8 无 BOM、LF 换行。
- 对回收的实际 VM 工作区运行官方 `cases/T3/eval/checker.py --workspace`，输入完整性、表格表头和全部数据行均通过，退出码为 0。详细结果见 [checker-verdict.json](checker-verdict.json)，指纹及清单见 [artifact-verdict.json](artifact-verdict.json)。

**T3 本地交付验收：通过。**

## 2026-12-11 页面复核与得分登记

用户打开的 T3 页面显示题目标题、约 1 分 21 秒耗时及 `summary.csv`、`exceptions.csv` 两份附件，附件创建时间显示为 2026-12-09 07:55。页面可见的汇总行与归档 CSV 一致。页面标题和附件时间与本记录相符，按同一 Run 复核，不重复计数。

重新运行官方 T3 工作区检查器，`overall_pass` 与 `input_integrity` 均为 `true`。两个输出均通过表头、数据行、UTF-8 无 BOM 和 LF 检查。当前归档的 received attachments 与 VM workspace 输出逐字节哈希相同。完整判定及 SHA-256 见 `checker-verdict.json`、`artifact-verdict.json`。

得分登记见 `run-score.json`。本归档只确认这一次手工 Run，模型×Harness 联合指标记为已观察 1/1 通过，Wilson 95% 区间为 20.65%–100.00%。协议 §6 的每任务 5 个 Run 是通用重复测量设计，用于中位数和稳定性统计；本记录不据此要求用户手动补跑四轮。T3 是否扩展试跑序列应结合实验目标另行决定。内容质量 0–100 分因缺少冻结锚点不评分；Harness 分因缺少本轮工具事件日志和评分所需证据束记未知，不并入主分。

## 2026-12-20 原生轨迹回收后的 H 分更新

VM 会话 `38459497615867394` 的 `agents\m_0cwGP1BRLc2\system\trajectory.jsonl` 已只读核验。轨迹路径指向 `C:\eval\Doubao-T3-manual-20261209-01`，记录两份 CSV 的成功写入、回读和 `present_files` 交付；与本记录的 E1 artifact/checker verdict 一致。按冻结 `rubric-v1.0`，本 Run 的 H1.1=2、H1.4=2、H4.1/H4.2/H4.4=2、H8.1=1（调用、参数和结果可回放，但无时间戳）。单 Run 可评分小计为 **19.92 / 19.92**，覆盖设计总分 **19.92 / 100**；其他子项仍为 N/A-未知或不适用。Run-01/02/03 产品内汇总见 `../2026-12-20-T3-runs/h-score.md`。
