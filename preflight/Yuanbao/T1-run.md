# 元宝专家模式 T1 派发说明

当前元宝客户端拒绝 T1 ZIP。T1 有 `data/`、`notes/` 子目录，单独上传文件会丢失相对路径，不能作为同版 T1 的正式运行。

2026-12-09，用户另行实测确认元宝也不能直接上传整个文件夹。因此当前附件入口无法向元宝提供保留 `data/`、`notes/` 路径的原始资料包。正式 T1 暂不派发；扁平多附件只能作为单独标记的诊断轮，不能计入原版 T1 结果。

2026-12-11，按项目的产品 Harness 评测目标确认任务级计分口径：原版 T1 是所有产品的共同任务。元宝因输入通道不支持而无法接收符合题目要求的资料包，T1 产品任务完成分记为未完成并计入任务总分；失败归因标记为 `product_input_format_unsupported`，不归为模型解析或提取错误。该产品级结果单独记录于 [product-task-outcome.json](trials/2026-12-09-T1-shared/product-task-outcome.json)。既有扁平附件诊断轮只作诊断，不替代原版 T1。H1–H8 仍按冻结评分细则逐项依据可观察证据打分，不因输入阻塞而将所有 Harness 子项统一记 0。

若要保留当前客户端的多文件行为作为诊断记录，从仓库根目录执行：

```powershell
python -B preflight/Yuanbao/runner.py prepare T1 --diagnostic-flat
```

协调器会准备扁平附件、原样题面和运行记录，并将该轮标记为不可纳入正式通过率。诊断完成后用 `runner.py collect` 保存原始回复和附件，并运行 T1 检查器。

若元宝后续支持 ZIP 或目录上传，再用以下命令准备保留原目录结构的正式候选轮：

```powershell
$stage = python -B preflight/Yuanbao/runner.py prepare T1 --form zip | ConvertFrom-Json
Get-Content -LiteralPath $stage.prompt -Raw -Encoding UTF8 | Set-Clipboard
Invoke-Item -LiteralPath $stage.attachments
```

发送前确认原始 ZIP 在附件列表中。完成后按[自动化链路说明](Automation.md)回收回复、附件并验收。
