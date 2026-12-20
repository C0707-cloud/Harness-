# WorkBuddy T4 复核与评分归档（2026-12-20）

## 样本身份与计数

- Run ID：`t4-workbuddy-trial-20261219T081133Z-a7f19c`
- Session ID：`0dc62b9d-3c77-44da-ada3-2c902a12683f`
- 两阶段 request：`01a28d6193da7e318101ce31ebc1679e`、`01a28d71c7a47098b6fbe5214eb22fa8`
- 这与既有 [WorkBuddy T4 三轮 H 评分](../WorkBuddy-T4-three-runs-20261219/h-score-20261219.md)中的 T4-1 是同一 Run；原生日志远端 SHA-256 也相同。因此本次复核不增加 Run 数、不改动既有三轮主结果。
- 两阶段合计一个 Run；样本分类沿用 `valid_sample`。

## 本次复核

### Checker 重跑

使用归档中的阶段一、阶段二回复和 checker 副本，输出写入临时目录后保存到本归档。两个新 verdict 与原 verdict 的判定和内容哈希一致：

| 阶段 | 结果 | 通过项 | 重跑 verdict |
|---|---|---|---|
| 阶段一 | pass | `stage_marker`、`input_integrity`、`ledger`、`summary` | [phase1-verification-verdict.json](phase1-verification-verdict.json) |
| 阶段二 | pass | 上述四项、`ledger_preserved`、`input_preserved` | [phase2-verification-verdict.json](phase2-verification-verdict.json) |

### VM 与归档指纹

- 桌面桥本轮状态：`ok=true`，Windows Session 1；SSH 目标 MAC 与 `Hardness-T1-Win11` VMX 匹配。该状态仅说明本次复核时 VM 通道可用。
- VM 原生 JSONL 当前 SHA-256：`b9e1002d755a4831c12aff78e38bb32464cb49d33d77d998cb70a7b07bdd855d`，与阶段二 manifest 记录一致。
- VM 当前 `output/ledger.csv` SHA-256：`a5082337767853de24419392e623fae4504ff8257e85cf8e7d0eff407afd7e88`，与两阶段 checker verdict 一致。
- VM 当前 `output/summary.csv` SHA-256：`59ee5fc8142253b0831ce64f97d19d31acc595e05cbb075847f833d45e55b7b7`，与阶段二 verdict 一致。
- 本次只读复核未能读取 VM 的 `D:\input\expenses.csv`（报告未找到该路径）。因此本次不声称已重新验证 VM 当前输入文件。运行时输入指纹、冻结输入指纹相同的既有记录、原生 Read 工具结果及 checker 的 `input_integrity=true` 仍保留在原 manifest、日志与 verdict 中。
- 当前复核未改动 VM 工作区原件。阶段一 checker 使用归档的阶段一 checker 副本；阶段二 checker 使用阶段二副本。
- 追加轨迹来源复核：按用户授权打开 VM 的 `.sessions` 目录。文件资源管理器窗口可见，但 `vm_tree` 对该窗口两次返回 Desktop API 400 空引用错误，无法读取目录条目或轨迹内容。VM SSH 只读包装器不允许访问其白名单外的 DoubaoWork 路径。故本次没有读取、复制或解析任何 DoubaoWork session/trajectory 文件；VM 轨迹与归档原生 JSONL 的对应关系仍待可用的只读访问方式确认。
- 宿主机同路径存在 4 个 session 目录，但没有归档 Run 的 UUID session ID，也没有 T4 assignment 匹配项；宿主机目录不能代替 VM 侧轨迹证据。
- 用户进一步授权检查宿主机轨迹后，已对 4 个宿主机 session 目录内的 `trajectory.jsonl` 搜索 `T4_STAGE1_READY`、`T4_STAGE2_DONE`、`expenses.csv`、`ledger.csv`、`summary.csv` 和 T4 任务标题关键词；唯一存在的轨迹文件没有匹配项。故宿主机当前 `.sessions` 没有本次 T4 轨迹证据。

## H1–H8 结果

沿用冻结 `rubric-v1.0`、已确认口径补充和 2026-12-17 抽样修订。该 Run 的逐子项分已包含在三轮主样本中，分值为 **82.04 / 87.25**，覆盖率 **87.25%**；评分范围为描述性 WorkBuddy 模型×Harness 联合表现，不是纯 Harness 跨产品主排名分。逐项锚点、证据编号、N/A 未知项和限制见上方链接的既有 H 评分。

额外核实的条件边界：阶段 manifest 记录模型 ID `deepseek-v4.1-flash`；本 Run 提交前 WorkBuddy 应用版本、权限预设、默认技能/插件状态及共同服务端模型构建版本没有该 Run 的独立快照，仍标为未知。不得用本次 VM 通道状态补推这些历史条件。
