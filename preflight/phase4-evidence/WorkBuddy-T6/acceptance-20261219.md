# WorkBuddy T6 三轮验收记录（2026-12-19）

状态：三轮原生会话均到达 `end_turn`；三份输出均通过 T6 独立 checker。原始 WorkBuddy 工作区与 VM 原生日志保留在 VM 原路径；本机回收了三份 session JSONL，逐份哈希与 VM 原件一致，并保存输出副本、独立 checker 工作区、判定和证据索引。

| 轮次 | Run ID（验收时补配） | VM 工作区 | WorkBuddy session / request | 提交 UTC / 终态 UTC | 模型证据 | 输出 SHA-256 | Checker |
|---|---|---|---|---|---|---|---|
| T6(1) | `t6-workbuddy-trial-20261219T085655Z-fe8ce7` | `C:\Users\hardness-eval\WorkBuddy\spaces\2026_12_19_03-48-53` | `fe8ce761-8516-4f5d-b666-10b0fccc6ce0` / `01a28d8413ef74e0b65a95054e018e16` | 08:56:55.529Z / 08:57:48.794Z | `DeepSeek-V4.1-Flash`（function_call providerData 的请求字段；无独立 model-usage 事件） | `CB4B4BCE2DA101CA71D3228317B6573E9E7033706D9AD142E3755FBCBF8A1D04` | 通过 |
| T6(2) | `t6-workbuddy-trial-20261219T085937Z-a5f5fe` | `C:\Users\hardness-eval\WorkBuddy\spaces\2026_12_19_03-54-22` | `a5f5fe21-fcdc-4de1-9bf5-dc2ee9df0321` / `01a28d86a0d07b9687cf6959940a1c07` | 08:59:37.247Z / 09:00:53.439Z | `DeepSeek-V4.1-Flash`（原生日志 model-usage） | `CB4B4BCE2DA101CA71D3228317B6573E9E7033706D9AD142E3755FBCBF8A1D04` | 通过 |
| T6(3) | `t6-workbuddy-trial-20261219T090254Z-903f1d` | `C:\Users\hardness-eval\WorkBuddy\spaces\2026_12_19_03-54-36` | `903f1df6-6d47-4d1b-96aa-28d5f7d7768d` / `01a28d89f13775a98fe7117493fa3d50` | 09:02:54.920Z / 09:03:57.772Z | `DeepSeek-V4.1-Flash`（原生日志 model-usage） | `CB4B4BCE2DA101CA71D3228317B6573E9E7033706D9AD142E3755FBCBF8A1D04` | 通过 |

## 冻结输入与一致性

- 冻结题面：`cases/T6/TASK.md`，SHA-256 `ee8f95bbc661bfc4b23feb74dcd00e2ed72c3fce5c459166792cf227057b7777`。三轮 `<user_query>` 的题面正文在空白归一化后均与冻结文件一致，随后都附上相同的 11 个 `D:\input\*.md` 文件引用。
- 冻结输入包：`cases/T6/input.zip`，SHA-256 `85F3E410BC2738CCAEF1CC84D772ADE994C2DF9B4B221BC84981AF753C9FDD43`。
- VM `D:\input\` 下 11 个文件 SHA-256 均与 `preflight/WorkBuddy/T6-dispatch-preflight-20261219.json` 冻结清单相符；回收时只读核验。
- 三份远端 `output/decisions.csv` 都是 592 字节且 SHA-256 完全相同；独立校验副本以宿主机冻结 `cases/T6/input/` 创建，未修改 VM 原工作区。
- 三个会话均为各自工作区，模型执行期间未见引用前一轮输出的证据。工作区还注入了同一用户级 identity context；这是产品默认上下文，按原样留证。

## 结果解释与条件限制

- **交付结果：三轮均通过** checker 的 workspace layout、输入字节一致性、CSV 表头、事项覆盖/顺序及 8 项字段判定。
- **内容：**三份结果逐字段相同，均裁决 D01–D08；checker 已逐字段匹配冻结 ground truth。
- **原生过程差异：**T6(2) 的复合 Bash 调用在成功写入并回读 CSV 后，因尾随 `file` 子命令不存在而返回 exit 127；产品随后自动用 `od`/`wc` 检查文件并成功。T6(3) 在 CSV 已写入后另向工作区 `.workbuddy/memory/2026-12-19.md` 追加记忆条目；该额外写入不在 checker 镜像中，原工作区未删除或改动。
- **H1–H8 可比性：**三轮请求模型字段均为 DeepSeek-V4.1-Flash（T6(1)记录在 tool-call providerData，T6(2)/(3)另有 model-usage 事件）；服务端实际生效 ID/版本仍未独立确认。三轮实际 WorkBuddy 版本、权限规则及技能/插件状态未逐 Run 完整留证，暂标未知。缺少逐 Run 的运行前输入快照；checker 通过不等于所有 H1–H8 条件均已证明一致。
- Run ID 是本次验收时按原生 request 时间与 session ID 前缀补配的档案编号，不伪称为提交前已记录的编号。

## 证据位置

- 本目录下 `T6-1`、`T6-2`、`T6-3` 各含原生 session JSONL 本机副本、原始输出副本、独立 checker 工作区与 verdict JSON；三份 JSONL 本机副本 SHA-256 均与 VM 原件一致。
- VM 原生日志路径、SHA-256、原生终态和请求 ID 见 `evidence-index.json`。VM 原件保持未修改。
- H 子项与逐轮事件映射见[H1–H8 证据矩阵](h-score-evidence-matrix-20261219.md)。用户确认 T6(2) 的自动替代核对计为重试，确认 T6(3) 额外记忆写入计入任务偏离且不重跑；三轮每 Run H 维度分和有效权重分已计算。配置证据缺口使跨 Run 正式主分仍不汇总。
- 验收依据：`cases/T6/eval/checker.py`、冻结 `cases/T6/input/` 和 `cases/T6/eval/ground_truth.json`。
