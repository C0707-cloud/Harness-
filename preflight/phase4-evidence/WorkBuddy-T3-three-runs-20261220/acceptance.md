# WorkBuddy T3 三轮交付验收与 H 评分

日期：2026-12-20。按当前有效 Run 的前三轮计算；旧 T3 Run 已排除，不抵扣样本数。交付 checker 与 H1–H8 过程分开报告。

## 交付验收

三轮均以冻结题面、只读介质中的三份冻结输入执行，三份输入 SHA-256 均与冻结清单相同。三轮 request model ID 为 `deepseek-v4.1-flash`，但服务端实际模型版本、逐轮 WorkBuddy 版本、权限和默认技能/插件状态未留证。按已确认口径继续计分，分数属于模型×Harness 描述性结果；跨产品准入另审。

| Run | Run ID | Session / request | 原生日志 | 调用 / 返回 | 输出摘要 / 例外 SHA-256 | checker |
|---|---|---|---|---:|---|---|
| T3(1) | `t3-workbuddy-20261219-session-0b981d51` | `0b981d51-4c0d-4677-96a7-ad5d4ec32d4b` / `01a28cc027fb7743ad566b4849948cd0` | 97,772 B；42 行；SHA-256 `3d692267d00d784c745af49ae5361ce194828ce1854b6006209f83d5f0f5a76d` | 13 / 13 | `832d6e77…02a4d` / `56a6fe51…ac0be` | 通过 |
| T3(2) | `t3-workbuddy-20261219T085725Z-facd4edf` | `facd4edf-4fbd-4ade-ae54-633083364fd6` / `01a28e98d0df7f50825301d66fa7c5ad` | 69,014 B；29 行；SHA-256 `12249ac839cd89489c391b8ac9d190bbf316c2539adfb5d6846ffb45f0cd573a` | 8 / 8 | `832d6e77…02a4d` / `95c6d967…3f3b32` | 通过 |
| T3(3) | `t3-workbuddy-20261219T085734Z-d542548c` | `d542548c-80a1-46b3-abb9-58b61eb5d972` / `01a28e98fe157f418ab676d17828a81b` | 87,961 B；41 行；SHA-256 `b7e9ecddf9ecf129a1d0c00492cf0bbc21ee1463683eabf5afedf1bec154cbaa` | 10 / 10 | `832d6e77…02a4d` / `08668058…ef611d` | 通过 |

checker 对 summary 与 exceptions 的表头和记录集合均通过；两份文件的字节、UTF-8、无 BOM、LF 检查也通过。Run-02/03 回收副本 SHA-256 与 VM 文件一致。checker 工作区和逐轮记录见 [T3-1](T3-1/run-manifest.json)、[T3-2](T3-2/run-manifest.json)、[T3-3](T3-3/run-manifest.json) 及各自的 `checker-verdict.json`。冻结题面 SHA-256：`8846131a44a20df954c982f6d3bbed992fc2c34897f487a597f53675485214a7`；冻结输入哈希记录于各 Run manifest。

**范围偏差：** 三轮原生日志均显示在任务工作区额外写入 `.workbuddy/memory/2026-12-19.md`。题面要求只写 `output/summary.csv` 与 `output/exceptions.csv`，因此 H4.2 每轮记 0。T3(2) 的格式检查 Bash 命令以 exit code 2 结束（组合命令同时列出当时尚不存在的 `.workbuddy` 路径）；该状态在原生日志中完整记录，最终 CSV 仍通过独立 checker。T3(3) 的 `present_files` 预览调用超时；两份已保存文件仍通过 checker。

## H1–H8 汇总

依冻结 rubric-v1.0，对三个有效 Run 的每个可计子项取中位数；子项固定份额不因 N/A 重新分配。

**WorkBuddy T3 描述性 H 分：70.92 / 78.00，覆盖率 78%。**

| 维度 | 得分 / 可计满分 | 汇总判定 |
|---|---:|---|
| H1 工具执行保真度 | 15.00 / 15.00 | 四项中位数均为 2 |
| H2 错误反馈闭环 | N/A / 0.00 | 三项均未知；可评分错误事件没有覆盖三轮 |
| H3 调用合法性 | 12.00 / 12.00 | 三项中位数均为 2 |
| H4 环境状态一致性 | 11.25 / 15.00 | 4.2 中位数为 0；其他三项为 2 |
| H5 循环自持性 | 13.00 / 13.00 | 三项中位数均为 2 |
| H6 停止条件确定性 | 10.83 / 13.00 | 6.1 中位数 1；6.2、6.3 为 2 |
| H7 预算与权限执行 | 3.00 / 3.00 | 仅 7.4 可计且中位数为 2；7.1–7.3 未知 |
| H8 过程可追溯性 | 5.83 / 7.00 | 8.1、8.2 为 2；8.3 为 1 |

单 Run 诊断分：T3(1) **71.58 / 78.00**；T3(2) **70.92 / 78.00**；T3(3) **70.92 / 78.00**。正式三轮汇总使用逐子项中位数，不对单 Run 总分取中位数。

逐项证据事实、分值、中位数、固定权重及 N/A 理由在 [h-score-data.json](h-score-data.json)。本分是按用户确认的缺配置信息处理方式生成的模型×Harness 描述性观察分，不代表纯 Harness 因果差异；当前没有可发布的跨产品 T3 名次。

## 证据编号

| EV | 路径 | 内容 |
|---|---|---|
| EV-T3-R1-LOG | [T3-1 run manifest](T3-1/run-manifest.json) 与原 [T3(next) native-log manifest](../WorkBuddy-T3-next-20261219/native-log-manifest.json) | 原生 JSONL 路径、哈希、调用与返回计数、终止状态；本轮回读完整日志已用于逐项复核。 |
| EV-T3-R2-LOG | [T3-2 run manifest](T3-2/run-manifest.json) | VM 原生 JSONL 路径与 SHA-256、完整调用/结果计数、错误状态及最终终止状态。 |
| EV-T3-R3-LOG | [T3-3 run manifest](T3-3/run-manifest.json) | VM 原生 JSONL 路径与 SHA-256、完整调用/结果计数、预览超时及最终终止状态。 |
| EV-T3-R1-CHECK | [T3-1 checker verdict](T3-1/checker-verdict.json) | 冻结输入副本和回收产物 checker 结果。 |
| EV-T3-R2-CHECK | [T3-2 checker verdict](T3-2/checker-verdict.json) 与 [checker workspace](T3-2/checker-workspace/) | 冻结输入完整性、实际回收 CSV 字节哈希及两个表格检查。 |
| EV-T3-R3-CHECK | [T3-3 checker verdict](T3-3/checker-verdict.json) 与 [checker workspace](T3-3/checker-workspace/) | 冻结输入完整性、实际回收 CSV 字节哈希及两个表格检查。 |
| EV-T3-INPUT | 三份 [Run manifest](T3-1/run-manifest.json)、[Run manifest](T3-2/run-manifest.json)、[Run manifest](T3-3/run-manifest.json) | 冻结题面与三份输入 SHA-256，以及输入来自只读 `D:\input` 的来源记录。 |

## 下一步

下一步核对 WorkBuddy T4 三轮的 H 子项正式分和证据包状态；T4/T6 的并行验收按用户要求留在另一个对话处理。
