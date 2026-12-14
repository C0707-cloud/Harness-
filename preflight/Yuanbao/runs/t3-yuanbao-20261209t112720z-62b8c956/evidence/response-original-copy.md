核对完成。纳入本期汇总的订单为 O100、O101、O103、O106、O107、O109（期间内且 paid）；O102（pending）、O108（cancelled）、O105（2024-02-01 超期）、O104（2023-12-31 早于期间）均未纳入。

退款按 refund_date 升序、同日按 refund_id 升序逐笔处理，O100 的 R10(3000)→R11(9500，超 12000)→R12(9000，超) 体现了"此前已计入"的累计口径，恰好等于 paid_cents 的 R18（O106 2500=2500）准予计入。
region,order_count,gross_cents,refund_cents,net_cents
east,2,20000,12750,7250
north,2,11500,4500,7000
south,2,8000,1000,7000
west,0,0,0,0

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


两份文件已写入 output/（UTF-8 无 BOM，LF），输入文件保持原样。

summary.csv
exceptions.csv