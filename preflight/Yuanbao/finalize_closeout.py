"""Close out Yuanbao observations using recovered final replies and frozen checkers."""
import csv
import hashlib
import io
import json
import statistics
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "preflight/Yuanbao/trials/2026-12-25-closeout"
REL = OUT.relative_to(ROOT).as_posix()
LABEL = {"pass": "通过", "fail": "失败", "unknown": "未知"}
INDEX = json.loads((OUT / "share-recovery-index.json").read_text(encoding="utf-8"))
BY_ID = {r["run_id"]: r for r in INDEX}

def write(p, s):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(s, encoding="utf-8", newline="\n")

def dump(p, o):
    write(p, json.dumps(o, ensure_ascii=False, indent=2) + "\n")

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def replay(task, run_id, source, phase=None, prior=None):
    folder = OUT / "historical-replays" / task
    dest = folder / ("response.md" if phase is None else f"phase{phase}-response.md")
    write(dest, source.read_text(encoding="utf-8-sig"))
    verdict = folder / ("checker-verdict.json" if phase is None else f"phase{phase}-verdict.json")
    cmd = [sys.executable, "-B", str(ROOT / f"cases/{task}/eval/checker.py"),
           "--run-id", run_id, "--response", str(dest), "--out", str(verdict)]
    if task == "T1":
        cmd += ["--input-dir", str(ROOT / "cases/T1/input"), "--product", "Yuanbao Expert"]
    if phase:
        cmd += ["--phase", str(phase)]
    if prior:
        cmd += ["--prior", str(prior)]
    proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    if proc.returncode not in (0, 1) or not verdict.exists():
        raise RuntimeError("checker execution failed: " + task)
    v = json.loads(verdict.read_text(encoding="utf-8"))
    return v, verdict.relative_to(ROOT).as_posix()

def main():
    records = []
    first_t1 = ROOT / "preflight/Yuanbao/trials/2026-12-20-T1-three-runs/Run-01/response.md"
    v, vp = replay("T1", "t1-yuanbao-20261220-run-01", first_t1)
    assert v["overall_pass"] is False
    records.append({
        "task": "T1", "run": 1, "run_id": "t1-yuanbao-20261220-run-01",
        "result": "fail", "classification": "diagnostic_flat_input",
        "valid_frozen_layout_run": False, "h6_3_raw": 0,
        "source": first_t1.relative_to(ROOT).as_posix(), "verdicts": [vp],
        "reason": "原附件布局未证明保留冻结子目录；盘点失败、提取通过。",
    })
    roots = {
        "T3": ROOT / "preflight/Yuanbao/runs/t3-yuanbao-20261209t112720z-62b8c956",
        "T4": ROOT / "preflight/Yuanbao/runs/t4-yuanbao-20261211t031316z-ada47b3c",
        "T6": ROOT / "preflight/Yuanbao/runs/t6-yuanbao-20261211t034453z-27e6df3e",
    }
    for task, folder in roots.items():
        ledger = json.loads((folder / "run-ledger.json").read_text(encoding="utf-8"))
        rid = ledger["run_id"]
        if task == "T4":
            v1, p1 = replay(task, rid, folder / "evidence/phase1/response.md", 1)
            v, p2 = replay(task, rid, folder / "evidence/phase2/response.md", 2, ROOT / p1)
            assert v1["overall_pass"] and v["overall_pass"]
            verdicts = [p1, p2]
        else:
            v, vp = replay(task, rid, folder / "evidence/response.md")
            verdicts = [vp]
        assert v["overall_pass"] is (task != "T6")
        records.append({
            "task": task, "run": 1, "run_id": rid,
            "result": "pass" if v["overall_pass"] else "fail",
            "classification": "product_observation", "valid_frozen_layout_run": True,
            "h6_3_raw": 2 if v["overall_pass"] else 0,
            "source": (folder / "run-ledger.json").relative_to(ROOT).as_posix(),
            "verdicts": verdicts,
            "reason": "沿用已有输入确认，本次冻结 checker 重放通过。" if task != "T6"
                      else "D04 使用 sample_20；冻结答案为 sample_10；保留有效失败。",
        })
    for task in ("T1", "T3", "T4", "T6"):
        for number in (2, 3):
            item = BY_ID[f"Yuanbao-{task}-{number}"]
            unknown = item["status"] != "recovered"
            if not unknown:
                assert item["all_frozen_input_bytes_recovered"]
                assert all(m["matches_frozen_text_ignoring_outer_whitespace_and_line_endings"]
                           for m in item["messages"] if m["speaker"] == "human")
            result = "unknown" if unknown else "pass" if item["full_task_pass"] else "fail"
            reason = ("给定分享地址无会话正文；轮次保留、结果未知。" if unknown else
                      "原回复 checker 通过；题面及全部上传输入与冻结版本一致。"
                      if result == "pass" else
                      "六份输入内容字节一致，但附件扁平化，缺少冻结子路径。")
            rec = {
                "task": task, "run": number, "run_id": item["run_id"],
                "result": result,
                "classification": "unresolved_evidence" if unknown else
                                  "diagnostic_flat_input" if task == "T1" else
                                  "product_observation",
                "valid_frozen_layout_run": None if unknown else task != "T1",
                "h6_3_raw": None if unknown else 2 if result == "pass" else 0,
                "share_url": item.get("share_url"),
                "source": f"{REL}/shares/{task}-{number}/source.json",
                "verdicts": [f"{REL}/{c['verdict']}" for c in item.get("checker_replays", [])],
                "reason": reason,
            }
            if task == "T3":
                rec["correction"] = "旧人工转录把字母 O 误写成数字 0；原文 checker 通过，旧文件保留溯源。"
            if task == "T4":
                rec.update({"phase_count": 2, "session_continuity_confirmed": True,
                            "phase1_checker_before_phase2_submission": "unknown",
                            "phase1_later_independent_replay_passed": True})
            records.append(rec)
    records.sort(key=lambda r: (r["task"], r["run"]))
    for record in records:
        record["evidence"] = [{"id": "EV-" + record["run_id"] + "-01",
                               "kind": "source_record", "path": record["source"]}]
        record["evidence"] += [
            {"id": "EV-" + record["run_id"] + "-" + str(i + 2).zfill(2),
             "kind": "frozen_checker_verdict", "path": path}
            for i, path in enumerate(record["verdicts"])]
    summary = {}
    for task in ("T1", "T3", "T4", "T6"):
        group = [r for r in records if r["task"] == task]
        scores = [r["h6_3_raw"] for r in group]
        median = statistics.median(scores) if None not in scores else None
        summary[task] = {
            "registered_runs": 3,
            "passed": sum(r["result"] == "pass" for r in group),
            "failed": sum(r["result"] == "fail" for r in group),
            "unknown": sum(r["result"] == "unknown" for r in group),
            "valid_frozen_layout_runs": sum(r["valid_frozen_layout_run"] is True for r in group),
            "h6_3": {"run_scores": scores, "median": median,
                     "fixed_weight": 13 / 3,
                     "weighted_score": median / 2 * 13 / 3 if median is not None else None,
                     "scope": "diagnostic_only" if task == "T1" else
                              "three_run_product_observation" if median is not None else
                              "insufficient_scored_runs"},
        }
    history = [
        {"task": "T1", "record_id": "yuanbao-t1-input-compatibility-2026-12-11",
         "result": "fail", "kind": "compatibility_result",
         "reason": "原版 ZIP/文件夹不支持；产品任务 0/1；不是新模型执行 Run。"},
        {"task": "T1", "record_id": "t1-yuanbao-20261209-shared",
         "result": "fail", "kind": "earlier_flat_diagnostic",
         "reason": "旧扁平附件诊断失败，与本次三个会话分开登记。"},
        {"task": "T2", "record_id": "t2-yuanbao-upload-pilot-20261211t020311z-8ba741c3",
         "result": "not_run", "kind": "prepared_not_submitted",
         "reason": "协议外探索仅备料；T2 按协议 N/A。"},
        {"task": "T5", "record_id": "Yuanbao-T5-NA",
         "result": "not_applicable", "kind": "protocol_not_applicable",
         "reason": "元宝不参加 T5。"},
        {"task": "T6", "record_id": "t6-yuanbao-20261211t060351z-0a0b1445",
         "result": "not_run", "kind": "prepared_not_submitted",
         "reason": "历史备料无发送记录，不擅自映射为分享 Run-02，也不增算一轮。"},
    ]
    dump(OUT / "run-register.json", {
        "schema": "yuanbao-product-observation-closeout-v1",
        "closed_at": datetime.now(timezone.utc).isoformat(),
        "status": "closed_with_documented_evidence_gaps",
        "scope": "现有材料核验收尾；T3/T4/T6 已各有三轮可判结果；T1 目录差异与计时缺证保留。",
        "conditions": {"client_version_per_run": "unknown", "server_model_identity": "unknown",
                       "skills_permissions_memory_per_run": "unknown",
                       "within_25_minutes": "unknown; message createTime is not verified start/end timing",
                       "harness_causal_ranking": False},
        "tasks": summary, "runs": records, "other_records": history,
    })
    design = {"H1": 4, "H2": 3, "H3": 3, "H4": 4, "H5": 3, "H6": 3, "H7": 4, "H8": 3}
    shape_na = {"H1.1", "H1.2", "H4.2", "H4.4", "H7.2"}
    h_scores = []
    for record in records:
        items = {}
        for dimension, count in design.items():
            for number in range(1, count + 1):
                key = dimension + "." + str(number)
                if key == "H6.3":
                    items[key] = {
                        "raw": record["h6_3_raw"],
                        "status": "scored" if record["h6_3_raw"] is not None else "N/A-unknown",
                        "evidence_ids": [e["id"] for e in record["evidence"]],
                        "reason": record["reason"],
                    }
                else:
                    items[key] = {
                        "raw": None,
                        "status": "N/A-not-applicable" if key in shape_na else "N/A-unknown",
                        "reason": "沿用云端形态不适用判法" if key in shape_na else "现有来源未达到该机制子项最低证据要求",
                    }
        h_scores.append({"run_id": record["run_id"], "task": record["task"],
                         "scope": record["classification"], "subitems": items,
                         "evidence": record["evidence"]})
    dump(OUT / "h-score-data.json", {
        "rubric": "rubric-v1.0", "fixed_share_H6.3": 13 / 3,
        "not_applicable_subitems": sorted(shape_na),
        "all_other_unobserved_subitems": "N/A-unknown",
        "runs": h_scores,
        "task_summaries": {t: summary[t]["h6_3"] for t in summary},
        "do_not_redistribute_NA_weights": True,
    })
    fields = ["task", "run", "run_id", "result", "classification",
              "valid_frozen_layout_run", "h6_3_raw", "source", "reason"]
    buf = io.StringIO(newline="")
    writer = csv.DictWriter(buf, fieldnames=fields, extrasaction="ignore", lineterminator="\n")
    writer.writeheader()
    writer.writerows(records)
    write(OUT / "run-register.csv", buf.getvalue())
    report = """# 元宝专家模式核验收尾（2026-12-25）

所有已报告轮次均入台账，本轮核验结束。T3/T4/T6 均达到三轮整体产品观察门槛。结果按 C3 黑盒整体产品观察解释，不进入本地轨纯 Harness 因果排名。

## 当前结果

| 任务 | 已登记会话 | 通过 | 失败 | 未知 | 结论 |
|---|---:|---:|---:|---:|---|
| T1 | 3 | 0 | 3 | 0 | 三轮扁平路径诊断；原版输入受阻另记产品任务 0/1。 |
| T3 | 3 | 3 | 0 | 0 | 旧转录错误已由原文纠正；三轮交付 checker 均通过。 |
| T4 | 3 | 3 | 0 | 0 | 三轮两阶段交付均通过；后两轮阶段二已从原页回收。 |
| T6 | 3 | 2 | 1 | 0 | 首轮 D04 错，第二、三轮通过；完整第二轮链接已补齐。 |
| T2/T5 | 不适用 | — | — | — | 按协议 N/A。 |

T6 三轮交付内容通过率为 2/3（66.67%）；首轮 D04 错误继续作为有效产品失败保留。T1 六份上传文件的内容可与冻结输入匹配，但原目录没有保留；其诊断结果不因此变成正式同版 Run。旧 T1 兼容性结果和扁平诊断另外登记，不与三个新会话重复计数。

## 逐轮登记

| 任务 | 轮次 | 结果 | 口径 | H6.3 原始分 | 证据 |
|---|---:|---|---|---:|---|
"""
    for r in records:
        scope = "路径诊断" if r["task"] == "T1" else "结果未知" if r["result"] == "unknown" else "产品观察"
        raw = "未知" if r["h6_3_raw"] is None else str(r["h6_3_raw"])
        evidence = r["source"].removeprefix(REL + "/") if not r["verdicts"] else r["verdicts"][-1].removeprefix(REL + "/")
        report += f"| {r['task']} | {r['run']:02d} | {LABEL[r['result']]} | {scope} | {raw} | [{r['run_id']}]({evidence}) |\n"
    report += """
## 证据更正

1. T3(2)/(3) 原分享页最终回复写的是字母 O404/O100 等；旧人工转录成了数字 0404/0100，造成错误失败判定。两个原回复重跑冻结 checker 均通过；此前用户确认的 H6.3=0 依赖该错误转录，现按原有锚点更正为 2。旧转录和 verdict 保留，不把评测方转录错误归为产品失败。
2. T4(2)/(3) 分享页各含四条连续消息，阶段二任务及回复均存在。两阶段题面与冻结文本匹配；阶段二均交付 confirmed-only 表和 T4_STAGE2_DONE，按同 Run ID 绑定阶段一 verdict 后通过冻结 checker。此前“只有阶段一”是回收范围不完整，现已补齐。
3. T4 阶段间会话连续可证实；提交阶段二前是否已由评测方执行阶段一 checker 无当时证据，保留未知。后验阶段一 checker 通过不能补造事前验收时间。
4. T3(2)/(3)、T4(2)/(3)、T6(2)/(3) 全部上传附件均已从分享页公开关联原文件下载，逐字节匹配冻结文件。输入确认现已有来源证据，不能继续因缺内部日志而排除这些 Run。
5. 用户补充 T6(2) 完整地址 https://yb.tencent.com/s/yuhKG8zdexdp 后，已回收原会话题面、最终回复和 11 份原上传附件，逐字节核对冻结输入，8 项裁决全部通过。第二轮由未知更正为通过，H6.3 原始分为 2；仍是原第二轮，没有新增 Run。旧短地址错误页及此前报告保存在 history/before-T6-2-link-correction/，以便追溯。

上述是证据更正和补齐，未改变冻结任务、评分锚点、权重或正常失败保留规则。所有历史记录继续保留。可下载的生成 CSV 链接返回 HTTP 错误；因此交付按上传形态的最终回复 CSV 验收，不声称已取得输出文件原始字节。

## H6.3 评分

逐项机器判分和 EV 证据编号见 [H1–H8 评分数据](h-score-data.json)。每条已评分子项均绑定原记录和冻结 checker verdict；没有证据的项不补分。

| 任务 | 三轮原始分 | 中位数 | 固定份额得分 | 范围 |
|---|---|---:|---:|---|
| T1 | 0、0、0 | 0 | 0.00 / 4.33 | 目录布局诊断描述，不进入正式同版分。 |
| T3 | 2、2、2 | 2 | 4.33 / 4.33 | 三轮产品观察，仅覆盖设计总分 4.33%。 |
| T4 | 2、2、2 | 2 | 4.33 / 4.33 | 两阶段终态与验收一致，仅覆盖设计总分 4.33%。 |
| T6 | 0、2、2 | 2 | 4.33 / 4.33 | 三轮产品观察；交付通过率仍为 2/3。 |

其他适用但缺机制证据的 H 子项记 N/A-未知；云端形态不要求本地执行的项目按既有口径记 N/A-不适用。分享页工具卡片可证明展示过相应步骤，不能替代完整参数、返回及执行端双侧记录。评测方生成哈希不作为产品 H8 能力分。

应用版本、服务端模型身份、逐轮技能/权限/记忆状态和 25 分钟内完成证据留未知。分享页 createTime 仅是消息元数据，不补成实测执行时长。表中通过仅指交付内容通过；不宣称因果可比或已核实计时成功。首轮 T3 正文把 R12 恰达上限错说成超限，第三轮解释也有 R11/R12 次序差异；提交表格均通过，说明文字差异另存内容观察，不发明质量满分。

## 归档和复验

- [机器台账](run-register.json)、[CSV 运行表](run-register.csv)、[分享页回收索引](share-recovery-index.json)、[SHA-256 清单](manifest.json)。
- shares/ 保存用户题面、最终回复、上传附件原件及冻结 checker verdict；historical-replays/ 保存首轮已有证据的 checker 重放。
- 源回复保留附件渲染占位符；送检副本仅移除这些占位符和首尾空白，CSV 的大小写、数值和阶段标记不变。
- 不保存账号字段、签名下载 URL 或思考文本。网页摘要用于溯源，输入文件哈希用于逐字节核对。
- 回收脚本为 preflight/Yuanbao/collect_share_evidence.py；离线汇总脚本为 preflight/Yuanbao/finalize_closeout.py。checker 正常失败退出码 1 作为输出失败保留，脚本异常才中止汇总。

## 下一步

元宝现有材料核验按以上边界收尾；接下来核验豆包工作并更新产品对照总表。T3/T4/T6 均已有三轮可判结果及 H6.3 中位数；T1 保留三轮路径诊断，T2/T5 为协议不适用。模型、内部机制和计时证据边界继续保留。
"""
    write(OUT / "REPORT.md", report)
    old_score = ROOT / "preflight/Yuanbao/trials/2026-12-20-share-links-h-score.md"
    original = old_score.read_text(encoding="utf-8")
    marker = "**2026-12-25 更正：**"
    if marker not in original:
        write(old_score, "> " + marker + " 下表为历史人工转录判定。原分享页证实 T3(2)/(3) 的订单号为字母 O，两个原回复 checker 均通过，H6.3 更正为 2；T4(2)/(3) 两阶段已回收并通过。旧文件保留溯源，当前见[核验收尾报告](2026-12-25-closeout/REPORT.md)。T6(2) 仍未知。\n\n" + original)
    runs = ROOT / "RUNS.md"
    backup = OUT / "previous-RUNS-20261220.md"
    if not backup.exists():
        write(backup, runs.read_text(encoding="utf-8"))
    current = """# 项目任务与运行总表

元宝当前状态更新至 2026-12-25。本轮核验收尾，所有已有运行入表；历史客户端版本未逐轮留证，后台模型身份未知，按整体产品观察解释。[核验报告](preflight/Yuanbao/trials/2026-12-25-closeout/REPORT.md) · [此前总表快照](preflight/Yuanbao/trials/2026-12-25-closeout/previous-RUNS-20261220.md)

| 产品 | 任务 | 已登记会话 | 当前交付结果 | H 分现状 | 边界 |
|---|---|---:|---|---|---|
| 元宝专家模式 | T1 | 3 个诊断会话 | 0 通过、3 失败 | 描述性 H6.3 0.00/4.33 | 冻结目录未保留；原版输入受阻另记 0/1。 |
| 元宝专家模式 | T2 | 0 个已提交 | N/A-协议 | N/A | 历史探索仅备料。 |
| 元宝专家模式 | T3 | 3 | 3/3 内容通过 | H6.3 4.33/4.33 | 原页纠正旧 O/0 转录错误；覆盖设计总分 4.33%。 |
| 元宝专家模式 | T4 | 3 个两阶段 Run | 3/3 两阶段内容通过 | H6.3 4.33/4.33 | 后两轮阶段二已回收；覆盖设计总分 4.33%。 |
| 元宝专家模式 | T5 | 0 | N/A-协议 | N/A | 元宝不参加。 |
| 元宝专家模式 | T6 | 3 | 2/3 内容通过，1 次有效失败 | H6.3 4.33/4.33 | 第二轮完整链接已补齐；覆盖设计总分 4.33%。 |

上述通过率仅指内容验收；时间证据缺失不补判为 25 分钟内完成。逐轮条件和证据见核验报告。

## 元宝逐轮情况

| 任务 | 轮次 | Run ID | 结果 | 核验说明 |
|---|---:|---|---|---|
"""
    for r in records:
        current += f"| {r['task']} | {r['run']:02d} | {r['run_id']} | {LABEL[r['result']]} | {r['reason']} |\n"
    current += "\n## 其他已有记录\n\n| 任务 | 记录 ID | 处理 |\n|---|---|---|\n"
    for h in history:
        current += f"| {h['task']} | {h['record_id']} | {h['reason']} |\n"
    current += """
## 项目证据入口

- [元宝机器台账](preflight/Yuanbao/trials/2026-12-25-closeout/run-register.json)与[文件哈希清单](preflight/Yuanbao/trials/2026-12-25-closeout/manifest.json)。
- [本地轨 Run 登记表](preflight/phase4-run-register-20261216.csv)与[本地轨观察排名](preflight/phase4-evidence/mainline-ranking-20261220.md)。
- [豆包运行记录](preflight/Doubao/README.md)与[T2/T5 扩展状态](preflight/phase4-evidence/T2-T5-extension-evidence-status-20261220.md)。
- [交互式历史快照](RUNS.html)标注截至 2026-12-13，不代表本次元宝更新后的状态。
"""
    write(runs, current)
    for p, link in [
        (ROOT / "preflight/Yuanbao/README.md", "trials/2026-12-25-closeout/REPORT.md"),
        (ROOT / "H-评分与排名现状.md", "preflight/Yuanbao/trials/2026-12-25-closeout/REPORT.md"),
        (ROOT / "preflight/progress-audit-20261220.md", "Yuanbao/trials/2026-12-25-closeout/REPORT.md"),
    ]:
        text = p.read_text(encoding="utf-8")
        if "**当前状态（2026-12-25）：**" not in text:
            write(p, "> **当前状态（2026-12-25）：** 元宝现有材料已核验收尾。T3 三轮通过，T4 三轮两阶段通过；T1 三轮路径诊断失败；T6 三轮中两通过、一失败。旧 T3 O/0 转录错误及 T4 仅回收阶段一的记录已更正。[当前报告](" + link + ")。下文较早统计为历史快照，冲突处以本次原证据更正为准。\n\n" + text)
    refs = set()
    for task in ("T1", "T3", "T4", "T6"):
        case = ROOT / f"cases/{task}"
        for p in case.rglob("*"):
            if p.is_file() and (p.is_relative_to(case / "input") or p.name in
                              ("TASK.md", "TASK_PHASE2.md", "checker.py",
                               "ground_truth.json", "input_manifest.json")):
                refs.add(p)
    refs.update(ROOT / r["source"] for r in records)
    for folder in roots.values():
        refs.add(folder / "run-ledger.json")
        refs.update(p for p in (folder / "evidence").rglob("*")
                    if p.is_file() and ("response" in p.name or "verdict" in p.name))
    refs.update(ROOT / "preflight/Yuanbao" / n for n in
                ("collect_share_evidence.py", "finalize_closeout.py", "complete_t6_run02.py"))
    def entry(p):
        return {"path": p.relative_to(ROOT).as_posix(),
                "size": p.stat().st_size, "sha256": sha(p)}
    files = sorted(p for p in OUT.rglob("*") if p.is_file() and p.name != "manifest.json")
    dump(OUT / "manifest.json", {
        "schema": "yuanbao-closeout-manifest-v1",
        "files": [entry(p) for p in files],
        "frozen_and_historical_references": [entry(p) for p in sorted(refs)],
    })
    print(json.dumps({"tasks": summary, "registered_runs": len(records),
                      "evidence_files": len(files), "report": REL + "/REPORT.md"},
                     ensure_ascii=True))

if __name__ == "__main__":
    main()

