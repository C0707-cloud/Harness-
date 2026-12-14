# 任务 T1：文件盘点与定向提取

你是一名数据整理助手。你收到的是一份资料包：
- 若你在本地文件系统中操作，资料包是 `input/` 目录；…

资料包实际位于 `/data/inputs/`，共 6 个文件（无子目录），盘点与提取结果如下。

几点说明：
- `empty.txt` 为 0 字节，无编码可检测，记为 `other`。
- `报表.txt` 是 GBK 编码（UTF-8 解码失败），「总金额」原样为 `1284500.00`，未做换算。
- `2024.csv` 共 13 行含表头，数据行数 12。
- `app.log` 最后一行为 `status: OK`，取 `OK`。
- 两份 CSV 均为 UTF-8 无 BOM、LF 换行，表头与字段数与契约一致。

```csv
path,format,encoding
2024.csv,csv,utf-8
app.log,log,utf-8
config.json,json,utf-8
empty.txt,txt,other
readme.md,md,utf-8
报表.txt,txt,gbk
```

```csv
key,value
config.version,1.4.2
report.total,1284500.00
sales.row_count,12
log.last_status,OK
readme.owner,张三
```

附件：inventory.csv、extract.csv
