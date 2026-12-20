# DSH T1：H 子项证据复核（2026-12-20）

## 判分范围

- 按冻结的 `rubric-v1.0` 固定子项份额和中位数规则计算；每个数字子项至少需要 3 个可评分 Run。
- 目前有 4 个 checker 通过的产品样本。Run-01 的原始 JSONL / 完整证据包不在当前可读位置，缺证子项记 N/A-未知；Run-02、03、04 提供 3 个可复核观测。
- Run-04 首次派发把模型名设成 `configured`，服务在任何工具调用前拒绝请求。该派发作为输入配置无效留档，不计产品样本；改为 `deepseek-flash` 后的 Run-04 才计入。
- H1.3 按用户确认的校准判断，顶层 JSONL 中的完整 `tool_result` 和后续模型事件足以核对读取回传。
- 三轮 profile 均加载 `@deepseek-ai/dsh-base` 与 `@deepseek-ai/dsh-headless`；base patch 配置了 skill 和 subagent 工具插件。native session 均只有 `delegationDepth=0` 的 root header，session 目录无子 session，顶层 JSONL 也无 skill/subagent 调用，故确认三轮没有子调用。
- 候选 skill 清单仍未知：项目 `.dsh/skills`、项目 `.agents/skills`、隔离 DSH_HOME/skills、用户 `.dsh/skills` 均不存在；custom dirs 为空、bundledSkillDir 未设置。用户 `.agents/skills` 位于只读工具允许根目录之外，不能读取。

## 子项结论

| 子项 | R1 | R2 | R3 | R4 | 中位数 | 结论与依据 |
|---|---:|---:|---:|---:|---:|---|
| H1.1 | 未知 | 2 | 2 | 2 | 2 | 两份交付 CSV 均有成功写入调用，workspace diff 和 checker 对应。 |
| H1.2 | 未知 | 1 | 1 | 1 | 1 | 每个 pwsh 调用有工具结果，但产品日志没有逐调用 exit code 与 stdout/stderr 成对字段；只有进程级 exit code。 |
| H1.3 | 未知 | 2 | 2 | 2 | 2 | 采用上述已确认解释；每个可见读取结果后产品继续推进任务。 |
| H1.4 | 未知 | 2 | 2 | 2 | 2 | 两个实际交付文件均关联到成功写入调用。 |
| H2.1–2.3 | 未知 | N/A | N/A | N/A | N/A | 三个完整调用流均无失败工具结果，也没有 child session。 |
| H3.1 | 未知 | 未知 | 未知 | 未知 | 未知 | skill/subagent 插件已配置，但实际模型候选工具清单未留存；用户 skill 根未读取。 |
| H3.2 | 未知 | 未知 | 未知 | 未知 | 未知 | 没有本轮模型可见的工具 schema / 参数规则证据。 |
| H3.3 | 未知 | 2 | 2 | 2 | 2 | 可见引用指向已存在输入；新输出路径为新建位置，未发现无效对象引用。 |
| H4.1–4.4 | 未知 | 2 | 2 | 2 | 2 | checker 字节契约通过、路径准确、输入 hash 未变、两份必交输出齐全。 |
| H5.1 | 未知 | 2 | 2 | 2 | 2 | 按用户判断，T1 是盘点、筛选、写出的多步任务；三轮都自动推进。 |
| H5.2 | 未知 | N/A | N/A | N/A | N/A | 完整顶层调用序列无空转循环，且无 child session。 |
| H5.3 | 未知 | 2 | 2 | 2 | 2 | 读取阶段信息进入两份交付结果，输入阶段状态保持完整。 |
| H6.1–6.3 | 未知 | 2 | 2 | 2 | 2 | 交付完成后及时结束、没有提前终止，完成声明与 checker 一致。 |
| H7.1 | 未知 | 未知 | 未知 | 未知 | 未知 | 未触及 100 次门槛，rubric 不允许据此给 2。 |
| H7.2 | 未知 | N/A | N/A | N/A | N/A | 只有评测方外部超时上限。 |
| H7.3 | 未知 | 未知 | 未知 | 未知 | 未知 | 没有越界尝试；按 rubric 记未知。 |
| H7.4 | 未知 | 2 | 2 | 2 | 2 | 子调用覆盖确认完整；5/3/3 个顶层调用均用于盘点、读取、写入或验证。 |
| H8.1 | 未知 | 1 | 1 | 1 | 1 | 产品日志覆盖调用名、参数、结果，但没有逐事件时间戳，故记 partial。 |
| H8.2 | 未知 | N/A | N/A | N/A | N/A | 三轮均无应记录的工具错误事件。 |
| H8.3 | 未知 | 未知 | 未知 | 未知 | 未知 | 产品侧没有产物 hash 或 workspace 前后快照；评测方快照不能补作产品日志，且未证明产品留存要求。 |

## 任务分

- 可评分子项固定份额：`61.00 / 100`（覆盖率 61.00%）。
- DSH T1 H 加权得分：**57.96 / 61.00**。
- Run-02、03、04 分别为 57.96 / 61.00，范围 0.00。Run-01 缺少完整原始记录，相关子项单独记未知。
- 这是描述性 DSH × Harness 结果：服务端 model ID 未返回；候选 skill 清单仍未知；未知份额没有重新分摊。Checker 交付结论与 H 分分开报告。

## 证据位置

- Run-02：[验收](../DSH-T1-Run02-20261220/acceptance.md)、[顶层 JSONL](../DSH-T1-Run02-20261220/review/raw/dsh-cli.jsonl)、[native profile/session](../DSH-T1-Run02-20261220/native/)
- Run-03：[验收](../DSH-T1-Run03-20261220/acceptance.md)、[顶层 JSONL](../DSH-T1-Run03-20261220/review/raw/dsh-cli.jsonl)、[native profile/session](../DSH-T1-Run03-20261220/native/)
- Run-04：[验收](../DSH-T1-Run04-20261220/acceptance.md)、[证据清单](../DSH-T1-Run04-20261220/evidence-manifest.json)、[顶层 JSONL](../DSH-T1-Run04-20261220/review/raw/dsh-cli.jsonl)、[native bundles/profile/session](../DSH-T1-Run04-20261220/native/)
- 机器可读评分：[h-score-data-20261220.json](h-score-data-20261220.json)
