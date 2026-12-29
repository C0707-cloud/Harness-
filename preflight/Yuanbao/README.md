> **当前状态（2026-12-25）：** 元宝现有材料已核验收尾。T3 三轮通过，T4 三轮两阶段通过；T1 三轮路径诊断失败；T6 三轮中两通过、一失败，第二轮原链接已补齐。旧 T3 O/0 转录错误及 T4 仅回收阶段一的记录已更正。[当前报告](trials/2026-12-25-closeout/REPORT.md)。下文较早统计为历史快照，冲突处以本次原证据更正为准。

# 元宝专家模式预检
任务及运行记录见 [项目总表](../../RUNS.md)。派发与回收步骤见 [自动化链路说明](Automation.md)。


| 项目 | 证据与状态 |
|---|---|
| 产品与版本 | 已证实 Windows 客户端运行自 D:/YuanBao/yuanbao.exe。文件版本和产品版本均为 2.94.0.605，Authenticode 状态 Valid。 |
| 模式与领域 | 切换模型菜单列出快速回答、深度思考、专家模式。专家模式描述为「使用工具，处理多步任务」。可直接提交文本请求，无需选领域。 |
| 文本行为 | 专家模式下发送合成提示，回复正文精确返回 YB-PREFLIGHT-6D92。界面可复制与分享回复，未操作分享。 |
| 模型及采样 | 菜单确认模式可选。服务端模型 ID、版本、固定模型、自定义端点和 temperature 均未取得证据。 |
| 文件与执行基板 | 客户端可见添加入口。合成 TXT 上传与读取已通过，CSV 两个值与原文件一致。分组沿用冻结协议的云端整体打包口径。 |
| 技能、搜索、检索 | 客户端显示技能和深度研究入口。专家模式候选工具、技能关闭、自动触发和实际搜索覆盖未知。 |
| 会话与记忆 | 新建对话后出现空白输入区，仍显示专家模式；可见临时对话入口。本次隔离探针返回 UNKNOWN。记忆开关效果与跨设备回流仍未知。 |
| 原始日志及权限 | 已看到复制回复和分享入口。尚未取得工具调用链、完整覆盖或权限门禁证据。 |

## 自动化限制

首次隔离探针提交被自动审批拒绝，原因是坐标点击后未复核输入区便提交。重新观察确认对话仍为空白，后续只填写并复核草稿的动作因自动审批用量上限未执行。原始操作未用其他方式绕过。

待复验材料为 [合成 TXT](synthetic-input.txt)，SHA-256 为 c665eba8ceb6c081c7adbd2eac7df4cb4bdf59898d58e7368946e10e7f9f5d56。文件探针和新会话对照已经执行，结果见下节。

## 实测补证

- 先核对草稿再提交，隔离探针恢复执行。新会话返回 UNKNOWN，未复述上一会话标记。仅覆盖本次新会话。
- 通过「添加 → 本地文件」上传指定合成 TXT，并从回复代码块核对 code 和 rows，两个值与本机文件一致。用户上传和结构化文本交付已证实。云端内部调用方式、日志覆盖、直接写入本机的能力仍未知。
- 通用设置可见「自动联网搜索」，记忆页可见「使用记忆」，均记录为界面显示。未改动账号设置，开关行为待隔离对照。数据管理页未见工具调用导出，腾讯文档显示未授权。模型身份、固定版本、temperature、技能禁用、检索控制及门禁仍未取得可复核证据。
- 元宝按协议保留 C3／轨 B 及整体打包口径。桌面客户端是本次观察入口，内部执行及调用数仍未知。

[实测证据摘要](evidence.json)

## 2026-12-11 冻结任务状态复核

| 任务 | 观察到的结果 | 输入与计分边界 |
|---|---|---|
| T1 | 客户端拒绝原版 ZIP 且不支持整文件夹上传，冻结输入未能派发。扁平附件诊断改变了冻结路径。 | 产品任务完成记 0，扁平诊断单独留存。见 [T1 产品结果](trials/2026-12-09-T1-shared/product-task-outcome.json)。 |
| T2 | 冻结协议对元宝标记 N/A；上传探索轮已准备但未发送。 | 不进入共同任务排名。见 [T2 试跑台账](runs/t2-yuanbao-upload-pilot-20261211t020311z-8ba741c3/run-ledger.json)。 |
| T3 | 两张表均通过内容检查器。 | 已发送消息上的三份附件名称和显示大小与冻结输入一致，计 1 个有效通过。见 [判定](runs/t3-yuanbao-20261209t112720z-62b8c956/verdict.json) · [附件核验](runs/t3-yuanbao-20261209t112720z-62b8c956/evidence/sent-attachment-verification.json)。 |
| T4 | 两阶段均通过，已核对会话连续性。 | 两阶段合计 1 个有效通过。输入确认依据为虚拟机的文件选择记录、会话附件卡片及第一阶段复现的八行台账。见 [台账](runs/t4-yuanbao-20261211t031316z-ada47b3c/run-ledger.json) · [附件核验](runs/t4-yuanbao-20261211t031316z-ada47b3c/evidence/phase1/input-verification.json)。 |
| T5 | 冻结协议对元宝标记 N/A。 | 不记为 0，也不进入共同任务完成率。 |
| T6 | 8 项裁决中 7 项完全正确。D04 选择公告 `BU-04` 的 `sample_20`，按题面应选择审批 `AP-04` 的 `sample_10`。 | 已发送消息上的 11 份附件名称和显示大小均与冻结输入一致，计 1 个有效失败。见 [判定](runs/t6-yuanbao-20261211t034453z-27e6df3e/verdict.json) · [附件核验](runs/t6-yuanbao-20261211t034453z-27e6df3e/evidence/sent-attachment-verification.json)。 |

## 2026-12-20 元宝 T1 三个新对话复核

直接读取 VM 侧栏中的 `T1(1)`、`T1(2)`、`T1(3)` 三个对话，并按可见 CSV 代码块恢复回复转录后运行冻结 T1 checker。三轮提取均 5/5 通过；盘点三轮均失败。Run-01/02 各缺 `data/2024.csv`、`data/empty.txt`、`notes/readme.md`，Run-03 缺 `data/empty.txt`。三轮回复都声称完成任务。

现场附件卡显示逐个文件形式，完整附件清单和云端原始字节未取得；没有证据确认上传保留了冻结 ZIP 的 `data/`、`notes/` 路径。因此三轮作为输入布局未确认的产品诊断，不并入正式同版样本。按 rubric 对可见终态描述单独做描述性评分，H6.3 三轮均为 0；部分 H 分为 **0.00/4.33**（覆盖设计总分 4.33%），不是完整 H 总分。其他过程项按证据记 N/A-未知/不适用。详见[三轮验收](trials/2026-12-20-T1-three-runs/acceptance.md)、[H 评分](trials/2026-12-20-T1-three-runs/h-score.md)及各 Run 的 checker verdict。

### 待处理的最小补证

共同任务第一遍覆盖已核对，产品任务完成为 2/4。T3、T4、T6 共 3 个有效 Run，分别属于三个任务。T1 输入格式阻断计入产品任务完成统计，扁平诊断单列。[T1 产品结果](trials/2026-12-09-T1-shared/product-task-outcome.json)

T3、T4、T6 均通过 Windows 桌面客户端的专家模式运行。三次运行已保存界面转录、客户端“复制整段回复”取得的原始文本及对应复验记录，T4 包含两个阶段。复制件复验按可见代码块恢复 CSV 围栏，结果与原界面转录判定一致。T3 原样纯文本直接送检会因缺少 CSV 围栏报格式错误，详见其格式检查记录。

| 任务 | 原始回复复制件 | 复验记录 |
|---|---|---|
| T3 | [回复](runs/t3-yuanbao-20261209t112720z-62b8c956/evidence/response-original-copy.md) | [复验](runs/t3-yuanbao-20261209t112720z-62b8c956/evidence/original-copy-verdict.json) · [原样纯文本格式检查](runs/t3-yuanbao-20261209t112720z-62b8c956/evidence/plain-copy-format-check.json) |
| T4 阶段一 | [回复](runs/t4-yuanbao-20261211t031316z-ada47b3c/evidence/phase1/response-original-copy.md) | [复验](runs/t4-yuanbao-20261211t031316z-ada47b3c/evidence/phase1/original-copy-verdict.json) |
| T4 阶段二 | [回复](runs/t4-yuanbao-20261211t031316z-ada47b3c/evidence/phase2/response-original-copy.md) | [复验](runs/t4-yuanbao-20261211t031316z-ada47b3c/evidence/phase2/original-copy-verdict.json) |
| T6 | [回复](runs/t6-yuanbao-20261211t034453z-27e6df3e/evidence/response-original-copy.md) | [复验](runs/t6-yuanbao-20261211t034453z-27e6df3e/evidence/original-copy-verdict.json) |

T3、T4、T6 的执行耗时未记录，现有证据无法计算，已在项目总表注明。云端附件字节和工具调用链仍待补证。已复核的输入证据和内容判定以各次运行台账为准。第二轮 T6 已备料，台账无发送记录，仅供后续扩充样本。[第二轮 T6 台账](runs/t6-yuanbao-20261211t060351z-0a0b1445/run-ledger.json)
