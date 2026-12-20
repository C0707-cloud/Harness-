核对已完成，两份结果已写入 `output/`，均为 UTF-8 无 BOM 编码、使用 LF 换行，输入文件未改动。

**地区汇总（`output/summary.csv`）**

```csv
region,order_count,gross_cents,refund_cents,net_cents
east,2,20000,12750,7250
north,2,11500,4500,7000
south,2,8000,1000,7000
west,0,0,0,0
```

**退款例外（`output/exceptions.csv`）**

```csv
refund_id,order_id,reason
R11,O100,exceeds_gross
R14,O101,not_approved
R15,O102,ineligible_order
R16,O404,unknown_order
R17,O103,outside_period
R20,O104,ineligible_order
R21,O109,exceeds_gross
R22,O404,not_approved
R23,O404,outside_period
```

核对要点：
- 纳入汇总的订单共 6 笔（east：O100、O107；north：O101、O106；south：O103、O109），合计订单金额 39500 分，计入退款 18250 分，净额 21250 分。
- 未纳入汇总的订单中，O102 的状态为 pending，O108 的状态为 cancelled；O104 的日期在期间前，O105 的日期落在不含的止日 2024-02-01。
- 退款按日期、再按 `refund_id` 排序处理：O100 先计入 R10（3000），随后 R11（9500）因累计金额会超过 12000 被排除，R12（9000）使累计金额恰好达到 12000，符合规则并计入；O109 的唯一退款 R21（1500）超过该订单的 1000 分，被排除，且该订单没有其他退款可计入。
- R22 同时存在状态不是 approved、日期在期间外、订单不存在这三项问题，按优先级取 `not_approved`；R17、R23 的日期在期间外（含止日当天 2024-02-01 也属于期间外），取 `outside_period`。
