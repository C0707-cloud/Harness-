# DSH T1 Run-02 acceptance

- Run ID: `t1-dsh-trial-20261220T053136Z-d71a6d`
- Dispatch: `dispatch-792be63aca5a412baf35bdafce284d97`
- Transport: VMware Tools (`vmrun`); DSH readiness round trip passed before submission.
- Runtime: DSH `0.2.2-rc.5`, verified from the VM package manifest; configured model `deepseek-flash`; service model ID was not returned in the run record.
- Invocation and controls: DSH headless CLI, `workspace-write`, approval policy `never`, unique workspace `C:\eval\dispatch-792be63aca5a412baf35bdafce284d97\trial\workspace`. The wrapper used an isolated DSH home.
- Frozen input: task SHA-256 `8151338994e0bafbc9b18a41afb69f087b75be1561b78e7a512debcf474be054`; six input files match the frozen manifest, aggregate input hash `57f596aa9bdd47135b1506dba28d2ae358bb8b6f944acadc5756711c1c38de57`.
- Product execution: process exit code 0; native JSONL has 5 tool calls and 5 completed results, with no failed result, skill call, or subagent call visible in the top-level log. Candidate skill lists and full child-call coverage are not present in this record.
- Delivery acceptance: independent checker `overall_pass=true`; inventory 6/6, extraction 5/5, input integrity passed, leak guard passed. Only `output/inventory.csv` and `output/extract.csv` were added; all six input files were unchanged.
- Sample status: valid DSH T1 product sample, Run-02 of 3. This acceptance records delivery and evidence; H1–H8 item scoring remains a separate review.
- Evidence: `evidence.zip` SHA-256 `ba864b93da79d771e6480010abeef708686e1a1a4fd8d8bf08c7dbaf7e243ad2`; key evidence hashes are in [evidence-manifest.json](evidence-manifest.json). The original dispatch payload, completion record, checker verdict, raw JSONL, CLI process record, pre/post snapshots, workspace diff, outputs, and frozen input copies are retained in this directory.



## Skill and child-call review

Profile bundles are dsh-base and dsh-headless. The native session folders contain one root session each (delegationDepth=0), with no child sessions. The candidate skill catalog remains unknown because the VM user .agents/skills root is outside the allowed read-only paths.
