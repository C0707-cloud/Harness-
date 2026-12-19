# WorkBuddy VM 稳定运行操作卡

用途：减少每轮正式任务前重复检查 SSH、桌面桥和 VM relay，以及无依据重启。

## 2026-12-17 核验状态

- `vm_health` 返回 `ok=true`、Windows Session 1、桌面尺寸 2358×1360。VMware Workstation 当前打开 `Hardness-T1-Win11`，VM 桌面显示 WorkBuddy 5.13.1。
- SSH `vm_exec` 只读查询成功。VM 的 `D:` 是虚拟 CD-ROM，当前卷标 `DSH_SUITE`；VM 内不存在旧运行手册记载的 `D:\Hardness-VM` 路径。
- 宿主机四个 WorkBuddy 输入 ISO 已生成、逐文件回读校验并放在 `D:\Hardness-VM`。它们尚未挂载到 VM、复制到工作区或提交。铺设步骤见[输入介质操作说明](input-transfer.md)。

这些观察只证明当时通道和界面状态；不证明后续产品任务成功。不要按旧路径假设 ISO 已挂载。

## 三条通道的职责

| 通道 | 用途 | WorkBuddy 正式 Run 的使用规则 |
|---|---|---|
| 桌面控制桥（`vm_health`、`vm_windows`、`vm_tree`、`vm_action`） | 检查并操作 VM 交互桌面 | 唯一的正式提交入口；使用已登录的 WorkBuddy 桌面客户端 5.13.1 |
| SSH 命令通道（`vm_exec`） | 只读检查进程、读取原生日志、回收证据 | 不用 SSH 启动或操作 GUI；会话 0 的 GUI 不能代表桌面 Session 1 |
| GuestInfo relay / `dispatch-codex-vm.py` | Codex、DSH 等后台产品派发和回收 | 不把它当 WorkBuddy 桌面提交入口；不启动包内 CodeBuddy 模块代替 WorkBuddy 桌面端 |

SSH 可用不代表桌面桥可用，桌面桥可用也不代表 GuestInfo relay 正在轮询。只检查当前任务真正依赖的通道。

## 每轮执行顺序

1. 在同一 VM 会话开始时，分别确认一次桌面桥和 SSH 状态。当前已有成功状态时，不重复做连接探针。
2. 按[输入介质操作说明](input-transfer.md)在宿主机 VMware Workstation 挂载对应只读 ISO；VM 内核对盘符、卷标和 SHA-256，再复制到空白独立工作区。`vm_exec` 不用作输入字节传输。
3. 进入 WorkBuddy 桌面确认版本、模型、权限规则、工作区和冻结题面。保存本 Run 的配置与工作区前快照。
4. 从桌面提交一次题面。看到提交后，以原生 JSONL 的 request/session 和 user_query 确认任务是否真正发送。
5. 等待原生终态并保存工具调用、工作区后快照、diff 和归档哈希；再运行独立 checker。
6. 每 Run 的输入、权限、模型、版本和工作区证据仍需单独留存；连接自检、VM 恢复和 relay 安装不必每轮重做。

## 故障分支

- **SSH 失败、桌面桥正常：**若只需提交任务，可继续桌面流程。日志回收暂不可用时，保留原会话与工作区，先修回收路径；不要重交题面。
- **桌面桥失败、SSH 正常：**不要用 SSH 启动 GUI。做一次桌面桥健康复核；若仍失败，记录桥接故障并暂停桌面提交。不要重启 WorkBuddy 来修 SSH。
- **提交已点击但是否送达不明：**先用 SSH 只读查原生 JSONL、request ID 和 workspace。确认是否存在本轮 user_query/会话后再决定下一步；禁止盲目重发。
- **WorkBuddy daemon 可见但无响应：**进程存在不等于健康。先保存现有会话和日志，只有观察到 daemon 错误或明确无响应证据时才执行一次有记录的恢复；恢复后只复查失败的通道与同一任务状态。
- **VM 不可达：**做一次 VM 电源/会话状态检查。避免循环 SSH 重试、连续重启或反复切换 transport；每次恢复只针对已观察到的故障。

## 运行耗时记录

每次保存以下时间点：桌面提交、原生 user_query、首个模型调用、最后一个工具结果、`end_turn`、证据回收、checker 完成。由这些时间差区分桌面等待、模型/工具执行、VM 通道与归档耗时。没有时间戳前不把总耗时归因于模型或 SSH。

