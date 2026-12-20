# WorkBuddy VM 输入介质与工作区铺设

## 冻结与传输规则

- 正式入口是 VM 中 WorkBuddy 桌面客户端。SSH/`vm_exec` 只用于只读状态核查和证据回收，不用于把任务字节写入 VM；GuestInfo relay 也不用于提交 WorkBuddy 任务。
- 每题使用独立的只读 ISO，盘内只含原样 `TASK.md`、`input/` 和 `input-manifest.json`。不放 `eval/`、checker、答案、产品提交器或可自动运行脚本。
- 在 WorkBuddy 里新建本 Run 的空工作区；用 VM 桌面文件管理器把 ISO 上的 `TASK.md` 与 `input/` 复制到工作区。保持 ISO 挂载只读，禁止从它直接写输出。
- 复制后由评测侧读取盘内清单，逐文件核对工作区输入 SHA-256。保存 ISO 哈希、盘符/卷标、工作区路径、前快照及核验结果，再在 WorkBuddy 桌面提交题面。
- 模型实际执行的题面必须从该工作区提交；原生日志中的 `user_query` 与冻结题面核对。checker 留在宿主评测端，T5 的 `input/verify_report.py` 例外：它是题面明确授权、随题输入的只读验证程序。

## 已冻结介质

用 `build-input-media.py` 构建，依赖固定为 `pycdlib==1.23.0`（隔离依赖目录见 `preflight/t4-builder-readiness-20261215.json`）。构建器会逐文件从 ISO 回读并比对字节；盘内清单记录每个输入的路径、字节数和 SHA-256。冻结 ISO 的整盘哈希见 [iso-index.json](materials/iso/iso-index.json)。

当前宿主机副本位于 `D:\Hardness-VM`。VM 的 `D:` 是 VMware 虚拟 CD-ROM；上次只读核查看到它挂载 `DSH_SUITE`，所以每次正式任务前都要重新确认当前介质。挂载时在 VMware Workstation 的当前 VM 设置中将 CD/DVD 指向对应 `workbuddy-<task>-input-v1.iso`；不经文件传输工具、SSH 或 relay 注入字节。切换每题光盘前记录当时 VM 介质状态。

**T3 介质（2026-12-19）**　T3 已加入构建器支持列表。输入介质位于宿主机 `D:\Hardness-VM\workbuddy-t3-input-v1.iso`，SHA-256：`8805d5f2f8ba7a268e989913d8d94fa1e376ab9de8c0dd879c75b97bac5c3dd4`；ISO 索引副本为 `workbuddy-t3-input-v1-iso-index.json`。盘内共 5 个文件：原样 `TASK.md`、`input/orders.csv`、`input/policy.json`、`input/refunds.csv` 和 `input-manifest.json`；构建器回读校验通过。宿主机清单副本见 [T3 输入清单](materials/iso-T3-v1/input-manifest.json)，构建记录见 [T3 介质记录](t3-input-media-20261219.json)。本次仅生成并复制宿主机介质，尚未挂载到 VM 或启动产品 Run。

**T1 介质（2026-12-19）**　为补足 T1 样本，已从冻结源生成 `workbuddy-t1-input-v1.iso`，包括原样 `TASK.md`、6 份 `input/` 文件和清单，不含 `eval/`。构建器已逐文件回读核验，工作区和宿主机 `D:\Hardness-VM` 两份 ISO 的 SHA-256 同为 `bb278412d763146ca7e2107ead96256e06457e72ad11742bd17da06355a34461`。T1 的嵌套输入目录由构建器创建 Joliet 目录后写入；清单见 [T1 输入清单](materials/iso-T1-v1/input-manifest.json)。此处只准备介质，尚未在 VM 挂载或提交产品 Run。

## 每题派发门槛

1. VMware 当前仅运行目标 VM `Hardness-T1-Win11`；确认 WorkBuddy 5.13.1、DeepSeek-V4.1-Flash、C2 工作区权限规则和本 Run 空白工作区。
2. 挂载对应任务 ISO；在 VM 只读确认卷标与题目一致（`WB_T1` 至 `WB_T6`），并核对清单/输入 SHA-256。
3. 从 ISO 复制到本 Run 的全新工作区。核对只出现该题的允许输入和 `TASK.md`，运行前拍摄工作区快照。T2/T5 的任务输入按原样保留。
4. 从 WorkBuddy 桌面一次性提交本阶段冻结题面。确认原生 `user_query`、session、working directory 与本 Run 唯一关联后才继续；结果不明时先只读查会话，绝不盲目重发。
5. 结束后归档原生日志、工作区前后快照、diff、模型/权限/技能记录、ISO 与输入哈希、checker 结果。T4 第一阶段先离线 checker；只有通过才在同一 WorkBuddy 会话发送 `TASK_PHASE2.md`。

## T2/T5 扩展任务冻结包

便于宿主评测归档的 ZIP 只作冻结副本，不是 VM 传输通道：

- `materials/workbuddy-t2-frozen-v1.zip`：仅含 `TASK.md`、`input/test_totals.py`、`input/totals.py`。
- `materials/workbuddy-t5-frozen-v1.zip`：仅含 `TASK.md`、`input/requests.csv`、`input/verify_report.py`。
- [manifest.json](materials/manifest.json) 记录以上逐文件哈希、大小和 ZIP 哈希。T2/T5 合成演练和正式 checker 仍从 `cases/T2/eval/`、`cases/T5/eval/` 由评测方使用，不进入产品工作区。
