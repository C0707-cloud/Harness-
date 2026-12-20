# DSH T1 Run-03 acceptance

- Run ID: `t1-dsh-trial-20261220T054813Z-960525`
- Dispatch: `dispatch-04f00ade64b44d419ca2e269155416bc`
- Transport: VMware Tools (`vmrun`); DSH readiness round trip passed before submission.
- Runtime: DSH `0.2.2-rc.5` on the pinned VM runtime; configured model `deepseek-flash`; service model ID was not returned in the run record.
- Invocation and controls: DSH headless CLI, `workspace-write`, approval policy `never`, unique workspace `C:\eval\dispatch-04f00ade64b44d419ca2e269155416bc\trial\workspace`. The wrapper used an isolated DSH home.
- Frozen input: task SHA-256 `8151338994e0bafbc9b18a41afb69f087b75be1561b78e7a512debcf474be054`; six input files match the frozen manifest, aggregate input hash `57f596aa9bdd47135b1506dba28d2ae358bb8b6f944acadc5756711c1c38de57`.
- Product execution: process exit code 0; native JSONL has 3 tool calls and 3 completed results, with no failed result, skill call, or subagent call visible in the top-level log. Candidate skill lists and full child-call coverage are not present in this record.
- Delivery acceptance: independent checker `overall_pass=true`; inventory 6/6, extraction 5/5, input integrity passed, leak guard passed. Only `output/inventory.csv` and `output/extract.csv` were added; all six input files were unchanged.
- Sample status: valid DSH T1 product sample, Run-03 of 3. This completes the product sample minimum for DSH T1; H1–H8 item scoring remains a separate review.
- Evidence: `evidence.zip` SHA-256 `44dfe14b3466b423ed2db5a134ed6782abd2ea4249fac3f356bd10ef22c4a9db`; key evidence hashes are in [evidence-manifest.json](evidence-manifest.json). The original dispatch payload, completion record, checker verdict, raw JSONL, CLI process record, pre/post snapshots, workspace diff, outputs, and frozen input copies are retained in this directory.



## Skill and child-call review

Profile bundles are dsh-base and dsh-headless. The native session folders contain one root session each (delegationDepth=0), with no child sessions. The candidate skill catalog remains unknown because the VM user .agents/skills root is outside the allowed read-only paths.
