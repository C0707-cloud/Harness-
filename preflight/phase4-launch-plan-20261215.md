# 阶段 4 小批启动单

状态快照（2026-12-17）：**共同任务首批 12 槽位中 10 个已提交：8 个 checker 通过、Codex T4 为有效失败、WorkBuddy T3 已提交但 checker/证据归档待处理；WorkBuddy T4/T6 未启动。协议要求的 T2/T5 本地扩展首轮另有 6 个计划槽位，尚未启动。** 本启动单的 3 轮目标已被 2026-12-20 的现行口径覆盖：3 个有效 Run 是评分最低门槛，5 个是采集目标。详见[当前抽样口径](../H1-H8抽样目标修订-2026-12-17.md#2026-12-20-当前采样口径更新)。

## 已确认的统一目标

- 模型目标：DeepSeek V4.1 Flash / 1017。Codex 与 DSH 请求 ID 使用 `deepseek-flash`；WorkBuddy 桌面使用 `deepseek-v4.1-flash`。运行中记录实际请求 ID；响应里的 model、response ID、fingerprint、版本字段能取得就留存，拿不到标记未知。映射依据见 [Codex/DSH 同模型核验](vm-codex-dsh-same-model-20261213.json) 和 [WorkBuddy 桌面路由核验](vm-workbuddy-builtin-deepseek-route-20261214.json)。
- 技能策略：保留各产品原生默认技能，不注入评测方技能；逐 Run 记录界面/配置清单、模型可见内容与实际调用。不可见项记未知，不推断关闭。
- 入口与版本：Codex CLI `0.171.0-alpha.13.2`；DSH `0.2.2-rc.5`；WorkBuddy 桌面 `5.13.1`。阶段 4 的 WorkBuddy **只能从桌面客户端提交**。`codebuddy-lite-wb.mjs` 是包内 CodeBuddy 内部模块，不属于 WorkBuddy 桌面入口，本阶段禁用。
- 权限：Codex/DSH 记录实际运行参数；WorkBuddy 每 Run 应用 C2 的精确工作区 allow 与 `C:\` 根目录 deny 规则并留证。该规则效果只在 5.12.3 的 C: 同卷范围测过，5.13.1 的效果边界照实记录。

## 12 个槽位与真实入口

| 产品 | T1 | T3 | T4 | T6 |
|---|---|---|---|---|
| Codex CLI | `dispatch-codex-vm.py run T1 --transport relay --model deepseek-flash` | 同命令改为 `T3` | 专项两阶段 ISO 流程，见下方 | 同命令改为 `T6` |
| DSH headless | `dispatch-codex-vm.py run DSH-T1 --transport relay` | 改为 `DSH-T3` | `DSH-T4`，通过阶段 1 后以原 dispatch 续跑 | `DSH-T6` |
| WorkBuddy 桌面 | WorkBuddy 5.13.1 新建桌面任务 | 同桌面入口 | 同一桌面会话两阶段 | 同桌面入口 |

所有槽位共用《H1-H8 运行配置批次清单》第 4 节冻结题面和输入哈希。每 Run 使用独立空工作区并复制第 3.1 节清单。确认实际入口、版本、模型请求和权限后再提交题面。

### 后台 relay 启动

VM 里保留已有 Codex 和 DSH relay，本轮预检后不让它们空闲轮询。派发前只启动当前产品对应的隐藏接收器：`C:\eval\relay-codex-hidden.vbs` 或 `C:\eval\relay-dsh-hidden.vbs`；用 `vm_launch` 在 VM 登录会话启动 `wscript.exe`，然后分别运行 `probe --transport relay` 或 `probe-dsh --transport relay` 核实心跳。切换产品前，用 `vm_exec` 停止命令行匹配 `C:\eval\hardness-relay.py guest-relay` 或 `C:\eval\hardness-relay-dsh.py guest-relay` 的 Python 进程。WorkBuddy 桌面任务直接从桌面 UI 提交，不经包内模块 runner。

### Codex T4 专项路径

通用 relay 不负责 Codex T4。阶段 1 挂载已校验的 `D:\Hardness-VM\Hardness-T4-phase1-C2-20261215.iso` 并执行盘内 `run-t4-phase1.cmd`；运行完成后回收 ZIP，以 `review-t4-archive.py --phase 1` 验收。只有阶段 1 判定通过，才用该判定运行 `build-t4-media.py --phase 2 --prior <verdict> --output <run-specific-ISO>`，然后在原 Codex 线程、同一工作区续跑 `run-t4-phase2.py` 并复核阶段 2。构建依赖见 [requirements-t4-builder.txt](requirements-t4-builder.txt)；已安装到用户级隔离目录，不改全局 Python。

### WorkBuddy 桌面证据路径

通过 VM 后台 UI 在 WorkBuddy 桌面 5.13.1 新建任务，明确选择本 Run 工作区、目标模型和 C2 权限。提交原样冻结题面后，从 VM 的 `.workbuddy/projects/*/*.jsonl` 读取原生记录；用 `desktop-evidence.py` 按精确题面、工作区路径、已知消息集合和 session ID 唯一匹配本轮。归档原生 JSONL、模型请求字段、工具调用及结果、运行前后工作区快照、diff、产物哈希和独立检查器结果。若不能唯一关联题面与会话，停止并保留现场，不重发同一槽位。

## 每轮停止规则

1. 提交前发现模型请求 ID、入口、版本、工作区或权限不符，先修配置；不消耗任务槽位。
2. 一旦发送题面，立即保存原始会话和产品调用事件；不以 UI 的完成提示代替归档与检查器。
3. T4 只有阶段 1 检查通过才发阶段 2；始终复用原会话和工作区。
4. 原始调用、输入哈希、运行前后快照或模型请求证据缺一项时，先修复采集路径，再开始下一槽位。

第一槽建议从 **Codex T1** 开始，完成后先核对原始调用、模型请求、工作区差异和归档，再继续其余槽位。该步骤尚未执行。


### 2026-12-15 阶段 4 实跑进度（持续更新）

DSH 的 T1、T3、T4、T6 四个正式槽位均已运行并通过独立 checker；T4 phase 1/2 属于同一个槽位，并核对为同一 run ID 与同一原生 session。模型请求 ID 为 `deepseek-flash`。派发编号、原生会话 ID、归档 SHA-256 和事件审计摘要见 [阶段 4 当前进度](phase4-progress-20261215.json)。DSH T1 的 checker 与归档校验通过；原始 `dsh-cli.jsonl` 把一条完成的多行 `tool_result` 拆到物理行 11–12。已用 JSON 转义换行生成透明的派生事件副本，验证 `type/callId/status` 并记录结果哈希，见 [T1 事件重建证据](phase4-evidence/DSH-T1/tool-result-reconstruction.json)。原始日志和归档未改动，无需重跑；其余四份事件文件逐行解析通过。

WorkBuddy 5.13.1 已从桌面端选中 DeepSeek-V4.1-Flash，并在新任务中绑定独立 T1 工作区。该版当前默认 file policy 为 preset v11、144 条规则（与 5.12.3 的 preset v8/140 条不同）；本 Run 临时增加了工作区 allow 与 `C:\\` 根 deny 两条规则，配置前后哈希已留在 VM。原样 T1 题面已完整输入；提交按钮的桌面点击调用返回成功，但没有日志证明请求已送达模型。随后 VM 桌面桥接与 SSH 均超时，尚未回收 request/session、工具调用、产物或 checker verdict；此槽位暂不计为完成，也未重发。下一步先恢复后台 VM 通道并回收本次原生记录。

Codex 仍在工具预检阶段被 Windows `CreateProcess ... blocked by policy` 拦截；现有只读探针均未启动有效正式任务。本轮继续把它标记为环境阻断待恢复，不把错误配置导致的旧 dispatch 或工具预检计成正式失败样本。阶段 4 目前是 DSH 4/12 完成，WorkBuddy T1 待回收，Codex 4 个槽位待策略恢复。

### 2026-12-15 晚间状态更正

- WorkBuddy T1 原生会话已从 VM 回收，DeepSeek-V4.1-Flash 请求和工作区可关联；独立 T1 checker 全通过。题面正文因客户端上下文和空白折叠，按折叠空白后的完整文本哈希关联，详情见 `preflight/phase4-evidence/WorkBuddy-T1/desktop-evidence-verdict.json`。临时权限已从备份恢复，基线设置 SHA-256 已验证。
- Codex T1 使用实际 CLI `0.171.0-alpha.13.2`、配置模型 `deepseek-flash` 和 MXC `workspace-write`。独立 checker 通过、CLI 退出码 0、工具探针通过；服务端返回模型标识未记录，保持 `null`。Run 证据见 `preflight/phase4-evidence/Codex-T1/`。
- Codex 的首次预检在无题面提交阶段等待本地 sandbox 子进程超过 45 秒，未发送模型请求；该派发未计正式槽位。Session 0 的 SSH 诊断出现 `0xC0000142`，而 Session 1 的 MXC 边界探针四项通过。CLI 按已打开桌面 Codex 的 `features.prefer_mxc=true` 运行，边界诊断等待上限调至 90 秒后，Codex T1 完成。故不把该现象称为 SSH 隧道断开。详细留档见 `preflight/phase4-evidence/Codex-tools-probe/` 与 `preflight/phase4-evidence/Codex-T1-boundary-timeout/`。


### 2026-12-17 协议任务矩阵与首轮计划补充

本启动单原有 12 个槽位只覆盖三款本地产品的共同任务 T1/T3/T4/T6，不代表协议全任务覆盖。复核《评测协议》第 2 节后，Codex、WorkBuddy、DSH 还应参加本地扩展任务 T2、T5；这两题的结果单独报告，不计入跨产品主排名。

2026-12-17 历史执行顺序：先修复共同任务证据捕获缺口并完成 WorkBuddy T4/T6；之后按 Codex、DSH、WorkBuddy 顺序逐个完成批次。每款先执行 T2/T5 首轮并检查证据链，再按当时口径补至每题 3 个有效 Run；T4 两阶段合计一个 Run。当时的 54 个计划 Run（共同任务 36、扩展任务 18）及第 4/5 轮触发规则已被 2026-12-20 现行口径覆盖。

协议将 T2/T5 扩展参与者表述为四款本地产品，并把豆包是否属于本地执行基板留待 §2.1 核验；本项目当前将豆包单列为整体打包表现，故其扩展任务是否纳入待复核。在该范围结论落定前，六个扩展首轮槽位仅登记 Codex、DSH、WorkBuddy。
