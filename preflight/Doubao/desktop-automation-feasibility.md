# 豆包工作桌面端 T 任务自动化

2026-12-09。评测入口为 VM 中独立的豆包工作 Windows 客户端。

## 已验证的桌面能力

- 通过 VMware Guest Operations 在已登录来宾账户中启动探针并回收结果。宿主侧先尝试读取文件时遇到正常的「文件尚未生成」状态，随后按原 ID 回收了同一次来宾探针结果。已修正轮询，支持 `--recover-id` 重取原结果。 [首轮探针](automation-probe/ui-discovery-b9955de43f43.metadata.json)
- 首轮探针在主窗口只读到 14 个原生控件。向来宾的 `Chrome_RenderWidgetHostHWND` 请求标准 Windows 无障碍接口后，主窗口有 378 个后代控件，其中 377 个可读。可访问树新增网页文档及「新建项目」「本地电脑」「项目」等控件，未重启客户端或修改启动参数。 [渲染区探针](automation-probe/ui-discovery-d39c8ee01efa.metadata.json)
- 已通过 UI Automation 打开「创建项目」和「添加本地文件夹」，并识别前台原生「选择文件夹」对话框。下一步需实测用新目录完成选择与创建。 [项目表单](automation-probe/2c085ef1c715-controls.json) · [文件夹选择器](automation-probe/426a089b922f-controls.json)
- 历史 T1 第 3–5 轮的三个工作区选择事件都含 `general_agent_task_param_workspace_changed` 和 `resWorkspace`。驱动从本轮开始前的日志偏移读取新增记录，核对完整路径。若项目表单直接显示完整路径，也可用作证据。已在夹具验证排除旧事件与仅部分匹配路径。 [事件提取](automation-probe/native-workspace-events-f1a8654442fb.json)

## 与 WorkBuddy 共用的代码

宿主派发器已注册 `DOU-T1` 至 `DOU-T6`，沿用 WorkBuddy 的派发编号、冻结题面／输入清单、SHA-256 校验、证据回收及原有宿主检查器。豆包的来宾适配器沿用工作区前后快照、证据 ZIP 和续收格式。当前通过 VMware Guest Operations 在登录会话内启动桌面驱动。GuestInfo 是可选的传输机制，其旧接收端心跳过期，本次接入无需依赖它。[宿主派发器](../dispatch-codex-vm.py) · [来宾适配器](run-desktop.py)

本地模拟验证覆盖六题打包、工作区布局和归档。T2 使用原有宿主只读沙箱。T5 附带指定工作区外路径的前后观察。没有确认桌面已提交的归档按自动化中止处理。产物验收仍只依据冻结交付契约，附件另存时保留来源。T4 续跑需要确认同一桌面会话，当前尚未启用。

T4 续跑使用新派发号，沿用第一阶段的 `run_id`、工作区和原生会话。只有第一阶段独立验收通过，输入、台账、汇总和原始回复四项 SHA-256 一致，并确认第一阶段回复仍是原会话最后一轮，才可发第二阶段。两阶段共用 25 分钟，包含阶段间等待。顶层工具调用在可观察时累计，缺失时记录未知。 [T4 冻结说明](../../cases/T4/README.md)

用冻结 T1 包实测了宿主派发、来宾解包和宿主续收，派发编号 `dispatch-1d6a1513ae2f46f3a20619d687175926`。回收 ZIP 的 SHA-256 与来宾清单一致，来宾快照的六个原始输入文件逐字节匹配派发包。驱动在锁屏检查处中止，未提交题面，宿主没有生成交付判定。宿主在检查产物前会核对实际提交、会话、题面指纹和 25 分钟内的桌面终态。

## 现场验证进度

本次操作已到项目创建及文件夹选择。VM 在两次诊断间自动进入睡眠，现已恢复运行。来宾诊断显示主会话的输入桌面不可访问，同会话有 Windows 登录进程。需要用户在 VMware 中解锁。桌面驱动在执行期间向 Windows 请求保持唤醒，退出后解除。 [桌面驱动](desktop-driver.ps1)

已根据来宾控件树实现输入框定位和题面回读。选择器使用 `input-engine-container`、可聚焦控件和文本模式。发送前核对前台窗口、输入焦点和题面文本，并记录冻结文件的 SHA-256。解析检查通过，真实项目中的控件层级和多行题面回读待实测。 [题面回读](desktop-composer.ps1)

解锁后，用 `python -B preflight/Doubao/run-desktop-probe.py --probe prompt` 在合成工作区验证路径、项目创建和题面回读。该命令只把合成题面放进草稿。若此前诊断打开的空项目表单还在，可加 `--continue-open-project`。随后执行合成短任务验证发送、运行、终态和回收，再用冻结正文跑 T1。 [桌面探针](run-desktop-probe.py)
