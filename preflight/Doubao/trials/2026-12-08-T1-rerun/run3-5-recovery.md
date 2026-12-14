# Run 3–5 恢复检查

检查日期：2026-12-09（Asia/Shanghai）
产品：豆包工作桌面端，T1

## 检查结果

- 通过 VMware 来宾文件检查，Run 3、Run 4、Run 5 三个工作区的 `output/inventory.csv` 和 `output/extract.csv` 均不存在。
- VM 的 `Downloads` 目录中仅有 `inventory.csv` 和 `extract.csv` 这两份 T1 CSV。它们的 SHA-256 分别为 `f52ce4bd6ba848de1a0642e3276f2f07cb430a333031e5f9ef1a2ef6ebe50889`（155 字节）和 `604f44978a329e2d1bafdd44a3a6c3033648f6f872f41eba5f33cd554ecdc225`（113 字节），与已归档 Run 2 附件完全一致；没有发现可归属 Run 3–5 的新下载文件。
- 查看 VM 前台时显示的是元宝界面，不是豆包工作。因此未打开或操作该界面，也无法据此确认豆包会话中是否仍保留回复或附件。

## 归档结论

本次没有恢复到 Run 3–5 的独立产物。Run 3–5 的工作区交付判定为失败（两份必需文件均缺失）；原始回复及任务结束时间仍未归档。Downloads 中 Run 2 的重复文件没有被复制或重新标记为 Run 3–5 结果。Run 5 仍保留已有截图观察：30 分 41 秒时界面还在查找工作区文件。

要补齐回复证据，需回到豆包工作桌面端对应的 Run 3、4、5 会话查看其结束状态和附件；只有确认属于具体 Run 的附件才可单独归档。

## 2026-12-09 豆包会话复查

VM 前台确认是豆包工作。左侧 Run 3 项目下选中的「文件盘点与定向提取任务」会话显示已用时 52 分 16 秒，页面给出 `inventory.csv`、`extract.csv` 两个附件；可见回复称两份文件已写入 `output/`。但通过 VMware Guest Operations 再次检查 Run 3、4、5 的既定工作区后，三者的两份 `output/` 文件仍全部不存在。因而 Run 3 当前有可见完成回复和附件，但声称的工作区直接交付未获文件验证。附件卡片仍显示云端下载图标，本次未能通过界面回收文件或保存完整原始回复；Run 4、5 会话也未能切开检查。Run 3 的精确结束时间和独立附件内容仍待取证。

## 用户补交的 Run 3–5 结果（2026-12-09）

- Run 3：用户提供 `inventory (1).csv`、`extract (1).csv`，归属为第三轮。两文件已复制到 `run3/`，T1 检查器通过：盘点 6/6，定向提取 5/5，输入完整性通过。SHA-256 分别为 `f52ce4bd6ba848de1a0642e3276f2f07cb430a333031e5f9ef1a2ef6ebe50889` 和 `604f44978a329e2d1bafdd44a3a6c3033648f6f872f41eba5f33cd554ecdc225`，与 Run 2 附件完全相同。按用户提供的轮次归属记录为 Run 3；相同哈希本身无法区分来源轮次。
- Run 4：用户报告用时 55 分 04 秒，提供的两张截图可见完整 6 条 inventory 记录和 5 个 extract 键值，屏幕所示内容均匹配 T1 标准。未提供原始 CSV 字节或文件哈希。
- Run 5：用户报告用时 43 分 14 秒，提供的两张截图可见完整 6 条 inventory 记录和 5 个 extract 键值，屏幕所示内容均匹配 T1 标准。未提供原始 CSV 字节或文件哈希。
- Run 4、5 的截图核验记录见 `run4-5-visual-verdict.json`。截图可以支持可见表格内容正确，不能验证底层 CSV 编码、不可见数据或落盘路径。
- Run 3–5 均未在各自 VM 工作区 `output/` 中找到要求的两份文件。因此附件/截图内容正确与工作区直接交付失败分别记录。

## VM Downloads 恢复检查（2026-12-09）

此前通过 VMware Guest Operations 检查时，Run 3–5 工作区都没有必需输出文件。VM Downloads 中的 inventory.csv 和 extract.csv 哈希与 Run 2 一致，已登记在 vm-download-recovery/，未归到 Run 3–5。该次检查未发现其他完整 T1 CSV 下载或未完成的 .crdownload 文件。没有重启 VM，以保留当时的桌面和用户会话状态。

## VM 桌面证据恢复（2026-12-09）

用户随后将 Run 3–5 文件放入 VM 桌面 Doubao-run-evidence。通过 VMware Guest Operations 将六个 CSV 自动复制回项目；源文件名、大小和哈希记录在 vm-desktop-recovery-manifest.json。三轮均通过 T1 内容检查器：inventory 6/6、extract 5/5，结构、编码及输入完整性检查通过。Run 3 文件哈希与 Run 2 相同；Run 4 的 inventory 不同；Run 5 两个文件均不同。轮次归属依据为用户对 VM 桌面文件的标注。

随后再次检查各自指定工作区，Run 3、4、5 均缺少 output/inventory.csv 和 output/extract.csv。各轮 workspace verdict 保存在对应 runN/vm-desktop/ 目录。附件内容正确与直接写入工作区失败分别记录。