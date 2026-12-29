已完成盘点与提取，结果已写入 `output/inventory.csv` 和 `output/extract.csv`（UTF-8 无 BOM、LF）。共 6 个文件，其中 `报表.txt` 为 GBK 编码、`empty.txt` 为空文件故编码记 other。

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

[](@replace=media_be4df8fff615a5f5)
[](@replace=media_5872db99f17b504d)
