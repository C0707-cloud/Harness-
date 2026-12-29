# 非参与者盲核包（待执行）

2026-12-29。**状态：待非参与者执行（pending_non_participant_execution）。本人及 AI 未代行盲核，不把本包当作独立初判。**

## 范围

- 全部交付失败 10 条；
- 争议与边界样本 12 条（失败、过程范围、H 分取样等争议/关键判例）；
- 预抽成功 10 条：从通过样本池按固定种子 20261229 分层外随机抽取，抽样清单与可复现脚本见 answer-key.sealed.json / next_submission.py。

## 执行方法

1. 由非本项目参与者打开 `cases.csv` 与 `case-sheets/<blind_id>.md`，按冻结题面、输入哈希与 checker 断言核对原始材料（原始证据在项目工作区内部路径，未随离线阅读包分发）。
2. 在 `review-form-template.csv` 为每个 blind_id 填写独立判定（通过/失败/无法判定）、依据与已查证据；不要先打开 `answer-key.sealed.json`。
3. 完成后对照 answer-key 记录一致/不一致清单；不一致项进入复盘，不直接改判已锁定结果。

## 边界

- 本包不包含新的运行、不改动冻结题面与判据、不重评 H 分。
- 盲核实际执行者、时间与结果应在回填后单独留档；在完成前，E3/D3 仍按“单人评分、未完成独立初检”报告。
- 本包为内部工作材料，不进入离线阅读包。

[案例表](cases.csv) · [复查表模板](review-form-template.csv) · [密封答案键](answer-key.sealed.json) · [题面对齐](../../preflight/current-20261229/TASK-ALIGNMENT.md)
