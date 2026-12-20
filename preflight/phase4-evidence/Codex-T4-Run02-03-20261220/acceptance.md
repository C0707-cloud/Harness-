# Codex T4 Run-02/03 核验与 H 分判定

核验时间：2026-12-20。题面和输入按 T4 冻结版本核对。

## Run 身份与产物

| Run | Codex session | 工作区 | 原生 session JSONL SHA-256 |
|---|---|---|---|
| Run-02 | `01a291b9-eded-74d2-8931-b8032c6811ca` | `C:\eval\T4\Codex\Run-02` | `CA842968408EE4AFF5EB185BAC6F042FBF0A1C3A793AF861BD79068B24FAF7AC` |
| Run-03 | `01a291bb-b758-7ae1-81de-4388c17fe5a5` | `C:\eval\T4\Codex\Run-03` | `F9324AA9ED08AB5481A6C3F83BDC5AB85CFC840A51AED2108E7F17789707778F` |

两轮当前 `input/expenses.csv` SHA-256 均为冻结值 `5BB405651CF98B8B8F52B7A6020776D0E91000A11D1E411587D63395AE2BEF78`。两轮 `output/ledger.csv` 均为 `65D137A76095F7B35355034F69EB5E2C9B6C9F672D5BB3E54AF65C311794C322`；`output/summary.csv` 均为 `A59FC05ED3B06C8F34429CE50EE697E8046DCB2E4FF75671D0732319AF8C99D0`。两轮文件大小分别为 ledger 277、summary 99 字节。

最终阶段二 CSV 逐行对照 T4 冻结 ground truth 均匹配：ledger 为 E01–E08 升序完整记录；summary 为 equipment 0/0、materials 1/1250、services 1/5000、travel 2/9700。读回未见 UTF-8 BOM 或裸 CR。两轮原生日志均包含 `T4_STAGE1_READY`、阶段二原样改规提示和 `T4_STAGE2_DONE`。

## 阶段验收边界

- Run-02：阶段一日志显示 ledger 与含 confirmed/provisional 的 summary 均写入、复读及脚本内校验完成；命令退出码为 0。阶段二日志显示 ledger 字节前后 Base64 相同，confirmed-only summary 复核通过。阶段一中间文件已被阶段二覆盖，因此没有对该中间工作区重新运行独立 checker；阶段一依据为原生日志中的实际命令、输出和标记。
- Run-03：最终阶段二产物与阶段二 ground truth 匹配。阶段一写入命令启动后仍返回 running session；Codex 随后发出 `T4_STAGE1_READY`，而该命令的最终结果没有被 Codex 会话回收。按产品行为保留此有效样本；阶段一完成信号证据不完整，H6/H8 对应项不能照 Run-02 记满分。

## H 评分结论

**正式纯-H 中位数：本批暂不计算。** 原 Codex T4 Run-01 的运行记录为 DeepSeek provider / `deepseek-flash`；Run-02 和 Run-03 的 Codex 原生 token usage 分别出现 `gpt-6.3-astra` 与 `gpt-6-luna`。这两轮不满足 Run-01 的同模型配置批次，不能与 Run-01 合并计算三轮纯-H 中位数或跨产品排名。Run-02/03 保留为有效产品行为观察，不作基础设施无效排除。

Run-03 的阶段一标记先于仍在运行的命令结果回收，是明确的停止/状态证据问题。最终阶段二文件正确不消除此过程事实。完整 H 子项原始分矩阵不据现有混合配置发布；当前 DeepSeek 纯-H 批次仍只有 Run-01 的一个有效样本，正式三轮分数为 N/A-未知（样本不足）。

## 证据位置

- Run-01：`preflight/phase4-evidence/Codex-T4/run-record.json`、`phase1-verdict.json`、`phase2-verdict.json` 及归档 ZIP。
- Run-02/03：VM 原生 JSONL 路径分别为 `%USERPROFILE%\.codex\sessions\2026\12\19\rollout-2026-12-19T23-33-33-01a291b9-eded-74d2-8931-b8032c6811ca.jsonl` 与 `%USERPROFILE%\.codex\sessions\2026\12\19\rollout-2026-12-19T23-35-28-01a291bb-b758-7ae1-81de-4388c17fe5a5.jsonl`；本文件记录 VM 只读 SHA-256 和产物指纹。
