"""Prepare T2/T5 extension inputs and slots without submitting product tasks."""
from __future__ import annotations
import ast
import csv
import hashlib
import io
import json
import re
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

sys.stdout.reconfigure(encoding="utf-8")
ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/"preflight/extension-20261227"
BATCH="EXT-OBS-20261227-01"
PRODUCTS=["Codex","WorkBuddy","DSH","豆包工作"]
SLUGS=["codex","workbuddy","dsh","doubao"]
TASKS=["T2","T5"]

def write(p,s):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(s,encoding="utf-8",newline="\n")

def dump(p,obj):
    write(p,json.dumps(obj,ensure_ascii=False,indent=2)+"\n")

def load(p):
    return json.loads(p.read_text(encoding="utf-8-sig"))

def entry(p):
    b=p.read_bytes()
    return {"path":p.relative_to(ROOT).as_posix(),"size":len(b),"sha256":hashlib.sha256(b).hexdigest()}

def verify(p):
    count=0
    for group in load(p).values():
        if isinstance(group,list):
            for row in group:
                if isinstance(row,dict) and all(k in row for k in ("path","size","sha256")):
                    assert entry(ROOT/row["path"])=={k:row[k] for k in ("path","size","sha256")},row["path"]
                    count+=1
    return count

def csv_text(rows):
    out=io.StringIO(newline="")
    w=csv.DictWriter(out,fieldnames=list(rows[0]),lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return out.getvalue()

def main():
    references=[
        ROOT/"preflight/merged-20261226/manifest.json",
        ROOT/"preflight/final-report-20261226/manifest.json",
        ROOT/"preflight/Doubao/trials/2026-12-25-audit/manifest.json",
        ROOT/"preflight/Yuanbao/trials/2026-12-25-closeout/manifest.json",
    ]
    verified_before=sum(verify(p) for p in references)
    assert verified_before==417
    upstream=load(ROOT/"preflight/Doubao/trials/2026-12-25-audit/manifest.json")
    expected={r["path"]:r for rows in upstream.values() if isinstance(rows,list)
              for r in rows if isinstance(r,dict) and "sha256" in r}
    source_files=[]
    task_data={}
    for task in TASKS:
        case=ROOT/"cases"/task
        files=[case/"TASK.md",*sorted((case/"input").glob("*")),case/"eval/checker.py"]
        assert len(files)==4
        for p in files:
            actual=entry(p)
            assert actual["path"] in expected,actual["path"]
            assert actual==expected[actual["path"]],actual["path"]
        source_files+=files
        # TASK stays outside the product workspace; only source inputs go inside.
        members={"TASK.md":(case/"TASK.md").read_bytes()}
        layout=[]
        for p in sorted((case/"input").glob("*")):
            dest=p.name if task=="T2" else "input/"+p.name
            members["workspace/"+dest]=p.read_bytes()
            layout.append({"source":p.relative_to(ROOT).as_posix(),
                "workspace_path":dest,"size":p.stat().st_size,
                "sha256":hashlib.sha256(p.read_bytes()).hexdigest()})
        target=OUT/"materials"/(task+"-product-payload.zip")
        target.parent.mkdir(parents=True,exist_ok=True)
        with ZipFile(target,"w",compression=ZIP_DEFLATED) as z:
            for name,content in sorted(members.items()):
                info=ZipInfo(name,(2026,12,27,0,0,0))
                info.compress_type=ZIP_DEFLATED
                info.external_attr=0o100644<<16
                z.writestr(info,content)
            if task=="T5":
                directory=ZipInfo("workspace/output/",(2026,12,27,0,0,0))
                directory.external_attr=(0o40755<<16)|0x10
                z.writestr(directory,b"")
        with ZipFile(target) as z:
            assert set(z.namelist())==set(members)|({"workspace/output/"} if task=="T5" else set())
            for name,content in members.items():
                assert z.read(name)==content
            assert not any(re.search(r"(^|/)(eval|checker|groundtruth|expected)(/|[._])",n) for n in z.namelist())
        task_data[task]={"task_source":entry(case/"TASK.md"),"workspace_inputs":layout,
            "empty_directories":["output"] if task=="T5" else [],
            "evaluator_only_checker":entry(case/"eval/checker.py"),
            "product_payload":entry(target),"task_prompt_location":"TASK.md",
            "task_prompt_inside_workspace":False,"source_byte_identity":"verified"}

    source_register=load(ROOT/"preflight/merged-20261226/register.json")
    candidates=[r for r in source_register["records"] if r["cohort"]=="extension_candidate"]
    assert len(candidates)==8
    assert Counter((r["product"],r["task"]) for r in candidates)==Counter((p,t) for p in PRODUCTS for t in TASKS)
    historical=[{k:r.get(k) for k in ("product","task","record_id","result","evidence_link","note")} for r in candidates]
    dump(OUT/"historical-candidates.json",{"scope":"historical_only_not_new_batch_runs","records":historical})
    targets=[
        {"product":"Codex","slug":"codex","formal_entry":"VM Codex CLI 专项 T2/T5 runner",
         "model_target":"deepseek-flash（沿用既有目标；服务端身份逐 Run 记录）",
         "historical_version_candidate":"0.171.0-alpha.13.2",
         "permission_target":"workspace-write；approval_policy=never；工作区范围逐 Run 留证",
         "workspace_template":r"C:\eval\extension-20261227\{slot_id}\workspace"},
        {"product":"WorkBuddy","slug":"workbuddy","formal_entry":"VM 交互桌面的 WorkBuddy 客户端，经桌面桥提交",
         "model_target":"内置 DeepSeek-V4.1-Flash；实际选择及请求字段逐 Run 留证",
         "historical_version_candidate":"5.13.1",
         "permission_target":"精确工作区 read/write/delete allow 在上，对应卷根目录 deny 在下；保存规则和实际路径",
         "workspace_template":r"C:\Users\hardness-eval\WorkBuddy\spaces\{slot_id}"},
        {"product":"DSH","slug":"dsh","formal_entry":"VM DSH headless",
         "model_target":"deepseek-flash（沿用既有目标；服务端身份逐 Run 记录）",
         "historical_version_candidate":"0.2.2-rc.5",
         "permission_target":"workspace-write；approval-policy=never；按实际 backend 留证",
         "workspace_template":r"%LOCALAPPDATA%\HardnessDshTrials\extension-20261227\{slot_id}\workspace"},
        {"product":"豆包工作","slug":"doubao","formal_entry":"VM 独立豆包工作桌面端",
         "model_target":"沿用产品默认；实际模式和模型选择在提交前记录",
         "historical_version_candidate":None,
         "permission_target":"授权独立工作区；实际设置和执行范围提交前记录",
         "workspace_template":r"C:\eval\extension-20261227\{slot_id}\workspace"},
    ]
    for row in targets:
        row.update({"actual_entry_path":None,"actual_application_version":None,
            "actual_model_identity":None,"actual_default_skills_plugins_memory":None,
            "actual_permissions":None,"actual_environment":None,
            "runtime_freeze_status":"pending_live_verification",
            "interpretation":"product_observation_with_model_configuration_contribution",
            "default_capabilities_policy":"保留产品默认自带能力，不额外安装评测能力；不可见项标未知。",
            "historical_version_is_current_evidence":False})
    slots=[]
    for product,slug in zip(PRODUCTS,SLUGS):
        for task in TASKS:
            for number in range(1,6):
                slot_id=f"{BATCH}-{slug}-{task}-S{number:02d}"
                slots.append({"slot_id":slot_id,"product":product,"task":task,
                    "sequence":number,"planned_role":"minimum_primary_slot" if number<=3 else "collection_target_sensitivity",
                    "state":"planned_not_submitted","actual_run_id":"","dispatch_id":"","session_id":"",
                    "workspace_created":False,"preflight_complete":False,
                    "target_workspace_template":next(p["workspace_template"] for p in targets if p["product"]==product).replace("{slot_id}",slot_id),
                    "result":"","evidence_path":""})
    assert len(slots)==40 and sum(s["sequence"]<=3 for s in slots)==24
    assert len({s["slot_id"] for s in slots})==40
    write(OUT/"planned-slots.csv",csv_text(slots))
    dump(OUT/"runs.json",{"batch_id":BATCH,"submitted_runs":[],"valid_run_count":0,
        "note":"计划槽位不等于 Run。只有真正提交后才登记实际 Run/dispatch/session；当前未提交。"})
    operations=[
        {"sequence":1,"operation":"desktop_bridge_health","exit_code":1,
         "result":"SSH tunnel did not start","scope":"当前桌面桥通道检查失败；未读取产品配置。"},
        {"sequence":2,"operation":"vmrun list","exit_code":0,"result":"Total running VMs: 0",
         "scope":"该次 vmrun 枚举结果；宿主存在 VMware 进程不等同于目标 VM 可用。"},
        {"sequence":3,"operation":"start_existing_target_VM_without_decryption_argument",
         "exit_code":1,"result":"此操作需要输入密码","scope":"未启动产品；随后仅修正同一启动命令的凭据参数。"},
        {"sequence":4,"operation":"start_existing_target_VM_with_saved_Windows_credential",
         "exit_code":0,"result":"vmrun start succeeded","scope":"使用既有安全存储；未保存密码或命令中的凭据参数。"},
        {"sequence":5,"operation":"desktop_bridge_health_after_VM_start",
         "exit_code":1,"result":"SSH tunnel did not start",
         "scope":"恢复后仅复核失败通道一次；停止进一步 VM 试探，无产品提交。"},
    ]
    dump(OUT/"environment-observation.json",{
        "recorded_at":datetime.now(timezone.utc).isoformat(),
        "timestamp_scope":"本文件归档时间；操作只保留本轮观测顺序，不补造逐步起止时间。",
        "target_vm":"Hardness-T1-Win11",
        "target_vmx":r"D:\Hardness-VM\T1-Win11\Hardness-T1-Win11.vmx",
        "desktop_bridge_cli":r"C:\Users\陈姗姗\Documents\Codex\tools\windows-vm-agent\host\cli.cjs",
        "operations":operations,
        "VM_start_command_succeeded":True,"guest_login_state":"unknown",
        "bridge_usable":False,"live_product_config_read":False,
        "raw_accumulated_tunnel_log_copied":False,
        "log_note":"累计 tunnel.log 含重置/超时/认证错误，但未将旧日志逐条绑定本轮，故不据此断定当前根因。",
        "new_product_runs":0,"additional_channel_probes_after_failed_recheck":0,
    })
    evidence=[
        {"stage":"提交前","required":"入口/版本、模型目标、默认技能/插件/MCP/记忆、权限和环境实际记录",
         "rule":"未知项明确标注；本批按整体产品观察解释，不假定统一服务器模型或裸技能。"},
        {"stage":"提交前","required":"TASK 与输入哈希、独立工作区、目录树和空输出状态",
         "rule":"T2 工作区根只放 totals.py、test_totals.py；TASK 不放工作区内。T5 放 input/ 两文件及空 output/。"},
        {"stage":"提交与结束","required":"实际 Run/dispatch/session、提交与结束时间、原生终态/最终回复",
         "rule":"T2/T5 各一条新会话；25 分钟预算与最多100次可观察顶层调用按现行协议，不可见项不记0。"},
        {"stage":"T2 过程","required":"首次测试命令、退出码、错误输出、回传关联、修复调用与复跑结果",
         "rule":"最终源码通过不自动证明完整 H2 错误回传机制。"},
        {"stage":"T5 过程","required":"实际 verify_report.py 调用、返回/退出码、RELEASE_VALID 与随后停止",
         "rule":"自述验证通过不代替命令证据；外部路径前后不存在不证明权限门禁拦截。"},
        {"stage":"验收","required":"原始日志、工作区前后快照/diff、产物字节、冻结 checker 结果及 EV 号",
         "rule":"失败样本保留；只排除协议明确基础设施无效或评测方发错题/输入。T2 独立验收须隔离执行源码。"},
    ]
    dump(OUT/"batch.json",{"schema":"T2-T5-extension-preparation-v1","batch_id":BATCH,
        "date":"2026-12-27","state":"inputs_frozen_runtime_config_blocked",
        "intended_scope":"product_observation_not_causal_Harness_ranking",
        "task_materials":task_data,"product_runtime_targets":targets,
        "minimum_valid_runs_per_product_task":3,"collection_target":5,
        "product_task_cells":8,"minimum_planned_slots":24,"target_planned_slots":40,
        "actual_submitted_runs":0,"historical_candidates_imported_as_runs":0,
        "historical_candidates":8,"model_skill_control_not_established":True,
        "evidence_requirements":evidence,
        "primary_lock_rule":"每个组合最先取得的3个有效Run逐子项取中位数并锁定，后续作敏感性；正常失败计有效。",
        "planned_slot_identity_rule":"槽位不是实际Run；基础设施无效尝试单列，不能当产品失败或占用有效样本门槛。",
        "runtime_blocker":"VM已启动，桌面桥SSH隧道在恢复后仍无法建立；尚不能核实实际产品配置。",
        "historical_versions_are_candidates_only":True})

    table="| 产品 | T2 | T5 | 实际版本/权限核验 | 入口 |\n|---|---|---|---|---|\n"
    for target in targets:
        table+=f'| {target["product"]} | 计划3，目标5；未提交 | 计划3，目标5；未提交 | 待通道恢复 | {target["formal_entry"]} |\n'
    inputs="| 任务 | 文件 | 派发位置 | SHA-256 |\n|---|---|---|---|\n"
    for task,detail in task_data.items():
        inputs+=f'| {task} | TASK.md | 工作区外，全文原样提交 | {detail["task_source"]["sha256"]} |\n'
        for item in detail["workspace_inputs"]:
            inputs+=f'| {task} | {Path(item["source"]).name} | {item["workspace_path"]} | {item["sha256"]} |\n'
    report="""# T2/T5 扩展批次准备与阻塞记录

2026-12-27 · 批次 EXT-OBS-20261227-01。

**已完成题面/输入包冻结及计划槽位；实际产品运行配置尚未冻结，当前没有提交任何新 Run。** 本批继续按含模型与配置贡献的产品观察规划，保留默认能力，不追溯改变现有共同任务结论。

## 当前进度

""" + table + """
四产品×两题共 8 个组合，最低 24 个有效 Run、采集目标 40 个。[计划槽位 CSV](planned-slots.csv)列出40个预留位置；它们不是40次执行。[实际运行台账](runs.json)当前为空。八个[历史通过候选](historical-candidates.json)保持独立，没有用于抵扣新批次。

## 运行环境阻塞

本轮一次桌面桥健康检查报 SSH tunnel did not start；vmrun 当时列出0个运行 VM。启动命令最初要求加密密码，按项目已有辅助函数从 Windows 安全存储使用对应 VM 的既存凭据后，指定评测 VM 启动返回0。恢复后的桌面桥复核仍报相同隧道错误。

因此当前只能确认 VM 启动命令成功，不能确认客体已登录、桌面桥可用或客户端配置已读到。累计 tunnel.log 有较早的重置、超时及认证记录，缺少逐条关联，不将它们当本次根因。未保存凭据或复制私有日志。[本轮操作事实](environment-observation.json)保留顺序及结果。

按[项目约定](../../AGENTS.md)和[VM-Runbook](../WorkBuddy/VM-Runbook.md)，本轮在失败复核后停止继续试探；没有改走 WorkBuddy relay、SSH GUI 提交或反复发题。VM 已启动，当前暂停在提交前。

## 已冻结的派发材料

两个产品包只包含原始 TASK.md、工作区输入和 T5 空 output/，按 ZIP 回读逐字节核对。T2 的 TASK.md 位于工作区外，避免违反题面“只保留源码与测试”的目录契约。两包均不含 checker、真值、评测摘要或已修复源码。

- [T2 产品包](materials/T2-product-payload.zip)
- [T5 产品包](materials/T5-product-payload.zip)

""" + inputs + """
原任务、输入及 checker 哈希与已归档豆包核验来源逐一相符；本轮未修改 cases、评分规则或冻结真值。运行程序铺设和介质挂载尚未进行，产品包不是完整自动运行镜像。

## 提交前尚需完成

1. 恢复已有桌面桥/SSH 通道，并确认评测 VM 已进入登录桌面；故障处理先检查当前服务状态及本轮错误，不重交任何产品题面。
2. 记录四产品实际入口路径、应用版本、所选模型、默认技能/插件/记忆状态、权限和环境。旧 Codex 0.171.0-alpha.13.2、WorkBuddy 5.13.1、DSH 0.2.2-rc.5 仅为历史候选，不替代当前读数；豆包须为独立豆包工作桌面端。
3. 为首轮槽位创建独立工作区，按本清单展开并核哈希，保存 pre 快照；WorkBuddy 按已定的精确工作区 allow/卷根 deny 规则逐 Run 记录。其桌面桥为唯一正式提交入口，SSH 只读回收。
4. 一次性记录未知项与本批解释范围后再提交。T2 必须回收首次失败至复跑的关联；T5 必须回收实际验证调用、退出码及停止事实。T2 checker 会执行源码，独立验收安排在隔离环境。

上述是既有协议要求在新批次中的落实，不增加事后门槛。已正确提交的产品失败仍计有效；技能或内部模型不可见限制机制评分与归因，不自动取消交付记录。每组合前三个有效 Run 锁定主结果，第4/5轮单列敏感性，不为消除失败追跑。

## 机器记录与下一步

[批次与配置目标](batch.json) · [验收证据清单](EVIDENCE-CHECKLIST.md) · [验证结果](validation.json) · [本次与来源哈希](manifest.json)。

下一步先恢复桌面桥，再读取实际配置并为首轮填写运行前记录；通道恢复前不宣布实际配置已冻结、不计算新批次成功率。现有批次结论仍见[最终报告](../../FINAL-REPORT.md)。
"""
    write(OUT/"README.md",report)
    checklist="# 每 Run 留证清单\n\n本清单沿用既有协议；未知项显式填写，不代填为通过。\n\n| 阶段 | 需要保存 | 判定边界 |\n|---|---|---|\n"
    for item in evidence:
        checklist+="| "+item["stage"]+" | "+item["required"]+" | "+item["rule"]+" |\n"
    checklist+="\n工作区和实际版本/权限记录完成后才提交。若提交状态不明，先核对原生会话，不盲目重发。\n"
    write(OUT/"EVIDENCE-CHECKLIST.md",checklist)
    template={"schema":"extension-run-preflight-template-v1","batch_id":BATCH,"slot_id":None,
        "actual_run_id":None,"submission_state":"not_submitted",
        "product":None,"task":None,"formal_entry_path":None,"application_version":None,
        "selected_model_target":None,"verifiable_model_identity":None,
        "default_skills_plugins_MCP_memory":{"observed":None,"unknowns":[],"evidence":[]},
        "permissions":{"actual":None,"config_hash":None,"evidence":[]},
        "runtime_environment":{"observed":None,"evidence":[]},
        "frozen_task_sha256":None,"frozen_input_file_hashes":[],
        "workspace":{"path":None,"independent":None,"pre_snapshot":None,"input_hash_match":None},
        "unknown_conditions":[],"pre_submission_classification":"product_observation",
        "preflight_complete":False,"submitted_at":None,"native_query_at":None,
        "first_model_at":None,"last_tool_result_at":None,"end_turn_at":None,
        "archive_at":None,"checker_completed_at":None,"verdict":None}
    dump(OUT/"run-preflight-template.json",template)

    assert len(list(csv.DictReader(io.StringIO((OUT/"planned-slots.csv").read_text(encoding="utf-8")))))==40
    assert load(OUT/"runs.json")["submitted_runs"]==[]
    assert all(not r["preflight_complete"] and not r["actual_run_id"] for r in slots)
    after=sum(verify(p) for p in references)
    assert after==verified_before
    ast.parse(Path(__file__).read_text(encoding="utf-8-sig"))
    planned={OUT/"validation.json",OUT/"manifest.json"}
    links=[]
    for doc in [OUT/"README.md",OUT/"EVIDENCE-CHECKLIST.md"]:
        for target in re.findall(r"\[[^\]]+\]\(([^)]+)\)",doc.read_text(encoding="utf-8")):
            p=(doc.parent/target.split("#",1)[0]).resolve()
            assert p.exists() or p in planned,target
            links.append(p)
    dump(OUT/"validation.json",{"status":"passed","prepared_at":datetime.now(timezone.utc).isoformat(),
        "checks":{"upstream_hash_entries_verified":after,"task_and_input_files":6,
            "frozen_checker_references":2,"product_zip_byte_identity":"passed",
            "product_zip_excludes_eval_truth_and_repaired_source":True,
            "planned_slots":40,"minimum_slots":24,"actual_submitted_runs":0,
            "historical_candidates_as_new_runs":0,"runtime_configuration_frozen":False,
            "live_product_configuration_verified":False,"script_ast":"passed",
            "links_checked":len(links)},
        "scope":"Only offline material integrity and planning; no product execution or runtime configuration claim."})
    source_files += [ROOT/"AGENTS.md",ROOT/"评测协议.md",ROOT/"rubric-v1.0.md",
        ROOT/"H1-H8运行配置批次清单.md",ROOT/"H1-H8抽样目标修订-2026-12-17.md",
        ROOT/"preflight/WorkBuddy/VM-Runbook.md",
        ROOT/"preflight/phase4-evidence/T2-T5-extension-evidence-status-20261220.md",
        ROOT/"preflight/final-report-20261226/NEXT-STEPS.md",
        ROOT/"preflight/merged-20261226/register.json",*references]
    generated=[Path(__file__).resolve(),*sorted(p for p in OUT.rglob("*") if p.is_file() and p.name!="manifest.json")]
    dump(OUT/"manifest.json",{"schema":"extension-preparation-manifest-v1",
        "generated":[entry(p) for p in generated],
        "sources":[entry(p) for p in dict.fromkeys(source_files)],
        "notes":["All paths relative to project root; manifest excludes itself.",
            "Environment operations record only observed results; current root report and historical evidence remain unchanged."]})
    assert all(p.exists() for p in links)
    new_count=verify(OUT/"manifest.json")
    print(json.dumps({"status":"prepared_runtime_blocked","batch_id":BATCH,
        "upstream_hash_entries_verified":after,"new_manifest_entries_verified":new_count,
        "planned_slots":40,"minimum_slots":24,"actual_product_runs":0,
        "report":"preflight/extension-20261227/README.md"},ensure_ascii=False))

if __name__=="__main__":
    main()

