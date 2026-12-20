# T4 其他产品样本盘点与直接传输

2026-12-19 历史盘点：本表按当时“每组合 3 个有效 Run”的评分最低门槛盘点 T4；T4 两阶段合计一轮，输入符合协议的产品失败计入样本数。2026-12-20 起采集目标调整为 5 轮，达到 3 轮的既有评分保持锁定，追加轮次单列敏感性分析。

| 产品 | 已有可复核 T4 交付轮次 | 到 3 轮还差 | 现有证据与范围 |
| --- | ---: | ---: | --- |
| Codex CLI | 1 | 2 | `t4-codex-trial-20261215T141041Z-50152b`；阶段二未更新 `summary.csv`，已裁为有效失败样本，计入 1/3。见 `preflight/Codex-T4-sample-adjudication-20261219.json`。 |
| DSH headless | 1 | 2 | `t4-dsh-trial-20261215T115606Z-6a437c`，交付 checker 通过。历史记录中第一阶段加载 ACL 技能；正式 H 排名准入须按当期已确认的默认技能条件复核，交付轮次不因此抹去。若该轮不能进入同条件 H 主分，须另外备齐 3 轮该条件下的 Run。 |
| WorkBuddy | 3 | 0 | 2026-12-19 三个独立 T4 工作区，六个阶段检查均通过；已单独验收与计分。 |
| 豆包办公 | 1 | 2 | `2026-12-09-T4-manual` 两阶段 checker 通过；完整工具事件不足，作为可复核交付观察，H 过程项按证据覆盖评分。 |
| 元宝专家模式 | 1 | 2 | `t4-yuanbao-20261211t031316z-ada47b3c` 两阶段通过，上传包与冻结输入哈希一致；内部工具不可见。原目录在当前工作树缺失，但 `git show HEAD:.../run-ledger.json` 可读；本次未恢复或删除旧证据。 |

Codex、DSH、WorkBuddy 属于本地共同任务主排名；豆包、元宝的整体产品表现单列。上述“交付轮次”不直接等于各 H 子项的可评分样本数。

## 传输准备

`preflight/stage-t4-direct-vm.py` 已验证宿主机冻结文件的 SHA-256，并计划通过 VMware Guest Operations 的 `CopyFileFromHostToGuest` 直接传入，不挂载新的 ISO，也不经 SSH 写入。每个槽位有独立 `C:\eval\t4-direct-<batch>\<slot>` 工作区，阶段二题面单独放在 `operator` 目录，须在各轮阶段一通过后才提交。

计划槽位：`codex-02/03`、`dsh-02/03/04`、`doubao-02/03`、`yuanbao-02/03`。`dsh-04` 仅预备给旧轮不能进入同条件 H 主分的情形，并非要求额外补跑一轮。元宝槽位采用 `input.zip` 上传形式，其余槽位采用 `input/expenses.csv` 文件形式。



## Direct transfer index

The first T4-only temporary folder is superseded. Current paths use C:/eval/<Task>/<Product>/Run-<NN>; see [simple index](../ranking-direct-staging-20261219/README.md).
