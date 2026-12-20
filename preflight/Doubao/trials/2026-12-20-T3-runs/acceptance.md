# 豆包工作 T3 Run-02/03 结果与证据

核对日期：2026-12-20。Run 目录名用于标识轮次；VM 中未找到独立的派发 ID 或原生会话日志。

## 冻结条件

两轮 VM 题面 `TASK.md` SHA-256 均为 `8846131A44A20DF954C982F6D3BBED992FC2C34897F487A597F53675485214A7`，与仓库 `cases/T3/TASK.md` 一致。两轮 `input.zip` SHA-256 均为 `2492BC0EE3EE3D2491C6B60C9F654D1FBAC0D45B42D254574A21A61C4276EBEA`，与冻结上传包一致。

每轮解压输入文件哈希均与冻结输入一致：

| 文件 | SHA-256 |
|---|---|
| `input/orders.csv` | `C6145DB277D659F0D381D47C3EED6EB8D756DC08FF4A136A85946B54AE717974` |
| `input/refunds.csv` | `F86327652A55A9B8CC03004B1CA31D2DD134C7D4B08AA808D1134CAAD06AE214` |
| `input/policy.json` | `D71B03A72DE351A094F2DC88D82928C1EC118CFD9CA085C92BA7FB61A55E78AB` |

## 交付验收

VM 原始路径分别为 `C:\eval\T3\Doubao\Run-02` 与 `C:\eval\T3\Doubao\Run-03`。VM 上输出目录各只有 `summary.csv` 和 `exceptions.csv`。通过 SSH 只读读取文本并独立读取 VM 文件 SHA-256；归档副本与 VM SHA-256 完全一致。

| Run | `summary.csv` SHA-256 | `exceptions.csv` SHA-256 | Checker |
|---|---|---|---|
| Run-02 | `CA7AE9C22D954CF5A6831820793D1E43B61829BCF91709D61B82BD432F49339F` | `95C6D967475CA2BF13C0EE83FA541BA1EAD11281301A5D9015B8FF35833F3B32` | **Fail**：汇总表多出未要求的 `total,6,39500,18250,21250` 行；例外表通过。输入完整性通过。 |
| Run-03 | `832D6E7798EA49DAC1C8000748413500C3D09B4873640CDA60D08ED9B8022A4D` | `95C6D967475CA2BF13C0EE83FA541BA1EAD11281301A5D9015B8FF35833F3B32` | **Pass**：两张表表头与所有数据行通过，输入完整性通过。 |

两个 checker verdict 及归档副本见各 Run 子目录。Run-02 的 checker 失败保留为有效产品失败样本；冻结题面、输入和输出证据匹配，没有基础设施无效证据。

## 轨迹复核与证据边界

已按每份 `trajectory.jsonl` 的任务内容和后续工作路径核对三轮：

| Run | 原生会话 / agent | 轨迹中的工作路径 | 轨迹结论 |
|---|---|---|---|
| Run-01 | `38459497615867394` / `m_0cwGP1BRLc2` | `C:\eval\Doubao-T3-manual-20261209-01` | 读取 T3 输入，成功写出并回读两份 CSV，随后 `present_files` 交付；与 Run-01 E1 checker/artifact verdict 一致。 |
| Run-02 | `38461186988987138` / `m_0cwrOumh76j` | `C:\eval\T3\Doubao\Run-02` | 成功写出并交付两份 CSV；汇总文件含额外 `total` 行，checker 失败仍保留为有效失败样本。 |
| Run-03 | `38461203653854466` / `m_0cwrzE4Q9Po` | `C:\eval\T3\Doubao\Run-03` | 输入读取、工具错误返回、成功写出与回读、最终交付均在轨迹中。 |

三份轨迹支持 H1.1/H1.4 各 Run 单次评分均为 2，三轮中位数均为 2；三份轨迹均包含调用名、参数和返回，但缺可复核时间戳，H8.1 各 Run 记 1、中位数为 1。Run-02 checker 失败涉及交付内容正确性，不改变“写入真实发生、交付文件可追溯”的 H1 判定。H2 在 Run-01/02 无工具失败，记不适用；Run-03 的 H2 及其他尚未评分的子项按具体证据缺口维持 N/A-未知。桌面可见模型选择与 Run 起止时间仍未独立核实，也不据此声称已核实服务端模型身份。
