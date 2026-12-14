# 元宝任务派发与回收

## 流程

`runner.py` 为 T1、T3、T4、T6 建立独立运行目录，核对本地任务包，准备原样题面和可上传附件，收集回复与下载附件，调用各题已有检查器，并写入运行记录。它不调用元宝私有接口。客户端中的专家模式选择、附件确认和发送仍在官方界面完成。

元宝客户端拒绝 T1 ZIP。T1 资料含 `data/` 和 `notes/` 子目录，逐个上传会改变冻结路径。协调器默认拒绝把扁平文件形态准备成正式 T1 Run。T3、T4、T6 的 ZIP 成员都在根目录，逐个上传可以保留相对路径。

## 准备 T3

```powershell
$stage = python -B preflight/Yuanbao/runner.py prepare T3 | ConvertFrom-Json
if ($LASTEXITCODE -ne 0) { throw 'Yuanbao T3 staging failed' }
Get-Content -LiteralPath $stage.prompt -Raw -Encoding UTF8 | Set-Clipboard
Invoke-Item -LiteralPath $stage.attachments
```

在元宝专家模式新建会话，粘贴题面，选择打开的附件目录内所有文件。核对附件列表后发送。保存发送时间和会话引用。下载模型产物，将完整回复保存为 UTF-8 Markdown。

## 准备 T2 元宝上传试跑

T2 在冻结协议中原本对元宝标为 N/A，因为它是本地仓库和命令执行任务。按用户要求，可用下面的脚本准备一次独立上传形态探索：

```powershell
$stage = python -B preflight/Yuanbao/prepare-t2-upload.py | ConvertFrom-Json
if ($LASTEXITCODE -ne 0) { throw 'Yuanbao T2 staging failed' }
Get-Content -LiteralPath $stage.prompt -Raw -Encoding UTF8 | Set-Clipboard
Invoke-Item -LiteralPath $stage.attachments
```

附件中的 `totals.py` 和 `test_totals.py` 就是工作区根目录的全部文件。题面要求元宝专家模式使用其隔离 Python 执行环境运行指定测试；没有执行工具时必须报告受限，不能编造测试结果。此轮只测试元宝，不要求其他产品重跑；它是冻结主排名之外的探索性 T2 试跑，验收时用 `cases/T2/eval/checker.py` 独立检查交付源码。

## 回收与验收

```powershell
$runId = $stage.run_id
python -B preflight/Yuanbao/runner.py collect $runId --response C:/path/to/response.md --input-confirmed --sent-at '2026-12-09T10:00:00+08:00' --session-reference '可复核的元宝会话链接或标识' --attachment C:/path/to/summary.csv --attachment C:/path/to/exceptions.csv
```

`--input-confirmed` 表示已在发送前按准备目录核对附件。收集器保存回复、附件、SHA-256、检查器判定和运行记录。检查器退出码 0 表示交付通过，1 表示交付未通过。没有 `--input-confirmed` 时，运行保留为待核实。

T4 分两阶段运行。第一阶段用 `prepare T4` 和 `collect`。收集时登记会话引用并确认附件。只有第一阶段检查通过后才能准备第二阶段：

```powershell
$stage2 = python -B preflight/Yuanbao/runner.py prepare T4 --phase 2 --prior-run $runId | ConvertFrom-Json
Get-Content -LiteralPath $stage2.prompt -Raw -Encoding UTF8 | Set-Clipboard
```

在同一元宝会话发送第二阶段题面。用同一 `run_id` 回收，并传 `--phase 2` 和相同的 `--session-reference`。阶段一的 `verdict.json` 会保留，阶段二另存 `phase2-verdict.json`。

```powershell
python -B preflight/Yuanbao/runner.py collect $runId --phase 2 --response C:/path/to/phase2-response.md --session-reference '与阶段一相同的会话标识'
```

## T6 11 份附件核对

T6 上传包在根目录平铺 11 个文件。元宝若只显示部分附件卡片，不能仅凭暂存目录或聊天回复断定输入已完整上传。

1. 使用 `prepare T6` 创建的新 Run，打开该 Run 的 `attachments/`，在元宝专家模式的新会话里逐个选择 11 份文件。
2. 发送前读取完整附件列表，核对文件名恰为 `00-index.md` 至 `10-monthly.md` 的 11 份材料；保存附件列表或文件选择历史。视口只显示部分卡片时，滚动并逐段留证，不能将未见条目推定为已选。
3. 发送后再核对本轮用户消息的附件清单与选择历史一致，记录真实发送时间和会话引用。任一环节不能确认时，不传 `--input-confirmed`，将本轮保留为上传未核实。
4. 回收助手的完整 CSV 回复，并下载 `decisions.csv`（若产品可下载）；分别保存回复、文件、SHA-256 与附件选择历史后运行收集器和 T6 检查器。

## T1 输入限制

准备扁平多附件诊断轮：

```powershell
python -B preflight/Yuanbao/runner.py prepare T1 --diagnostic-flat
```

此轮会明确标为输入路径不符，不纳入同版 T1 通过率。若元宝后续接受原始 ZIP，可用 `prepare T1 --form zip` 准备保持原路径的正式候选轮。

## 当前边界

目前没有已验证的元宝公开派发或会话导出接口。任务提交、附件下载、回复保存仍需在客户端界面完成。协调器自动完成材料校验、运行隔离、回收归档和内容验收。

## 虚拟机内 UI 自动化预检

桌面端操作使用 VMware Guest Operations 在虚拟机已登录的 Windows 会话里运行 UI Automation，不再从宿主机向 VMware 窗口发送坐标点击。脚本按窗口标题和 Edge 窗口类定位元宝；激活窗口后必须读回前台状态。模式和附件按钮通过发送按钮所在工具栏的相对位置识别，不依赖固定分辨率坐标。执行专家模式选择后会重新打开菜单并读回已选状态；未能唯一定位控件或状态不匹配时返回错误，不报告成功。

```powershell
python -B preflight/Yuanbao/ui_probe.py --action Inspect
python -B preflight/Yuanbao/ui_probe.py --action SelectExpert
python -B preflight/Yuanbao/ui_probe.py --action ExpandAttach
```

脚本通过同步 `runProgramInGuest` 等待每个 UIA 动作完成，避免异步启动后的高成本状态轮询。每次结果和传输/执行分段耗时写入 `automation-probe/`。本轮只读定位用时 14.0 秒，专家模式选择用时 17.4 秒，附件菜单检查用时 14.6 秒；超时上限可用 `--timeout` 调整，失败会报告所处阶段。模式选择连续两次读回成功，附件菜单打开并读到「本地文件」「图片」「文件」后自动收起。该预检解决了窗口定位、前台激活、固定坐标漂移和无休止轮询；它尚未自动完成文件选择、任务发送、完成检测及回复/附件回收。发送仍须由操作者确认页面上的附件后执行。
