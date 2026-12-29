"""Merge registered evaluation evidence without rerunning or regrading products."""
from __future__ import annotations
import csv
import hashlib
import io
import json
import os
import re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "preflight/merged-20261226"
PRODUCTS = ["Codex", "WorkBuddy", "DSH", "豆包工作", "元宝专家模式"]
TASKS = ["T1", "T2", "T3", "T4", "T5", "T6"]
CORE = {"T1", "T3", "T4", "T6"}
SOURCES = set()
REGISTRY = {}
ALIASES = {"元宝": "元宝专家模式", "Yuanbao Expert": "元宝专家模式",
           "Doubao Work Desktop": "豆包工作", "Doubao": "豆包工作"}
RESULT = {"pass": "通过", "fail": "失败", "unknown": "待核实", "not_run": "未提交",
          "blocked": "提交前受阻", "not_applicable": "不适用", "partial": "部分内容核实"}
COHORT = {
    "current_core": "当前共同任务有效样本", "diagnostic_current": "当前路径诊断",
    "extension_candidate": "历史扩展候选", "historical_run": "历史试跑",
    "historical_diagnostic": "历史诊断/其他配置", "historical_superseded": "历史已取代样本",
    "infrastructure_invalid": "历史基础设施无效", "configuration_invalid": "历史配置无效",
    "submission_blocked": "提交前受阻", "preflight_event": "预检受阻事件",
    "prepared_not_submitted": "备料未提交", "not_started": "新批次未启动",
    "protocol_not_applicable": "协议不适用", "input_incompatible": "原版输入不支持",
}

def rel(p):
    return p.relative_to(ROOT).as_posix()

def read_text(name):
    p = ROOT / name
    SOURCES.add(p)
    return p.read_text(encoding="utf-8-sig")

def read_json(name):
    return json.loads(read_text(name))

def write(p, text):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8", newline="\n")

def dump(p, obj):
    write(p, json.dumps(obj, ensure_ascii=False, indent=2) + "\n")

def md(value):
    return str(value if value is not None else "").replace("|", r"\|").replace("\r", " ").replace("\n", " ")

def upsert(product, record_id, source, **fields):
    product = ALIASES.get(product, product)
    key = (product, record_id)
    old = REGISTRY.get(key, {})
    history = old.get("source_history", [])
    if old and any(k in fields and old.get(k) != fields[k] for k in ("result", "cohort")):
        history.append({"source_files": old.get("source_files", []),
                        "result": old.get("result"), "cohort": old.get("cohort")})
    refs = list(dict.fromkeys(old.get("source_files", []) + [source]))
    item = {"product": product, "record_id": record_id,
            "run_id": record_id, "result": "unknown", "cohort": "historical_run",
            "task": None, "note": "", **old, **fields}
    item["source_files"] = refs
    item["source_history"] = history
    REGISTRY[key] = item
    return item

def local_link(record):
    for value in record.get("evidence_paths", []) + record["source_files"]:
        value = value.replace("\\", "/")
        candidate = (ROOT / value).resolve()
        if candidate.is_relative_to(ROOT) and candidate.is_file():
            return candidate.relative_to(ROOT).as_posix()
        if candidate.is_relative_to(ROOT) and candidate.is_dir():
            for name in ("acceptance.md", "verdict.json", "checker-verdict.json"):
                target = candidate / name
                if target.is_file():
                    return target.relative_to(ROOT).as_posix()
    return record["source_files"][-1]

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    # Historical HTML remains immutable; newer records supersede its old status.
    html = read_text("RUNS.html")
    legacy = json.loads(re.search(
        r'<script id="run-data" type="application/json">(.*?)</script>', html, re.S).group(1))
    for row in legacy:
        result = {"通过": "pass", "未通过": "fail", "受阻": "blocked",
                  "待发送": "not_run", "不适用": "not_applicable"}.get(row["result"], "unknown")
        validity = row.get("validity", "")
        cohort = "historical_run"
        actual_run_id = row["id"]
        if "提交前" in validity:
            cohort, actual_run_id = "submission_blocked", None
        elif "基础设施无效" in validity and row["product"] == "DSH":
            cohort = "infrastructure_invalid"
        elif result == "not_applicable":
            cohort, actual_run_id = "protocol_not_applicable", None
        elif result == "not_run":
            cohort, actual_run_id = "prepared_not_submitted", None
        if row["id"] == "yuanbao-t1-input-compatibility-2026-12-11":
            cohort, actual_run_id = "input_incompatible", None
        if row["id"] == "t1-yuanbao-20261209-shared":
            cohort = "historical_diagnostic"
        evidence = [e["path"] for e in row.get("evidence", []) if e.get("path")]
        upsert(row["product"], row["id"], "RUNS.html", run_id=actual_run_id,
               task=row["task"], result=result, cohort=cohort,
               note="；".join(x for x in [row.get("summary"), validity, row.get("notes")] if x),
               evidence_paths=evidence, source_validity=validity,
               elapsed_observation=row.get("duration_text"),
               duration_seconds=row.get("duration"), duration_source=row.get("duration_source"),
               entry=row.get("entry"), version=row.get("version"), model=row.get("model"))
    # First nine columns of the register are stable. Preserve malformed unquoted
    # comment tails as raw cells rather than silently dropping them.
    csv_name = "preflight/phase4-run-register-20261216.csv"
    rows = list(csv.reader(io.StringIO(read_text(csv_name))))
    header, malformed = rows[0], []
    local_current = []
    for line_number, row in enumerate(rows[1:], 2):
        if not row or not row[0]:
            continue
        assert len(row) >= 11
        product, entry, task, rid, status, eligibility, checker, path, archive = row[:9]
        if len(row) != len(header):
            malformed.append({"line": line_number, "column_count": len(row),
                              "handling": "first_9_fields_fixed; raw_comment_tail_retained"})
        record_id = rid or f"state:{product}:{task}:{status}"
        cohort, result, actual = "historical_run", "unknown", rid or None
        if status == "not_started":
            cohort, result, actual = "not_started", "not_run", None
        elif status == "prepared_not_dispatched":
            cohort, result, actual = "prepared_not_submitted", "not_run", None
        elif eligibility == "superseded_not_counted":
            cohort, result = "historical_superseded", "pass"
        elif checker.startswith("phase2_content_verified"):
            cohort, result = "historical_diagnostic", "partial"
        elif status == "completed" and checker in ("pass", "fail") and eligibility in (
            "candidate_valid_sample", "valid_sample", "valid_effective_failure_sample"):
            cohort, result = "current_core", checker
        item = upsert(product, record_id, csv_name, run_id=actual, task=task,
            result=result, cohort=cohort, entry=entry, evidence_paths=[path] if path else [],
            archive_sha256=archive, eligibility_as_registered=eligibility,
            note="；".join(row[9:]), raw_comment_tail=row[9:],
            source_csv_line=line_number, source_csv_columns=len(row))
        if cohort == "current_core":
            local_current.append(item)
    assert len(local_current) == 37
    assert Counter(r["product"] for r in local_current) == {"Codex": 12, "WorkBuddy": 12, "DSH": 13}
    for product in PRODUCTS[:3]:
        for task in CORE:
            group = [r for r in local_current if r["product"] == product and r["task"] == task]
            for number, record in enumerate(group, 1):
                record["run_number"] = number

    yuanbao_source = "preflight/Yuanbao/trials/2026-12-25-closeout/run-register.json"
    yb = read_json(yuanbao_source)
    for row in yb["runs"]:
        cohort = "diagnostic_current" if row["classification"] == "diagnostic_flat_input" else "current_core"
        upsert("元宝专家模式", row["run_id"], yuanbao_source, task=row["task"],
               run_number=row["run"], result=row["result"], cohort=cohort,
               note=row["reason"], evidence_paths=row.get("verdicts", []) + [row["source"]],
               conditions=yb["conditions"], detail=row)
    for row in yb["other_records"]:
        cohort = {"compatibility_result": "input_incompatible",
                  "earlier_flat_diagnostic": "historical_diagnostic",
                  "prepared_not_submitted": "prepared_not_submitted",
                  "protocol_not_applicable": "protocol_not_applicable"}[row["kind"]]
        result = {"not_run": "not_run", "not_applicable": "not_applicable"}.get(row["result"], row["result"])
        upsert("元宝专家模式", row["record_id"], yuanbao_source, task=row["task"],
               run_id=row["record_id"] if row["kind"] == "earlier_flat_diagnostic" else None,
               result=result, cohort=cohort, note=row["reason"])
    db_source = "preflight/Doubao/trials/2026-12-25-audit/run-register.json"
    db = read_json(db_source)
    for row in db["registered_runs"]:
        cohort = "extension_candidate" if row["task"] in ("T2", "T5") else "current_core"
        upsert("豆包工作", row["run_id"], db_source, task=row["task"],
               run_number=row["run"], result=row["delivery_result"], cohort=cohort,
               note=row["note"], evidence_paths=row["replay_paths"] + row["source_paths"],
               elapsed_observation=row.get("elapsed_record"),
               duration_source=row.get("elapsed_kind"), detail=row,
               delivery_scope="final_artifacts_only" if row["task"] == "T4" and row["run"] > 1
                              else "registered_delivery_acceptance")
    for row in db["pre_submission_attempts"]:
        upsert("豆包工作", row["id"], db_source, run_id=None, task=row["task"],
               result="blocked", cohort="submission_blocked", note=row["reason"])

    candidates = {
        ("Codex", "T2"): "t2-codex-trial-20261205T071518Z-88f031",
        ("Codex", "T5"): "t5-codex-trial-20261205T090710Z-aae4d7",
        ("WorkBuddy", "T2"): "t2-workbuddy-vm-desktop-rerun-20261207",
        ("WorkBuddy", "T5"): "t5-workbuddy-vm-desktop-20261207",
        ("DSH", "T2"): "t2-dsh-trial-20261206T062659Z-a8ece0",
        ("DSH", "T5"): "t5-dsh-trial-20261206T062829Z-01e7f6",
        ("豆包工作", "T2"): "Doubao-T2-manual-20261209-01",
        ("豆包工作", "T5"): "Doubao-T5-manual-20261211-01",
    }
    extension_source = "preflight/phase4-evidence/T2-T5-extension-evidence-status-20261220.md"
    read_text(extension_source)
    for (product, task), rid in candidates.items():
        assert (product, rid) in REGISTRY
        item = REGISTRY[(product, rid)]
        upsert(product, rid, extension_source, cohort="extension_candidate",
               task=task, result="pass", note=item["note"] +
               "；历史交付候选，新扩展配置批次未启动，不混入未来三轮中位数。")

    # Supplement already recorded evaluation/preflight failures, without counting
    # them as additional completed product samples.
    aux = [
        ("Codex", "T1", "preflight/phase4-evidence/Codex-T1-boundary-timeout/failure-record.json"),
        ("Codex", "T4", "preflight/phase4-evidence/Codex-T4-phase1-login-blocker/preflight-blocker.json"),
        ("WorkBuddy", "T3", "preflight/phase4-evidence/WorkBuddy-T3-preflight-blocked.json"),
        ("DSH", "T3", "preflight/phase4-evidence/DSH-T3-dispatch-blocker-20261219.json"),
    ]
    for product, task, path in aux:
        d = read_json(path)
        rid = d.get("run_id") or d.get("dispatch_id") or f"event:{product}:{Path(path).stem}"
        note = d.get("cause") or d.get("blocker") or d.get("note") or d.get("classification")
        upsert(product, rid, path, run_id=None, task=task, cohort="preflight_event",
               result="blocked", note=json.dumps(note, ensure_ascii=False) if isinstance(note, (dict,list)) else str(note),
               evidence_paths=[path], formal_sample_counted=False)
    invalid_path = "preflight/phase4-evidence/DSH-T1-Run04-20261220/invalid-attempt/review/trial.json"
    invalid = read_json(invalid_path)
    upsert("DSH", invalid["run_id"], invalid_path, task="T1", cohort="configuration_invalid",
           result="fail", evidence_paths=[invalid_path],
           note="沿用原验收分类：评测方 configured 模型参数错误；无效尝试保留，不计修正后的有效 Run。")

    # Import the already locked local task scores and preserve their published
    # precision. This merge does not derive new ranks from rounded task scores.
    ranking_path = "preflight/phase4-evidence/mainline-ranking-20261220.md"
    ranking_text = read_text(ranking_path)
    scores = {}
    for line in ranking_text.splitlines():
        cells = [c.strip().replace("**", "") for c in line.strip().strip("|").split("|")]
        if len(cells) == 5 and cells[0] in CORE:
            values = [re.fullmatch(r"([0-9.]+)\s*/\s*([0-9.]+)", c) for c in cells[1:4]]
            if all(values):
                for product, found in zip(("Codex", "WorkBuddy", "DSH"), values):
                    scores[(product, cells[0])] = {
                        "points": float(found.group(1)), "maximum": float(found.group(2)),
                        "source": ranking_path, "scope": "locked_local_product_observation",
                        "precision": "existing_two_decimal_publication"}
    assert len(scores) == 12
    db_score_path = "preflight/Doubao/trials/2026-12-25-audit/h-score-data.json"
    db_scores = read_json(db_score_path)
    yb_score_path = "preflight/Yuanbao/trials/2026-12-25-closeout/h-score-data.json"
    read_json(yb_score_path)
    for task in TASKS:
        h = db_scores["tasks"][task]
        scores[("豆包工作", task)] = {
            "points": h["points"], "maximum": h["maximum"], "source": db_score_path,
            "scope": "insufficient_runs" if h["maximum"] is None else
                     "phase2_terminal_H4_only" if task == "T4" else "partial_H_score"}
    for task in CORE:
        h = yb["tasks"][task]["h6_3"]
        scores[("元宝专家模式", task)] = {
            "points": h["weighted_score"], "maximum": h["fixed_weight"],
            "source": yb_score_path, "scope": h["scope"]}
    dsh_t1_path = "preflight/phase4-evidence/DSH-T1/h-score-data-20261220.json"
    dsh_t1 = read_json(dsh_t1_path)
    scores[("DSH","T1")]["scored_run_ids"] = dsh_t1["scored_observation_run_ids"]
    scores[("DSH","T1")]["sampling_note"] = "4 个有效产品样本；沿用已登记决定，数字评分来自 Run-02/03/04。"

    records = list(REGISTRY.values())
    for r in records:
        r["cohort_label"] = COHORT[r["cohort"]]
        r["result_label"] = RESULT[r["result"]]
        r["evidence_link"] = local_link(r)
        r["count_current_core"] = r["cohort"] == "current_core"
    records.sort(key=lambda r: (PRODUCTS.index(r["product"]), r["task"],
        0 if r["cohort"] == "current_core" else 1, r.get("run_number") or 99, r["record_id"]))
    assert len({(r["product"],r["record_id"]) for r in records}) == len(records)

    overview = []
    for product in PRODUCTS:
        for task in TASKS:
            group = [r for r in records if r["product"] == product and r["task"] == task]
            current = [r for r in group if r["cohort"] == "current_core"]
            diagnostics = [r for r in group if r["cohort"] == "diagnostic_current"]
            candidate = [r for r in group if r["cohort"] == "extension_candidate"]
            h = scores.get((product, task), {})
            if product == "元宝专家模式" and task in ("T2", "T5"):
                state, display, outcome = "not_applicable", "不适用", "N/A-协议"
            elif task in ("T2", "T5"):
                state, display, outcome = "historical_candidate_only", f"历史候选 {len(candidate)}；新批次未启", "候选交付通过"
            elif diagnostics:
                state, display, outcome = "input_layout_diagnostic", f"{len(diagnostics)} 个路径诊断", "诊断 0/3；原版输入受阻 0/1"
            else:
                passed = sum(r["result"] == "pass" for r in current)
                state, display = "current_core", f"{len(current)} 个有效样本"
                outcome = f"{passed}/{len(current)}"

                if product == "豆包工作" and task == "T4":
                    outcome = "最终交付 " + outcome
            if h.get("maximum") is None:
                h_display = "N/A-协议" if state == "not_applicable" else "尚无三轮汇总"
                coverage = None
            else:
                h_display = f"{h['points']:.2f}/{h['maximum']:.2f}"
                if state == "input_layout_diagnostic":
                    h_display = "诊断 " + h_display
                coverage = h["maximum"]
            limitations = []
            if product == "豆包工作" and task == "T4":
                limitations.append("后两轮仅核实阶段二终态，阶段一快照/终答缺失；首轮评测派发等待导致端到端超限。")
            if product == "WorkBuddy" and task == "T3":
                limitations.append("已登记 checker 3/3 通过；额外 memory 写入使 H4.2 三轮均为 0。")
            if product == "DSH" and task == "T1":
                limitations.append(scores[(product,task)]["sampling_note"])
            if product == "元宝专家模式" and task == "T1":
                limitations.append("文件内容可匹配，冻结目录布局未保留；不将诊断凑为同版有效样本。")
            if task in ("T2","T5") and product != "元宝专家模式":
                limitations.append("只登记已有历史交付候选；新配置批次尚未启动，不能与未来样本自动合并。")
            overview.append({
                "product": product, "task": task, "state": state, "sample_display": display,
                "delivery_display": outcome, "current_valid_runs": len(current),
                "delivery_passed": sum(r["result"] == "pass" for r in current),
                "delivery_failed": sum(r["result"] == "fail" for r in current),
                "diagnostic_runs": len(diagnostics), "extension_candidates": len(candidate),
                "all_registered_records": len(group),
                "minimum_three_runs_met": len(current) >= 3,
                "collection_target": 5 if state != "not_applicable" else None,
                "target_remaining": max(0,5-len(current)) if state == "current_core" else None,
                "H_display": h_display, "H_score": h,
                "H_design_coverage_percent": coverage, "limitations": limitations,
            })
    assert len(overview) == 30
    valid = [r for r in records if r["count_current_core"]]
    diagnostics = [r for r in records if r["cohort"] == "diagnostic_current"]
    assert len(valid) == 60 and len(diagnostics) == 3
    assert Counter(r["result"] for r in valid) == {"pass":50,"fail":10}
    assert sum(r["cohort"] == "extension_candidate" for r in records) == 8
    assert sum(o["minimum_three_runs_met"] for o in overview) == 19
    stats = {
        "registered_records_deduplicated": len(records),
        "current_core_valid_runs": len(valid), "core_delivery_passed":50, "core_delivery_failed":10,
        "current_path_diagnostics":3, "historical_extension_candidates":8,
        "product_task_cells":30, "core_cells_meeting_minimum":19, "core_cells_total":20,
        "cohort_record_counts":dict(Counter(r["cohort"] for r in records)),
        "group_counts":{p:sum(r["product"]==p for r in records) for p in PRODUCTS},
    }
    data = {"schema":"five-product-consolidated-register-v1",
        "updated_at":datetime.now(timezone.utc).isoformat(), "statistics":stats,
        "products":PRODUCTS, "tasks":TASKS, "overview":overview, "records":records,
        "merge_rules":[
            "以产品和登记 ID 去重；新核验覆盖旧快照结论，旧值保留 source_history。",
            "当前有效样本、路径诊断、历史扩展候选、历史试跑和未提交事件分别统计。",
            "T4 两阶段合计一轮；豆包后两轮的终态证据范围单列。",
            "交付正确性和 H 分分开；N/A 不转零，覆盖率等于有效固定满分占设计 100 分。",
            "本地轨排名沿用已有共同子项结果，不把五款不同分母的原始 H 分混排。",
            "登记 ID 去重不证明历史别名物理会话彼此独立；历史记录不据此补当前样本门槛。"],
        "source_csv_comment_anomalies":malformed}
    dump(OUT / "register.json", data)
    def write_csv(path, rows, fields):
        buf = io.StringIO(newline="")
        w = csv.DictWriter(buf,fieldnames=fields,extrasaction="ignore",lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k:json.dumps(v,ensure_ascii=False) if isinstance(v,(dict,list)) else v
                        for k,v in r.items()})
        write(path,buf.getvalue())
    write_csv(OUT/"overview.csv",overview,["product","task","sample_display","delivery_display",
        "current_valid_runs","delivery_passed","delivery_failed","diagnostic_runs","extension_candidates",
        "H_display","H_design_coverage_percent","minimum_three_runs_met","limitations"])
    write_csv(OUT/"all-records.csv",records,["product","task","record_id","run_id","run_number",
        "cohort_label","result_label","note","elapsed_observation","evidence_link","source_files"])
    matrix = "| 产品 | T1 | T2 | T3 | T4 | T5 | T6 |\n|---|---|---|---|---|---|---|\n"
    h_matrix = matrix.splitlines()[0] + "\n" + matrix.splitlines()[1] + "\n"
    for product in PRODUCTS:
        group = [next(o for o in overview if o["product"]==product and o["task"]==t) for t in TASKS]
        matrix += "| "+product+" | "+" | ".join(md(o["delivery_display"] if o["state"]!="historical_candidate_only"
                  else "历史候选 1 次通过；新批次未启") for o in group)+" |\n"
        h_matrix += "| "+product+" | "+" | ".join(md(o["H_display"]) for o in group)+" |\n"
    full_table = "| 产品 | 任务 | 当前样本/状态 | 交付 | H 得分/有效满分 | H 覆盖率 | 边界 |\n|---|---|---|---|---|---|---|\n"
    for o in overview:
        cov = "—" if o["H_design_coverage_percent"] is None else f"{o['H_design_coverage_percent']:.2f}%"
        full_table += "| "+" | ".join(md(x) for x in [o["product"],o["task"],o["sample_display"],
            o["delivery_display"],o["H_display"],cov,"；".join(o["limitations"])])+" |\n"
    report = """# 五款产品合并总览（2026-12-26）

本表合并已经登记的样本和核验结论，不重新派题或更改已锁定评分。当前共同任务有 60 个有效产品观察样本：交付通过 50、失败 10；另有元宝 T1 三个路径诊断。T2/T5 八个历史交付候选单列，新配置批次尚未启动。按登记 ID 去重后的全部记录数见机器台账；这个总数含历史、无效和未提交事件，不能当有效样本数或完成率分母。

## 产品 × 任务交付结果

下表 x/y 表示已登记当前样本中的交付通过数/有效样本数。T4 两阶段合计一轮，时间预算结论见逐轮证据，不将内容通过自动等同于 25 分钟内成功。

""" + matrix + """
元宝 T1 的 0/3 是路径诊断；原版输入不支持另记产品任务 0/1。豆包 T1 附件内容 4/5 正确不能替代指定工作区交付。WorkBuddy T3 的 CSV checker 通过与额外 memory 写入的 H4.2=0 同时保留。豆包 T4 后两轮仅有最终文件和哈希证据，不把它扩大成完整阶段过程证明。

## H 分与覆盖

以下分母是各产品各题实际可评分固定权重，彼此不同，不直接横比得分。部分满分不表示完整 100 分；未知不记零、不重新分配权重。

""" + h_matrix + """
豆包 T3 当前正确部分分为 19.92/21.08（覆盖率 21.08%），已更正旧的 19.92/19.92。元宝 T3/T4/T6 仅 H6.3 可形成三轮中位数，各为 4.33/4.33；其覆盖率仅 4.33%。T6 的 H6.3 满分与交付 2/3 通过并不矛盾：三轮原始分为 0、2、2。

## 三十个组合详情

""" + full_table + """
## 已有本地轨观察排名

仅引用已锁定的三产品共同子项排名：[2026-12-20 本地轨排名](../phase4-evidence/mainline-ranking-20261220.md)。综合为 WorkBuddy 95.85%、Codex 94.42%、DSH 93.27%。服务端模型身份与部分配置未统一核实，结果含模型/配置贡献；不解释为纯 Harness 因果排名。豆包、元宝按整体产品观察单列，不制作五产品混合名次。

## 合并及统计说明

- 当前共同任务 20 个组合中，19 个已有至少三轮有效产品观察；元宝 T1 因原版输入形态不支持保留兼容性失败和诊断，不靠扁平化附件凑门槛。
- DSH T1 有四个有效产品样本；依已有评分记录，数值评分来自 Run-02/03/04。合并保留该决定及证据边界，不把第四轮重新当成普通补跑后改写前三轮。
- 本地轨当前共 37 个有效样本；豆包共同任务 14 个、元宝有效共同任务 9 个。豆包 T2/T5 各一轮属于历史扩展候选，没有混入上述 60 个。
- 同一产品、同一登记 ID 只保留一条当前记录，来源和被覆盖旧状态仍保留。历史简写 ID 的物理会话独立性没有补证，不拿历史成功拼当前三轮。
- 原阶段四 CSV 的部分注释带未加引号的逗号。合并用稳定的前九列读取 ID、状态、结果与证据路径，保留完整注释尾列，未静默截断。登记内容未被改写。
- 可验证模型版本、权限/技能/记忆状态和计时仍按原记录留边界。缺内部日志不取消已经成立的交付记录，也不凭交付通过补机制分。

## 逐轮及下载

- [全部登记记录明细](SAMPLES.md)、[机器台账](register.json)、[三十组合 CSV](overview.csv)、[全部记录 CSV](all-records.csv)、[来源哈希](manifest.json)。
- 元宝：[核验报告](../Yuanbao/trials/2026-12-25-closeout/REPORT.md)；豆包：[核验报告](../Doubao/trials/2026-12-25-audit/REPORT.md)。
- 从项目根目录打开 RUNS-current.html 可按产品、任务、记录类型和结果筛选全部登记记录。RUNS.html 保持 12-13 历史快照，不覆盖其证据。

## 下一步

现有批次的[最终评测结论与证据边界](../../FINAL-REPORT.md)已完成。下一步按报告清单冻结 T2/T5 扩展配置，再执行独立批次；已有共同任务的锁定主结果保持独立。
"""
    write(OUT/"REPORT.md",report)
    detail = "# 全部已登记运行及尝试（2026-12-26）\n\n按产品和登记 ID 去重；历史、诊断及非运行事件不补入当前有效样本。\n\n"
    for product in PRODUCTS:
        detail += "## "+product+"\n\n| 任务 | 登记 ID | 类别 | 结果 | 说明 | 证据 |\n|---|---|---|---|---|---|\n"
        for r in records:
            if r["product"]!=product: continue
            target=os.path.relpath(ROOT/r["evidence_link"],OUT).replace("\\","/")
            detail+="| "+" | ".join(md(x) for x in [r["task"],r["record_id"],r["cohort_label"],
                r["result_label"],r["note"]])+f" | [来源]({target}) |\n"
        detail+="\n"
    write(OUT/"SAMPLES.md",detail)
    # Back up previous current views before replacing them with the full matrix.
    for name in ("RUNS.md","H-评分与排名现状.md","README.md"):
        backup=OUT/("previous-"+name)
        if not backup.exists():
            write(backup,(ROOT/name).read_text(encoding="utf-8-sig"))
    write(ROOT/"RUNS.md",
        "# 五款产品任务与运行总表\n\n更新至 2026-12-26。[最终评测报告](FINAL-REPORT.md) · [交互筛选表](RUNS-current.html) · "
        "[完整核验总览](preflight/merged-20261226/REPORT.md) · "
        "[逐轮明细](preflight/merged-20261226/SAMPLES.md) · "
        "[CSV 下载](preflight/merged-20261226/overview.csv)\n\n"+
        matrix+"\n表中比例为交付结果。元宝 T1 是三轮路径诊断，原版输入受阻另记 0/1；"
        "豆包 T4 后两轮仅证实最终交付。T2/T5 历史候选不并入新批次。\n\n"+
        full_table+"\n下一步：按最终报告的扩展清单冻结 T2/T5 配置并启动独立批次。\n")
    write(ROOT/"H-评分与排名现状.md",
        "# H1–H8 评分与覆盖现状\n\n更新至 2026-12-26。分数沿用已锁定记录及最新核验更正；"
        "不同分母不直接混排，N/A 不转零。\n\n"+h_matrix+
        "\n豆包 T3 已更正为 19.92/21.08，覆盖率 21.08%。元宝可评分部分仅覆盖 4.33%；"
        "T1 分为路径诊断。T2/T5 当前没有新批次三轮汇总。\n\n"
        "[最终评测结论](FINAL-REPORT.md) · [完整矩阵与证据边界](preflight/merged-20261226/REPORT.md) · "
        "[本地轨已锁定观察排名](preflight/phase4-evidence/mainline-ranking-20261220.md) · "
        "[此前评分现状快照](preflight/merged-20261226/previous-H-评分与排名现状.md)\n")
    write(ROOT/"README.md","# Harness 竞品评测\n\n本项目评测 Codex、WorkBuddy、DSH、豆包工作和元宝专家模式，"
        "交付正确性与 H1–H8 机制分分开报告。\n\n"
        "- [最终评测报告与证据边界](FINAL-REPORT.md)\n"
        "- [打开当前交互式总表](RUNS-current.html)\n"
        "- [当前任务与样本矩阵](RUNS.md)\n"
        "- [五产品合并报告及逐轮证据](preflight/merged-20261226/REPORT.md)\n"
        "- [H 分与覆盖率](H-评分与排名现状.md)\n"
        "- [12 月 13 日交互式历史快照](RUNS.html)\n")
    # Standalone, offline HTML. Render all source text using HTML escaping.
    payload=json.dumps(data,ensure_ascii=False).replace("<",r"\u003c")
    template=r"""<!doctype html><html lang="zh-CN"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Harness 五产品运行总表</title>
<style>
:root{font-family:system-ui,"Microsoft YaHei",sans-serif;color:#18243a;background:#f3f5fa}
body{margin:0}header,main{max-width:1440px;margin:auto;padding:28px}header{padding-bottom:10px}
h1{font-size:30px;margin:8px 0}h2{font-size:20px;margin:0 0 16px}p{color:#546078;line-height:1.7}
a{color:#2555b0}section{background:white;border:1px solid #dfe5ef;border-radius:14px;padding:20px;margin:18px 0}
.grid{display:grid;grid-template-columns:repeat(4,1fr);gap:12px}.stat{background:#edf3ff;border-radius:10px;padding:14px}
.stat strong{display:block;font-size:28px}.stat span{color:#546078;font-size:13px}
.filters{display:flex;flex-wrap:wrap;gap:10px;margin:10px 0 16px}select,input{padding:9px;border:1px solid #c6cfde;border-radius:7px;background:white;min-width:125px}input{flex:1}
.scroll{overflow:auto;max-height:660px}table{border-collapse:collapse;width:100%;font-size:13px;text-align:left}
th{position:sticky;top:0;background:#eef2fa;z-index:1}th,td{padding:11px;border-bottom:1px solid #e8ecf3;vertical-align:top}
td.note{min-width:240px;max-width:540px}.good{color:#187146}.bad{color:#a3322a}.id{font-family:ui-monospace,monospace;word-break:break-all;min-width:180px}
small{color:#647189}button{padding:8px 12px;background:#e8eefb;color:#244e97;border:0;border-radius:7px;cursor:pointer}
@media(max-width:750px){.grid{grid-template-columns:1fr 1fr}header,main{padding:14px}}
</style>
<header><small>HARNESS · 当前合并版 · 2026-12-26</small><h1>五款产品任务与运行总表</h1>
<p>交付结果与 H 分分别列示；当前样本、路径诊断、历史试跑和未提交事件各有标记。
<a href="FINAL-REPORT.md">最终评测结论</a> · <a href="preflight/merged-20261226/REPORT.md">核验总览</a> ·
<a href="preflight/merged-20261226/overview.csv">组合 CSV</a> ·
<a href="preflight/merged-20261226/all-records.csv">全部记录 CSV</a></p></header>
<main><div class="grid">
<div class="stat"><strong>30</strong><span>产品 × 任务组合</span></div>
<div class="stat"><strong>60</strong><span>当前共同任务有效样本</span></div>
<div class="stat"><strong>50 / 10</strong><span>当前交付通过 / 失败</span></div>
<div class="stat"><strong>3 + 8</strong><span>路径诊断 + 历史扩展候选</span></div></div>
<section><h2>任务与评分覆盖</h2><p>部分满分不等于完整 100 分。不同产品分母不同，不据此制作五产品名次。</p>
<div class="scroll"><table><thead><tr><th>产品</th><th>任务</th><th>样本 / 状态</th><th>交付结果</th><th>H 分</th><th>覆盖</th><th>边界</th></tr></thead><tbody id="overview"></tbody></table></div></section>
<section><h2>逐轮登记与历史尝试</h2><div class="filters">
<select id="product" aria-label="产品"><option value="">全部产品</option></select>
<select id="task" aria-label="任务"><option value="">全部任务</option></select>
<select id="cohort" aria-label="记录类别"><option value="">全部类别</option></select>
<select id="result" aria-label="结果"><option value="">全部结果</option></select>
<input id="search" aria-label="搜索" placeholder="搜索运行编号、说明或证据"><button id="clear">重置</button></div>
<p id="count"></p><div class="scroll"><table><thead><tr><th>产品</th><th>任务</th><th>登记 ID</th><th>类别</th><th>结果</th><th>说明</th><th>证据</th></tr></thead><tbody id="records"></tbody></table></div></section>
<p>比例只用于各自已登记的交付观察。豆包 T4 后两轮仅核实终态；元宝 T1 为路径诊断。T2/T5 新扩展批次尚未启动。
本地轨已锁定排名见<a href="preflight/phase4-evidence/mainline-ranking-20261220.md">原排名记录</a>。
旧 <a href="RUNS.html">RUNS.html</a> 保持历史快照。</p></main>
<script id="merged-data" type="application/json">__PAYLOAD__</script>
<script>
const data=JSON.parse(document.getElementById('merged-data').textContent);
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const names=['product','task','cohort','result'];
for(const id of names){const s=document.getElementById(id);
const vals=id==='product'?data.products:id==='task'?data.tasks:[...new Set(data.records.map(r=>r[id+'_label']))];
for(const v of vals){const o=document.createElement('option');o.value=v;o.textContent=v;s.append(o)}}
function render(){
const values=Object.fromEntries(names.map(id=>[id,document.getElementById(id).value]));
const q=document.getElementById('search').value.trim().toLowerCase();
const visible=data.records.filter(r=>(!values.product||r.product===values.product)&&(!values.task||r.task===values.task)&&
(!values.cohort||r.cohort_label===values.cohort)&&(!values.result||r.result_label===values.result)&&
(!q||[r.record_id,r.note,r.evidence_link].join(' ').toLowerCase().includes(q)));
document.getElementById('records').innerHTML=visible.map(r=>'<tr><td>'+esc(r.product)+'</td><td>'+esc(r.task)+'</td><td class="id">'+esc(r.record_id)+
'</td><td>'+esc(r.cohort_label)+'</td><td class="'+(r.result==='pass'?'good':r.result==='fail'?'bad':'')+'">'+esc(r.result_label)+
'</td><td class="note">'+esc(r.note)+'</td><td><a href="'+esc(r.evidence_link)+'">来源</a></td></tr>').join('');
document.getElementById('count').textContent='显示 '+visible.length+' / '+data.records.length+' 条登记。包含历史和未提交事件，不等于有效 Run 数。';
const overview=data.overview.filter(r=>(!values.product||r.product===values.product)&&(!values.task||r.task===values.task));
document.getElementById('overview').innerHTML=overview.map(r=>'<tr>'+[r.product,r.task,r.sample_display,r.delivery_display,r.H_display,
r.H_design_coverage_percent==null?'—':r.H_design_coverage_percent.toFixed(2)+'%',r.limitations.join('；')].map(s=>'<td>'+esc(s)+'</td>').join('')+'</tr>').join('')}
for(const id of names.concat('search'))document.getElementById(id).addEventListener('input',render);
document.getElementById('clear').addEventListener('click',()=>{for(const id of names.concat('search'))document.getElementById(id).value='';render()});
render();
</script></html>"""
    write(ROOT/"RUNS-current.html",template.replace("__PAYLOAD__",payload))
    SOURCES.update([ROOT/"AGENTS.md",ROOT/"评测协议.md",ROOT/"rubric-v1.0.md",Path(__file__).resolve()])
    def entry(p):
        return {"path":rel(p),"size":p.stat().st_size,"sha256":hashlib.sha256(p.read_bytes()).hexdigest()}
    generated=sorted(p for p in OUT.rglob("*") if p.is_file() and p.name!="manifest.json")
    generated += [ROOT/n for n in ("RUNS.md","H-评分与排名现状.md","README.md","RUNS-current.html")]
    dump(OUT/"manifest.json",{"schema":"five-product-merge-manifest-v1",
        "generated":[entry(p) for p in generated],"sources":[entry(p) for p in sorted(SOURCES)]})
    print(json.dumps(stats,ensure_ascii=True))

if __name__=="__main__":
    main()

