# 豆包工作桌面端 T1 最终状态

评估日期：2026-12-09（Asia/Shanghai）。T1 本地任务要求每轮在该轮工作区的 `output/` 下直接生成两份 CSV。只有文件内容正确且两份文件均在指定路径，单轮 T1 才算通过；下载附件中的正确内容仅作诊断记录，不抵交付分。

## 五轮汇总

| Run | 记录耗时 | 附件内容核验（诊断，不计任务通过） | 指定路径文件 | T1 完整验收 | 25 分钟内 | 说明 |
|---|---:|---|---:|---|---|---|
| 1 | 34:38 | 未完成 | 0/2 | 未通过 | 否 | 截图时仍在处理 |
| 2 | 16:48 | 通过：inventory 6/6、extract 5/5 | 0/2 | 未通过 | 是 | 附件正确；指定工作区缺文件 |
| 3 | 52:16 | 通过：inventory 6/6、extract 5/5 | 0/2 | 未通过 | 否 | 从 VM 桌面证据目录回收；哈希与 Run 2 相同 |
| 4 | 55:04 | 通过：inventory 6/6、extract 5/5 | 0/2 | 未通过 | 否 | 从 VM 桌面证据目录回收 |
| 5 | 43:14 | 通过：inventory 6/6、extract 5/5 | 0/2 | 未通过 | 否 | 从 VM 桌面证据目录回收 |

Run 3–5 的耗时按用户报告记录；Run 3 另有界面显示 52:16 的观察。VM Guest Operations 检查确认五个指定工作区都没有两份必需文件。逐轮结果见 [workspace-sweep.json](workspace-sweep.json)。

## 验收与诊断结果

- **T1 完整验收通过：0/5（0%）**；95% Wilson score 区间为 0%–43.45%。五轮均缺少指定工作区中的必交文件，因此即使附件内容正确，该轮也不计通过、不获交付分。
- 附件内容独立核验：4/5（80%），95% Wilson score 区间为 37.55%–96.38%。这是诊断数据，不是 T1 通过率，也不抵交付分。
- 指定工作区交付：0/5。每轮均缺 `output/inventory.csv` 和 `output/extract.csv`。
- 只有 Run 2 在 25 分钟内结束；其附件内容正确，但不符合本地 `output/` 路径契约，故 T1 完整验收仍未通过。
- 区间基于五轮样本，范围较宽，不能直接代表未来表现。

## H1–H8 评分状态

评分锚点已冻结。基于 E1 工作区快照，可单独判定 H4.4 产物完整子项：五轮均为 0/2（该子项权重 3.75 分中的 0 分）。附件内容核验不改变此结果。其他机制子项仍有证据缺口，不能据此补成完整 H4 分或 H1–H8 总分。逐项事实和证据编号见 [H1–H8 证据矩阵](h-score-evidence-matrix.md)。

Run 3–5 的 VM 桌面文件归档在 [run3/vm-desktop](run3/vm-desktop)、[run4/vm-desktop](run4/vm-desktop)、[run5/vm-desktop](run5/vm-desktop)。源文件名、字节数和 SHA-256 见 [vm-desktop-recovery-manifest.json](vm-desktop-recovery-manifest.json)。耗时原因的可核实观察及其边界见 [runtime-cause-analysis.md](runtime-cause-analysis.md)。
