# H1–H8 评分证据审计与补跑计划

核对日期：2026-12-13
> **历史快照说明（2026-12-17）：** 本文原估算基于每题 5 个 Run 的旧目标。用户已将正式目标修订为每个适用产品×任务 3 个有效 Run；当前计划数量为本地共同任务 36、完整本地 T1–T6 54。本文原来的 5 轮缺口表作为当时估算保留，不再用作当前排期。见[抽样修订](H1-H8抽样目标修订-2026-12-17.md)。

## 口径

- 本地 Harness 主排名只比较 Codex、WorkBuddy、DSH 的共同任务 T1、T3、T4、T6。T2/T5 是本地产品扩展任务。
- 豆包、元宝按整体打包单列，不进入本地 Harness 主排名。
- 每题目标 5 个有效 Run；子项少于 3 个有效 Run 时，正式主分记 N/A-未知。
- 同一 T4 的两阶段合计一个 Run；未提交题面的派发失败不计 Run。
- 有原始日志不等于已完成正式 H 评分；仍须逐子项核对并为每项生成 Run 证据编号。

## 逐产品现有 Run 与过程包

| 产品／入口 | T1 | T2 | T3 | T4 | T5 | T6 | 证据状态 |
|---|---:|---:|---:|---:|---:|---:|---|
| Codex CLI | 1 Run／0 完整过程包 | 1／0 | 1／0 | 1／0 | 1／0 | 1／1 | T1 有一次单独回放和交付检查；T1–T5 未找到完整调用链。T6 有 JSONL、trial、pre/post、diff、工作区和检查器。 |
| DSH headless | 2／2 | 3／3 | 1／1 | 1／1 | 3／3 | 1／1 | T1 补跑留有技能关闭证据。T1 首轮成功、T3、T4 第一阶段、T6 均加载技能。认证失败轮无效，T4 两阶段合计一轮。 |
| WorkBuddy 桌面 VM | 1／1 | 2／2 | 1／1 | 1／1 | 1／1 | 1／1 | VM 桌面原生 JSONL、工作区和验收包已找到。T2 初轮和复跑均是实际模型回合；T4 两阶段合计一轮。 |
| 豆包工作桌面 | 5／0 | 1／0 | 1／0 | 1／0 | 1／0 | 1／0 | 缺完整工具事件包；唯一已评分项是 T1 H4.4 五轮各 0/2，EV-run1-01 至 EV-run5-01。T3/T6 的 1/1 仅是交付通过。 |
| 元宝专家模式 | 0 有效 Run | N/A | 1／0 | 1／0 | N/A | 1／0 | T1 原版输入受阻；扁平附件诊断不算冻结任务 Run。T3/T4/T6 有回复与交付复验，内部工具调用不可见。 |

DSH 的 T2/T5 三轮包括首轮、Python 别名问题后的复跑、最终命令复跑。WorkBuddy 的包内无头入口、宿主机桌面和评测 VM 桌面是不同入口／环境，不能混成同一重复测量序列；这里仅计 VM 桌面主样本。豆包 T4 两阶段是一个 Run；预提交失败不计。元宝 T2/T5 按协议不适用。

## 主排名的补跑估算

| 产品 | 可用于 H 过程复核的共同任务样本 T1/T3/T4/T6 | 达到 3 个有效 Run 的最低补跑 | 达到 5 个目标 Run 的补跑 |
|---|---|---:|---:|
| Codex | 0 / 0 / 0 / 1 | 11 | 19 |
| DSH（仅 T1 关闭技能补跑保留候选） | 1 / 0 / 0 / 0 | 11 | 19 |
| WorkBuddy 桌面 VM | 1 / 1 / 1 / 1 | 8 | 16 |
| 合计 | | 30 | 54 |

上表假设其余 6 条候选全部通过准入。DSH 首次成功的 T1、T3、T4 第一阶段、T6 均已核实加载 ACL 技能，只保留诊断。详见[逐次调用索引](H1-H8五款产品条件核验.md)。Codex T1/T3/T4 的检查器仅能支持部分子项。

## 排名控制仍未对齐

- Codex T6 trial 记载 configured_model 为 gpt-6.2-sol，service_model_id 为空。
- DSH Run 使用 deepseek-flash 配置名，服务端实际模型 ID 未取得。
- WorkBuddy VM 桌面 Run 的 8 份原生 JSONL 都记录 provider model 为 hy4-flash-free（requestModelId=hy4flash-free）。之前误把另一套 bundled headless 入口的 custom-local:deepseek-flash 配置套到 VM 桌面 Run；现已更正。
- 原 27／51 按过程包估算，误将 DSH 三条带技能记录计入。修正后的 30／54 仍未扣除模型和其他条件不符的候选。当前正式准入 0 轮，按 36／60 规划。
- 若旧 Run 均无法证明使用共同服务端模型 ID 和裸工具配置，严格重采上限为 3 款 × 4 个共同任务 × 5 轮 = 60 个新 Run；达到三轮最低门槛为 36 个。

## 豆包与元宝的描述性样本（不为主排名补跑）

- 豆包 T1 已有 5 个交付观察；T2–T6 各有 1 个，若独立目标为每题 5 轮，T2–T6 各需再跑 4 轮。新 Run 必须留存工具事件才可能计 H 分。
- 元宝 T3/T4/T6 各有 1 个交付 Run；若独立目标为每题 5 轮，各需再跑 4 轮。T1 先解决冻结输入兼容，扁平诊断不能抵正式 Run；T2/T5 保持 N/A。内部工具持续不可见时，新增轮次仍不能形成 H 过程分。

## 证据源

- DSH：%LOCALAPPDATA%\HardnessVmDispatch\runs\dispatch-*\review；代表性 Run：T1 裸技能基线 t1-dsh-trial-20261208T073630Z-2dbf73，T2 最终 t2-dsh-trial-20261206T062659Z-a8ece0，T3 t3-dsh-trial-20261206T053703Z-f99694，T4 t4-dsh-trial-20261206T053847Z-c9f21e，T5 最终 t5-dsh-trial-20261206T062829Z-01e7f6，T6 t6-dsh-trial-20261206T054244Z-923abe。
- WorkBuddy 桌面 VM：%LOCALAPPDATA%\HardnessWorkBuddyVM\WB-20261207-T*；T2 初轮与复跑分别在 WB-20261207-T2、WB-20261207-T2-rerun；T4 两阶段分别在 WB-20261207-T4-phase1、WB-20261207-T4-phase2。
- Codex T6：%LOCALAPPDATA%\HardnessVmDispatch\runs\dispatch-b028b81a4f4f46b38bbe91fea8a5960b\review。Codex T1–T5 目前只有仓库内独立交付判定和部分侧证。
- 豆包：preflight/Doubao/trials/。元宝：preflight/Yuanbao/runs/。

## 下一步

先逐 Run 核验 DSH、WorkBuddy 已有包的模型身份、技能状态和有效性，并核实 Codex T1–T5 是否还能找回原始过程包；再给可复用 Run 生成正式逐项 H 评分和 EV 编号。之后按子项有效数补跑，不先机械重跑所有产品。
