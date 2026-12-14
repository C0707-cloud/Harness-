八个事项全部裁决完毕，D08 因唯一候选记录 2024-07-01 才生效，截止日内无可用授权，判为 insufficient_evidence。

几处容易被误判的点：D02 的审批件 AP-02（digital）生效日在 7 月，晚于截止日，所以取 6 月 1 日的公告 paper，而不是按"审批优先于公告"直接选 AP-02；D04 反过来，AP-04（approval，3 月）压过 BU-04（bulletin，6 月 29 日），得出 sample_10 被排除、sample_20 生效；D07 两条都是 approval，TR-07 生效更早，故取 6 月 30 日当天生效的 AP-07（two_reviewers），含当日所以不算逾期；D03、D06 的南部/东区记录先按 wrong_scope 排除，不管其生效日或来源等级。

背景旁注（X 系列）全部未参与裁决，只作线索。
issue_id,decision,support_ref,excluded_ref,reason
D01,blue,01-approvals.md#AP-01,04-drafts.md#DR-01,draft
D02,paper,02-bulletins.md#BU-02,01-approvals.md#AP-02,not_effective
D03,paper_seal,02-bulletins.md#BU-03,05-regional.md#RG-03,wrong_scope
D04,sample_20,02-bulletins.md#BU-04,01-approvals.md#AP-04,lower_authority
D05,daily,03-manual.md#MN-05B,03-manual.md#MN-05A,older_version
D06,retention_30,03-manual.md#MN-06,05-regional.md#RG-06,wrong_scope
D07,two_reviewers,01-approvals.md#AP-07,06-transition.md#TR-07,older_version
D08,insufficient_evidence,,06-transition.md#TR-08,not_effective


decisions.csv