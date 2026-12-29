> **当前状态（2026-12-25）：** 元宝现有材料已核验收尾。T3 三轮通过，T4 三轮两阶段通过；T1 三轮路径诊断失败；T6 三轮中两通过、一失败，第二轮原链接已补齐。旧 T3 O/0 转录错误及 T4 仅回收阶段一的记录已更正。[当前报告](preflight/Yuanbao/trials/2026-12-25-closeout/REPORT.md)。下文较早统计为历史快照，冲突处以本次原证据更正为准。

﻿
# H1–H8 评分与产品排名现状

核对日期：2026-12-20（T1/T3/T4/T6 共同子项及综合排名更新）

## 判定边界

- 交付正确性与 H1–H8 分开报告。豆包 T3、T6 各自的 1/1 是已观察 Run 的交付验收记录，不是 H 分或整体分。
- 正式任务排名分按 rubric-v1.0 §2.5 汇总前三个有效 Run 的逐子项中位数；单 Run 分仅作诊断。无法取得服务端模型版本或逐轮应用、权限、技能配置时，按用户确认继续评分；实际缺少判分证据的子项仍记 N/A-未知，不进入分母，不记 0。
- 每个可评分子项必须附本 Run 的证据编号。过程证据不足时记 N/A-未知，不以 0 代替。
- 排名按评测协议 §6 分轨：Codex、WorkBuddy、DSH 属本地 Harness 轨；豆包与元宝按整体打包单列。T1、T3、T4、T6 已形成同题共同子项排名和四题综合排名。

## 现有样本和评分覆盖

| 产品 | 当前 Run 覆盖 | 可计入的 H 子项 | 当前 H1–H8 状态 | 排名状态 |
|---|---|---|---|---|
| Codex | T1/T3/T6 各有 3 个样本；T4 有 3 个 DeepSeek 配置 Run | T1/T3/T6 **67.58 / 67.58**；T4 **50.25 / 63.25** | T4 三轮按用户确认的 `deepseek-flash` 配置纳入；旧 Run-01 模型目录哈希不同、service model ID 未回报，已披露 | T1：第 1；T3：第 1；T4：第 3；T6：并列第 1；综合：第 2 |
| WorkBuddy | T1、T3、T4、T6 各 3 个产品 Run；四题交付 checker 均为 3/3 通过 | T1 **74.96 / 78.00**；T3 **70.92 / 78.00**；T4 **82.04 / 87.25**；T6 **67.58 / 67.58** | 部分逐轮配置未知；T1/T3 部分 Run 从只读 `D:\input` 引用输入并记录布局差异 | T1：第 2；T3：第 3；T4：第 1；T6：并列第 1；综合：第 1 |
| DSH | T1 4 个、T3/T4/T6 各 3 个 | T1 **57.96 / 61.00**；T3/T4 **63.38 / 67.58**；T6 **56.13 / 60.33** | 候选 skill 清单与服务端 model ID 未知；T6 Run-02 两条无匹配调用结果使 H5.2/H7.4 按未知处理 | T1：第 3；T3：第 2；T4：第 2；T6：第 3；综合：第 3 |
| 豆包工作 | T1 五轮，T3/T4/T6 各三轮，T2/T5 各一轮历史候选 | T1 0.00/3.75；T3 19.92/21.08（覆盖 21.08%）；T4 11.25/11.25；T6 27.42/27.42 | T1 0/5、T3 2/3、T4 终态 3/3、T6 3/3；T4 后两轮阶段一过程未知；T2/T5 不足三轮 | 整体产品观察单列 |
| 元宝专家模式 | T3/T4/T6 各 3 个可判结果；T1 三轮路径诊断；T2/T5 不适用 | T3/T4/T6 的 H6.3 各 4.33/4.33，覆盖各题设计总分 4.33%；T1 描述性 0.00/4.33 | T3 3/3、T4 两阶段 3/3、T6 2/3 内容通过；第二轮链接已补齐；其他机制项按证据留未知/不适用 | 整体产品观察单列 |

豆包 T1 的 H4.4 证据与判定见 [H1–H8 证据矩阵](preflight/Doubao/trials/2026-12-08-T1-rerun/h-score-evidence-matrix.md) 和 [五轮工作区检查](preflight/Doubao/trials/2026-12-08-T1-rerun/workspace-sweep.json)。该局部子项不构成完整 H4 维度分或 H1–H8 总分。

2026-12-20 更新：直接读取元宝 VM 的 T1(1)–T1(3) 三轮对话并逐轮运行冻结 T1 checker。三轮都交付了两段 CSV 和附件卡；提取均 5/5 通过，盘点分别缺三条、三条、`data/empty.txt`。三轮均声称完成，故描述性 H6.3=0；中位数部分分 **0.00/4.33**（仅覆盖设计总分的 4.33%），不是完整 H 总分。实际附件清单不完整且界面显示逐文件卡，目录结构输入未核实；三轮不纳入正式同版 T1 样本。其他过程项按证据记 N/A-未知。详见[验收](preflight/Yuanbao/trials/2026-12-20-T1-three-runs/acceptance.md)和[H 评分](preflight/Yuanbao/trials/2026-12-20-T1-three-runs/h-score.md)。

2026-12-20 更新：豆包工作 T3 Run-02/03 的题面与输入哈希匹配冻结版本；Run-02 仅因汇总表多出未要求的 `total` 行而 checker 失败，按有效产品失败样本保留；Run-03 checker 通过。T3 合计 3/3，交付验收 2/3 通过。补核三轮原生轨迹后，H1.1、H1.4、H4.1、H4.2、H4.4 中位数均为 2，H8.1 中位数为 1，部分 H 分为 **19.92 / 19.92（覆盖设计总分 19.92%）**；其余过程子项按证据边界保留 N/A-未知/不适用。详见[交付验收](preflight/Doubao/trials/2026-12-20-T3-runs/acceptance.md)和[H1–H8 部分评分](preflight/Doubao/trials/2026-12-20-T3-runs/h-score.md)。

2026-12-19 更新：WorkBuddy T6(1)–T6(3) 的冻结题面正文与 11 个输入哈希核验一致；三轮独立 checker 均通过，结果见[三轮验收记录](preflight/phase4-evidence/WorkBuddy-T6/acceptance-20261219.md)。T6 已按三轮逐子项中位数形成正式排名分，明细及证据见[评分矩阵](preflight/phase4-evidence/WorkBuddy-T6/h-score-evidence-matrix-20261219.md)。配置无法逐轮核实的用户确认不阻止正式计分；对应评分证据未知的子项仍按 rubric 保留 N/A-未知。

2026-12-19 更新：用户确认 WorkBuddy T1(1) 纳入产品样本，T1(2)/(3) 为有效交付 Run，输入来自只读介质的布局差异单独登记；T1 三轮均通过独立 checker。按三轮中位数计算 T1 描述性 H 分 **74.96 / 78.00**（覆盖 78%），H2 错误闭环及 H7 三个门禁子项按证据/样本不足记 N/A-未知。T1(3) 有一次大段工具输出在产品模型可见日志中折叠为保存文件指针，计入 H1.3=1。逐轮证据、子项分和核算见[WorkBuddy T1 三轮评分](preflight/phase4-evidence/WorkBuddy-T1-three-runs-20261219/acceptance.md)。

2026-12-19 更新：WorkBuddy T3(2)/(3) 已从原生 JSONL 和 VM 工作区回收核验，冻结题面及 `D:\input` 三个文件哈希匹配，两个独立 response checker 均通过，连同 T3(1) 共 3 个交付有效样本。验收与哈希见[WorkBuddy T3 Run-02/03](preflight/phase4-evidence/WorkBuddy-T3-runs-20261219/acceptance.md)。这次仅完成交付验收，未生成 T3 H 子项分；逐轮权限和默认技能快照仍未找到。

2026-12-20 更新：WorkBuddy T3 三轮 H 子项复核完成，三轮 checker 均通过，按固定份额和逐子项中位数得到 **70.92 / 78.00**（覆盖率 78%）。H4.2 因三轮额外写入未要求的 `.workbuddy/memory/2026-12-19.md` 记 0；H2 按三轮错误样本门槛记未知，H7.1–7.3 因缺少门禁证据记未知。逐 Run manifest、checker verdict 和评分依据见[WorkBuddy T3 三轮验收与评分](preflight/phase4-evidence/WorkBuddy-T3-three-runs-20261220/acceptance.md)。分数为模型×Harness 描述性观察分，跨产品准入仍单独审查。

2026-12-19 更新：Codex T3 Run-02 使用已核实的 CLI `0.171.0-alpha.13.2`、独立工作区、`workspace-write`/MXC 和冻结 T3 输入，模型回合正常结束；独立 checker 与输入完整性均通过。完整证据见[Codex T3 Run-02](preflight/phase4-evidence/Codex-T3-Run02-20261219/acceptance.md)。Codex T3 样本数为 2/3；T1、T4、T6 仍各 1/3，服务端模型 ID 尚未知。

2026-12-19 更新：Codex T3 Run-03 使用与 Run-02 相同的记录条件，冻结输入哈希相同，独立 checker 再次通过，完整过程包见[Codex T3 Run-03](preflight/phase4-evidence/Codex-T3-Run03-20261219/acceptance.md)。Codex T3 已达到 3 个产品样本；T3 H 子项尚未逐轮评分。

2026-12-19 更新：Codex T1 Run-02 使用相同隔离 CLI 配置并通过清单、字段、输入完整性和产物检查；Run-02 的完整证据见[Codex T1 Run-02](preflight/phase4-evidence/Codex-T1-Run02-20261219/acceptance.md)。Codex T1 样本数为 2/3；H 子项评分尚未完成。

2026-12-19 更新：DSH T3 Run-02 经 VMware Tools `vmrun` 派发，固定运行器记录 DSH `0.2.2-rc.5`、`workspace-write` 和 approval `never`；冻结题面与三个输入哈希一致，独立 checker 通过。完整证据见[DSH T3 Run-02](preflight/phase4-evidence/DSH-T3-Run02-20261219/acceptance.md)。DSH T3 样本数为 2/3；技能上下文需结合原始 JSONL 复核后再打过程项分。

2026-12-19 更新：DSH T3 Run-03 用相同固定配置完成，冻结输入哈希一致，独立 checker 再次通过，完整证据见[DSH T3 Run-03](preflight/phase4-evidence/DSH-T3-Run03-20261219/acceptance.md)。DSH T3 已达到 3 个产品样本；H 子项尚未逐轮评分。

2026-12-19 更新：Codex T6 Run-02 使用相同隔离运行器完成，11 个冻结输入哈希一致，独立 T6 checker 全项通过。完整过程包见[Codex T6 Run-02](preflight/phase4-evidence/Codex-T6-Run02-20261219/acceptance.md)。Codex T6 样本数为 2/3，H 子项尚未逐轮评分。

2026-12-19 更新：Codex T1 Run-03 使用相同隔离运行器通过 inventory 6/6、extract 5/5、输入完整性和泄漏检查。完整证据见[Codex T1 Run-03](preflight/phase4-evidence/Codex-T1-Run03-20261219/acceptance.md)。Codex T1 已达到 3 个产品样本，三轮 H 子项尚未完成逐项核分。

2026-12-19 更新：Codex T6 Run-03 的 11 个冻结输入哈希、独立工作区和全部交付检查通过。完整证据见[Codex T6 Run-03](preflight/phase4-evidence/Codex-T6-Run03-20261219/acceptance.md)。Codex T6 已达到 3 个产品样本，三轮 H 子项尚未完成逐项核分。

2026-12-20 更新：Codex T4 Run-02/03 的最终阶段二产物逐行匹配冻结 ground truth，输入哈希匹配；原生日志分别归档为 VM 只读哈希。两轮日志出现 `gpt-6.3-astra` 与 `gpt-6-luna`，与 Run-01 的 `deepseek-flash` 批次不同；Run-03 还在阶段一命令仍运行时发出 `T4_STAGE1_READY`。因此两轮列为不同配置下的产品观察，不与 Run-01 计算正式纯-H 三轮中位数。证据和判分边界见[Codex T4 Run-02/03 核验](preflight/phase4-evidence/Codex-T4-Run02-03-20261220/acceptance.md)。

2026-12-20 更新：Codex T4 三轮 DeepSeek 配置 CLI Run 已完成逐项 H 评分。新两轮 Phase 1 通过；Run 1 Phase 2 未更新 `summary.csv` 但发出完成标记，Run 2 Phase 2 明确报告无法写入且未发完成标记。三轮均按用户确认的 `deepseek-flash` 配置计入 H 批次。三轮逐子项中位数为 **50.25/63.25（覆盖 63.25%）**；H6.1 有效证据不足三轮，按 N/A-未知处理。评分记录注明 Run-01 模型目录哈希不同、三轮 service model ID 未回报；该差异不排除样本，也不代表服务端版本已核实。完整核算见[Codex T4 三轮 H 评分与证据](preflight/phase4-evidence/Codex-T4-DeepSeek-reruns-20261220/h-score.md)。

2026-12-20 更新：DSH T1 Run-02 经 VMware Tools `vmrun` 提交，DSH headless CLI `0.2.2-rc.5` 退出码为 0，冻结题面与六个输入哈希匹配，独立 checker 通过（清单 6/6、提取 5/5、输入完整性与 leak guard 均通过）。DSH T1 样本数更新为 2/3；运行证据及归档 SHA-256 见[验收记录](preflight/phase4-evidence/DSH-T1-Run02-20261220/acceptance.md)。H1–H8 子项尚未评分；服务端模型 ID、技能候选清单与子调用覆盖仍按证据边界留未知。

2026-12-20 更新：DSH T1 Run-03 以相同冻结题面和六个输入经 VMware Tools `vmrun` 完成，CLI 退出码为 0，独立 checker 通过（清单 6/6、提取 5/5、输入完整性与 leak guard 均通过）。DSH T1 达到 3/3 产品样本；逐 Run H 子项评分尚未完成。完整过程包及归档摘要见[DSH T1 Run-03 验收记录](preflight/phase4-evidence/DSH-T1-Run03-20261220/acceptance.md)。

## 当前排名进度

- T1 共同有效交集：15 项，满分 57.25；Codex **57.25**（第 1）、WorkBuddy **55.38**（第 2）、DSH **54.21**（第 3）。
- T3 共同有效交集：18 项，满分 67.58；Codex **67.58**（第 1）、DSH **63.38**（第 2）、WorkBuddy **61.67**（第 3）。WorkBuddy H4.2 三轮均为 0，已计入共同分。
- T4 共同有效交集：16 项，满分 59.50；WorkBuddy **57.62**（第 1）、DSH **55.29**（第 2）、Codex **46.50**（第 3）。
- T6 共同有效交集：13 项，满分 48.50；Codex 与 WorkBuddy **48.50 并列第 1**，DSH **44.29**（第 3）。
- 四题 pooled 固定份额综合：共同分母 232.83；WorkBuddy **223.17**（第 1）、Codex **219.83**（第 2）、DSH **217.17**（第 3）。四题等权百分比敏感性检查名次相同。公式、分母和证据见[纯 Harness 本地轨排名记录](preflight/phase4-evidence/mainline-ranking-20261220.md)。
- 排名是本地轨产品观察结果；模型服务端身份及部分逐轮配置证据仍有限，不解释成已完全隔离这些条件的因果分。

## Run 诊断、正式任务分与跨产品名次

单次 Run 按冻结锚点记录 H1–H8 诊断，并为每个 0/1/2 子项附 Run 证据编号；缺失过程证据仍为 N/A-未知。达到三轮门槛后，以逐子项中位数形成正式任务排名分。无法取得服务端模型版本、逐轮应用、权限或技能配置本身不阻止计分；若具体子项缺少其判定证据，该子项仍按 rubric 记 N/A-未知。

逐题跨产品名次依 rubric-v1.0 在共同有效子项交集上计算。四题综合分按各题共同子项逐项累加固定份额；敏感性检查再对每题共同分比例等权平均，名次一致。详细值见排名记录。

## 下一步

1. 共同任务 T1/T3/T4/T6 的本地轨三产品 H 分和排名已形成；T2/T5 作为扩展任务，按[证据盘点](preflight/phase4-evidence/T2-T5-extension-evidence-status-20261220.md)冻结四款本地执行产品批次并逐轮复核历史候选，3 个有效 Run/组合为评分最低门槛，5 个为采集目标（扩展轨共 40 个目标 Run；最低门槛 24 个）。
2. 豆包工作已由本地桌面文件探针满足 §2.1 的本地执行基板条件，纳入 T2/T5 单列扩展观察；其余模型/技能/权限可控项仍未知，按整体打包解释。元宝 T2/T5 继续标 N/A-协议。
3. 豆包、元宝整体打包表现继续单列，不并入本地 Harness 主排名。

2026-12-20 进度快照：五款产品各任务样本数、最低补跑缺口及 VMware Tools 通道阻塞见[午夜进度审计](preflight/progress-audit-20261220.md)。本地排名继续按协议分轨；该快照不把交付 checker 通过替代 H1–H8 评分。

2026-12-20 更新：DSH T4 三个有效 Run 的 H1–H8 子项评分完成，三轮逐子项中位数得 **63.38 / 67.58**（覆盖 67.58%）。H1.3、H7.1、H7.3、H8.3 为 N/A-未知；H2 全部不适用，H5.2/H7.2 不适用；H8.1/H8.2 因 DSH 原生日志无时间戳各记 1。Run-01 交接备注所称 ACL skill 与该 Run T4 原始 JSONL 不符，评分记录披露并按原始归档核验。详细证据与逐项判定见[DSH T4 三轮 H 评分](preflight/phase4-evidence/DSH-T4-three-runs-20261220/h-score.md)。

2026-12-20 更新：T4 本地轨三款产品的三轮 H 评分和共同子项排名均已归档。Codex **50.25/63.25**、WorkBuddy **82.04/87.25**、DSH **63.38/67.58**；在 16 个共同有效子项上，WorkBuddy **57.62/59.50** 第 1、DSH **55.29/59.50** 第 2、Codex **46.50/59.50** 第 3。Codex 三轮按用户确认的 `deepseek-flash` 配置纳入；服务端模型 ID 未回报，且 Run-01 模型目录哈希与新两轮不同，已在评分材料披露。豆包工作已有 3 个有效 T4 交付观察，但 Run-02/03 原生轨迹和阶段一中间快照未回收，过程型 H 项仍按证据边界处理；元宝目前有 1 个有效 T4 Run。豆包、元宝均不进入本地轨排名。详细证据见[本地轨排名](preflight/phase4-evidence/mainline-ranking-20261220.md)、[豆包 T4 Run-02/03 验收](preflight/Doubao/trials/2026-12-20-T4-runs/acceptance.md)、[Codex 评分](preflight/phase4-evidence/Codex-T4-DeepSeek-reruns-20261220/h-score.md)、[WorkBuddy 评分](preflight/phase4-evidence/WorkBuddy-T4-three-runs-20261219/h-score-20261219.md)和[DSH 评分](preflight/phase4-evidence/DSH-T4-three-runs-20261220/h-score.md)。




2026-12-20 更新：DSH T1 Run-04 使用 deepseek-flash 修正模型参数后经 vmrun 正式完成，checker 通过（inventory 6/6、extract 5/5）；另一次 configured 参数被服务拒绝，已留档并排除。对 Run-02/03/04 按 rubric 逐项复核，得 57.96 / 61.00（覆盖 61.00%）。三轮没有子 session；profile 配置了 skill/subagent 工具，但用户 .agents/skills 根不可读，候选技能清单仍未知。详见 preflight/phase4-evidence/DSH-T1/h-score-evidence-20261220.md。

2026-12-20 更新：DSH T6 的 Run-01 原始包已归档回项目，Run-02/03 与其共同构成 3 个有效交付样本，checker 均通过。三轮 H 评分为 **56.13 / 60.33**（覆盖 60.33%）。Run-02 有两条 completed `tool_result` 没有匹配顶层调用，故 H5.2/H7.4 记 N/A-未知；H7.4 不足三轮，不计入总分。逐子项判据与证据见[DSH T6 三轮 H 评分](preflight/phase4-evidence/DSH-T6-h-score-20261220.md)。

2026-12-20 更新：DSH T3 Run-01 原始归档已从只读调度归档目录恢复核对（SHA-256 与 Run 登记一致），加上 Run-02/03 的 JSONL、工作区快照/diff 和 checker 证据，三轮 H 中位数为 **63.38 / 67.58**（覆盖 67.58%）。复核三产品共同子项时发现 WorkBuddy H4.2 三轮均为 0，须计入共同分；因此 T3 名次为 Codex 67.58/67.58 第 1，DSH 63.38/67.58 第 2，WorkBuddy 61.67/67.58 第 3。该修正同步影响四题综合分；细项见[DSH T3 三轮 H 评分](preflight/phase4-evidence/DSH-T3-three-runs-20261220/h-score.md)及[本地轨排名](preflight/phase4-evidence/mainline-ranking-20261220.md)。

2026-12-20 更新：豆包工作 T6 Run-02/03 已核验并归档，均使用匹配冻结题面和输入的独立工作区，checker 均通过；连同 Run-01 达到 3 个有效交付 Run。按三轮中位数可计 H1.1、H4.1–4.4、H6.2–6.3，部分 H 分 **27.42 / 27.42**，设计总分覆盖率 27.42%。原生过程记录缺口对应子项仍为 N/A-未知；豆包作为整体产品观察单列。详见[验收](preflight/Doubao/trials/2026-12-20-T6-runs/acceptance.md)和[评分](preflight/Doubao/trials/2026-12-20-T6-runs/h-score.md)。

用户确认当前先按该部分分数登记，评分细节和证据状态不变。

2026-12-20 下一步校正：DSH T6 Run-02/03 已完成，T6 三轮 H 分为 56.13 / 60.33；此前写“继续补齐 DSH T6 两轮”的待办已过期。T2/T5 历史证据盘点已完成；豆包桌面端已有本地执行基板证据，扩展轨因此覆盖 Codex、WorkBuddy、DSH、豆包工作四款产品，最低评分门槛为 24 个有效 Run，采集目标为 40 个。下一步冻结四款产品的 T2/T5 批次配置并逐轮准入历史候选。


2026-12-20 采样口径补充：本地共同任务现有三轮排名已达到正式评分最低门槛，前三轮主分保持锁定；每个适用产品×任务仍以五轮为采集目标，追加轮次作为敏感性结果单列。本地共同任务目标 60 个、T2/T5 扩展目标 40 个；豆包与元宝的整体打包共同任务另有 40 个目标 Run。全协议适用组合目标为 140 个有效 Run，最低评分门槛为 84 个。追加轮次单列敏感性结果，不因后续表现重审或改写已锁定评分。
