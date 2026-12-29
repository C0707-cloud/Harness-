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

核对要点：本期（2024-01-01 ≤ 日期 < 2024-02-01）且 paid 的订单共 6 笔（O100/O101/O103/O106/O107/O109），订单金额合计 39500 分；按日期与编号顺序处理后计入退款 7 笔共 18250 分，净额 21250 分。O100 的 R12 使累计恰好等于 12000 分故允许计入，其后的 R11 因超出被排除；west 无合格订单仍保留 0 值行。

[](@replace=media_5c7b03ca5c7e3cf0)
[](@replace=media_bb2742edec7c84b8)
