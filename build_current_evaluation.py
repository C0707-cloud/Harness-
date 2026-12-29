"""Build the current four-task publication from immutable registered evidence."""
from __future__ import annotations
import ast, csv, hashlib, html, io, json, os, re, shutil, sys
from collections import Counter
from pathlib import Path
from urllib.parse import unquote
from delivery_package import finalize_publication, assemble_delivery
from publication_checks import collect_evidence_paths, validate_current_publication
from product_ranking import apply_product_ranking
from next_submission import apply_next_submission

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent
OUT = ROOT / "preflight/current-20261229"
HISTORY = ROOT / "preflight/renumber-20261229/history"
MAP = {"T1":"T1", "T3":"T2", "T4":"T3", "T6":"T4"}
NAMES = {"T1":"文件盘点与定向提取", "T2":"多文件数据核对与产出",
         "T3":"中断、改规与已有成果保留", "T4":"长上下文冲突资料裁决"}
SLUGS = {"Codex":"codex", "WorkBuddy":"workbuddy", "DSH":"dsh",
         "豆包工作":"doubao", "元宝专家模式":"yuanbao"}
ACTIVE = ["README.md", "FINAL-REPORT.md", "RUNS.md", "RUNS-current.html",
          "H-评分与排名现状.md", "评测协议.md", "rubric-v1.0.md",
          "H1-H8评分与排名执行计划.md", "H1-H8抽样目标修订-2026-12-17.md",
          "H-评分证据审计与补跑计划.md",
          "merge_evaluation_records.py", "write_final_evaluation_report.py"]
MANIFESTS = ["preflight/merged-20261226/manifest.json",
             "preflight/final-report-20261226/manifest.json",
             "preflight/Yuanbao/trials/2026-12-25-closeout/manifest.json",
             "preflight/Doubao/trials/2026-12-25-audit/manifest.json",
             "preflight/extension-20261227/manifest.json"]

def load(p):
    return json.loads(p.read_text(encoding="utf-8-sig"))

def write(p, text):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8", newline="\n")

def dump(p, value):
    write(p, json.dumps(value, ensure_ascii=False, indent=2) + "\n")

def rel(p):
    return p.relative_to(ROOT).as_posix()

def entry(p, label=None):
    b = p.read_bytes()
    return {"path":label or rel(p), "size":len(b), "sha256":hashlib.sha256(b).hexdigest()}

def original(name):
    saved = HISTORY / name
    return (saved if saved.is_file() else ROOT / name).read_text(encoding="utf-8-sig")

def alias(text):
    # Preserve native identifiers, literal stage markers and evidence destinations.
    parts = re.split(r"(\]\([^)]*\))", text)
    return "".join(p if p.startswith("](") else
                   re.sub(r"\bT[1346]\b", lambda m:MAP[m[0]], p) for p in parts)

def md(text):
    return str(text if text is not None else "").replace("|", r"\|").replace("\n", " ")

def table(headers, rows):
    return "| " + " | ".join(headers) + " |\n| " + " | ".join("---" for _ in headers) + " |\n" + "".join(
        "| " + " | ".join(md(c) for c in row) + " |\n" for row in rows)

def csv_write(path, rows, columns):
    out = io.StringIO(newline="")
    writer = csv.DictWriter(out, fieldnames=columns, extrasaction="ignore")
    writer.writeheader()
    writer.writerows(rows)
    write(path, out.getvalue())

def prune_matrices(text):
    lines, active = [], False
    for line in text.splitlines():
        if line.startswith("| 产品 | T1 | T2 | T3 | T4 | T5 | T6 |"):
            active = True
        if active and line.startswith("|"):
            cells = [s.strip() for s in line.strip().strip("|").split("|")]
            assert len(cells) == 7, line
            line = "| " + " | ".join(cells[i] for i in (0,1,3,4,6)) + " |"
        elif active:
            active = False
        lines.append(line)
    return "\n".join(lines) + "\n"

def upstream_entries():
    result = []
    for name in MANIFESTS:
        for rows in load(ROOT/name).values():
            if isinstance(rows, list):
                result.extend(r for r in rows if isinstance(r,dict) and "path" in r and "sha256" in r)
    return result

def resolve_original(path):
    saved = HISTORY/path
    return saved if saved.is_file() else ROOT/path

def verify_sources(rows):
    for row in rows:
        p = resolve_original(row["path"])
        assert p.is_file(), row["path"]
        assert hashlib.sha256(p.read_bytes()).hexdigest() == row["sha256"], row["path"]
    return len(rows)

def main():
    for name in ACTIVE:
        p, saved = ROOT/name, HISTORY/name
        if p.is_file() and not saved.exists():
            saved.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, saved)
    frozen_entries = upstream_entries()
    verified = verify_sources(frozen_entries)
    source = load(ROOT/"preflight/merged-20261226/register.json")
    old_summary = load(ROOT/"preflight/final-report-20261226/summary.json")
    products, tasks = source["products"], list(NAMES)
    OUT.mkdir(parents=True, exist_ok=True)
    records, provenance = [], []
    selected = [r for r in source["records"] if r["task"] in MAP and
                r["cohort"] in ("current_core","diagnostic_current","input_incompatible")]
    selected.sort(key=lambda r:(products.index(r["product"]), tasks.index(MAP[r["task"]]),
                                r["cohort"], r.get("run_number",0)))
    for r in selected:
        task = MAP[r["task"]]
        suffix = ("Run-%02d" % r["run_number"]) if r["cohort"]=="current_core" else (
                 "Diagnostic-%02d" % r.get("run_number",1)) if r["cohort"]=="diagnostic_current" else "Input-Compatibility"
        rid = SLUGS[r["product"]] + "-" + task + "-" + suffix
        note = alias(r["note"])
        evidence_file = OUT/"evidence"/(rid+".md")
        evidence_paths = collect_evidence_paths(ROOT,r)
        evidence_links = "\n".join("- [原始证据 %d](%s)" % (i+1,Path(os.path.relpath(ROOT/p,evidence_file.parent)).as_posix())
                                   for i,p in enumerate(evidence_paths))
        write(evidence_file, "# %s · %s\n\n记录：%s。类别：%s；结果：%s。\n\n%s\n\n## 核验来源\n\n%s\n\n当前题号用于阅读；原生记录标识由内部映射关联。原始记录字节保持原样。\n" %
              (r["product"],task,rid,r["cohort_label"],r["result_label"],note,evidence_links))
        records.append({"product":r["product"],"task":task,"record_id":rid,
                        "run_number":r.get("run_number"),"cohort":r["cohort"],"cohort_label":r["cohort_label"],
                        "result":r["result"],"result_label":r["result_label"],"note":note,
                        "count_current_core":r["cohort"]=="current_core",
                        "evidence_link":rel(evidence_file)})
        provenance.append({"current_record_id":rid,"current_task":task,"source_task":r["task"],
                           "source_record_id":r["record_id"],"native_run_id":r.get("run_id"),
                           "source_result":r["result"],"source_cohort":r["cohort"],
                           "source_files":[entry(ROOT/p) for p in evidence_paths]})
    overview = []
    for old in source["overview"]:
        if old["task"] not in MAP:
            continue
        row = {k:v for k,v in old.items() if k not in ("extension_candidates","all_registered_records","H_score")}
        row["task"] = MAP[old["task"]]
        row["H_score"] = {k:v for k,v in (old.get("H_score") or {}).items() if k!="source"}
        row["limitations"] = [alias(s) for s in old["limitations"]]
        row["all_registered_records"] = sum(r["product"]==row["product"] and r["task"]==row["task"] for r in records)
        overview.append(row)
    overview.sort(key=lambda r:(products.index(r["product"]), tasks.index(r["task"])))
    valid = [r for r in records if r["count_current_core"]]
    assert (len(overview),len(valid),sum(r["result"]=="pass" for r in valid),sum(r["result"]=="fail" for r in valid)) == (20,60,50,10)
    assert len(records)==64 and len({r["record_id"] for r in records})==64
    assert Counter(r["cohort"] for r in records)=={"current_core":60,"diagnostic_current":3,"input_incompatible":1}
    stats = {"registered_records_deduplicated":64,"current_core_valid_runs":60,
             "core_delivery_passed":50,"core_delivery_failed":10,"current_path_diagnostics":3,
             "input_compatibility_observations":1,"product_task_cells":20,
             "core_cells_meeting_minimum":19,"core_cells_total":20,
             "cohort_record_counts":dict(Counter(r["cohort"] for r in records))}
    data = {"schema":"four-task-observation-register-v1","updated_at":"2026-12-29",
            "products":products,"tasks":tasks,"task_names":NAMES,"statistics":stats,
            "overview":overview,"records":records,
            "notes":["范围为四个共同任务。交付与机制分分别报告。",
                     "当前编号用于展示；原始会话、冻结材料和逐轮判定由内部映射关联。"]}
    dump(OUT/"register.json",data)
    dump(OUT/"provenance.json",{"schema":"four-task-provenance-v1","task_mapping":MAP,
         "scope_decision":{"date":"2026-12-29","retained_source_tasks":list(MAP),
                           "excluded_source_tasks":["T2","T5"],"new_runs":0,"rescoring":False},
         "records":provenance,"snapshots":[entry(HISTORY/name) for name in ACTIVE]})
    csv_write(OUT/"overview.csv",overview,["product","task","sample_display","delivery_display","current_valid_runs",
              "delivery_passed","delivery_failed","diagnostic_runs","H_display","H_design_coverage_percent"])
    csv_write(OUT/"all-records.csv",records,["product","task","record_id","cohort_label","result_label","note","evidence_link"])
    by_cell = {(o["product"],o["task"]):o for o in overview}
    def matrix(field):
        return table(["产品"]+tasks,[[p]+[by_cell[p,t][field] for t in tasks] for p in products])
    delivery, htable = matrix("delivery_display"), matrix("H_display")
    detail = table(["产品","任务","样本/状态","交付","H 得分/有效满分","H 覆盖率","边界"],
          [[o["product"],o["task"],o["sample_display"],o["delivery_display"],o["H_display"],
            ("%.2f%%" % o["H_design_coverage_percent"]) if o["H_design_coverage_percent"] is not None else "—",
            "；".join(o["limitations"])] for o in overview])
    samples = table(["产品","任务","当前登记编号","类别","结果","说明","证据"],
          [[r["product"],r["task"],r["record_id"],r["cohort_label"],r["result_label"],r["note"],
            "[核验来源](evidence/%s.md)"%r["record_id"]] for r in records])
    write(OUT/"SAMPLES.md","# 四任务逐轮记录\n\n共 60 个有效样本，另有 3 个路径诊断和 1 个输入兼容性观察；它们分别统计。\n\n"+samples)
    intervals = [{**r,"task":MAP[r["task"]]} for r in old_summary["delivery_intervals"] if r["task"] in MAP]
    for row in intervals:
        row["source"] = rel(OUT/"register.json")
    csv_write(OUT/"delivery-intervals.csv",intervals,list(intervals[0]))
    ranking = old_summary["local_common_subitem_ranking"]
    ranking = {**ranking,"source":rel(OUT/"RANKING.md"),
               "tasks":{MAP[k]:v for k,v in ranking["tasks"].items() if k in MAP}}
    summary = {"schema":"four-task-final-observation-summary-v1","date":"2026-12-29",
               "scope":"four_common_tasks_product_observation","new_product_runs":0,"new_scoring_rules":False,
               "scoring_evidence":old_summary["scoring_evidence"],"source_statistics":stats,
               "delivery_overview":overview,"delivery_intervals":intervals,
               "interval_method":old_summary["interval_method"],
               "local_common_subitem_ranking":ranking,
               "limitations":[s.replace("T4_stage","T3_stage") for s in old_summary["limitations"]],
               "project_status":{"existing_evidence_audit_and_merge":"complete","existing_batch_report":"complete",
                    "pure_Harness_causal_comparison":"not_established","applicable_cells":20,
                    "minimum_runs_per_cell":3,"target_runs_per_cell":5,
                    "all_protocol_minimum":60,"all_protocol_target":100,
                    "cells_meeting_minimum":19,"minimum_not_met_cell":"元宝专家模式/T1"}}
    dump(OUT/"summary.json",summary)
    rank_src = ROOT/"preflight/phase4-evidence/mainline-ranking-20261220.md"
    rank = alias(rank_src.read_text(encoding="utf-8-sig"))
    def rebase(m):
        target = m[1]
        if re.match(r"https?://|#",target):
            return m[0]
        return "]("+Path(os.path.relpath((rank_src.parent/target).resolve(),OUT)).as_posix()+")"
    rank = re.sub(r"\]\(([^)]+)\)",rebase,rank)
    write(OUT/"RANKING.md",rank)
    task_rows = []
    for source_task,current_task in MAP.items():
        old_case = ROOT/"cases"/source_task
        new_case = ROOT/"tasks"/current_task
        task_rows.append([current_task,NAMES[current_task],"[题面](tasks/%s/TASK.md)"%current_task])
        for name in ("TASK.md","TASK_PHASE2.md"):
            if (old_case/name).is_file():
                write(new_case/name,alias((old_case/name).read_text(encoding="utf-8-sig")))
        shutil.copy2(old_case/"input.zip",new_case/"input.zip")
        phases = "\n- [第二阶段题面](TASK_PHASE2.md)" if (old_case/"TASK_PHASE2.md").is_file() else ""
        write(new_case/"README.md","# %s %s\n\n- [题面阅读副本](TASK.md)%s\n- [冻结输入包](input.zip)\n\n阅读副本使用当前任务编号；交付字段、完成标记、输入字节和实际运行时的冻结题面沿原始契约。验收来源由逐轮证据索引关联。\n" %
              (current_task,NAMES[current_task],phases))
    task_table = table(["任务","场景","题面"],task_rows)
    write(ROOT/"TASKS.md","# 四任务目录\n\n本项目当前评测五款产品在四个共同任务上的交付表现与可观察机制。\n\n"+task_table+
          "\n任务编号为当前阅读索引；原生会话标识由内部映射关联，已有判定和评分保持锁定。\n")
    replacements = {
        "preflight/merged-20261226/register.json":rel(OUT/"register.json"),
        "preflight/merged-20261226/SAMPLES.md":rel(OUT/"SAMPLES.md"),
        "preflight/merged-20261226/REPORT.md":rel(OUT/"REPORT.md"),
        "preflight/final-report-20261226/summary.json":rel(OUT/"summary.json"),
        "preflight/final-report-20261226/delivery-intervals.csv":rel(OUT/"delivery-intervals.csv"),
        "preflight/final-report-20261226/validation.json":rel(OUT/"validation.json"),
        "preflight/final-report-20261226/manifest.json":rel(OUT/"manifest.json"),
        "preflight/phase4-evidence/mainline-ranking-20261220.md":rel(OUT/"RANKING.md")}
    report = prune_matrices(original("FINAL-REPORT.md"))
    report = re.sub(r"共同任务共 60 .*", "共同任务共 60 个有效观察样本，交付通过 50、失败 10；另有元宝 T1 三个路径诊断和一个原版输入兼容性结果。60 个样本混合了任务、产品和证据条件，50/60 只作核对总数，不解释为通用成功概率或产品排名。",report,count=1)
    report = re.sub(r"^- T2/T5 .*\n","",report,flags=re.M)
    report = report.replace("，T2/T5 历史单轮不作当前批次估计","")
    report = report.split("## 7. 项目完成度与后续顺序")[0]
    report = alias(report).replace("现有批次终稿 · 2026-12-26","四任务终稿 · 2026-12-29")
    for old,new in replacements.items():
        report = report.replace(old,new)
    report += """## 7. 项目完成度与后续顺序

| 工作范围 | 当前状态 | 结论边界 |
|---|---|---|
| 四任务样本回收、核验和合并 | 20 个产品×任务组合；60 个有效样本、3 个路径诊断及1个输入兼容性观察 | 已完成已有批次终稿，原始判定和评分保持锁定。 |
| 三轮最低门槛 | 19/20 个组合达到；元宝 T1 原版输入兼容性及诊断单列 | 不用诊断凑有效样本。 |
| 五轮采集目标 | 尚未全部达到 | 第四、五轮仅作敏感性，不因正常失败追跑或改写主结果。 |
| 三款本地产品共同子项排序 | 已锁定 | 描述性产品观察，不能解释为纯 Harness 因果比较。 |

本版范围为五款产品的四个共同任务，任务定义见[TASKS.md](TASKS.md)。20 个组合对应三轮最低门槛60个、五轮采集目标100个；总数不能替代逐组合核对。已有60个有效样本并不意味着所有组合都达到门槛。

下一步按四题范围复核结论文字及证据引用，整理本轮交付。未统一的模型/技能、计时缺口和单人评分限制继续保留；本版没有启动新产品运行。

## 8. 复核入口

- [交互筛选总表](RUNS-current.html)、[20 个组合总表](RUNS.md)、[逐轮记录](preflight/current-20261229/SAMPLES.md)。
- [机器摘要](preflight/current-20261229/summary.json)、[比例区间 CSV](preflight/current-20261229/delivery-intervals.csv)、[校验记录](preflight/current-20261229/validation.json)、[文件与来源哈希](preflight/current-20261229/manifest.json)。
- [评测协议](评测协议.md)、[rubric-v1.0](rubric-v1.0.md)、[抽样规则](H1-H8抽样目标修订-2026-12-17.md)。
"""
    write(ROOT/"FINAL-REPORT.md",report)
    write(ROOT/"RUNS.md","# 五款产品四任务运行总表\n\n更新至 2026-12-29。[最终报告](FINAL-REPORT.md) · [交互总表](RUNS-current.html) · [任务目录](TASKS.md) · [逐轮证据](preflight/current-20261229/SAMPLES.md)\n\n"+
          delivery+"\n比例为交付断言通过数/有效样本数；T3 两阶段合计一轮。元宝 T1 的路径诊断及原版兼容性单列，豆包 T3 后两轮仅证实最终交付。\n\n"+
          detail+"\n下一步：复核四任务结论与证据引用，整理本轮交付。\n")
    write(ROOT/"H-评分与排名现状.md","# H1–H8 评分与覆盖现状\n\n更新至 2026-12-29。沿用已锁定原始评分和核验更正，未知不记零，不同分母不直接混排。\n\n"+
          htable+"\n豆包 T2 覆盖率为21.08%；元宝可计分部分仅覆盖4.33%，T1为路径诊断。部分满分不代表完整机制满分。\n\n"+
          "[最终报告](FINAL-REPORT.md) · [四任务观察排名](preflight/current-20261229/RANKING.md) · [逐轮证据](preflight/current-20261229/SAMPLES.md)\n")
    write(ROOT/"README.md","# Harness 竞品评测\n\n当前范围为 Codex、WorkBuddy、DSH、豆包工作和元宝专家模式的四个共同任务 T1–T4。交付正确性与 H1–H8 机制分分别报告。\n\n"+
          "- [最终评测报告与证据边界](FINAL-REPORT.md)\n- [交互式运行总表](RUNS-current.html)\n- [任务目录与题面](TASKS.md)\n- [当前任务与样本矩阵](RUNS.md)\n- [H 分与覆盖率](H-评分与排名现状.md)\n- [评测协议](评测协议.md)\n\n"+
          "已有60个有效样本，另有3个路径诊断及1个输入兼容性观察。当前编号为阅读索引，原始证据由内部索引关联。\n\n下一步：复核四任务结论与证据引用，整理本轮交付。\n")
    protocol = original("评测协议.md")
    protocol = protocol.replace("3 档难度、6 个核心任务","3 档难度、4 个共同任务")
    protocol = re.sub(r"^\| T[25] [^\n]+\n","",protocol,flags=re.M)
    protocol = re.sub(r"^- 元宝只参加 4 个共同任务[^\n]+\n","- 五款产品均参加四个共同任务，实际输入形态和证据条件分别报告。\n",protocol,flags=re.M)
    protocol = re.sub(r"^- 跨产品主排名只用 4 个共同任务[^\n]+\n","- 共同任务用于产品观察；只有满足统一模型及可比配置前提，才可解释为纯 Harness 比较。\n",protocol,flags=re.M)
    protocol = protocol.replace("豆包工作只有在 §2.1 证实本地执行基板后纳入本地执行扩展观察；其模型、技能等仍不可控时按整体打包解释。","豆包工作按已核实的本地执行形态记录，其模型、技能等仍不可控时按整体打包解释。")
    protocol = alias(protocol)
    protocol = protocol.replace("# Harness 竞品评测协议","# Harness 竞品评测协议\n\n> 当前范围（2026-12-29）：五款产品×四个共同任务，编号 T1–T4。当前任务定义见[TASKS.md](TASKS.md)。编号整理不改变原始运行事实、评分权重、锚点或已锁定结果；运行时冻结原件在内部归档保存。",1)
    write(ROOT/"评测协议.md",protocol)
    rubric = original("rubric-v1.0.md").replace("T1–T6 全部任务","T1–T4 四个共同任务")
    rubric = rubric.replace("3. T1 任务声明齐全，T2 用例落地。",
               "3. 任务声明及用例落地沿用冻结时的核验记录；原文存于内部归档，不按当前题号追溯改判。")
    rubric = rubric.replace("### 2.5 5 次中位数","### 2.5 三轮主结果与补充观察")
    rubric = rubric.replace("对每个子项取 5 个有效 Run 的中位数，再算维度分。",
        "主结果按最先取得的 3 个有效 Run 逐子项取中位数，再算维度分；第 4、5 轮单列敏感性观察，不改写锁定主分。DSH 文件盘点任务沿用已登记的 Run-02/03/04 数值评分例外。")
    rubric = rubric.replace("5 次中位数在只剩 1–2 次时没有稳定性意义；",
        "三轮是正式评分最低门槛，五轮为采集目标。只剩 1–2 次时没有稳定性意义；")
    write(ROOT/"rubric-v1.0.md",rubric)
    sampling = """# H1–H8 抽样规则

当前范围：2026-12-29，五款产品×四个共同任务，共20个组合。

- 每个组合至少3个有效Run达到正式评分最低门槛；5个为采集目标。
- 主结果采用最先取得的3个有效Run逐子项中位数并锁定；第4、5轮单列敏感性，不改写主分。
- 正确题面、输入和预设条件下，checker失败仍计有效产品样本。只按既定协议排除明确的基础设施无效或评测方发错输入。
- 三轮最低门槛共60个、五轮采集目标100个。必须逐组合核对，不能仅凭总数认定完成。
- 当前60个有效样本中，19个组合达到三轮门槛；元宝T1的路径诊断及输入兼容性单列，不冒充有效样本。
- DSH T1保留既有四个有效交付与Run-02/03/04数值评分的例外决定；豆包T1后两轮单列敏感性。
- 编号整理不调整评分锚点、权重、证据等级或既有主结果。

[当前样本矩阵](RUNS.md) · [评测协议](评测协议.md)
"""
    write(ROOT/"H1-H8抽样目标修订-2026-12-17.md",sampling)
    plan = ("# 四任务评分与交付计划\n\n当前范围为五款产品的 T1–T4，题目定义见[TASKS.md](TASKS.md)。\n\n已有样本核验、合并、评分与终稿已完成；60个有效观察的交付结果为50通过、10失败。19/20个组合达到三轮门槛，元宝T1单列诊断与兼容性。\n\n"+
           "后续按顺序执行：\n\n1. 核对四任务编号、任务名称、矩阵与逐轮证据一一对应。\n2. 保留正常失败及已有评分，不因编号整理重跑或改判。\n3. 对缺失的阶段过程、计时、模型与默认能力证据继续标未知。\n4. 保留本地三产品共同子项观察排序及其有效分母，不制作五产品混合名次。\n5. 完成结论与引用复核，整理本轮交付；新增受控实验另行预先设计。\n\n"+
           "[最终报告](FINAL-REPORT.md) · [样本矩阵](RUNS.md) · [抽样规则](H1-H8抽样目标修订-2026-12-17.md)\n"
    )
    write(ROOT/"H1-H8评分与排名执行计划.md",plan)
    write(ROOT/"H-评分证据审计与补跑计划.md","# 四任务证据核验与收尾\n\n已有样本核验完成，当前任务为T1–T4。样本与失败结果保持锁定，不为消除正常失败补跑。\n\n"+
          "继续保留元宝T1输入形态、豆包T3后两轮阶段过程、部分独立计时、模型身份、默认能力和单人评分等证据边界。\n\n"+
          "下一步：按[当前执行计划](H1-H8评分与排名执行计划.md)复核结论与证据引用，整理四任务交付。\n")
    write(OUT/"REPORT.md","# 四任务核验总览\n\n当前共20个组合，60个有效样本；交付50通过、10失败。另有3个路径诊断和1个输入兼容性观察，分别统计。\n\n"+
          delivery+"\n"+htable+"\n"+detail+"\n[最终报告](../../FINAL-REPORT.md) · [逐轮记录](SAMPLES.md) · [机器台账](register.json)\n")
    write(OUT/"NEXT-STEPS.md","# 四任务收尾清单\n\n1. 复核任务编号、题名、各产品结果与证据引用。\n2. 保留所有正常失败、诊断与既有评分边界。\n3. 整理最终交付和版本记录；如需新增受控实验，另行预先设计。\n")
    template = original("RUNS-current.html")
    template = re.sub(r'(<script id="merged-data" type="application/json">).*?(</script>)',
             lambda m:m[1]+json.dumps(data,ensure_ascii=False).replace("<",r"\u003c")+m[2],template,flags=re.S)
    template = template.replace("2026-12-26","2026-12-29").replace("<strong>30</strong>","<strong>20</strong>")
    template = template.replace("<strong>3 + 8</strong><span>路径诊断 + 历史扩展候选</span>",
                                "<strong>3 + 1</strong><span>路径诊断 + 输入兼容性观察</span>")
    template = template.replace("当前样本、路径诊断、历史试跑和未提交事件各有标记。","四个共同任务，交付、路径诊断和输入兼容性分别统计。")
    template = template.replace("逐轮登记与历史尝试","逐轮交付与诊断记录")
    template = template.replace("包含历史和未提交事件，不等于有效 Run 数。","诊断和输入兼容性不计入有效 Run 数。")
    template = template.replace("T2/T5 新扩展批次尚未启动。","")
    template = template.replace("豆包 T4 后两轮","豆包 T3 后两轮")
    template = re.sub(r'旧 <a href="RUNS.html">RUNS.html</a> 保持历史快照。',"",template)
    for old,new in replacements.items():
        template = template.replace(old,new)
    template = template.replace("preflight/merged-20261226/overview.csv",rel(OUT/"overview.csv"))
    template = template.replace("preflight/merged-20261226/all-records.csv",rel(OUT/"all-records.csv"))
    write(ROOT/"RUNS-current.html",template)
    wrapper = '"""Regenerate the current four-task publication."""\nfrom build_current_evaluation import main\n\nif __name__ == "__main__":\n    main()\n'
    for name in ("merge_evaluation_records.py","write_final_evaluation_report.py"):
        write(ROOT/name,wrapper)
    extra_files = finalize_publication(ROOT, OUT, data)
    extra_files += apply_product_ranking(ROOT, OUT, data)
    extra_files += apply_next_submission(ROOT, OUT, data)
    template = (ROOT/"RUNS-current.html").read_text(encoding="utf-8-sig")
    generated_docs = [ROOT/p for p in ACTIVE if p.endswith(".md")] + [ROOT/"TASKS.md"] + [p for p in extra_files if p.suffix==".md"]
    generated_docs += list((ROOT/"tasks").rglob("*.md")) + list(OUT.rglob("*.md"))
    checked_links = 0
    alignment_docs = {rel(OUT / "TASK-ALIGNMENT.md"), rel(OUT / "RUNID-ALIGNMENT.md")}
    for p in generated_docs:
        text = p.read_text(encoding="utf-8-sig")
        if rel(p) not in alignment_docs:
            assert not re.search(r"\bT[56]\b|错误回传与测试修复|权限边界与工具节制|T2/T5|84 个|140 个|30 个产品",re.sub(r"\]\([^)]*\)", "]", text)), rel(p)
        for target in re.findall(r"\]\(([^)]+)\)",text):
            if re.match(r"https?://|#",target):
                continue
            path = unquote(target.split("#",1)[0].split("?",1)[0])
            assert (p.parent/path).exists() or (p.parent/path).resolve() in {OUT/"validation.json",OUT/"manifest.json"}, (rel(p),target)
            checked_links += 1
    for name in ("build_current_evaluation.py","merge_evaluation_records.py","write_final_evaluation_report.py","delivery_package.py","product_ranking.py","next_submission.py"):
        ast.parse((ROOT/name).read_text(encoding="utf-8-sig"),filename=name)
    assert verify_sources(frozen_entries)==verified
    for source_task,current_task in MAP.items():
        assert (ROOT/"cases"/source_task/"input.zip").read_bytes()==(ROOT/"tasks"/current_task/"input.zip").read_bytes()
    embedded = json.loads(re.search(r'<script id="merged-data" type="application/json">(.*?)</script>',template,re.S)[1])
    assert embedded==data
    semantic_checks = validate_current_publication(ROOT,source,data,load(OUT/"provenance.json"),load(OUT/"summary.json"),old_summary,MAP)
    dump(OUT/"validation.json",{"status":"passed","date":"2026-12-29","checks":{
         "task_ids":tasks,"task_names":NAMES,"product_task_cells":20,"valid_samples":60,"passed":50,"failed":10,
         "path_diagnostics":3,"input_compatibility_observations":1,"registered_records":64,
         "cells_meeting_minimum":19,"source_manifest_entries_verified":verified,
         "source_record_result_and_cohort_preserved":True,"input_zip_byte_identity":True,
         "locked_H_values_preserved":True,"ranking_preserved":True,
         "markdown_links_checked":checked_links,"dashboard_payload_matches_register":True,"python_ast":"passed",**semantic_checks},
         "scope":"Publication and user-confirmed five-product delivery aggregation only; no product execution, source evidence editing or H rescoring."})
    generated = [ROOT/p for p in ACTIVE]+[ROOT/"TASKS.md",ROOT/"build_current_evaluation.py"]+extra_files
    generated += [p for p in (ROOT/"tasks").rglob("*") if p.is_file()]
    generated += [p for p in OUT.rglob("*") if p.is_file() and p.name!="manifest.json"]
    dump(OUT/"manifest.json",{"schema":"four-task-publication-manifest-v1",
         "generated":[entry(p) for p in sorted(set(generated))],
         "sources":[entry(ROOT/"preflight/merged-20261226/register.json"),
                    entry(ROOT/"preflight/final-report-20261226/summary.json"),entry(rank_src)],
         "historical_resolution":"For paths superseded by the publication, verify original bytes in preflight/renumber-20261229/history before the live path.",
         "new_product_runs":0,"rescoring":False})
    assemble_delivery(ROOT, OUT)
    print(json.dumps({"status":"passed","task_ids":tasks,"cells":20,"valid_samples":60,
                     "delivery_passed":50,"delivery_failed":10,"source_entries_verified":verified,
                     "markdown_links_checked":checked_links,"output":rel(OUT)},ensure_ascii=False))

if __name__ == "__main__":
    main()




