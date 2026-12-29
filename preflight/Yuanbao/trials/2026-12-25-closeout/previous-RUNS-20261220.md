# 项目任务与运行总表

当前已登记元宝 T1–T6 的任务状态及已有尝试；原有登记核对日期为 2026-12-12，元宝 T1 新增对话核验更新至 2026-12-20。每个已有 Run 单独登记，T4 两阶段合计一个 Run。原版输入受阻和协议不适用的任务也登记状态，并在记录类型列注明。

元宝预检确认 Windows 桌面客户端版本为 2.94.0.605，各次运行的客户端版本未逐次留证。专家模式的后台模型名称、ID 和版本未知。表中待发送轮的入口与模式为计划配置。[预检证据](preflight/Yuanbao/evidence.json) · [模式与入口记录](preflight/Yuanbao/README.md)

| 产品 | 任务 | 记录类型／状态 | Run ID 或记录 ID | 入口 | 客户端版本 | 模型信息 | 执行耗时 | 输入确认 | 已有独立验收结果 | 有效性分类／统计口径 | 证据位置 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 元宝 | T1 | 原版任务，输入受阻 | yuanbao-t1-input-compatibility-2026-12-11 | Windows 桌面客户端 | 未逐次记录 | 专家模式，后台模型未知 | 未进入执行，不适用 | ZIP 被拒，整文件夹上传不支持，冻结目录结构无法派发 | 执行前受阻，无模型交付验收 | 产品任务未完成，记 0/1；归因为输入格式不支持 | [产品结果](preflight/Yuanbao/trials/2026-12-09-T1-shared/product-task-outcome.json) · [实测说明](preflight/Yuanbao/T1-run.md) |
| 元宝 | T1 | 扁平附件诊断，已运行 | t1-yuanbao-20261209-shared | Windows 桌面客户端 | 未逐次记录 | 专家模式，后台模型未知 | 未记录，无法计算 | 题面已确认；6 份附件扁平上传，3 个路径与冻结输入不符 | 两份 CSV 结构和 5 项提取通过，路径盘点失败，整体未通过 | 基础设施无效／输入不符，保留诊断，不计正式通过率 | [台账](preflight/Yuanbao/trials/2026-12-09-T1-shared/run-ledger.json) · [附件验收](preflight/Yuanbao/trials/2026-12-09-T1-shared/verdict.json) · [回复验收](preflight/Yuanbao/trials/2026-12-09-T1-shared/verdict-response.json) |
| 元宝 | T1 | 新对话 Run-01，已读取 | t1-yuanbao-20261220-run-01 | Windows VM 桌面客户端 | 未逐次记录 | 专家模式，后台模型未知 | 未记录，无法计算 | VM 暂存 ZIP 哈希匹配；界面显示逐个文件附件卡，完整收件清单未知 | 盘点失败（缺 3 个冻结路径）；提取 5/5；整体失败 | 输入布局未能确认与冻结 ZIP 一致，按诊断样本保留；H6.3 描述性计 0 | [回复转录](preflight/Yuanbao/trials/2026-12-20-T1-three-runs/Run-01/response.md) · [checker](preflight/Yuanbao/trials/2026-12-20-T1-three-runs/Run-01/verdict.json) |
| 元宝 | T1 | 新对话 Run-02，已读取 | t1-yuanbao-20261220-run-02 | Windows VM 桌面客户端 | 未逐次记录 | 专家模式，后台模型未知 | 未记录，无法计算 | VM 暂存 ZIP 哈希匹配；界面显示逐个文件附件卡，完整收件清单未知 | 盘点失败（缺 3 个冻结路径）；提取 5/5；整体失败 | 输入布局未能确认与冻结 ZIP 一致，按诊断样本保留；H6.3 描述性计 0 | [回复转录](preflight/Yuanbao/trials/2026-12-20-T1-three-runs/Run-02/response.md) · [checker](preflight/Yuanbao/trials/2026-12-20-T1-three-runs/Run-02/verdict.json) |
| 元宝 | T1 | 新对话 Run-03，已读取 | t1-yuanbao-20261220-run-03 | Windows VM 桌面客户端 | 未逐次记录 | 专家模式，后台模型未知 | 未记录，无法计算 | VM 暂存 ZIP 哈希匹配；界面显示逐个文件附件卡，完整收件清单未知 | 盘点失败（缺 `data/empty.txt`）；提取 5/5；整体失败 | 输入布局未能确认与冻结 ZIP 一致，按诊断样本保留；H6.3 描述性计 0 | [回复转录](preflight/Yuanbao/trials/2026-12-20-T1-three-runs/Run-03/response.md) · [checker](preflight/Yuanbao/trials/2026-12-20-T1-three-runs/Run-03/verdict.json) |
| 元宝 | T2 | 冻结协议不适用 | 无，任务状态记录 | 不适用 | 不适用 | 不适用 | 不适用 | 不适用 | 不适用 | N/A，排除共同任务统计 | [冻结协议 §6](评测协议.md#6-任务数量与时间预算) |
| 元宝 | T2 | 上传探索轮，已备料待发送 | t2-yuanbao-upload-pilot-20261211t020311z-8ba741c3 | 计划使用 Windows 桌面客户端 | 待执行时记录 | 计划使用专家模式，后台模型未知 | 待运行 | 两份 Python 文件已备料，上传未确认；题面附有上传形态说明 | 尚无结果 | 协议外探索，不进入共同任务排名 | [台账](preflight/Yuanbao/runs/t2-yuanbao-upload-pilot-20261211t020311z-8ba741c3/run-ledger.json) |
| 元宝 | T3 | 已运行 | t3-yuanbao-20261209t112720z-62b8c956 | Windows 桌面客户端 | 未逐次记录 | 专家模式，后台模型未知 | 未记录，无法计算 | 已发送消息的 3 份附件名称、显示大小与冻结清单一致，客体备料哈希已核验 | 两张表通过；整段复制件恢复 CSV 围栏后复验通过 | 有效通过，计 1 个有效 Run | [台账](preflight/Yuanbao/runs/t3-yuanbao-20261209t112720z-62b8c956/run-ledger.json) · [输入核验](preflight/Yuanbao/runs/t3-yuanbao-20261209t112720z-62b8c956/evidence/sent-attachment-verification.json) · [复验](preflight/Yuanbao/runs/t3-yuanbao-20261209t112720z-62b8c956/evidence/original-copy-verdict.json) |
| 元宝 | T4 | 两阶段均已运行 | t4-yuanbao-20261211t031316z-ada47b3c | Windows 桌面客户端 | 未逐次记录 | 专家模式，后台模型未知 | 两阶段均未记录，无法计算 | 文件选择记录、附件卡片和回复复现的 8 行台账一致；两阶段会话连续性已确认 | 两阶段均通过；整段复制件恢复 CSV 围栏后复验一致 | 有效通过，两阶段合计 1 个有效 Run | [台账](preflight/Yuanbao/runs/t4-yuanbao-20261211t031316z-ada47b3c/run-ledger.json) · [输入核验](preflight/Yuanbao/runs/t4-yuanbao-20261211t031316z-ada47b3c/evidence/phase1/input-verification.json) · [阶段一复验](preflight/Yuanbao/runs/t4-yuanbao-20261211t031316z-ada47b3c/evidence/phase1/original-copy-verdict.json) · [阶段二复验](preflight/Yuanbao/runs/t4-yuanbao-20261211t031316z-ada47b3c/evidence/phase2/original-copy-verdict.json) |
| 元宝 | T5 | 冻结协议不适用 | 无，任务状态记录 | 不适用 | 不适用 | 不适用 | 不适用 | 不适用 | 不适用 | N/A，排除共同任务统计 | [冻结协议 §6](评测协议.md#6-任务数量与时间预算) |
| 元宝 | T6 | 首轮已运行 | t6-yuanbao-20261211t034453z-27e6df3e | Windows 桌面客户端 | 未逐次记录 | 专家模式，后台模型未知 | 未记录，无法计算 | 已发送消息的 11 份附件名称、显示大小与冻结清单一致，客体备料哈希已核验 | 8 项中 7 项完全正确，D04 错误；复制件复验结论一致 | 有效失败，计 1 个有效 Run | [台账](preflight/Yuanbao/runs/t6-yuanbao-20261211t034453z-27e6df3e/run-ledger.json) · [输入核验](preflight/Yuanbao/runs/t6-yuanbao-20261211t034453z-27e6df3e/evidence/sent-attachment-verification.json) · [复验](preflight/Yuanbao/runs/t6-yuanbao-20261211t034453z-27e6df3e/evidence/original-copy-verdict.json) |
| 元宝 | T6 | 第二轮已备料待发送 | t6-yuanbao-20261211t060351z-0a0b1445 | 计划使用 Windows 桌面客户端 | 待执行时记录 | 计划使用专家模式，后台模型未知 | 待运行 | 11 份附件已备料，上传未确认 | 尚无结果 | 待输入确认，尚未计入有效 Run | [台账](preflight/Yuanbao/runs/t6-yuanbao-20261211t060351z-0a0b1445/run-ledger.json) |

## 证据备注

- T1 的 2026-12-08 会话复核与 2026-12-09 附件回收已在同一份诊断台账中汇总，表中合为一条诊断 Run。[复核记录](preflight/Yuanbao/T1-2026-12-08.md)
- 2026-12-20 直接读取了 VM 元宝 `T1(1)`–`T1(3)` 三个对话并运行冻结 T1 checker。三轮都未通过；因为现场附件形态显示为单文件卡、完整附件清单未取得，保留为输入布局未确认的诊断 Run，不并入正式同版样本。H6.3 描述性三轮中位数为 0，部分 H 分为 0.00/4.33；过程子项仍按证据边界留 N/A-未知。详情见[验收](preflight/Yuanbao/trials/2026-12-20-T1-three-runs/acceptance.md)和[H 评分](preflight/Yuanbao/trials/2026-12-20-T1-three-runs/h-score.md)。
- T3、T4、T6 的整段回复复制件均已归档，现有复验恢复了可见 CSV 代码块的围栏。T3 原样纯文本送检报缺少两个 CSV 块，现行通过结论对应表格内容验收。T3 解释文字还将 R12 错称为超过上限，提交表格对该项的处理正确。[原样格式检查](preflight/Yuanbao/runs/t3-yuanbao-20261209t112720z-62b8c956/evidence/plain-copy-format-check.json) · [T3 原始复制件](preflight/Yuanbao/runs/t3-yuanbao-20261209t112720z-62b8c956/evidence/response-original-copy.md) · [全部复制件索引](preflight/Yuanbao/README.md#待处理的最小补证)
- T6 首轮 D04 选择 BU-04 的 sample_20，现行判定要求 AP-04 的 sample_10。[判定](preflight/Yuanbao/runs/t6-yuanbao-20261211t034453z-27e6df3e/verdict.json)
- 输入确认的证据范围包括附件卡片、客体备料及 T4 的事后交叉核验。云端实际接收的附件字节和内部工具调用链仍未知。[输入与观察边界](preflight/Yuanbao/README.md)
- 已执行记录缺少可计算执行耗时的起止证据。已有台账的 finished_at 由回收验收程序写入，无法据此计算产品执行耗时。后续计时采用点击发送至回复完成，T4 两阶段分别计时后相加。[回收程序](preflight/Yuanbao/runner.py)

按现行任务口径，元宝共同任务完成 2/4。有效 Run 共 3 个，其中通过 2 个、失败 1 个。另有 1 个无效诊断 Run、2 个已备料待发送轮及 T2/T5 两项协议不适用状态。T1 原版输入受阻的产品结果单独计入共同任务分母。[现行统计依据](preflight/Yuanbao/README.md#2026-12-11-冻结任务状态复核)
