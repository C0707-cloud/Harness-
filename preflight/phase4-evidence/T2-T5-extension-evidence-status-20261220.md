# T2/T5 本地扩展任务首轮证据盘点

核对日期：2026-12-20。Codex、WorkBuddy、DSH、豆包工作四款本地执行产品的 T2/T5 单列扩展报告，不进入共同任务排名。当前每个组合 3 个有效 Run 为正式评分最低门槛，5 个为采集目标；扩展轨最低门槛共 24 个、采集目标共 40 个有效 Run。

## 现存历史候选

| 产品 | T2 | T5 | 目前可确认的材料 | 当前处理 |
|---|---|---|---|---|
| Codex | `t2-codex-trial-20261205T071518Z-88f031`，checker 通过 | `t5-codex-trial-20261205T090710Z-aae4d7`，checker 通过 | 仓库有 verdict sidecar 和证据 ZIP SHA-256；对应 ZIP、原生调用链及逐 Run 配置记录未在项目内找到。 | 各留作历史交付候选；不据 sidecar 补 H 过程分，也不并入新扩展配置批次。 |
| WorkBuddy | `t2-workbuddy-vm-desktop-rerun-20261207`，checker 通过；更早错目录轮不计 | `t5-workbuddy-vm-desktop-20261207`，checker 通过 | 本机归档目录有 evidence ZIP、原生 JSONL、工作区与 verdict。两轮属于 2026-12-07 桌面版 5.12.3 历史批次；T2 首次 Run 的工作区多出 `.workbuddy/memory` 且布局失败。 | T2 rerun/T5 各留作历史交付候选；不同于 12-19/20 的 5.13.1 批次，不混算新批次三轮。 |
| DSH | `t2-dsh-trial-20261206T062659Z-a8ece0`，checker 通过 | `t5-dsh-trial-20261206T062829Z-01e7f6`，checker 通过 | 两个完整 evidence ZIP、request/complete/verdict 均在宿主本机 dispatch archive；ZIP SHA-256 分别为 `41e8193e…cd2227f`、`e69cdde9…f0e06dae`。旧 Python Store 别名导致的先前尝试已与最终 Run 分开。 | 各留作历史交付候选；最终 Run 有完整过程包，但逐 Run 技能与其它配置边界仍需按证据记录。 |
| 豆包工作 | `Doubao-T2-manual-20261209-01`，checker 通过 | `Doubao-T5-manual-20261211-01`，checker 通过 | 仓库内有 VM 工作区归档、冻结输入核对和 checker verdict；T2/T5 原生调用轨迹不足，过程型 H 项不据此补分。独立桌面探针另证明本机文件读写。 | 按本地执行资格纳入扩展观察；各留作历史交付候选，不能与新冻结批次自动合并成正式三轮中位数。 |

## 入组判定

- 这八个候选都早于本轮 12-19/20 的共同任务配置批次；WorkBuddy 明确为旧 5.12.3 桌面版本。按配置变化启用新批次的规则，现阶段不把旧候选与未来新批次凑成 3 轮中位数。
- Codex T2/T5 只有 checker sidecar 和 ZIP digest，缺少项目内原始包；WorkBuddy 与 DSH 有可回看的原生包，但输入/配置记录完整度不同。交付通过不自动证明 H1–H8 条件齐备。
- 统计上先登记为“每产品×任务至少有 1 个历史交付候选；当前扩展批次正式样本计数待配置冻结与逐 Run 准入复核”，不写成 0/3，也不把历史成功直接视作正式扩展主分。
- 豆包工作桌面端的 §2.1 本地基板条件已由独立桌面文件探针证实：本机 input/output 均为 47 字节，输入前后 SHA-256 相同，输出与输入 SHA-256 一致（[desktop-evidence.json](../Doubao/desktop-evidence.json)）。这只确认本地执行资格，不证明模型、技能、权限等完整配置可控；依 §2.2 豆包仍按整体打包解释。元宝 T2/T5 为 N/A-协议。
- 四款本地执行产品 × T2/T5 × 每组合 3 个有效 Run 的正式评分最低门槛共 24 个；按每组合 5 个采集目标，共 40 个。三款本地产品的共同任务最低门槛为 36 个、采集目标为 60 个。历史交付候选是否准入新批次，逐 Run 按冻结题面/输入、配置边界和协议有效性复核。

## 下一步

为 Codex、WorkBuddy、DSH、豆包工作分别冻结 T2/T5 的产品入口、版本、模型目标、默认技能/插件和权限批次；然后按对应正式入口补首轮运行前清单、提交、原生证据、工作区快照及 checker 记录。豆包作为本地执行的整体打包观察纳入扩展报告；WorkBuddy 继续走桌面桥，执行顺序遵循 `preflight/WorkBuddy/VM-Runbook.md`。本盘点没有启动新产品 Run。

## 证据索引

- Codex：`preflight/t2-codex-trial-20261205T071518Z-88f031.verdict.json`、`preflight/t5-codex-trial-20261205T090710Z-aae4d7.verdict.json`。
- WorkBuddy：本机 `%LOCALAPPDATA%\HardnessWorkBuddyVM\WB-20261207-T2-rerun\` 与 `WB-20261207-T5\`；产品历史、版本和首次 T2 偏差见 `preflight/WorkBuddy/README.md`。
- DSH：本机 `%LOCALAPPDATA%\HardnessVmDispatch\runs\dispatch-3bb01651c7ad4f2c87e75328a36e4af8\` 和 `dispatch-66f0ec2002a345368dd2f3c3a2846f07\`；任务汇总见 `preflight/DSH/README.md` 与 `suite-verification.json`。
- 豆包工作：`preflight/Doubao/trials/2026-12-09-T2-manual/`、`preflight/Doubao/trials/2026-12-11-T5-manual/`；本地基板资格见 `preflight/Doubao/desktop-evidence.json`。
