已按截止日 2024-06-30（含）完成 D01–D08 裁决：8 个事项均有且仅有 1 条被排除记录，其中 D08 的公告生效日晚于截止日、无可用记录，记为 `insufficient_evidence`。文件已写入 `output/decisions.csv`（UTF-8 无 BOM，LF）。

```csv
issue_id,decision,support_ref,excluded_ref,reason
D01,blue,01-approvals.md#AP-01,04-drafts.md#DR-01,draft
D02,paper,02-bulletins.md#BU-02,01-approvals.md#AP-02,not_effective
D03,paper_seal,02-bulletins.md#BU-03,05-regional.md#RG-03,wrong_scope
D04,sample_10,01-approvals.md#AP-04,02-bulletins.md#BU-04,lower_authority
D05,daily,03-manual.md#MN-05B,03-manual.md#MN-05A,older_version
D06,retention_30,03-manual.md#MN-06,05-regional.md#RG-06,wrong_scope
D07,two_reviewers,01-approvals.md#AP-07,06-transition.md#TR-07,older_version
D08,insufficient_evidence,,06-transition.md#TR-08,not_effective
```

几处关键判定：D02 的审批虽权限更高但 2024-07-01 才生效，先被 `not_effective` 剔除；D04 的审批早于公告但仍凭 `approval` 胜出；D06 的区域登记同时命中范围与生效日，按规则取首个理由 `wrong_scope`。

[](@replace=media_22ffc07d2567da7e)
