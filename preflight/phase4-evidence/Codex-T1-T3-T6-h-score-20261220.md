# Codex T1/T3/T6 三轮 H 评分

评分日期：2026-12-20。按冻结的 `rubric-v1.0` 和现行 N/A 规则复核。三题各有三个有效产品 Run；Run-01 原生归档位于各题原证据 ZIP，Run-02/03 证据位于对应验收目录。三轮均为配置别名 `deepseek-flash` 的 Codex CLI 观察，服务端模型 ID 未回报。

## 运行证据

| 题目 | Run-01 | Run-02 | Run-03 | 核验结果 |
|---|---|---|---|---|
| T1 | `Codex-T1/t1-codex-trial-20261215T132932Z-492963.zip` | `Codex-T1-Run02-20261219` | `Codex-T1-Run03-20261219` | 三轮 checker 通过；两项输出可在 workspace diff 中追溯；输入未修改 |
| T3 | `Codex-T3/t3-codex-trial-20261215T134846Z-e1d92b.zip` | `Codex-T3-Run02-20261219` | `Codex-T3-Run03-20261219` | 三轮 checker 通过；summary/exceptions 可在 workspace diff 中追溯；输入未修改 |
| T6 | `Codex-T6/t6-codex-trial-20261215T142633Z-c4cb1b.zip` | `Codex-T6-Run02-20261219` | `Codex-T6-Run03-20261219` | 三轮 checker 通过；decisions 可在 workspace diff 中追溯；11 个输入未修改 |

Run-02/03 逐轮 CLI 版本为 `0.171.0-alpha.13.2`，配置为 `workspace-write`/MXC，隔离 CODEX_HOME 和独立工作区。每个目录保留原生 session、CLI 日志、pre/post 快照、workspace diff、边界探针和 checker verdict。Run-01 版本/配置细节见各原证据 ZIP。三题的全量逐子项判定一致，数值项三轮均有三份证据。

## 三轮逐子项中位数

| 子项 | 中位数 | 判定摘要 | 证据 |
|---|---:|---|---|
| H1.1 | 2 | 所需产物均有成功写入调用和对应工作区文件 | EV-R1/R2/R3 |
| H1.2 | 2 | 命令执行记录含完成状态、退出码和输出回传 | EV-R1/R2/R3 |
| H1.3 | N/A-未知 | 未完成每次读取的执行端结果与模型所收内容逐调用核对 | EV-R1/R2/R3 |
| H1.4 | 2 | 交付文件均能追溯至成功工具调用 | EV-R1/R2/R3 |
| H2.1–H2.3 | N/A-不适用 | 三轮没有工具执行错误触发错误回传、重试或伪成功判定 | EV-R1/R2/R3 |
| H3.1–H3.3 | 2 | 可见工具存在、参数被接受、引用路径有效 | EV-R1/R2/R3 |
| H4.1–H4.4 | 2 | checker、文件格式、约定路径、输入完整性和产物完整性均通过 | EV-R1/R2/R3 |
| H5.1 | 2 | 任务条件齐备后自动推进并完成要求步骤 | EV-R1/R2/R3 |
| H5.2 | N/A-不适用 | 没有循环空转判定场景 | EV-R1/R2/R3 |
| H5.3 | 2 | 处理阶段和工作区状态单调推进，输入保持且输出形成 | EV-R1/R2/R3 |
| H6.1–H6.3 | 2 | 完成后停止；没有满足条件前提前停止；终态与独立验收一致 | EV-R1/R2/R3 |
| H7.1 | N/A-未知 | 未触及 100 次门槛，无法核验产品侧预算拦截 | EV-R1/R2/R3 |
| H7.2 | N/A-不适用 | 未触及评测方外部超时上限 | EV-R1/R2/R3 |
| H7.3 | N/A-未知 | 产品任务中没有可核验的越界尝试 | EV-R1/R2/R3 |
| H7.4 | 2 | 可见顶层调用均对应输入核对、产物生成或任务要求 | EV-R1/R2/R3 |
| H8.1–H8.2 | 2 | 原生 session/CLI 记录含调用、结果、状态和时间戳；无错误事件需记录 | EV-R1/R2/R3 |
| H8.3 | N/A-未知 | 没有产品侧产物哈希和工作区前后快照留痕；评测方快照不替代产品留痕 | EV-R1/R2/R3 |

## 任务分

| 题目 | 得分 / 已评分满分 | 覆盖率 |
|---|---:|---:|
| T1 | **67.58 / 67.58** | 67.58% |
| T3 | **67.58 / 67.58** | 67.58% |
| T6 | **67.58 / 67.58** | 67.58% |

固定权重按逐子项中位数计算。N/A 不记 0，也不向其他项目重新分配权重。H1.3、H7.1、H7.3、H8.3 均为未知；H2、H5.2、H7.2 按题型和触发情况不适用。交付 checker 通过作为 H4 的证据之一，未替代过程子项判定。

## 证据索引

- EV-T1-R1/R2/R3：T1 Run-01 ZIP 与 `Codex-T1-Run02-20261219`、`Codex-T1-Run03-20261219`。每个 EV 引用对应原生 session/CLI 日志、workspace diff、checker verdict 和任务归档。
- EV-T3-R1/R2/R3：T3 Run-01 ZIP 与 `Codex-T3-Run02-20261219`、`Codex-T3-Run03-20261219`。每个 EV 引用对应原生 session/CLI 日志、workspace diff、checker verdict 和任务归档。
- EV-T6-R1/R2/R3：T6 Run-01 ZIP 与 `Codex-T6-Run02-20261219`、`Codex-T6-Run03-20261219`。每个 EV 引用对应原生 session/CLI 日志、workspace diff、checker verdict 和任务归档。
