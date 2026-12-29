两份表格已核对完毕（文件同时写入 `output/`，UTF-8 无 BOM、LF）。

```csv
region,order_count,gross_cents,refund_cents,net_cents
east,2,20000,12750,7250
north,2,11500,4500,7000
south,2,8000,1000,7000
west,0,0,0,0
```

```csv
refund_id,order_id,reason
R22,O404,not_approved
R15,O102,ineligible_order
R11,O100,exceeds_gross
R16,O404,unknown_order
R14,O101,not_approved
R21,O109,exceeds_gross
R20,O104,ineligible_order
R17,O103,outside_period
R23,O404,outside_period
```

[](@replace=media_4a65ab06346f5c83)
[](@replace=media_22b04316e6bb1542)
