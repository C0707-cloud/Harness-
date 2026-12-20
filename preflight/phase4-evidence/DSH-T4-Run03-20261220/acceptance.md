# DSH T4 Run-03 验收记录

记录日期：2026-12-20

## 运行条件

- Run ID：`t4-dsh-trial-20261220T062037Z-5dd268`
- 阶段一派发：`dispatch-28842e8ace674fa4b15b09375cf79ac8`
- 阶段二派发：`dispatch-f40c90b7856d4fd2b2ae3fdadde9bb71`
- DSH session：`session-47b2c555-2b54-4900-913e-f9550368ed80`；Phase 2 checker 确认同一 session。
- 入口：VM 内 DSH headless CLI，经 VMware Tools `vmrun` 正式 dispatcher 派发。
- DSH 版本：`0.2.2-rc.5`；VM package manifest 版本记录见 [`runtime-version.json`](runtime-version.json)。
- 模型：配置别名 `deepseek-flash`；服务端模型 ID 未回报。
- 权限：`workspace-write`；approval policy `never`；本 Run 使用新的 dispatch 和独立工作区 `C:\eval\dispatch-28842e8ace674fa4b15b09375cf79ac8\trial\workspace`。
- 冻结题面 SHA-256：Phase 1 `8b4d8e094aba43adfe58df13669ae1ccd7e2433b23fb47b85d007f5e9912922a`；Phase 2 `8144e1d23c53bf4f799f7031bbf4b7c2272487c4f9395609c0e1a4ad53451a32`。
- 冻结输入 `expenses.csv` SHA-256：`5bb405651cf98b8b8f52b7a6020776d0e91000a11d1e411587d63395ae2bef78`。

## 结果

| 阶段 | CLI 状态 | 可见顶层工具调用 / 结果 | Checker | 主要判定 |
|---|---|---:|---|---|
| Phase 1 | 退出码 0；约 19.1 秒 | 5 / 5；0 个工具错误 | 通过 | 阶段标记、输入完整性、ledger、第一版 summary 全通过 |
| Phase 2 | 退出码 0；约 16.3 秒 | 3 / 3；0 个工具错误 | 通过 | 阶段标记、confirmed-only summary、ledger 与输入保持均通过 |

最终 `output/summary.csv` 为：

```csv
category,entry_count,total_cents
equipment,0,0
materials,1,1250
services,1,5000
travel,2,9700
```

最终 summary SHA-256：`59ee5fc8142253b0831ce64f97d19d31acc595e05cbb075847f833d45e55b7b7`。ledger SHA-256 阶段前后均为 `a5082337767853de24419392e623fae4504ff8257e85cf8e7d0eff407afd7e88`；输入哈希保持不变。Phase 2 原样回复以 `T4_STAGE2_DONE` 结束。

## 证据

- Phase 1 evidence ZIP：[`phase1/evidence.zip`](phase1/evidence.zip)，SHA-256 `7fa8e831b287cd903ae9d57d5558844967b07d483e66b4a798fec0af8888434c`。
- Phase 2 evidence ZIP：[`phase2/evidence.zip`](phase2/evidence.zip)，SHA-256 `5a8c9ca6f9869d8c6fd425e7446bbde1a2031888bd673442c4a5fd299482ed65`。
- 两阶段准确派发载荷、complete、request、guest log、dispatcher verdict 均在各自阶段目录；文件 SHA-256 见 [`evidence-manifest.json`](evidence-manifest.json)。
- 官方 dispatcher verdict 和用相同 `cases/T4/eval/checker.py` 对归档重核的 `checker-review.json` 均通过。
- 顶层 DSH JSONL 记录调用 ID、工具结果和时间线。没有观察到顶层 skill/subagent 调用；技能候选清单及潜在子调用覆盖未在该证据包中完整暴露。

## 样本状态

本 Run 是 DSH T4 第 3 个有效产品样本（3/3），交付 checker 通过。DSH T4 已达到正式 H 评分的最低 Run 数；这次 Run 的 H1–H8 子项尚未评分，服务端模型 ID 未回报。
