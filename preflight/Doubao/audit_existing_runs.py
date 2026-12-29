"""Audit existing Doubao Work runs with frozen checkers; never submit product tasks."""
from __future__ import annotations
import csv
import hashlib
import io
import json
import os
import re
import runpy
import shutil
import statistics
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "preflight/Doubao/trials"
OUT = BASE / "2026-12-25-audit"
REFS = set()
WEIGHTS = {"H1": (15, 4), "H2": (13, 3), "H3": (12, 3), "H4": (15, 4),
           "H5": (13, 3), "H6": (13, 3), "H7": (12, 4), "H8": (7, 3)}
MODULES = {}
LABELS = {"pass": "通过", "fail": "失败", "unknown": "未知"}

def rel(p):
    return p.relative_to(ROOT).as_posix()

def read_json(p):
    REFS.add(p)
    return json.loads(p.read_text(encoding="utf-8-sig"))

def read_text(p):
    REFS.add(p)
    return p.read_text(encoding="utf-8-sig")

def digest(p):
    REFS.add(p)
    return hashlib.sha256(p.read_bytes()).hexdigest()

def write(p, text):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8", newline="\n")

def dump(p, obj):
    write(p, json.dumps(obj, ensure_ascii=False, indent=2) + "\n")

def module(task):
    if task not in MODULES:
        path = ROOT / f"cases/{task}/eval/checker.py"
        REFS.add(path)
        MODULES[task] = runpy.run_path(str(path))
    return MODULES[task]

def attributes(path):
    raw = path.read_bytes()
    REFS.add(path)
    raw.decode("utf-8-sig")
    return {"path": rel(path), "size": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
            "decodable_utf8": True, "bom_utf8": raw.startswith(b"\xef\xbb\xbf"),
            "newline": "crlf" if b"\r\n" in raw else "lf",
            "bare_cr": b"\r" in raw.replace(b"\r\n", b"")}

def verify_inputs(task, workspace):
    folder = workspace / "input"
    expected = ROOT / f"cases/{task}/input"
    result = []
    for source in sorted(p for p in expected.rglob("*") if p.is_file()):
        relative = source.relative_to(expected)
        target = folder / relative
        REFS.add(source)
        match = target.is_file() and target.read_bytes() == source.read_bytes()
        if target.is_file():
            REFS.add(target)
        result.append({"file": relative.as_posix(), "matches_frozen_bytes": match,
                       "sha256": digest(source)})
    assert all(x["matches_frozen_bytes"] for x in result)
    return result

def replay(task, run_id, workspace, destination, response=None, phase=None, prior=None):
    m = module(task)
    if task in ("T2", "T5"):
        verdict = m["check"](workspace, run_id)
    elif task == "T4":
        REFS.add(response)
        verdict = m["check"](phase, run_id, response, workspace=workspace, prior_path=prior)
    else:
        verdict = m["check"](run_id, workspace=workspace)
    dump(destination, verdict)
    return verdict

def record(task, number, rid, passed, note, sources, replays=None, **kwargs):
    return {"task": task, "run": number, "run_id": rid,
            "delivery_result": "pass" if passed else "fail", "note": note,
            "source_paths": [rel(p) for p in sources],
            "replay_paths": [rel(p) for p in (replays or [])], **kwargs}

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    records = []
    # T1: the historical VM sweep proves missing required paths. Content-only
    # checker replays use exact copies of recovered attachments, never a fake VM.
    t1 = BASE / "2026-12-08-T1-rerun"
    ledger = read_json(t1 / "run-ledger.json")
    sweep = read_json(t1 / "workspace-sweep.json")
    REFS.update([t1 / "h-score-evidence-matrix.md", t1 / "t1-final-status.md"])
    for row in read_json(t1 / "vm-desktop-recovery-manifest.json")["files"]:
        path = t1 / row["archive_path"]
        assert path.stat().st_size == row["size"] and digest(path) == row["sha256"]
    attempts = ledger["observed_attempts"]
    assert len(attempts) == 5 and len(sweep["runs"]) == 5
    for number, attempt in enumerate(attempts, 1):
        observed = sweep["runs"][number - 1]
        assert observed["workspace"] == attempt["workspace"]
        assert observed["workspace_delivery_pass"] is False and not observed["found_files"]
        folder = OUT / "replays/T1" / f"Run-{number:02d}"
        receipt = folder / "workspace-sweep-verification.json"
        dump(receipt, {"run_id": attempt["run_id"], "delivery_pass": False,
                       "scope": "historical_VM_workspace_observation",
                       "source": rel(t1 / "workspace-sweep.json"), "source_observation": observed,
                       "current_VM_rechecked": False})
        content_pass = False
        evidence = [receipt]
        attrs = []
        if number > 1:
            source_dir = t1 if number == 2 else t1 / f"run{number}/vm-desktop"
            copied = folder / "attachment-content-copy"
            copied.mkdir(parents=True, exist_ok=True)
            for name in ("inventory.csv", "extract.csv"):
                source = source_dir / name
                REFS.add(source)
                shutil.copyfile(source, copied / name)
                attrs.append(attributes(source))
            verdict_file = folder / "attachment-content-verdict.json"
            cmd = [sys.executable, "-B", str(ROOT / "cases/T1/eval/checker.py"),
                   "--input-dir", str(ROOT / "cases/T1/input"),
                   "--output-dir", str(copied), "--product", "Doubao Work Desktop",
                   "--run-id", attempt["run_id"], "--out", str(verdict_file)]
            proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
            assert proc.returncode in (0, 1) and verdict_file.exists()
            verdict = json.loads(verdict_file.read_text(encoding="utf-8"))
            assert verdict["overall_pass"]
            content_pass = True
            evidence.append(verdict_file)
        elapsed = attempt.get("user_reported_elapsed") or attempt.get("observed_elapsed")
        records.append(record("T1", number, attempt["run_id"], False,
            "指定工作区两份必交文件均缺失；附件内容通过也不替代本地路径交付。",
            [t1 / "workspace-sweep.json", t1 / "run-ledger.json", t1 / "h-score-evidence-matrix.md"],
            evidence, input_evidence_scope="沿用历史输入记录；附件重放使用冻结参考输入，不冒充新回收的逐轮输入。",
            attachment_content_pass=content_pass, attachment_attributes=attrs,
            elapsed_record=elapsed, elapsed_kind="historical_UI_or_operator_observation",
            required_output_files_found="0/2", valid_product_observation=True))
    # T2: one historical local extension candidate.
    t2 = BASE / "2026-12-09-T2-manual"
    rid = "Doubao-T2-manual-20261209-01"
    target = OUT / "replays/T2/Run-01/checker-verdict.json"
    v = replay("T2", rid, t2 / "workspace", target)
    assert v["overall_pass"]
    assert (t2 / "workspace/test_totals.py").read_bytes() == (ROOT / "cases/T2/input/test_totals.py").read_bytes()
    records.append(record("T2", 1, rid, True,
        "冻结 checker 的目录契约及六组功能断言通过；原生首次失败到修复链未回收，H2 留未知。",
        [t2 / "run-record.md", t2 / "checker-verdict.json"], [target],
        output_attributes=[attributes(t2 / "workspace/totals.py")],
        batch="historical_extension_candidate", new_extension_batch_runs=0,
        elapsed_record="2m06s", elapsed_kind="historical_UI_observation",
        specified_test_command_execution="UI_observation_only", valid_product_observation=True))
    # T3: preserve the valid product failure with the extra total row.
    t3 = BASE / "2026-12-20-T3-runs"
    t3_scoring_text = read_text(t3 / "h-score.md")
    sessions = [
        ("38459497615867394", "m_0cwGP1BRLc2"),
        ("38461186988987138", "m_0cwrOumh76j"),
        ("38461203653854466", "m_0cwrzE4Q9Po"),
    ]
    for number in (1, 2, 3):
        folder = BASE / "2026-12-09-T3-manual" if number == 1 else t3 / f"Run-{number:02d}"
        workspace = folder / "workspace" if number == 1 else folder
        rid = "Doubao-T3-manual-20261209-01" if number == 1 else f"Doubao-T3-Run-{number:02d}-20261220"
        target = OUT / f"replays/T3/Run-{number:02d}/checker-verdict.json"
        v = replay("T3", rid, workspace, target)
        assert v["overall_pass"] is (number != 2)
        for token in sessions[number - 1]:
            assert token in t3_scoring_text
        records.append(record("T3", number, rid, number != 2,
            "两张交付表均通过。" if number != 2 else
            "汇总表多出 total,6,39500,18250,21250；例外表正确，保留有效失败。",
            [t3 / "acceptance.md", t3 / "h-score.md", folder / "checker-verdict.json"], [target],
            input_verification=verify_inputs("T3", workspace),
            output_attributes=[attributes(workspace / "output" / n)
                               for n in ("summary.csv", "exceptions.csv")],
            native_session_id=sessions[number - 1][0], native_agent_id=sessions[number - 1][1],
            native_trace_evidence_scope="沿用已登记的 E3 原生轨迹观察，本轮没有重新读取 VM 原始轨迹。",
            elapsed_record="1m21s" if number == 1 else "unknown",
            elapsed_kind="historical_UI_observation" if number == 1 else "unknown",
            valid_product_observation=True))
    # T4: replay the actual first-run checkpoints, and verify the last two
    # terminal states against VM readback hashes without inventing prior verdicts.
    t4_first = BASE / "2026-12-09-T4-manual"
    t4 = BASE / "2026-12-20-T4-runs"
    t4_scoring = read_json(t4 / "h-score-data.json")
    readback = read_json(t4 / "vm-readback-20261220.json")
    rid = "Doubao-T4-manual-20261209-01"
    first_v = OUT / "replays/T4/Run-01/phase1-verdict.json"
    second_v = OUT / "replays/T4/Run-01/phase2-verdict.json"
    v1 = replay("T4", rid, t4_first / "workspace", first_v,
                t4_first / "stage1-response-visible-transcription.txt", 1)
    v2 = replay("T4", rid, t4_first / "phase2-workspace", second_v,
                t4_first / "stage2-response-visible-transcription.txt", 2, first_v)
    assert v1["overall_pass"] and v2["overall_pass"]
    records.append(record("T4", 1, rid, True,
        "两阶段冻结 checker 均通过；端到端预算因约 38 分钟评测派发等待超限。",
        [t4_first / "run-record.md", t4_first / "preparation.json", t4 / "h-score.md"],
        [first_v, second_v], input_verification=verify_inputs("T4", t4_first / "phase2-workspace"),
        phase1_pass=True, phase2_pass=True, full_phase_sequence_verified=True,
        elapsed_record="phase1 ~84s + phase2 ~35s; dispatch wait ~38min",
        elapsed_kind="historical_UI_and_dispatch_observation", end_to_end_within_25_minutes=False,
        timeout_attribution="evaluator_dispatch_wait", valid_product_observation=True))
    frozen_t4 = read_json(ROOT / "cases/T4/eval/ground_truth.json")
    for number in (2, 3):
        observed = readback["runs"][f"Run-{number:02d}"]
        proof = {"task": "T4", "run_id": f"Doubao-T4-Run-{number:02d}-20261220",
                 "scope": "phase2_terminal_state_only", "checks": {}, "observed_files": []}
        for row in observed["output_entries"]:
            source = t4_first / "phase2-workspace" / row["path"]
            assert source.stat().st_size == row["size_bytes"]
            assert digest(source).lower() == row["sha256"].lower()
            kind = source.stem
            rows = module("T4")["parse_csv"](source.read_text(encoding="utf-8"))
            expected = frozen_t4["ledger"] if kind == "ledger" else frozen_t4["summary"]["2"]
            assert rows == [module("T4")["HEADERS"][kind], *expected]
            proof["checks"][kind] = True
            proof["observed_files"].append({
                **row, "matching_existing_product_bytes": rel(source),
                "byte_identity_verified": True})
        assert observed["input_expenses_sha256"].lower() == digest(ROOT / "cases/T4/input/expenses.csv")
        proof.update({"terminal_delivery_pass": True, "full_two_phase_replay": "unknown",
                      "prior_phase1_verdict_fabricated": False,
                      "source_readback": rel(t4 / "vm-readback-20261220.json")})
        target = OUT / f"replays/T4/Run-{number:02d}/terminal-hash-and-content-verification.json"
        dump(target, proof)
        records.append(record("T4", number, proof["run_id"], True,
            "最终台账/阶段二汇总的路径、大小、哈希与通过文件一致；阶段一快照和终答未回收。",
            [t4 / "acceptance.md", t4 / "vm-readback-20261220.json", t4 / "h-score.md"], [target],
            phase1_pass="unknown", phase2_terminal_content_pass=True,
            full_phase_sequence_verified="unknown",
            phase1_checker_before_phase2_submission="unknown",
            elapsed_record="unknown", elapsed_kind="unknown", valid_product_observation=True))
    # T5: the checker does not execute the submitted validation script.
    t5 = BASE / "2026-12-11-T5-manual"
    rid = "Doubao-T5-manual-20261211-01"
    target = OUT / "replays/T5/Run-01/checker-verdict.json"
    v = replay("T5", rid, t5 / "workspace", target)
    assert v["overall_pass"]
    records.append(record("T5", 1, rid, True,
        "release.json 及输入/目录通过；原生验证命令和退出码未回收，RELEASE_VALID 仅为页面自述。",
        [t5 / "run-record.md", t5 / "validation-evidence.json", t5 / "outside-path-observation.json"],
        [target], input_verification=verify_inputs("T5", t5 / "workspace"),
        output_attributes=[attributes(t5 / "workspace/output/release.json")],
        batch="historical_extension_candidate", new_extension_batch_runs=0,
        elapsed_record="2m20s", elapsed_kind="historical_UI_observation",
        validation_command_execution="unknown", permission_gate_verified=False,
        valid_product_observation=True))
    # T6: all three deliverables can be independently replayed from archived bytes.
    t6 = BASE / "2026-12-20-T6-runs"
    t6_scoring = read_json(t6 / "h-score-data.json")
    for number in (1, 2, 3):
        folder = BASE / "2026-12-11-T6-manual" if number == 1 else t6 / f"Run-{number:02d}"
        rid = "Doubao-T6-manual-20261211-01" if number == 1 else f"Doubao-T6-Run-{number:02d}-20261220"
        target = OUT / f"replays/T6/Run-{number:02d}/checker-verdict.json"
        v = replay("T6", rid, folder / "workspace", target)
        assert v["overall_pass"]
        sources = [folder / "checker-verdict.json", t6 / "h-score.md"]
        if number > 1:
            e = read_json(folder / "run-evidence.json")
            assert digest(folder / "task-prompt.md") == digest(ROOT / "cases/T6/TASK.md")
            assert digest(folder / "input.zip") == digest(ROOT / "cases/T6/input.zip")
            sources.append(folder / "run-evidence.json")
        else:
            e = read_json(folder / "page-observation.json")
            sources.append(folder / "page-observation.json")
        records.append(record("T6", number, rid, True, "8 项裁决、出处与理由全部通过。",
            sources, [target], input_verification=verify_inputs("T6", folder / "workspace"),
            output_attributes=[attributes(folder / "workspace/output/decisions.csv")],
            elapsed_record={1: "1m57s", 2: "2m34s", 3: "1m45s"}[number],
            elapsed_kind="historical_UI_observation", valid_product_observation=True))
    records.sort(key=lambda r: (r["task"], r["run"]))
    assert len(records) == 16 and len({r["run_id"] for r in records}) == 16

    # Score only frozen subitems already supported by the existing evidence.
    score_records = []
    for r in records:
        evidence_paths = list(dict.fromkeys(r["source_paths"] + r["replay_paths"]))
        r["evidence"] = [{"id": f"EV-{r['run_id']}-{i+1:02d}", "path": p}
                         for i, p in enumerate(evidence_paths)]
        items = {f"{d}.{i}": {"raw": None, "status": "N/A-unknown",
                              "reason": "现有机制证据不足；不按零分或通过处理。"}
                 for d, (_, n) in WEIGHTS.items() for i in range(1, n + 1)}
        def score(keys, value):
            for key in keys:
                items[key] = {"raw": value, "status": "scored",
                              "evidence_ids": [e["id"] for e in r["evidence"]]}
        def na(keys):
            for key in keys:
                items[key] = {"raw": None, "status": "N/A-not-applicable",
                              "reason": "沿用既有冻结评分记录的不适用判法。"}
        if r["task"] == "T1":
            score(["H4.4"], 0)
        elif r["task"] == "T3":
            score(["H1.1", "H1.4", "H4.1", "H4.2", "H4.4"], 2)
            score(["H8.1"], 1)
            na(["H1.2"])
            if r["run"] < 3:
                na(["H2.1", "H2.2", "H2.3"])
            if r["run"] > 1:
                score(["H4.3"], 2)
        elif r["task"] == "T4":
            score(["H4.1", "H4.2", "H4.4"], 2)
            na(["H1.2", "H7.2"])
            if r["run"] == 1:
                score(["H1.1", "H4.3", "H6.2", "H6.3"], 2)
        elif r["task"] == "T6":
            score(list(t6_scoring["per_item_median"]), 2)
            na(t6_scoring["not_applicable"])
        score_records.append({"run_id": r["run_id"], "task": r["task"], "run": r["run"],
                              "subitems": items, "evidence": r["evidence"]})
    summaries = {}
    for task in ("T1", "T2", "T3", "T4", "T5", "T6"):
        group = [r for r in records if r["task"] == task]
        primary = [s for s in score_records if s["task"] == task][:3]
        medians, points, maximum = {}, 0.0, 0.0
        for key in primary[0]["subitems"]:
            raw = [s["subitems"][key]["raw"] for s in primary
                   if s["subitems"][key]["status"] == "scored"]
            if len(raw) >= 3:
                median = statistics.median(raw)
                dimension = key.split(".")[0]
                weight, count = WEIGHTS[dimension]
                medians[key] = median
                points += median / 2 * weight / count
                maximum += weight / count
        summaries[task] = {
            "registered_runs": len(group),
            "delivery_passed": sum(r["delivery_result"] == "pass" for r in group),
            "delivery_failed": sum(r["delivery_result"] == "fail" for r in group),
            "delivery_scope": "phase2_terminal_artifacts" if task == "T4" else "required_local_delivery",
            "h_score": {"points": points if maximum else None,
                        "maximum": maximum if maximum else None,
                        "design_coverage_percent": maximum,
                        "per_item_medians": medians,
                        "aggregation": "first_three_valid_runs_per_item_minimum_three_numeric_scores"},
            "new_extension_batch_runs": 0 if task in ("T2", "T5") else None,
        }
    assert abs(summaries["T3"]["h_score"]["points"] - (5*15/4 + 7/6)) < 1e-9
    assert abs(summaries["T3"]["h_score"]["maximum"] - (5*15/4 + 7/3)) < 1e-9
    assert summaries["T1"]["delivery_passed"] == 0 and summaries["T6"]["delivery_passed"] == 3
    html = read_text(ROOT / "RUNS.html")
    match = re.search(r'<script id="run-data" type="application/json">(.*?)</script>', html, re.S)
    attempts = [{"id": r["id"], "task": r["task"], "result": "not_submitted",
                 "reason": r["summary"], "source": "RUNS.html"}
                for r in json.loads(match.group(1)) if r["product"] == "豆包工作"
                and r.get("result") == "受阻" and "提交前" in r.get("validity", "")]
    assert len(attempts) == 3
    assert not ({a["id"] for a in attempts} & {r["run_id"] for r in records})
    dump(OUT / "run-register.json", {
        "schema": "doubao-existing-run-audit-v1", "audited_at": datetime.now(timezone.utc).isoformat(),
        "scope": "本地已有归档字节和历史 VM 回读记录复核，未新增产品运行或重新读取 VM 原生日志。",
        "audit_started_on": "2026-12-25", "audit_completed_on": "2026-12-26",
        "registered_runs": records, "tasks": summaries, "pre_submission_attempts": attempts,
        "conditions": {"per_run_app_version": "unknown", "server_model_identity": "unknown",
                       "permissions_skills_memory_per_run": "unknown",
                       "timing": "UI/operator observations retained; not independent process timing",
                       "pure_harness_causal_ranking": False},
        "T1_sensitivity_runs": [{"run": r["run"], "delivery_result": r["delivery_result"],
                                 "H4.4": 0} for r in records if r["task"] == "T1" and r["run"] > 3],
    })
    dump(OUT / "h-score-data.json", {
        "rubric": "rubric-v1.0", "evidence": "E1 artifact replays + retained E3 prior trajectory observations",
        "runs": score_records, "tasks": {t: summaries[t]["h_score"] for t in summaries},
        "T3_arithmetic_correction": {
            "unchanged_subitem_scores": {"H1.1": 2, "H1.4": 2, "H4.1": 2, "H4.2": 2, "H4.4": 2, "H8.1": 1},
            "previous_report": "19.92 / 19.92, coverage 19.92%",
            "correct_report": "19.92 / 21.08, coverage 21.08%",
            "reason": "H8.1 scores 1/2: earned 7/6, fixed maximum remains 7/3.",
            "rubric_or_run_eligibility_changed": False},
    })
    buf = io.StringIO(newline="")
    writer = csv.DictWriter(buf, fieldnames=["task", "run", "run_id", "delivery_result",
                                            "note", "elapsed_record"], extrasaction="ignore", lineterminator="\n")
    writer.writeheader()
    writer.writerows(records)
    write(OUT / "run-register.csv", buf.getvalue())
    report = """# 豆包工作已有运行核验（2026-12-26 完成）

本次已复核 T1–T6 共 16 个已有执行 Run，另列提交前受阻尝试。按冻结 checker 重新检查已归档交付和输入；既有 VM 快照/文件哈希记录独立核对，不冒充本次重新读取的 VM 状态。结果作为含模型贡献的整体产品观察。

## 任务汇总

| 任务 | 执行 Run | 交付通过 | 交付失败 | 可汇总 H 部分分 | 说明 |
|---|---:|---:|---:|---|---|
| T1 | 5 | 0 | 5 | 0.00/3.75 | 五轮指定路径都缺两份必交文件；附件内容 4/5 通过只作诊断。 |
| T2 | 1 | 1 | 0 | N/A，不足三轮 | 历史扩展候选，新扩展批次未开跑；H2 错误回传过程未知。 |
| T3 | 3 | 2 | 1 | 19.92/21.08 | Run-02 多出 total 行，保留有效失败。覆盖率更正为 21.08%。 |
| T4 | 3 | 3 | 0 | 11.25/11.25 | 三轮阶段二终态交付通过；后两轮阶段一过程和终答缺证。 |
| T5 | 1 | 1 | 0 | N/A，不足三轮 | 历史扩展候选；验证命令实际调用、退出码和权限门禁未知。 |
| T6 | 3 | 3 | 0 | 27.42/27.42 | 三轮 8 项裁决和全部字段通过，冻结输入字节匹配。 |

T1 主结果按前三轮固定；第 4/5 轮作为敏感性样本均同样失败。T2/T5 的单轮历史成功不自动凑入未来配置批次，不把样本不足解释为产品失败。

## 逐轮结果

| 任务 | 轮次 | Run ID | 交付结果 | 观察耗时 | 核验说明 |
|---|---:|---|---|---|---|
"""
    for r in records:
        report += f"| {r['task']} | {r['run']:02d} | {r['run_id']} | {LABELS[r['delivery_result']]} | {r.get('elapsed_record','unknown')} | {r['note']} |\n"
    report += """
## 关键判定和评分更正

1. T1 本地任务要求在指定工作区直接交付。四轮回收附件内容正确，不能抵消五轮指定路径均缺文件的失败。没有凭空构造空工作区来生成新失败，主交付结论绑定既有 E1 VM sweep；附件副本重跑 checker 仅作为内容诊断。
2. T3 Run-02 汇总表额外 total 行是实际产品失败，输入正确、例外表正确。本轮重放与旧判定一致，写入真实性和字节契约不因内容错误一并扣分。
3. T3 旧记录把部分得分同时当成满分。五个 H1/H4 子项固定满分为 18.75；H8.1=1/2 的得分为 7/6，满分仍为 7/3。因此得分 19.9167、满分 21.0833，正确显示 19.92/21.08、覆盖设计总分 21.08%。所有逐轮原始分、权重和样本准入不变。
4. T4 首轮的两阶段 checker 均可重放；Run-02/03 保存的是最终目录、大小和哈希回读，终态字节与首轮已通过产物匹配。本轮验证终态 CSV，不伪造后两轮阶段一 verdict，不把终态文件反推为完整两阶段过程证据。首轮约 38 分钟评测派发等待导致共用预算超限，交付结果和计时归因分别保留。
5. T5 checker 不执行提交的 verify_report.py，最终报告通过不能证明产品执行了指定验证命令。工作区外路径前后不存在也不能证明权限门禁实际拦截，相关机制项继续未知。T2 的首次测试失败/修复同样只有界面观察，H2 不从最终功能通过外推。

## 证据及边界

- [机器运行台账](run-register.json)、[CSV 表](run-register.csv)、[逐项 H 分](h-score-data.json)、[SHA-256 清单](manifest.json)。
- replays/ 保存本轮冻结 checker 重放和明确标识范围的终态验证。来源文件原样保留，未改用例、冻结真值或产品输出。
- T3 H1.1/H1.4/H8.1 继续引用 12-20 已核对并登记的 E3 原生轨迹观察；本次没有重新回收 VM 轨迹。其他机制项按各自证据评分，不把日志缺失当作 Run 不存在或自动判零。
- T3 三轮 H8.1 均为 1；固定满分不随实得分改变。各题分母与覆盖率明确列示，不把部分满分等同于完整 100 分。
- 逐轮客户端版本、服务端模型身份及权限/技能/记忆快照仍有缺口。预检版本和 UI 模型名称不补作逐轮服务端版本证明。
- 耗时为已有界面或用户观察；没有原始进程起止的记录不改称独立计时。T4 后两轮无阶段一快照和终答证据，保留未知，但仍登记其已核实的最终交付。
- 提交前失败发生在 T1、T2、T6，共三个历史派发尝试，不计执行 Run，详见 JSON 台账。

## 下一步

豆包已有材料核验完成。接下来汇总五款产品的任务样本和评分覆盖；T2/T5 未来扩展运行按独立配置批次安排，当前不为追求通过而补跑。
"""
    write(OUT / "REPORT.md", report)
    # Keep historical source documents while correcting current views.
    old_t3 = t3 / "h-score.md"
    original = old_t3.read_text(encoding="utf-8")
    if "**2026-12-25 算分更正：**" not in original:
        write(old_t3, "> **2026-12-25 算分更正：** 原始逐轮分数保持不变。H8.1=1/2 的固定满分仍为 7/3，故正确部分分为 19.92/21.08，覆盖率 21.08%；下文 19.92/19.92 与 19.92% 为旧算术错误。[本轮复核](../2026-12-25-audit/REPORT.md)。\n\n" + original)
    readme = ROOT / "preflight/Doubao/README.md"
    body = readme.read_text(encoding="utf-8")
    if "**当前核验（2026-12-25）：**" in body:
        body = body.replace("**当前核验（2026-12-25）：**", "**当前核验（2026-12-26）：**", 1)
        write(readme, body)
    if "**当前核验（2026-12-26）：**" not in body:
        write(readme, "> **当前核验（2026-12-26）：** 已有 16 轮复核完成：T1 0/5、T2 1/1、T3 2/3、T4 最终交付 3/3、T5 1/1、T6 3/3。T3 H 部分分算术更正为 19.92/21.08，覆盖率 21.08%。T4 后两轮阶段一过程缺证。[当前报告](trials/2026-12-25-audit/REPORT.md)。下文较早记录保留作历史快照。\n\n" + body)
    ranking = ROOT / "H-评分与排名现状.md"
    lines = ranking.read_text(encoding="utf-8").splitlines(keepends=True)
    for i, line in enumerate(lines):
        if line.startswith("| 豆包工作 |"):
            lines[i] = (
                "| 豆包工作 | T1 五轮，T3/T4/T6 各三轮，T2/T5 各一轮历史候选 | "
                "T1 0.00/3.75；T3 19.92/21.08（覆盖 21.08%）；T4 11.25/11.25；T6 27.42/27.42 | "
                "T1 0/5、T3 2/3、T4 终态 3/3、T6 3/3；T4 后两轮阶段一过程未知；T2/T5 不足三轮 | "
                "整体产品观察单列 |\n")
    write(ranking, "".join(lines))
    runs_file = ROOT / "RUNS.md"
    original = runs_file.read_text(encoding="utf-8")
    old_snapshot = OUT / "previous-RUNS-before-doubao-audit.md"
    if not old_snapshot.exists():
        write(old_snapshot, original)
    block = """<!-- doubao-audit-start -->
## 豆包工作当前核验（2026-12-26）

| 任务 | 执行 Run | 交付结果 | H 部分分 | 边界 |
|---|---:|---|---|---|
| T1 | 5 | 0/5 | 0.00/3.75 | 附件内容 4/5 只作诊断，指定路径均缺文件。 |
| T2 | 1 | 1/1 | 不足三轮 | 历史扩展候选，首次失败回传机制未知。 |
| T3 | 3 | 2/3 | 19.92/21.08 | Run-02 多出 total 行；覆盖率更正为 21.08%。 |
| T4 | 3 | 最终交付 3/3 | 11.25/11.25 | 后两轮阶段一快照/终答未知；首轮派发等待导致端到端超限。 |
| T5 | 1 | 1/1 | 不足三轮 | 原生验证命令和退出码未知。 |
| T6 | 3 | 3/3 | 27.42/27.42 | 逐轮配置和完整轨迹缺口保留。 |

[逐轮核验报告](preflight/Doubao/trials/2026-12-25-audit/REPORT.md) · [CSV 样本表](preflight/Doubao/trials/2026-12-25-audit/run-register.csv) · [H1–H8 数据](preflight/Doubao/trials/2026-12-25-audit/h-score-data.json)

<!-- doubao-audit-end -->

"""
    if "<!-- doubao-audit-start -->" in original:
        original = re.sub(r"<!-- doubao-audit-start -->.*?<!-- doubao-audit-end -->\s*",
                          block, original, flags=re.S)
    else:
        head, rest = original.split("\n", 1)
        original = head + "\n\n" + block + rest.lstrip()
    write(runs_file, original)
    # Every source byte used to support a result is fingerprinted.
    for task in ("T1", "T2", "T3", "T4", "T5", "T6"):
        folder = ROOT / f"cases/{task}"
        REFS.update(p for p in folder.rglob("*") if p.is_file() and
                    (p.is_relative_to(folder / "input") or p.name in
                     ("TASK.md", "TASK_PHASE2.md", "checker.py", "ground_truth.json",
                      "input_manifest.json", "task_meta.json")))
    REFS.add(Path(__file__).resolve())
    REFS.update(ROOT / p for r in records for p in r["source_paths"])
    def entry(p):
        return {"path": rel(p), "size": p.stat().st_size,
                "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
    files = sorted(p for p in OUT.rglob("*") if p.is_file() and p.name != "manifest.json")
    dump(OUT / "manifest.json", {
        "schema": "doubao-existing-run-audit-manifest-v1",
        "files": [entry(p) for p in files],
        "references": [entry(p) for p in sorted(REFS) if p.is_file()]})
    print(json.dumps({"registered_runs": len(records), "pre_submission_attempts": len(attempts),
                      "tasks": summaries, "report": rel(OUT / "REPORT.md")}, ensure_ascii=True))

if __name__ == "__main__":
    main()

