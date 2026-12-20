# WorkBuddy T1 补轮派发前卡

状态：**仅完成宿主机材料准备；未挂载 T1 ISO、未建立本轮 VM 工作区、未提交题面。**

## 计划编号与冻结材料

- 计划 Run ID：`t1-workbuddy-trial-20261219T120046Z-e6889c`。这是派发前分配的编号，不计为已执行 Run。
- 目标入口：评测 VM 中 WorkBuddy 桌面客户端；包内模块、SSH、relay 均不是本轮提交入口。
- 计划独立工作区：`C:\eval\phase4\WorkBuddy-T1-R2-20261219-e6889c\workspace`。2026-12-19 只读列举 `C:\eval\phase4` 时该目录不存在；仍须在提交前确认空白状态。
- 冻结题面：[TASK.md](../../cases/T1/TASK.md)，SHA-256 `8151338994e0bafbc9b18a41afb69f087b75be1561b78e7a512debcf474be054`。
- 冻结输入包：[input.zip](../../cases/T1/input.zip)，SHA-256 `05b1aac0c53a188b1ae0d7614641736d4741046dd400a050b35fa6b5d5bd9c5c`；本地形态须使用其中相同的 6 份 `input/` 文件。
- T1 只读 ISO：宿主机 `D:\Hardness-VM\workbuddy-t1-input-v1.iso`，SHA-256 `bb278412d763146ca7e2107ead96256e06457e72ad11742bd17da06355a34461`，预期卷标 `WB_T1`。构建器已回读盘内 8 个文件，宿主机副本与工作区副本哈希相同。逐文件清单见 [input-manifest.json](materials/iso-T1-v1/input-manifest.json)，构建记录见 [t1-input-media-20261219.json](t1-input-media-20261219.json)。ISO 内无 `eval/`、checker 或答案。

## 当前 VM 只读观察

- 本会话已确认桌面桥正常；SSH `system_info` 将目标 VMX、显示名和 MAC 核对为 `Hardness-T1-Win11`。
- WorkBuddy 桌面进程位于 `versions\5.13.1\WorkBuddy-app.exe`；这只证明当前进程路径，提交前仍需记录产品界面版本。
- VM `D:\input` 当前只有 `expenses.csv`，是 T4 介质的内容，**不是 T1**。T4/T6 的其他对话尚在处理时，不切换此介质或操作其工作区。

## 提交前一次性核对，逐项落盘后才派发

1. 确认 VM 当前未被 T4/T6 的其他对话占用，再在 VMware 中挂载 T1 ISO。只读确认卷标 `WB_T1`，对盘内 `TASK.md`、6 份输入和清单逐文件核对 SHA-256。
2. 在 VM 用桌面文件管理器建立计划工作区，复制 ISO 中的 `TASK.md`、`input/`，只创建题目需要的空 `output/`。记录工作区初始目录、前快照和输入指纹；checker、答案与 `eval/` 留在产品工作区之外。
3. 在 WorkBuddy 桌面记录本轮应用版本、实际选择的模型及可核实版本、默认技能/插件状态、权限规则及其配置哈希、工作区路径、题面和输入哈希。未知字段在提交前标明，并先决定本轮是正式比较还是描述性观察；不能完成这一步时不提交。
4. 从该独立工作区的冻结 `TASK.md` 原样复制题面，在 WorkBuddy 桌面新会话中提交一次。立即以原生 JSONL 的 `user_query`、request、session、working directory 核实送达；状态不明时只读查证，不盲目重发。
5. 自然终止后回收原始日志、回复、工具调用、工作区后快照与 diff、输入和两个输出 CSV 的 SHA-256，再用 [T1 checker](../../cases/T1/eval/checker.py) 独立验收。checker 失败仍按有效产品结果登记，除非满足协议规定的基础设施无效或评测方发错题/输入条件。

## 本轮尚缺的派发门槛

当前没有 T1 已挂载证据、VM 本轮工作区及前快照、逐 Run 权限和技能记录、提交前正式/描述性分类；因此现在不能提交 T1 题面。旧 T1 在登记表中仍是 `candidate_valid_sample`，本轮编号不预设为第几个正式有效样本。
