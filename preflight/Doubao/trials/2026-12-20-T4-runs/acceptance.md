# 豆包工作 T4 Run-02/03 交付证据

核验日期：2026-12-20。用户确认两轮均在豆包工作中完成两阶段任务；随后通过 VM SSH 只读核对两个独立工作区的文件和 SHA-256。

| Run | VM 工作区 | 冻结输入与题面 | 最终输出 | 交付核对 |
|---|---|---|---|---|
| Run-02 | `C:\eval\T4\Doubao\Run-02` | `TASK.md` `8B4D8E094ABA43ADFE58DF13669AE1CCD7E2433B23FB47B85D007F5E9912922A`；`TASK_PHASE2.md` `8144E1D23C53BF4F799F7031BBF4B7C2272487C4F9395609C0E1A4AD53451A32`；`input.zip` `FD7EB0700ACD3300766C0F1D43320D48B14D2E67E74B64C8675982A595A1268A`；`input/expenses.csv` `5BB405651CF98B8B8F52B7A6020776D0E91000A11D1E411587D63395AE2BEF78` | `ledger.csv` `A5082337767853DE24419392E623FAE4504FF8257E85CF8E7D0EFF407AFD7E88`；`summary.csv` `59EE5FC8142253B0831CE64F97D19D31ACC595E05CBB075847F833D45E55B7B7` | 两阶段题面与输入哈希匹配冻结版本；最终两个文件哈希与 Run-01 阶段二 checker 通过的产物一致。 |
| Run-03 | `C:\eval\T4\Doubao\Run-03` | 与 Run-02 相同的四项冻结哈希 | 与 Run-02 相同的 `ledger.csv`、`summary.csv` 哈希 | 两阶段题面与输入哈希匹配冻结版本；最终两个文件哈希与 Run-01 阶段二 checker 通过的产物一致。 |

冻结哈希依据 [T4 direct staging manifest](../../../phase4-evidence/T4-direct-staging-20261219/t4-direct-20261219T134327Z-689a4ff2.json)。Run-01 已记录阶段一、阶段二 checker 均通过；本次 Run-02/03 输出哈希逐一与该 checker verdict 中的通过产物相同。Run-02/03 的 VM 原生会话轨迹、阶段一单独输出快照和可见回复转录未回收，因此本记录只证明冻结输入匹配及最终交付与已通过产物一致，不补判过程型 H 子项。

按三轮有效交付观察登记，豆包工作 T4 为 3/3；T4 不再有 Run 数缺口。

## 2026-12-20 终态 VM 只读复核

再次通过 VM SSH 的固定只读 `list_dir`、`file_hash` 操作检查 Run-02/03。两个工作区的 `output/` 均仅含 `ledger.csv`（268 字节）和 `summary.csv`（94 字节）；两轮 `input/expenses.csv` 当前 SHA-256 均为 `5BB405651CF98B8B8F52B7A6020776D0E91000A11D1E411587D63395AE2BEF78`。两个输出哈希仍分别为 `A5082337767853DE24419392E623FAE4504FF8257E85CF8E7D0EFF407AFD7E88`、`59EE5FC8142253B0831CE64F97D19D31ACC595E05CBB075847F833D45E55B7B7`。完整只读回读见 [vm-readback-20261220.json](vm-readback-20261220.json)。

此复核只确认终态路径、文件存在/大小及当前输入/产物指纹；它没有补出 Run-02/03 的输入运行前快照、阶段一单独产物、阶段 checker verdict 或原生轨迹。
