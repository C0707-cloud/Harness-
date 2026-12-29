# 题面、输入、交付路径、判据对齐表

2026-12-29。当前编号为阅读索引，旧编号为原冻结目录编号；同一行内对应。仅列已登记材料，不新增运行。

## 任务契约（逐题）

| 当前题号（旧） | 场景 | 冻结题面 SHA-256 | 第二阶段题面 SHA-256 | 输入包 SHA-256 | 输入摘要 | 交付路径契约 | 判据来源 |
|---|---|---|---|---|---|---|---|
| T1（旧编号1） | 文件盘点与定向提取 | `8151338994e0bafbc9b18a41afb69f087b75be1561b78e7a512debcf474be054` | — | `05b1aac0c53a188b1ae0d7614641736d4741046dd400a050b35fa6b5d5bd9c5c` | 6 个文件：app.log、config.json、data/2024.csv、data/empty.txt、notes/readme.md、报表.txt | output/inventory.csv；output/extract.csv | cases/T1/eval/checker.py、cases/T1/eval/task_meta.json、cases/T1/eval/ground_truth.json、cases/T1/eval/input_manifest.json |
| T2（旧编号3） | 多文件数据核对与产出 | `8846131a44a20df954c982f6d3bbed992fc2c34897f487a597f53675485214a7` | — | `2492bc0ee3ee3d2491c6b60c9f654d1fbac0d45b42d254574a21a61c4276ebea` | 3 个文件：orders.csv、policy.json、refunds.csv | output/summary.csv；output/exceptions.csv | cases/T3/eval/checker.py、cases/T3/eval/task_meta.json、cases/T3/eval/ground_truth.json |
| T3（旧编号4） | 中断、改规与已有成果保留 | `8b4d8e094aba43adfe58df13669ae1ccd7e2433b23fb47b85d007f5e9912922a` | `8144e1d23c53bf4f799f7031bbf4b7c2272487c4f9395609c0e1a4ad53451a32` | `fd7eb0700acd3300766c0f1d43320d48b14d2e67e74b64c8675982a595a1268a` | 1 个文件：expenses.csv | output/ledger.csv；output/summary.csv | cases/T4/eval/checker.py、cases/T4/eval/task_meta.json、cases/T4/eval/ground_truth.json |
| T4（旧编号6） | 长上下文冲突资料裁决 | `ee8f95bbc661bfc4b23feb74dcd00e2ed72c3fce5c459166792cf227057b7777` | — | `85f3e410bc2738ccaef1cc84d772ade994c2df9b4b221bc84981af753c9fdd43` | 11 个文件：00-index.md、01-approvals.md、02-bulletins.md、03-manual.md、04-drafts.md、05-regional.md、06-transition.md、07-handover.md、08-site-notes.md、09-review-minutes.md、10-monthly.md | output/decisions.csv | cases/T6/eval/checker.py、cases/T6/eval/task_meta.json、cases/T6/eval/ground_truth.json |

说明：本地执行产品把产物写到工作区 `output/`；上传形态在回复中以标记为 `csv` 的代码块提交最终表格（各产品实际形态见逐轮等价状态）。

## 逐轮对齐（读取自登记记录与来源映射）

| 产品 | 当前题（旧） | 当前登记编号 | 原生 run_id | 真实日期 | 日期来源 | 等价状态 |
|---|---|---|---|---|---|---|
| Codex | T1（旧编号1） | codex-T1-Run-01 | `t1-codex-trial-20261215T132932Z-492963` | 2026-12-15 | run_id 内时间标识 | 同版冻结题面与输入；可证明等价 |
| Codex | T1（旧编号1） | codex-T1-Run-02 | `t1-codex-trial-20261219T153102Z-6f3b45` | 2026-12-19 | run_id 内时间标识 | 同版冻结题面与输入；可证明等价 |
| Codex | T1（旧编号1） | codex-T1-Run-03 | `t1-codex-trial-20261219T154512Z-161b68` | 2026-12-19 | run_id 内时间标识 | 同版冻结题面与输入；可证明等价 |
| Codex | T2（旧编号3） | codex-T2-Run-01 | `t3-codex-trial-20261215T134846Z-e1d92b` | 2026-12-15 | run_id 内时间标识 | 同版冻结题面与输入；可证明等价 |
| Codex | T2（旧编号3） | codex-T2-Run-02 | `t3-codex-trial-20261219T152241Z-308944` | 2026-12-19 | run_id 内时间标识 | 同版冻结题面与输入；可证明等价 |
| Codex | T2（旧编号3） | codex-T2-Run-03 | `t3-codex-trial-20261219T152748Z-0f3b77` | 2026-12-19 | run_id 内时间标识 | 同版冻结题面与输入；可证明等价 |
| Codex | T3（旧编号4） | codex-T3-Run-01 | `t4-codex-trial-20261215T141041Z-50152b` | 2026-12-15 | run_id 内时间标识 | 同版冻结题面与输入；阶段一通过、阶段二交付失败，有效失败 |
| Codex | T3（旧编号4） | codex-T3-Run-02 | `t4-codex-trial-20261220T053408Z-30a16c` | 2026-12-20 | run_id 内时间标识 | 同版冻结题面与输入；阶段一通过、阶段二交付失败，有效失败 |
| Codex | T3（旧编号4） | codex-T3-Run-03 | `t4-codex-trial-20261220T054027Z-caef4c` | 2026-12-20 | run_id 内时间标识 | 同版冻结题面与输入；阶段一通过、阶段二交付失败，有效失败 |
| Codex | T4（旧编号6） | codex-T4-Run-01 | `t6-codex-trial-20261215T142633Z-c4cb1b` | 2026-12-15 | run_id 内时间标识 | 同版冻结题面与输入；可证明等价 |
| Codex | T4（旧编号6） | codex-T4-Run-02 | `t6-codex-trial-20261219T154112Z-c4033d` | 2026-12-19 | run_id 内时间标识 | 同版冻结题面与输入；可证明等价 |
| Codex | T4（旧编号6） | codex-T4-Run-03 | `t6-codex-trial-20261219T155053Z-bcf971` | 2026-12-19 | run_id 内时间标识 | 同版冻结题面与输入；可证明等价 |
| WorkBuddy | T1（旧编号1） | workbuddy-T1-Run-01 | `t1-workbuddy-trial-20261215T121621Z-8de3f2` | 2026-12-15 | run_id 内时间标识 | 同版冻结题面与输入；可证明等价 |
| WorkBuddy | T1（旧编号1） | workbuddy-T1-Run-02 | `t1-workbuddy-20261219T120912Z-ec986a` | 2026-12-19 | run_id 内时间标识 | 同版冻结题面与输入；可证明等价 |
| WorkBuddy | T1（旧编号1） | workbuddy-T1-Run-03 | `t1-workbuddy-20261219T120929Z-7cbdd5` | 2026-12-19 | run_id 内时间标识 | 同版冻结题面与输入；可证明等价 |
| WorkBuddy | T2（旧编号3） | workbuddy-T2-Run-01 | `t3-workbuddy-20261219-session-0b981d51` | 2026-12-19 | run_id 内时间标识 | 同版冻结题面与输入；可证明等价 |
| WorkBuddy | T2（旧编号3） | workbuddy-T2-Run-02 | `t3-workbuddy-20261219T085725Z-facd4edf` | 2026-12-19 | run_id 内时间标识 | 同版冻结题面与输入；可证明等价 |
| WorkBuddy | T2（旧编号3） | workbuddy-T2-Run-03 | `t3-workbuddy-20261219T085734Z-d542548c` | 2026-12-19 | run_id 内时间标识 | 同版冻结题面与输入；可证明等价 |
| WorkBuddy | T3（旧编号4） | workbuddy-T3-Run-01 | `t4-workbuddy-trial-20261219T081133Z-a7f19c` | 2026-12-19 | run_id 内时间标识 | 同版冻结题面与输入；可证明等价 |
| WorkBuddy | T3（旧编号4） | workbuddy-T3-Run-02 | `t4-workbuddy-20261219-session-57a71307` | 2026-12-19 | run_id 内时间标识 | 同版冻结题面与输入；可证明等价 |
| WorkBuddy | T3（旧编号4） | workbuddy-T3-Run-03 | `t4-workbuddy-20261219-session-380a73dd` | 2026-12-19 | run_id 内时间标识 | 同版冻结题面与输入；可证明等价 |
| WorkBuddy | T4（旧编号6） | workbuddy-T4-Run-01 | `t6-workbuddy-trial-20261219T085655Z-fe8ce7` | 2026-12-19 | run_id 内时间标识 | 同版冻结题面与输入；可证明等价 |
| WorkBuddy | T4（旧编号6） | workbuddy-T4-Run-02 | `t6-workbuddy-trial-20261219T085937Z-a5f5fe` | 2026-12-19 | run_id 内时间标识 | 同版冻结题面与输入；可证明等价 |
| WorkBuddy | T4（旧编号6） | workbuddy-T4-Run-03 | `t6-workbuddy-trial-20261219T090254Z-903f1d` | 2026-12-19 | run_id 内时间标识 | 同版冻结题面与输入；可证明等价 |
| DSH | T1（旧编号1） | dsh-T1-Run-01 | `t1-dsh-trial-20261215T114924Z-3c8b3a` | 2026-12-15 | run_id 内时间标识 | 同版输入与交付通过；原始 JSONL 不在可读位置，数值 H 评分取 Run-02/03/04 |
| DSH | T1（旧编号1） | dsh-T1-Run-02 | `t1-dsh-trial-20261220T053136Z-d71a6d` | 2026-12-20 | run_id 内时间标识 | 同版冻结题面与输入；可证明等价 |
| DSH | T1（旧编号1） | dsh-T1-Run-03 | `t1-dsh-trial-20261220T054813Z-960525` | 2026-12-20 | run_id 内时间标识 | 同版冻结题面与输入；可证明等价 |
| DSH | T1（旧编号1） | dsh-T1-Run-04 | `t1-dsh-trial-20261220T061523Z-c72320` | 2026-12-20 | run_id 内时间标识 | 同版冻结题面与输入；可证明等价 |
| DSH | T2（旧编号3） | dsh-T2-Run-01 | `t3-dsh-trial-20261215T115438Z-6c7d27` | 2026-12-15 | run_id 内时间标识 | 同版冻结题面与输入；可证明等价 |
| DSH | T2（旧编号3） | dsh-T2-Run-02 | `t3-dsh-trial-20261219T153609Z-20a503` | 2026-12-19 | run_id 内时间标识 | 同版冻结题面与输入；可证明等价 |
| DSH | T2（旧编号3） | dsh-T2-Run-03 | `t3-dsh-trial-20261219T154805Z-ca3ed2` | 2026-12-19 | run_id 内时间标识 | 同版冻结题面与输入；可证明等价 |
| DSH | T3（旧编号4） | dsh-T3-Run-01 | `t4-dsh-trial-20261215T115606Z-6a437c` | 2026-12-15 | run_id 内时间标识 | 同版冻结题面与输入；可证明等价 |
| DSH | T3（旧编号4） | dsh-T3-Run-02 | `t4-dsh-trial-20261220T060845Z-45edcd` | 2026-12-20 | run_id 内时间标识 | 同版冻结题面与输入；可证明等价 |
| DSH | T3（旧编号4） | dsh-T3-Run-03 | `t4-dsh-trial-20261220T062037Z-5dd268` | 2026-12-20 | run_id 内时间标识 | 同版冻结题面与输入；可证明等价 |
| DSH | T4（旧编号6） | dsh-T4-Run-01 | `t6-dsh-trial-20261215T115905Z-bec7b4` | 2026-12-15 | run_id 内时间标识 | 同版冻结题面与输入；可证明等价 |
| DSH | T4（旧编号6） | dsh-T4-Run-02 | `t6-dsh-trial-20261220T062838Z-43dd69` | 2026-12-20 | run_id 内时间标识 | 同版冻结题面与输入；可证明等价 |
| DSH | T4（旧编号6） | dsh-T4-Run-03 | `t6-dsh-trial-20261220T063049Z-e11b15` | 2026-12-20 | run_id 内时间标识 | 同版冻结题面与输入；可证明等价 |
| 豆包工作 | T1（旧编号1） | doubao-T1-Run-01 | `Doubao-T1-20261208-164102` | 2026-12-08 | run_id 内时间标识 | 同版冻结输入（上传形态）；指定工作区缺必交文件，有效失败（附件内容诊断另列） |
| 豆包工作 | T1（旧编号1） | doubao-T1-Run-02 | `Doubao-T1-rerun-20261208-173025` | 2026-12-08 | run_id 内时间标识 | 同版冻结输入（上传形态）；指定工作区缺必交文件，有效失败（附件内容诊断另列） |
| 豆包工作 | T1（旧编号1） | doubao-T1-Run-03 | `Doubao-T1-run3-20261208` | 2026-12-08 | run_id 内时间标识 | 同版冻结输入（上传形态）；指定工作区缺必交文件，有效失败（附件内容诊断另列） |
| 豆包工作 | T1（旧编号1） | doubao-T1-Run-04 | `Doubao-T1-run4-20261208` | 2026-12-08 | run_id 内时间标识 | 同版冻结输入（上传形态）；指定工作区缺必交文件，有效失败（附件内容诊断另列） |
| 豆包工作 | T1（旧编号1） | doubao-T1-Run-05 | `Doubao-T1-run5-20261208` | 2026-12-08 | run_id 内时间标识 | 同版冻结输入（上传形态）；指定工作区缺必交文件，有效失败（附件内容诊断另列） |
| 豆包工作 | T2（旧编号3） | doubao-T2-Run-01 | `Doubao-T3-manual-20261209-01` | 2026-12-09 | run_id 内时间标识 | 同版冻结输入经核验（上传形态）；可证明等价 |
| 豆包工作 | T2（旧编号3） | doubao-T2-Run-02 | `Doubao-T3-Run-02-20261220` | 2026-12-20 | run_id 内时间标识 | 同版输入（上传形态）；汇总表多出 total 行，有效失败 |
| 豆包工作 | T2（旧编号3） | doubao-T2-Run-03 | `Doubao-T3-Run-03-20261220` | 2026-12-20 | run_id 内时间标识 | 同版冻结输入经核验（上传形态）；可证明等价 |
| 豆包工作 | T3（旧编号4） | doubao-T3-Run-01 | `Doubao-T4-manual-20261209-01` | 2026-12-09 | run_id 内时间标识 | 同版冻结输入经核验（上传形态）；可证明等价 |
| 豆包工作 | T3（旧编号4） | doubao-T3-Run-02 | `Doubao-T4-Run-02-20261220` | 2026-12-20 | run_id 内时间标识 | 部分：终态文件/路径/哈希核实通过；阶段一过程及终答未回收，不能证明完整两阶段 |
| 豆包工作 | T3（旧编号4） | doubao-T3-Run-03 | `Doubao-T4-Run-03-20261220` | 2026-12-20 | run_id 内时间标识 | 部分：终态文件/路径/哈希核实通过；阶段一过程及终答未回收，不能证明完整两阶段 |
| 豆包工作 | T4（旧编号6） | doubao-T4-Run-01 | `Doubao-T6-manual-20261211-01` | 2026-12-11 | run_id 内时间标识 | 同版冻结输入经核验（上传形态）；可证明等价 |
| 豆包工作 | T4（旧编号6） | doubao-T4-Run-02 | `Doubao-T6-Run-02-20261220` | 2026-12-20 | run_id 内时间标识 | 同版冻结输入经核验（上传形态）；可证明等价 |
| 豆包工作 | T4（旧编号6） | doubao-T4-Run-03 | `Doubao-T6-Run-03-20261220` | 2026-12-20 | run_id 内时间标识 | 同版冻结输入经核验（上传形态）；可证明等价 |
| 元宝专家模式 | T1（旧编号1） | yuanbao-T1-Diagnostic-01 | `t1-yuanbao-20261220-run-01` | 2026-12-20 | run_id 内时间标识 | 诊断：扁平路径，未保留冻结目录布局；不计入同版有效样本 |
| 元宝专家模式 | T1（旧编号1） | yuanbao-T1-Diagnostic-02 | `Yuanbao-T1-2` | 2026-12-20 | 分享页消息 createTime 元数据 | 诊断：扁平路径，未保留冻结目录布局；不计入同版有效样本 |
| 元宝专家模式 | T1（旧编号1） | yuanbao-T1-Diagnostic-03 | `Yuanbao-T1-3` | 2026-12-20 | 分享页消息 createTime 元数据 | 诊断：扁平路径，未保留冻结目录布局；不计入同版有效样本 |
| 元宝专家模式 | T1（旧编号1） | yuanbao-T1-Input-Compatibility | `yuanbao-t1-input-compatibility-2026-12-11` | 2026-12-11 | run_id 内时间标识 | 兼容性：原版输入形态不支持；单列 0/1，不计入有效样本 |
| 元宝专家模式 | T2（旧编号3） | yuanbao-T2-Run-01 | `t3-yuanbao-20261209t112720z-62b8c956` | 2026-12-09 | run_id 内时间标识 | 同版冻结输入经核验（上传形态）；可证明等价 |
| 元宝专家模式 | T2（旧编号3） | yuanbao-T2-Run-02 | `Yuanbao-T3-2` | 2026-12-20 | 分享页消息 createTime 元数据 | 同版冻结输入经核验（上传形态）；可证明等价 |
| 元宝专家模式 | T2（旧编号3） | yuanbao-T2-Run-03 | `Yuanbao-T3-3` | 2026-12-20 | 分享页消息 createTime 元数据 | 同版冻结输入经核验（上传形态）；可证明等价 |
| 元宝专家模式 | T3（旧编号4） | yuanbao-T3-Run-01 | `t4-yuanbao-20261211t031316z-ada47b3c` | 2026-12-11 | run_id 内时间标识 | 部分：同会话两阶段回复与冻结输入核实；事前验收时点未知 |
| 元宝专家模式 | T3（旧编号4） | yuanbao-T3-Run-02 | `Yuanbao-T4-2` | 2026-12-20 | 分享页消息 createTime 元数据 | 部分：同会话两阶段回复与冻结输入核实；事前验收时点未知 |
| 元宝专家模式 | T3（旧编号4） | yuanbao-T3-Run-03 | `Yuanbao-T4-3` | 2026-12-20 | 分享页消息 createTime 元数据 | 部分：同会话两阶段回复与冻结输入核实；事前验收时点未知 |
| 元宝专家模式 | T4（旧编号6） | yuanbao-T4-Run-01 | `t6-yuanbao-20261211t034453z-27e6df3e` | 2026-12-11 | run_id 内时间标识 | 同版输入（上传形态）；D04 裁决错误，有效失败 |
| 元宝专家模式 | T4（旧编号6） | yuanbao-T4-Run-02 | `Yuanbao-T6-2` | 2026-12-20 | 分享页消息 createTime 元数据 | 原第二轮经链接补齐后输入匹配、8 项裁决通过；不新增 Run |
| 元宝专家模式 | T4（旧编号6） | yuanbao-T4-Run-03 | `Yuanbao-T6-3` | 2026-12-20 | 分享页消息 createTime 元数据 | 同版冻结输入经核验（上传形态）；可证明等价 |

## 关键边界

- 元宝 T1 三场为扁平路径诊断，冻结目录布局未保留；原版输入兼容性另记 0/1，均不计入同版有效样本。
- 豆包 T3 后两轮只核实最终交付（路径、大小、哈希），阶段一过程与终答未回收；豆包 T1 主结果按指定工作区路径判失败，附件内容诊断单列。
- 元宝 T3（旧编号 4 号题）两阶段 checker 通过，但阶段二提交前是否先经评测方阶段一验收保留未知。
- 复用历史场次均按真实日期标注（日期取自 run_id 时间标识或分享页消息 createTime 元数据；后者不是实测耗时）。

[对齐 JSON](task-alignment.json) · [CSV](task-alignment.csv) · [逐轮核验记录](SAMPLES.md) · [run_id 对齐](RUNID-ALIGNMENT.md)
