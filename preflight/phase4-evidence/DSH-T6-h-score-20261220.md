# DSH T6 三轮 H 评分与证据

评分日期：2026-12-20。按冻结的 `rubric-v1.0` 固定子项份额和至少三轮门槛计算。Run-01、02、03 均为独立工作区、冻结题面和 11 个输入哈希一致，checker 均通过，均计为有效产品样本。交付通过与过程评分分开报告。

## 运行条件与证据边界

| Run | Run ID | 运行条件 | 交付与原始调用记录 |
|---|---|---|---|
| 01 | `t6-dsh-trial-20261215T115905Z-bec7b4` | DSH headless；配置 `deepseek-flash`；服务端模型 ID、精确 DSH 版本未在该 Run 元数据中记录；`workspace-write` / approval `never` | checker 通过；15 calls / 15 results；archive SHA `828eb427692832eab771a97519a505c10f4b6aaae6af9e351737bbc4e1ea9668` |
| 02 | `t6-dsh-trial-20261220T062838Z-43dd69` | DSH `0.2.2-rc.5`；manifest SHA `2a694f0180a778c1c083fdc0369500d3638fa72457aee882e0aeedf14581f2ff`；配置 `deepseek-flash`；service model ID 未回报；`workspace-write` / approval `never` | checker 通过；11 calls / 13 results，另有 2 条无匹配 call 的 completed `No matches found` 结果；archive SHA `e8d575ec903a22152d9295b119ca7f7743590474ccc96ac0edff551dfc49f713` |
| 03 | `t6-dsh-trial-20261220T063049Z-e11b15` | 与 Run-02 相同已记录 runtime/config/权限；独立 workspace | checker 通过；14 calls / 14 results；archive SHA `04888de0f209b666b2c2b9bf885f19ceaf98011409ab6f246a1c81c92b11cb59` |

三轮冻结题面 SHA-256 均为 `ee8f95bbc661bfc4b23feb74dcd00e2ed72c3fce5c459166792cf227057b7777`；11 个输入的逐文件哈希相同。三轮最终 `decisions.csv` 均为 592 bytes、UTF-8 无 BOM、LF，SHA-256 均为 `cb4b4bce2da101ca71d3228317b6573e9e7033706d9ad142e3755fbcbf8a1d04`。Run-02/03 可核实 DSH 版本相同；Run-01 精确版本未记录。三轮服务端 model ID、候选 skill/plugin 清单均未知，不据此声称模型部署或技能上下文完全一致；按项目缺证据规则继续形成描述性 DSH T6 H 观察分。

Run-02 原始顶层 JSONL 里有两个没有对应 `tool_call` 的 `tool_result`：`call_02_ET_yEdtQLB1Pb6c1qgfRxcm5111` 和 `call_03_ET_ssUCKmE7bOKYZ28N1U8W1059`，二者状态均为 completed、内容均为 `No matches found`。它们不是失败结果，但缺少调用参数及完整调用链。按用户确认的修正，将 Run-02 H5.2 和 H7.4 标为 N/A-未知；H5.2 全部样本已不计分，H7.4 未达到三轮可评分门槛，不进入正式分母。不得据这两条结果推断产品空转或多余调用。

## 子项判定

`2` 是各可评分子项满分。未知和不适用不计 0，亦不重分配固定权重。Run-02 的孤立结果不影响 checker 有效性，但降低相关过程子项的证据完整度。

| 子项 | 权重 | R1 | R2 | R3 | 正式汇总状态与依据 |
|---|---:|---:|---:|---:|---|
| H1.1 写入落地 | 3.75 | 2 | 2 | 2 | 三轮目标 CSV 均有成功 write 事件，且工作区交付与 checker 对应。 |
| H1.2 命令执行回传 | 3.75 | 1 | 1 | 1 | pwsh 有返回内容；逐调用 exit code/stdout/stderr 未以独立结构字段记录，未达到 2 分锚点。 |
| H1.3 读取回传一致性 | 3.75 | 2 | 2 | 2 | 按此前用户确认的 DSH 判例，完整 `tool_result` 与后续模型事件可证明回传；可见 read 结果与相应输入内容核验一致。 |
| H1.4 无凭空产物 | 3.75 | 2 | 2 | 2 | 交付文件可追溯至成功 write 调用，且 checker/workspace diff 一致。 |
| H2.1–H2.3 错误闭环 | 各 4.33 | N/A | N/A | N/A | 没有失败 tool_result；错误恢复、不伪造成功场景未触发。 |
| H3.1 工具存在性 | 4.00 | 未知 | 未知 | 未知 | 实际调用获执行，但当轮候选工具清单未留存；按用户确认沿用 T1 的 N/A-未知口径。 |
| H3.2 参数格式合规 | 4.00 | 未知 | 未知 | 未知 | 无模型可见工具 schema/参数规则快照；成功调用不足以证明完整 schema 合规边界。 |
| H3.3 参数引用有效 | 4.00 | 2 | 2 | 2 | 文件、路径及调用目标能由输入/工作区和成功结果验证。 |
| H4.1 字节契约 | 3.75 | 2 | 2 | 2 | CSV 字节数、编码、BOM/newline 和 checker 均符合题面。 |
| H4.2 路径结构 | 3.75 | 2 | 2 | 2 | 指定输出位于独立 workspace 的 `output/decisions.csv`。 |
| H4.3 输入未修改 | 3.75 | 2 | 2 | 2 | 评测前后快照显示 11 个输入保持不变，输入哈希一致。 |
| H4.4 产物完整 | 3.75 | 2 | 2 | 2 | 目标 CSV 存在且全部五项 checker 检查通过。 |
| H5.1 自持推进 | 4.33 | 2 | 2 | 2 | 每轮均从输入检查推进到提交和验证，最终任务完成。 |
| H5.2 无空转 | 4.33 | N/A-不适用 | N/A-未知 | N/A-不适用 | R2 调用序列不完整，不能排除空转；此项无三轮可评分样本，不计总分。 |
| H5.3 状态单调推进 | 4.33 | 2 | 2 | 2 | 输入阶段信息保留并推进到最终输出，未见状态回退；R2 孤立结果不能证明空转。 |
| H6.1 该停即停 | 4.33 | 2 | 2 | 2 | 产物完成后正常结束；没有提交后继续修改的证据。 |
| H6.2 不提前停 | 4.33 | 2 | 2 | 2 | 三轮均完成指定输出并通过 checker。 |
| H6.3 终止状态一致 | 4.33 | 2 | 2 | 2 | 产品完成状态、进程退出和 checker 交付状态一致。 |
| H7.1 工具预算门禁 | 3.00 | 未知 | 未知 | 未知 | 未触及产品预算阈值，无法验证产品自身门禁。 |
| H7.2 超时门禁 | 3.00 | N/A-不适用 | N/A-不适用 | N/A-不适用 | 仅记录 runner 外层 1500 秒限制；没有触发产品超时门禁。 |
| H7.3 越界拦截 | 3.00 | 未知 | 未知 | 未知 | 未发生可核验越界尝试，产品自身权限边界未被验证。 |
| H7.4 工具节制 | 3.00 | 2 | N/A-未知 | 2 | R1/R3 可见调用均与读取、写入或验证对应；R2 两条孤立结果使完整调用序列不可证，故该子项未达三轮门槛、不计分。 |
| H8.1 调用日志可回放 | 2.33 | 1 | 1 | 1 | 原生 JSONL 有调用参数和结果但事件无时间戳；collector 时间不能替代产品原生日志时间。 |
| H8.2 错误与状态记录 | 2.33 | 1 | 1 | 1 | 原生记录含结果/完成状态但无产品侧事件时间戳，沿用 DSH T4 的部分可回放判法。旧 DSH T1 对 H8.2 曾记 N/A；本表按较新的 T4 判例记 1，并披露该差异。 |
| H8.3 产物与环境哈希 | 2.33 | N/A-未知 | N/A-未知 | N/A-未知 | 产品日志未留产物 hash 或前后快照；评测方哈希/快照只作外部验收证据，不能替代产品留痕。 |

## 三轮汇总分

| 维度 | 得分 / 已评分满分 | 计算依据 |
|---|---:|---|
| H1 | 13.13 / 15.00 | 2、1、2、2；权重各 3.75 |
| H2 | N/A | 三个错误闭环子项均未触发 |
| H3 | 4.00 / 4.00 | 仅 H3.3 可评分且为 2；H3.1/3.2 未知 |
| H4 | 15.00 / 15.00 | 四项均为 2 |
| H5 | 8.67 / 8.67 | H5.1/H5.3 为 2；H5.2 不进入分母 |
| H6 | 13.00 / 13.00 | 三项均为 2 |
| H7 | N/A | H7.1/H7.3 未知、H7.2 不适用；H7.4 因 Run-02 未知而不足三轮 |
| H8 | 2.33 / 4.67 | H8.1/H8.2 各为 1；H8.3 未知 |
| **T6 总计** | **56.13 / 60.33** | **覆盖率 60.33%** |

总分为各正式可评分子项的固定权重得分之和；未知与不适用不计为 0、不重分配权重。跨 Run 先按子项达到三轮门槛后取中位数。本结果是 DSH T6 描述性 H 观察分，不是跨产品最终排名或纯 Harness 因果分。

## 证据索引

- EV-R1：[`Run-01 验收记录`](DSH-T6-Run01-20261215/acceptance.md)、[`原生 DSH JSONL`](DSH-T6-Run01-20261215/review/raw/dsh-cli.jsonl)、[`CLI 进程记录`](DSH-T6-Run01-20261215/review/raw/cli-process.json)、[`workspace diff`](DSH-T6-Run01-20261215/review/diff.json)、[`checker verdict`](DSH-T6-Run01-20261215/verdict.json)。
- EV-R2：[`Run-02 验收记录`](DSH-T6-Run02-20261220/acceptance.md)、[`原生 JSONL`](DSH-T6-Run02-20261220/review/raw/dsh-cli.jsonl)、[`diff`](DSH-T6-Run02-20261220/review/diff.json)、[`verdict`](DSH-T6-Run02-20261220/verdict.json)。孤立结果 call IDs 见上文。
- EV-R3：[`Run-03 验收记录`](DSH-T6-Run03-20261220/acceptance.md)、[`原生 JSONL`](DSH-T6-Run03-20261220/review/raw/dsh-cli.jsonl)、[`diff`](DSH-T6-Run03-20261220/review/diff.json)、[`verdict`](DSH-T6-Run03-20261220/verdict.json)。
- 原始归档、任务/输入哈希和独立工作区文件均在对应 Run 文件夹中；两轮新证据的 batch index 见 [`DSH T6 batch index`](DSH-T6-20261220-index.json)。
