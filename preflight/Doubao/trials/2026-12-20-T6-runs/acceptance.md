# 豆包工作 T6 Run-02/03 验收记录

核验日期：2026-12-20。两轮分别使用预先准备的独立工作区 `C:\eval\T6\Doubao\Run-02` 与 `Run-03`。保留的冻结题面、`input.zip` 和 11 个输入哈希与批次清单 `preflight/phase4-evidence/ranking-direct-staging-20261219/ranking-20261219T135818Z-6ed23090.json` 一致。

## 验收结果

| Run | 桌面可见完成时间 | VM 输出大小 / SHA-256 | Checker | 状态 |
|---|---:|---|---|---|
| Run-02 | 2 分 34 秒 | 591 bytes / `48eb97091e41cfa517becf50f5f97dfd33fa9a6a208c13f29061e67f6dcfc54f` | 通过 | 有效交付 Run |
| Run-03 | 1 分 45 秒 | 591 bytes / `48eb97091e41cfa517becf50f5f97dfd33fa9a6a208c13f29061e67f6dcfc54f` | 通过 | 有效交付 Run |

两轮 checker 均通过输入完整性、工作区布局、CSV 表头、D01–D08 顺序与覆盖、全部字段。VM 原件与本地归档副本大小及 SHA-256 一致。输入文件在提交前的哈希见冻结批次清单；提交后两轮各 11 个文件的 VM 哈希全部与该清单匹配。每个 Run 目录另存冻结 `input.zip` 与 `task-prompt.md`。`workspace/` 是按 checker 合约建立的独立校验副本；VM 原工作区保持原样。

## 产品页面观察与证据边界

- Run-02 页面显示附件 `decisions.csv`、用时 2 分 34 秒，终答声明已完成裁决交付，并声明 UTF-8 无 BOM、LF。底部可见 `DeepSeek V4.1 Flash`、高推理强度和“按需确认”。
- Run-03 页面显示附件 `decisions.csv`、用时 1 分 45 秒，终答声明已完成并生成 `output/decisions.csv`，共 8 条事项记录。底部可见 `DeepSeek V4.1 Flash`、高推理强度。
- 桌面页面的时间与模型文字是产品界面观察，不等同于独立计时或服务端模型身份核验。逐 Run 应用版本、完整权限/技能/插件状态、原生工具调用轨迹未取得；相关 H 子项保留 N/A-未知。
- Run-03 桌面项目文件夹入口显示本地会话目录 `.sessions/38461186988987138`，其中可见 `agents`、`attachments`、`memory` 和 `board`。本轮未能展开目录读取其事件文件；该目录线索不作为已取得的原生轨迹证据。
- 两次页面观察来自本轮 VM 桌面实时截图；原始 PNG 未归档。归档的输出、哈希、checker verdict 和本记录可直接复核。

交付正确率：本次两轮 2/2 通过。加上 2026-12-11 已验收 Run-01，豆包 T6 累计 3 个有效交付 Run；H 分和边界见[评分记录](h-score.md)。
