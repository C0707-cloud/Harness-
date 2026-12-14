# 豆包工作桌面端 T6 Run 记录

- Run ID：`Doubao-T6-manual-20261211-01`
- 状态：豆包页面显示任务已完成；VM 文件已回收，官方检查器通过
- VM 工作区：`C:\eval\Doubao-T6-manual-20261211-01\workspace`
- 冻结题面副本：[task-prompt.md](task-prompt.md)
- 冻结题面 SHA-256：见 preparation.json

任务开始前已复制 T6 的 11 份冻结输入到 `input/`。初始工作区根目录只有 `input/`，`output/` 尚不存在；当时的逐文件输入回读和哈希见 [准备清单](preparation.json) 与 [初始 VM 回读](vm-input-readback/)。

以上是准备时的状态。后续豆包工作页面出现同一 T6 工作区的完成记录；本次归档按该页面和 VM 终态文件验收，不把稍后的桌面窗口识别失败误记为产品任务失败。

## 页面观察与运行结果

VMware 中的豆包工作页面标题为「T6 交付档案冲突裁决」，显示用时 1 分 57 秒及附件 `decisions.csv`；页面回复称 `output/decisions.csv` 已生成，编码为 UTF-8 无 BOM、LF。页面消息时间显示「今天 00:39」。本次页面观察是在 2026-12-11 13:52（Asia/Shanghai）进行；原始截图未作为文件保存，观察细节见 [页面观察记录](page-observation.json)。

通过 VMware Guest Operations 只读回收最终 VM 工作区及 11 份输入回读，目录清单和哈希见 [VM 目录布局](vm-workspace-layout.json) 与 [交付物清单](artifact-manifest.json)。VM 工作区根目录只有 `input/`、`output/`；`output/` 只有 `decisions.csv`；11 份输入均与冻结输入逐字节一致。

对归档的最终工作区运行官方 `cases/T6/eval/checker.py --workspace`，结果 `overall_pass=true`：交付表头、D01–D08 顺序与覆盖，以及 8 项的裁决、支持出处、排除出处和理由全部通过。`decisions.csv` 为 592 字节，SHA-256 为 `cb4b4bce2da101ca71d3228317b6573e9e7033706d9ad142e3755fbcbf8a1d04`，UTF-8 无 BOM、LF。详细结果见 [检查器判定](checker-verdict.json)。

**T6 交付验收：通过（1/1 已观察 Run）。** 联合完成率 Wilson 95% 区间为 20.65%–100.00%。这里登记单次已观察结果，不要求为满足通用五 Run 设计而机械补跑四轮。内容质量 0–100 分因无冻结锚点评分表不另造分数；Harness 分因没有本轮工具调用事件日志记为未知、不并入主分。得分字段和证据链接见 [得分记录](run-score.json)。

## 独立派发器预提交失败

2026-12-11 13:47:50 发起的一次官方桌面派发在 `locate_window` 阶段失败，`submission_verified=false`、`completion_verified=false`，未向豆包提交任务，因此不是第二个产品 Run，也不计作任务失败。完整派发请求、驱动评估、日志和回收包保存在 [派发尝试证据](dispatch-attempts/dispatch-8c605a47df96477a94c6ac8fff8c3d7d/)；该失败与页面中已完成的 T6 交付分开记录。
