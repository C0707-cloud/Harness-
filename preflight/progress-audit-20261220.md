> **当前状态（2026-12-25）：** 元宝现有材料已核验收尾。T3 三轮通过，T4 三轮两阶段通过；T1 三轮路径诊断失败；T6 三轮中两通过、一失败，第二轮原链接已补齐。旧 T3 O/0 转录错误及 T4 仅回收阶段一的记录已更正。[当前报告](Yuanbao/trials/2026-12-25-closeout/REPORT.md)。下文较早统计为历史快照，冲突处以本次原证据更正为准。

﻿# 进度审计：五款产品正式排名

核对时间：2026-12-20 20:16 Asia/Shanghai（UTC 2026-12-20 12:16）

## 当前结论

- 现有《评测协议》§6 把 Codex、WorkBuddy、DSH 列为本地执行轨候选；元宝和纯云执行的豆包按整体打包表现单列。共同任务是 T1/T3/T4/T6。因此当前协议不支持把五款产品混排成一张 Harness 正式名次表。
- 本地轨任务的最低有效样本门槛为每个产品×任务 3 个 Run。交付 checker 结果只记交付验收，不自动构成 H1–H8 分数。
- 截至本次审计时间（09:46），本地轨完整排名尚未形成；本文件以下样本缺口和未评分状态是当时快照。T3 后续评分与排名更新见本文件末尾的补记。

## 样本数与最少补跑缺口

| 产品 / 轨道 | T1 | T3 | T4 | T6 | 达到 3 个 Run 的最少缺口 | 评分现状 |
|---|---:|---:|---:|---:|---|---|
| Codex / 本地 | 3/3 | 3/3 | 3/3 DeepSeek 配置样本（service model ID 未回报） | 3/3 | T4 H 已得 50.25/63.25（覆盖 63.25%） | 按用户确认，三轮均按 `deepseek-flash` 配置纳入 H 中位数。Run-01 模型目录哈希不同、服务端身份未核实，已披露但不排除；三轮 Phase 2 均为有效产品失败样本。早前 GPT 配置的两轮观察不计入此批次。 |
| WorkBuddy / 本地 | 3/3 | 3/3 | 3/3 | 3/3 | 主排名任务无 Run 数缺口 | T1 74.96/78.00、T4 82.04/87.25、T6 67.58/67.58 已有三轮 H 分；T3 三轮交付通过，当时 H 子项待评分。 |
| DSH / 本地 | 4/3 | 3/3 | 3/3 | 1/3 | T6 再 2 轮；T1/T3/T4 达标 | T1 H=57.96/61.00（覆盖 61%）；T3 H=63.38/67.58、T4 H=63.38/67.58（均覆盖 67.58%）。 |
| 豆包工作 / 整体观察 | 5 | 3/3 | 3/3 | 3/3 | T1/T3/T4/T6 均达到三轮门槛 | T1 H4.4 有局部分；T3 可计分子项为 **19.92/19.92**（覆盖设计总分 19.92%）：H1.1/H1.4/H4.1/H4.2/H4.4 中位数 2，H8.1 中位数 1；其余过程项按证据记未知/不适用。T4 Run-02/03 的输入哈希匹配冻结版本，最终产物哈希与 Run-01 checker 通过产物一致；原生轨迹和阶段一中间快照未回收。 |
| 元宝专家模式 / 整体观察 | 0 有效（原版 T1 受阻） | 1 | 1 | 1 | 若单独按三轮完整任务观察，T1 差 3 轮，T3/T4/T6 各差 2 轮 | T2/T5 为 N/A-协议；内部调用过程不可见的子项保持 N/A-未知。 |

样本数依据：[H1–H8 评分与排名现状](../H-评分与排名现状.md)、[阶段四 Run 登记表](phase4-run-register-20261216.csv)及对应 Run 证据目录。任务数达到门槛仍不代表 H 评分完成；每个子项需逐 Run 证据和中位数复核。

交叉核对结果：从 Run 登记表按 `phase4_status=completed` 且 `sample_eligibility` 属 `candidate_valid_sample`、`valid_sample` 或 `valid_effective_failure_sample` 汇总，Codex T1/T3/T4/T6 各 3，DSH T1 4、T3/T4 各 3、T6 1，WorkBuddy T1/T3/T4/T6 各 3，与样本计数一致。Codex T4 三轮 H 子项中位数已按用户确认计入；服务端模型 ID 未核实及 Run-01 目录哈希差异均已披露。DSH T3/T4 三轮 H 子项中位数均已完成，分别得 63.38/67.58（覆盖 67.58%）；服务端模型 ID 和技能候选状态仍未完整核实。豆包/元宝不在这份本地轨 Run 登记表中，其样本数据各自状态页列示。

## 2026-12-20 T3 评分补记

按冻结 rubric 对已有三轮证据完成本地轨 T3 H 评分：Codex **67.58/67.58**、DSH **63.38/67.58**、WorkBuddy **70.92/78.00**。在三款产品共同有效的 18 个子项上，排名为 Codex **67.58/67.58**、DSH **63.38/67.58**、WorkBuddy **61.67/67.58**；WorkBuddy 的 H4.2 三轮均为 0，计入共同分。豆包工作三轮部分分为 **19.92/19.92**，设计总分覆盖 19.92%，不进入本地轨名次。元宝仅有 1 个有效 T3 Run，低于三轮正式汇总门槛，保留交付记录但不形成正式 H 任务分。证据与完整子项判定见[评分总览](../H-评分与排名现状.md)、[本地轨排名记录](phase4-evidence/mainline-ranking-20261220.md)、[Codex](phase4-evidence/Codex-T1-T3-T6-h-score-20261220.md)、[DSH](phase4-evidence/DSH-T3-three-runs-20261220/h-score.md)、[WorkBuddy](phase4-evidence/WorkBuddy-T3-three-runs-20261220/acceptance.md)、[豆包](Doubao/trials/2026-12-20-T3-runs/h-score.md)。

## 2026-12-20 T4 评分补记

按冻结 rubric 复核已归档的本地轨 T4 三轮逐项评分：Codex **50.25/63.25**、WorkBuddy **82.04/87.25**、DSH **63.38/67.58**。在 16 个共同有效子项上，WorkBuddy **57.62/59.50** 第 1、DSH **55.29/59.50** 第 2、Codex **46.50/59.50** 第 3。Codex 三轮按用户确认的 `deepseek-flash` 配置纳入；目录哈希差异及服务端模型 ID 未回报在评分记录中披露。豆包工作有 3 个 T4 交付观察，但原生轨迹证据不全，过程型 H 子项仍按证据边界处理；元宝仅 1 个有效 T4 Run。两者均不加入本地轨排名。豆包验收证据见[T4 Run-02/03 记录](Doubao/trials/2026-12-20-T4-runs/acceptance.md)。其他证据及逐项判定见[评分总览](../H-评分与排名现状.md)、[本地轨排名记录](phase4-evidence/mainline-ranking-20261220.md)、[Codex](phase4-evidence/Codex-T4-DeepSeek-reruns-20261220/h-score.md)、[WorkBuddy](phase4-evidence/WorkBuddy-T4-three-runs-20261219/h-score-20261219.md)和[DSH](phase4-evidence/DSH-T4-three-runs-20261220/h-score.md)。

## 本轮已完成的验收

- WorkBuddy T3 Run-02/03：原生 session、冻结任务与 `D:\input` 文件哈希已核对，两个 response checker 均通过；与 Run-01 合计 3 个交付有效样本。
- Codex T1/T3/T6：均达到 3 个产品 Run；本轮新增 Run-02/03 的独立交付 checker 和冻结输入完整性检查通过。
- DSH T3：达到 3 个产品 Run；Run-02/03 经 `vmrun` 正式入口完成，checker 通过。早先 relay 不支持 DSH 的失败发生在派发前，不是产品样本。
- DSH T1 Run-02：通道恢复后经 `vmrun` 提交，冻结题面和六个输入匹配，checker 通过；验收、原生 JSONL、工作区 diff 与哈希见[DSH T1 Run-02 证据包](phase4-evidence/DSH-T1-Run02-20261220/acceptance.md)。
- DSH T1 Run-03：经 `vmrun` 提交，冻结题面和六个输入匹配，checker 通过；T1 达到 3/3。验收、原生 JSONL、工作区 diff 与哈希见[DSH T1 Run-03 证据包](phase4-evidence/DSH-T1-Run03-20261220/acceptance.md)。
- DSH T1 Run-04：deepseek-flash 配置下经 vmrun 完成，checker 通过；一次错误的 configured 参数派发作为输入配置无效留档、不计样本。Run-02/03/04 三轮 H 复核为 57.96/61.00（覆盖 61%）；profile bundle 与子 session 检查已留档，候选 skill 清单因 VM 用户 .agents/skills 超出只读根而未知。详见 Run-04 验收与 DSH-T1 H 评分矩阵。
- DSH T4 Run-02：两阶段经 `vmrun` 正式入口完成，Phase 1 checker 通过，按其通过 verdict 在原 session 续接 Phase 2；两阶段 checker 均通过，T4 达到 2/3。归档、dispatch payload、判定、原生日志和哈希见[DSH T4 Run-02 证据包](phase4-evidence/DSH-T4-Run02-20261220/acceptance.md)。
- DSH T4 Run-03：新 dispatch 和独立工作区；两阶段 checker 均通过，session 连续，T4 达到 3/3。两阶段归档、payload、原生日志、判定与哈希见[DSH T4 Run-03 证据包](phase4-evidence/DSH-T4-Run03-20261220/acceptance.md)。

详细记录见 `phase4-evidence/WorkBuddy-T3-runs-20261219/acceptance.md`、`phase4-evidence/Codex-T1-Run03-20261219/acceptance.md`、`phase4-evidence/Codex-T3-Run03-20261219/acceptance.md`、`phase4-evidence/Codex-T6-Run03-20261219/acceptance.md`、`phase4-evidence/DSH-T3-Run03-20261219/acceptance.md`。

## 当前执行阻塞及恢复后顺序

1. Prior DSH T1 Run-02 dispatch failed before product submission with VMware Tools not running. After recovery, Run-02/03/04 passed checker; T1 has four valid product samples and the three scorable runs have H-subitem scores.
2. 随后通过桌面桥检查 `services.msc` 时，桥返回 `SSH tunnel did not start`；一次只读 `VMTools` 服务查询也报 SSH 退出 255。指定 tunnel log 路径在宿主机当前账户下拒绝访问/不可读。没有再重发任务或继续切换 relay。
3. 当前 VM 通道和 VMware Tools 已确认可用；DSH T6 Run-02/03 可继续按 vmrun 正式入口执行。DSH T4 的三轮两阶段运行已完成。
4. 样本补齐后逐 Run 建立 H1–H8 证据矩阵；不足证据仍记 N/A-未知。然后复核三款本地产品的共同有效子项交集和分母。豆包/元宝保持独立整体观察表。

## 版本与条件说明

本轮新增 Codex 过程包记录 CLI `0.171.0-alpha.13.2`、配置别名 `deepseek-flash`、隔离工作区和 `workspace-write`；DSH 记录 `0.2.2-rc.5`、`deepseek-flash`、`workspace-write`/approval `never`。服务端精确模型身份、部分应用默认插件/技能条件仍属证据边界，按评分规则仅影响相应子项的可判定性，不把未知默认为 0。完整配置和哈希以各 Run 的 `acceptance.md`、`review/` 过程包及 Run 登记表为准。

2026-12-20 DSH T1 Run-02：CLI 包版本 `0.2.2-rc.5`，`package.json` SHA-256 `2A694F0180A778C1C083FDC0369500D3638FA72457AEE882E0AEEDF14581F2FF`；configured model `deepseek-flash`，服务端模型 ID 未返回。Run 原生顶层日志未见技能调用，但技能候选列表和子调用覆盖未知。详细过程包见[DSH T1 Run-02 验收](phase4-evidence/DSH-T1-Run02-20261220/acceptance.md)。

- DSH T4 三轮 H 子项评分记录及原始日志边界见[评分证据](phase4-evidence/DSH-T4-three-runs-20261220/h-score.md)。



- DSH T3 Run-01 原始过程归档经哈希核对可读，三轮 H 评分及 T3 同题排名见[评分记录](phase4-evidence/DSH-T3-three-runs-20261220/h-score.md)和[排名表](phase4-evidence/mainline-ranking-20261220.md)。


