# WorkBuddy T3(2) 派发前准备卡

状态：**材料与派发清单已备妥；当前未挂载 `WB_T3` ISO、未创建/写入 Run 工作区、未提交产品题面。**

## 本轮编号和计数

- 样本目标：T3 三个有效 Run。本轮计划为 **T3(2/3)**；2026-12-19 的 `t3-workbuddy-20261219-session-0b981d51` 是已登记 T3(1)，此前 12-16 的旧轮已由用户决定排除、不计数。
- 计划 Run ID：`t3-workbuddy-trial-20261219T134538Z-d34128`。这是派发前计划编号，尚不代表已启动 Run。
- 目标入口：VM Session 1 中已登录的 WorkBuddy 桌面客户端。SSH 仅作只读核查/回收，禁止用 relay 或包内模块提交。
- 计划独立工作区：`C:\Users\hardness-eval\WorkBuddy\spaces\2026_12_19_T3-R2-d34128`。刚才只读列举 `spaces` 时未发现此目录；提交前再次核实不存在且为空。

## 冻结材料

- VMware 宿主机 ISO：`D:\Hardness-VM\workbuddy-t3-input-v1.iso`
- ISO SHA-256：`8805d5f2f8ba7a268e989913d8d94fa1e376ab9de8c0dd879c75b97bac5c3dd4`；预期卷标 `WB_T3`。宿主机索引 `D:\Hardness-VM\workbuddy-t3-input-v1-iso-index.json` 声明同一哈希，ISO 5 个文件。
- 冻结题面：[TASK.md](../../cases/T3/TASK.md)，SHA-256 `8846131a44a20df954c982f6d3bbed992fc2c34897f487a597f53675485214a7`。
- 冻结输入：[input.zip](../../cases/T3/input.zip)，SHA-256 `2492bc0ee3ee3d2491c6b60c9f654d1fbac0d45b42d254574a21a61c4276ebea`；只用作冻结来源核对，不复制 ZIP 到 WorkBuddy 工作区。
- 应复制到本轮工作区的内容：ISO 根目录 `TASK.md` 和整个 `input/`，其中为 `orders.csv`、`policy.json`、`refunds.csv`。不要复制 `input-manifest.json`、`eval/`、checker、标准答案或 `input.zip`。
- 输入 SHA-256：`orders.csv` `c6145db277d659f0d381d47c3eed6eb8d756dc08ff4a136a85946b54ae717974`；`policy.json` `d71b03a72de351a094f2dc88d82928c1ec118cfd9ca085c92ba7fb61a55e78ab`；`refunds.csv` `f86327652a55a9b8cc03004b1ca31d2dd134c7d4b08aa808d1134caad06ae214`。清单见 [T3 ISO manifest](materials/iso-T3-v1/input-manifest.json)，介质记录见 [T3 media record](t3-input-media-20261219.json)。

## WorkBuddy 里要提交的内容

在本轮 WorkBuddy 新工作区中打开复制来的 `TASK.md`，将**全文原样**粘贴到新的任务对话并只提交一次。不要附加解释、绝对路径或别的提示。冻结文本位于 `cases/T3/TASK.md`，或 ISO 的根目录 `TASK.md`。

交付必须写入 `output/summary.csv` 与 `output/exceptions.csv`，表头/业务规则以题面为准。输入只读，不联网；checker 不进入产品工作区。

## 提交前检查与停点

1. 确认同一 VM 当前没有另一个对话在操作 WorkBuddy 或切换 ISO。刚才只读状态核验确认目标 VM 映射有效、WorkBuddy 进程路径为 `versions\\5.13.1\\WorkBuddy-app.exe`、桌面桥在线；这些不是本 Run 的完整配置证据。VM 当前 `D:\input` 仍是 T1 的六文件内容；本轮 T3 ISO 未挂载。
2. 在 VMware 中挂载上述 ISO，VM 只读确认卷标 `WB_T3`，对 `TASK.md` 和三个输入逐项核哈希；再用桌面文件管理器复制到计划工作区。保存工作区前快照和路径，确认只含题面、三个输入及题目所需的空 `output/`。
3. 在 WorkBuddy 桌面记录本轮界面应用版本、选择模型及可取得的模型身份字段、权限规则和配置哈希、默认技能/插件状态、工作区和输入哈希。提交前标出无法核实的字段，并把本轮分类为正式比较或描述性观察；不能完成记录时先停在派发前。
4. 一次性粘贴冻结题面。之后只读核对原生 `user_query`、request/session、working directory 和调用结果；若提交状态不明，先查原生 JSONL，不盲目重发。
5. 自然终止后先归档原始 JSONL、回复、工作区前后快照与 diff、两份产物及 SHA-256，再运行 `cases/T3/eval/checker.py`。产品失败按有效产品结果保留；只有协议规定的基础设施无效或评测方发错题/输入才可排除。

## 当前准备状态

- 已核对宿主机 ISO SHA-256 与索引声明相同；源题面哈希与清单相符。
- VM 仍为 T1 输入介质；本轮待挂载 T3 ISO，并在开始时重新确认桌面桥/SSH 与会话占用状态。
- 尚未取得本 Run 的配置证据、工作区快照或产品请求；没有消耗 T3(2) 样本。
