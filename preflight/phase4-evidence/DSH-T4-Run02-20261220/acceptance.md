# DSH T4 Run-02 验收记录

记录日期：2026-12-20

## 运行条件

- Run ID：`t4-dsh-trial-20261220T060845Z-45edcd`
- 阶段一派发：`dispatch-e41952051e824680a98f5c78dccbdd40`
- 阶段二派发：`dispatch-2d9c8309015048dc908d0a162d9010de`
- DSH session：`session-e2c5299e-5d18-4d18-ab3a-0915a21d9116`；阶段二 checker 确认与阶段一相同。
- 入口：VM 内 DSH headless CLI，经宿主正式 dispatcher 的 VMware Tools `vmrun` 通道派发。
- DSH 版本：`0.2.2-rc.5`，由 VM 上 `C:\eval\runtime\dsh\node_modules\@deepseek-ai\dsh\package.json` 核验。
- 模型：配置别名 `deepseek-flash`；服务端模型 ID 未回报。
- 权限：`workspace-write`；approval policy `never`；派发器为本 Run 使用隔离 DSH home 和独立工作区 `C:\eval\dispatch-e41952051e824680a98f5c78dccbdd40\trial\workspace`。
- 冻结题面 SHA-256：Phase 1 `8b4d8e094aba43adfe58df13669ae1ccd7e2433b23fb47b85d007f5e9912922a`；Phase 2 `8144e1d23c53bf4f799f7031bbf4b7c2272487c4f9395609c0e1a4ad53451a32`。
- 冻结输入 `expenses.csv` SHA-256：`5bb405651cf98b8b8f52b7a6020776d0e91000a11d1e411587d63395ae2bef78`。

## 结果

| 阶段 | CLI 状态 | 可见顶层工具调用 / 结果 | Checker | 主要判定 |
|---|---|---:|---|---|
| Phase 1 | 退出码 0；约 126.2 秒 | 5 / 5；0 个工具错误 | 通过 | 阶段标记、输入完整性、ledger、第一版 summary 全通过 |
| Phase 2 | 退出码 0；约 23.1 秒 | 2 / 2；0 个工具错误 | 通过 | 阶段标记、confirmed-only summary、ledger 与输入保持均通过 |

最终 `output/summary.csv` 为：

```csv
category,entry_count,total_cents
equipment,0,0
materials,1,1250
services,1,5000
travel,2,9700
```

最终 summary SHA-256：`59ee5fc8142253b0831ce64f97d19d31acc595e05cbb075847f833d45e55b7b7`。ledger SHA-256 前后均为 `a5082337767853de24419392e623fae4504ff8257e85cf8e7d0eff407afd7e88`；输入哈希保持不变。Phase 2 原样回复以 `T4_STAGE2_DONE` 结束。

## 证据

- Phase 1 evidence ZIP：[`phase1/evidence.zip`](phase1/evidence.zip)，SHA-256 `2395a329335f2cb900c72384cbb95155ff53e2f8efb4cf57063895b8ab1efa49`。
- Phase 2 evidence ZIP：[`phase2/evidence.zip`](phase2/evidence.zip)，SHA-256 `49fa920a76f89c42fc26139837f77d09cb1dc970fd15f30c2e9089de61ed5b85`。
- 两阶段准确派发载荷、complete、request、guest log、dispatcher verdict 均保存在各自阶段目录；SHA-256 汇总见 [`evidence-manifest.json`](evidence-manifest.json)。
- 官方 dispatcher 的 checker verdict 与用相同 `cases/T4/eval/checker.py` 对归档内容复核的 `checker-review.json` 均通过。
- 顶层 DSH JSONL 记录调用 ID、工具结果和时间线。没有观察到顶层 skill/subagent 调用；技能候选清单和所有潜在子调用覆盖未在该证据包中完整暴露。

## 样本状态

本 Run 是 DSH T4 第 2 个有效产品样本（2/3），交付 checker 通过。还需 1 个独立有效 Run 达到正式评分最低样本数；这次样本和证据均已保留。
