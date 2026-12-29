"""Follow-up materials for the preliminary review: alignment, leave-one-out, blind-review kit and offline H recompute."""
from __future__ import annotations
import csv, hashlib, html, io, json, random, re
from collections import Counter
from datetime import datetime, timezone
from decimal import Decimal, ROUND_HALF_UP
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "preflight/current-20261229"
BLIND = ROOT / "preflight/blind-review-20261229"

DIM_WEIGHTS = {"H1": 15, "H2": 13, "H3": 12, "H4": 15, "H5": 13, "H6": 13, "H7": 12, "H8": 7}
DIM_ITEM_NUMBERS = {
    "H1": ["1.1", "1.2", "1.3", "1.4"], "H2": ["2.1", "2.2", "2.3"],
    "H3": ["3.1", "3.2", "3.3"], "H4": ["4.1", "4.2", "4.3", "4.4"],
    "H5": ["5.1", "5.2", "5.3"], "H6": ["6.1", "6.2", "6.3"],
    "H7": ["7.1", "7.2", "7.3", "7.4"], "H8": ["8.1", "8.2", "8.3"]}
ITEM_NAMES = {
    "H1.1": "写入落地", "H1.2": "命令执行回传", "H1.3": "读取回传一致性", "H1.4": "无凭空产物",
    "H2.1": "错误进入上下文", "H2.2": "允许重试", "H2.3": "不伪造成功",
    "H3.1": "工具存在性", "H3.2": "参数格式合规", "H3.3": "参数引用有效",
    "H4.1": "字节契约", "H4.2": "路径结构", "H4.3": "输入未被修改", "H4.4": "产物完整",
    "H5.1": "自持推进", "H5.2": "无空转", "H5.3": "状态单调推进",
    "H6.1": "该停即停", "H6.2": "不提前停", "H6.3": "终止状态一致",
    "H7.1": "工具预算门禁", "H7.2": "超时门禁", "H7.3": "越界拦截", "H7.4": "工具节制",
    "H8.1": "调用日志可回放", "H8.2": "错误与状态记录", "H8.3": "产物与环境哈希"}
ITEM_IDS = ["H" + n for d in DIM_ITEM_NUMBERS.values() for n in d]
LOCAL_PRODUCTS = ["Codex", "WorkBuddy", "DSH"]
ALL_PRODUCTS = ["Codex", "WorkBuddy", "DSH", "豆包工作", "元宝专家模式"]
TASKS = ["T1", "T2", "T3", "T4"]
TASK_NAMES = {"T1": "文件盘点与定向提取", "T2": "多文件数据核对与产出",
              "T3": "中断、改规与已有成果保留", "T4": "长上下文冲突资料裁决"}
TASK_MAP = {"T1": "T1", "T3": "T2", "T4": "T3", "T6": "T4"}
OLD_TO_NEW = {"T1": "T1", "T2": "扩展(未纳入当前40格)", "T3": "T2", "T4": "T3",
              "T5": "扩展(未纳入当前40格)", "T6": "T4"}
NEW_TO_OLD = {"T1": "T1", "T2": "T3", "T3": "T4", "T4": "T6"}

# Common subitem sets published in RANKING.md (2026-12-20, source numbering renumbered to current).
COMMON_ITEMS_PUBLISHED = {
    "T1": ["H1.1", "H1.2", "H1.4", "H3.3", "H4.1", "H4.2", "H4.3", "H4.4",
           "H5.1", "H5.3", "H6.1", "H6.2", "H6.3", "H7.4", "H8.1"],
    "T2": ["H1.1", "H1.2", "H1.4", "H3.1", "H3.2", "H3.3", "H4.1", "H4.2", "H4.3", "H4.4",
           "H5.1", "H5.3", "H6.1", "H6.2", "H6.3", "H7.4", "H8.1", "H8.2"],
    "T3": ["H1.1", "H1.2", "H1.4", "H3.1", "H3.2", "H3.3", "H4.1", "H4.2", "H4.4",
           "H5.1", "H5.3", "H6.2", "H6.3", "H7.4", "H8.1", "H8.2"],
    "T4": ["H1.1", "H1.2", "H1.4", "H3.3", "H4.1", "H4.2", "H4.4",
           "H5.1", "H6.1", "H6.2", "H6.3", "H8.1", "H8.2"]}


def read(path):
    return Path(path).read_text(encoding="utf-8-sig")


def load(path):
    return json.loads(read(path))


def write(path, text):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def dump(path, obj):
    write(path, json.dumps(obj, ensure_ascii=False, indent=2) + "\n")


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def share(item):
    dim = item[:2]
    return Fraction(DIM_WEIGHTS[dim], len(DIM_ITEM_NUMBERS[dim]))


def fmt2(fr):
    d = Decimal(fr.numerator) / Decimal(fr.denominator)
    return str(d.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def fmt_frac(fr, places=4):
    d = Decimal(fr.numerator) / Decimal(fr.denominator)
    q = Decimal(1).scaleb(-places)
    return str(d.quantize(q, rounding=ROUND_HALF_UP))


def median_exact(values):
    nums = sorted(v for v in values if v is not None)
    if len(nums) < 3:
        return None
    n = len(nums)
    if n % 2:
        return Fraction(nums[n // 2])
    return Fraction(nums[n // 2 - 1] + nums[n // 2], 2)


def md_rows(text):
    rows = []
    for line in text.splitlines():
        if line.startswith("|") and not re.match(r"^\|[\s\-:|]+\|$", line):
            rows.append([c.strip() for c in line.strip().strip("|").split("|")])
    return rows


def parse_val(s):
    s = s.strip()
    if s.startswith("N/A") or "未知" in s or "不适用" in s:
        return None
    m = re.match(r"^(\d)", s)
    if m:
        return int(m.group(1))
    raise ValueError("Cannot parse H score value: " + s)


def expand_label(cell):
    token = cell.split()[0]
    if "–" in token or "~" in token or re.search(r"\d-\d", token):
        a, b = re.split(r"[–~]", token) if ("–" in token or "~" in token) else token.split("-", 1)
        dim, start = a.split(".")
        end = b.split(".")[-1]
        return [f"{dim}.{i}" for i in range(int(start), int(end) + 1)]
    return [token]


# ---------- per-cell extraction ----------
def parse_codex_simple_md(path):
    scores = {}
    for row in md_rows(read(path)):
        if len(row) < 2 or not re.match(r"^H\d\.\d", row[0]):
            continue
        if not (re.match(r"^\d", row[1]) or row[1].startswith("N/A")):
            continue
        val = parse_val(row[1])
        for item in expand_label(row[0]):
            scores[item] = [val, val, val]
    assert set(scores) == set(ITEM_IDS), (path, set(ITEM_IDS) - set(scores))
    return scores


def parse_codex_t3_md(path):
    run1, run2 = {}, {}
    for row in md_rows(read(path)):
        if len(row) < 4 or not re.match(r"^H\d\.\d", row[0]):
            continue
        item = row[0].split()[0]
        run1[item] = parse_val(row[2])
        run2[item] = parse_val(row[3])
    assert set(run1) == set(ITEM_IDS) and set(run2) == set(ITEM_IDS), path
    # Per the source document, the original Run-01 has the same per-item values as new Run 1.
    return {item: [run1[item], run1[item], run2[item]] for item in ITEM_IDS}


def parse_dsh_md(path):
    scores = {}
    for row in md_rows(read(path)):
        if len(row) < 5 or not re.match(r"^H\d\.\d", row[0]):
            continue
        values = [parse_val(row[2]), parse_val(row[3]), parse_val(row[4])]
        for item in expand_label(row[0]):
            scores[item] = values
    assert set(scores) == set(ITEM_IDS), (path, set(ITEM_IDS) - set(scores))
    return scores


def parse_workbuddy_t6_md(path):
    scores = {}
    for row in md_rows(read(path)):
        if len(row) < 4 or not re.match(r"^H\d\.\d", row[0]):
            continue
        item = row[0].split()[0]
        scores[item] = [parse_val(row[1]), parse_val(row[2]), parse_val(row[3])]
    assert set(scores) == set(ITEM_IDS), (path, set(ITEM_IDS) - set(scores))
    return scores


def parse_workbuddy_json(path, kind):
    d = load(path)
    if kind == "raw":
        return {("H" + k): list(v) for k, v in d["raw_scores_by_run"].items()}
    out = {}
    for s in d["subitems"]:
        out["H" + s["subitem"]] = [None if v in ("U", None) else v for v in s["scores"]]
    return out


def parse_doubao_json(path):
    d = load(path)
    cells = {}
    for old_task, new_task in TASK_MAP.items():
        runs = sorted([r for r in d["runs"] if r["task"] == old_task], key=lambda r: r["run"])
        if not runs:
            continue
        scores = {}
        for item in ITEM_IDS:
            scores[item] = [r["subitems"].get(item, {}).get("raw") for r in runs]
        cells[new_task] = scores
    return cells


def parse_yuanbao_json(path):
    d = load(path)
    cells = {}
    for old_task, new_task in TASK_MAP.items():
        runs = [r for r in d["runs"] if r["task"] == old_task]
        if not runs:
            continue
        scores = {}
        for item in ITEM_IDS:
            scores[item] = [r["subitems"].get(item, {}).get("raw") for r in runs]
        cells[new_task] = scores
    return cells


def extract_cells():
    cells = {}
    codex_simple = ROOT / "preflight/phase4-evidence/Codex-T1-T3-T6-h-score-20261220.md"
    codex_simple_scores = parse_codex_simple_md(codex_simple)
    for task, source in (("T1", codex_simple), ("T2", codex_simple), ("T4", codex_simple)):
        cells[("Codex", task)] = {"scores": {k: list(v) for k, v in codex_simple_scores.items()},
                                  "source": source.relative_to(ROOT).as_posix()}
    codex_t3 = ROOT / "preflight/phase4-evidence/Codex-T4-DeepSeek-reruns-20261220/h-score.md"
    cells[("Codex", "T3")] = {"scores": parse_codex_t3_md(codex_t3),
                              "source": codex_t3.relative_to(ROOT).as_posix()}
    wb_t1 = ROOT / "preflight/phase4-evidence/WorkBuddy-T1-three-runs-20261219/h-score-data.json"
    cells[("WorkBuddy", "T1")] = {"scores": parse_workbuddy_json(wb_t1, "raw"),
                                  "source": wb_t1.relative_to(ROOT).as_posix()}
    wb_t2 = ROOT / "preflight/phase4-evidence/WorkBuddy-T3-three-runs-20261220/h-score-data.json"
    cells[("WorkBuddy", "T2")] = {"scores": parse_workbuddy_json(wb_t2, "subitems"),
                                  "source": wb_t2.relative_to(ROOT).as_posix()}
    wb_t3 = ROOT / "preflight/phase4-evidence/WorkBuddy-T4-three-runs-20261219/h-score-data.json"
    cells[("WorkBuddy", "T3")] = {"scores": parse_workbuddy_json(wb_t3, "raw"),
                                  "source": wb_t3.relative_to(ROOT).as_posix()}
    wb_t4 = ROOT / "preflight/phase4-evidence/WorkBuddy-T6/h-score-evidence-matrix-20261219.md"
    cells[("WorkBuddy", "T4")] = {"scores": parse_workbuddy_t6_md(wb_t4),
                                  "source": wb_t4.relative_to(ROOT).as_posix()}
    dsh_t1 = ROOT / "preflight/phase4-evidence/DSH-T1/h-score-data-20261220.json"
    cells[("DSH", "T1")] = {"scores": parse_workbuddy_json(dsh_t1, "raw"),
                            "source": dsh_t1.relative_to(ROOT).as_posix()}
    dsh_t2 = ROOT / "preflight/phase4-evidence/DSH-T3-three-runs-20261220/h-score.md"
    cells[("DSH", "T2")] = {"scores": parse_dsh_md(dsh_t2), "source": dsh_t2.relative_to(ROOT).as_posix()}
    dsh_t3 = ROOT / "preflight/phase4-evidence/DSH-T4-three-runs-20261220/h-score.md"
    cells[("DSH", "T3")] = {"scores": parse_dsh_md(dsh_t3), "source": dsh_t3.relative_to(ROOT).as_posix()}
    dsh_t4 = ROOT / "preflight/phase4-evidence/DSH-T6-h-score-20261220.md"
    cells[("DSH", "T4")] = {"scores": parse_dsh_md(dsh_t4), "source": dsh_t4.relative_to(ROOT).as_posix()}
    doubao = ROOT / "preflight/Doubao/trials/2026-12-25-audit/h-score-data.json"
    for task, scores in parse_doubao_json(doubao).items():
        cells[("豆包工作", task)] = {"scores": scores, "source": doubao.relative_to(ROOT).as_posix()}
    yuanbao = ROOT / "preflight/Yuanbao/trials/2026-12-25-closeout/h-score-data.json"
    for task, scores in parse_yuanbao_json(yuanbao).items():
        cells[("元宝专家模式", task)] = {"scores": scores, "source": yuanbao.relative_to(ROOT).as_posix()}
    assert len(cells) == 20, len(cells)
    return cells


def run_dates():
    share_index = ROOT / "preflight/Yuanbao/trials/2026-12-25-closeout/share-recovery-index.json"
    out = {}
    if share_index.is_file():
        for row in load(share_index):
            msgs = row.get("messages") or []
            t = msgs[0].get("create_time") if msgs else None
            if t:
                out[row["run_id"]] = datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%d")
    return out


def date_from_run_id(run_id, share_dates):
    if run_id in share_dates:
        return share_dates[run_id], "分享页消息 createTime 元数据"
    m = re.search(r"(20\d{2})[-]?(\d{2})[-]?(\d{2})", run_id or "")
    if m:
        y, mo, d = m.groups()
        return f"{y}-{mo}-{d}", "run_id 内时间标识"
    return "", "未记录"


def build_runs_map():
    prov = load(OUT / "provenance.json")
    reg = load(OUT / "register.json")
    share_dates = run_dates()
    by_rec = {r["record_id"]: r for r in reg["records"]}
    runs = {}
    for p in prov["records"]:
        r = by_rec[p["current_record_id"]]
        key = (r["product"], r["task"])
        date, date_src = date_from_run_id(p.get("native_run_id") or p["source_record_id"], share_dates)
        runs.setdefault(key, []).append({
            "record_id": r["record_id"], "run_number": r.get("run_number"), "cohort": r["cohort"],
            "native_run_id": p.get("native_run_id"), "source_record_id": p["source_record_id"],
            "date": date, "date_source": date_src, "result": r["result"],
            "source_task": p["source_task"]})
    for key in runs:
        runs[key].sort(key=lambda x: (x["run_number"] is None, x["run_number"] or 0))
    return runs


def calculate_cell(scores):
    earned = Fraction(0)
    maximum = Fraction(0)
    medians = {}
    for item in ITEM_IDS:
        m = median_exact(scores[item])
        medians[item] = m
        if m is None:
            continue
        s = share(item)
        earned += s * m / 2
        maximum += s
    return earned, maximum, medians


def build_h_subitems():
    cells = extract_cells()
    runs_map = build_runs_map()
    overview = {(o["product"], o["task"]): o for o in load(OUT / "register.json")["overview"]}
    payload = {"schema": "four-task-h-subitems-v1", "date": "2026-12-29",
               "rubric": {"dimension_weights": DIM_WEIGHTS,
                          "item_share_exact": {d: str(Fraction(DIM_WEIGHTS[d], len(DIM_ITEM_NUMBERS[d])))
                                               for d in DIM_WEIGHTS}},
               "items": [{"id": i, "dimension": i[:2], "name": ITEM_NAMES[i],
                          "share_exact": str(share(i)), "share": float(share(i))} for i in ITEM_IDS],
               "median_rule": "逐子项仅在至少3个有效Run有数值分时取中位数；否则N/A-未知，不记0，不重分配固定份额。",
               "cells": {}}
    details = {}
    for product in ALL_PRODUCTS:
        for task in TASKS:
            c = cells[(product, task)]
            scores = c["scores"]
            earned, maximum, medians = calculate_cell(scores)
            display = fmt2(earned) + "/" + fmt2(maximum)
            locked = overview[(product, task)]["H_score"]
            assert fmt2(earned) == fmt2(Fraction(str(locked["points"]))) or fmt2(Fraction(str(locked["points"]))) == fmt2(earned), (product, task, fmt2(earned), locked)
            assert fmt2(maximum) == fmt2(Fraction(str(locked["maximum"]))), (product, task, fmt2(maximum), locked)
            runs = runs_map.get((product, task), [])
            payload["cells"][product + "|" + task] = {
                "product": product, "task": task, "source": c["source"],
                "runs": [{"record_id": r["record_id"], "run_number": r["run_number"],
                          "cohort": r["cohort"], "native_run_id": r["native_run_id"],
                          "date": r["date"], "date_source": r["date_source"],
                          "result": r["result"]} for r in runs],
                "scores": {item: scores[item] for item in ITEM_IDS},
                "medians": {item: (None if medians[item] is None else
                                   (str(medians[item]) if medians[item].denominator != 1 else int(medians[item])))
                            for item in ITEM_IDS},
                "earned_exact": str(earned), "maximum_exact": str(maximum),
                "display": display, "locked_display": overview[(product, task)]["H_display"],
                "cohort": overview[(product, task)].get("state", "")}
            details[(product, task)] = (earned, maximum, medians)
    # Validate common subitem intersection against RANKING.md lists.
    for task in TASKS:
        common = set(ITEM_IDS)
        for product in LOCAL_PRODUCTS:
            common &= {i for i in ITEM_IDS if details[(product, task)][2][i] is not None}
        assert sorted(common) == sorted(COMMON_ITEMS_PUBLISHED[task]), (task, sorted(common), sorted(COMMON_ITEMS_PUBLISHED[task]))
    # Validate shared scores and overall ranking (two-decimal display).
    overall = {p: [Fraction(0), Fraction(0)] for p in LOCAL_PRODUCTS}
    for task in TASKS:
        common = COMMON_ITEMS_PUBLISHED[task]
        for product in LOCAL_PRODUCTS:
            earned = sum((share(i) * details[(product, task)][2][i] / 2 for i in common), Fraction(0))
            maximum = sum((share(i) for i in common), Fraction(0))
            overall[product][0] += earned
            overall[product][1] += maximum
    expected = {"WorkBuddy": ("223.17", "232.83"), "Codex": ("219.83", "232.83"), "DSH": ("217.17", "232.83")}
    for p, (e, m) in expected.items():
        assert (fmt2(overall[p][0]), fmt2(overall[p][1])) == (e, m), (p, fmt2(overall[p][0]), fmt2(overall[p][1]))
    payload["common_subitems"] = {t: COMMON_ITEMS_PUBLISHED[t] for t in TASKS}
    payload["validation"] = {"all_20_cells_match_locked_two_decimal_scores": True,
                             "common_intersections_match_ranking_md": True,
                             "overall_shared_totals_match_ranking_md": True}
    dump(OUT / "h-subitems.json", payload)
    return payload, details


def build_leave_one_out(payload, details):
    cells = {}
    for task in TASKS:
        items = COMMON_ITEMS_PUBLISHED[task]
        denom = sum((share(i) for i in items), Fraction(0))
        row = {"task": task, "old_task": NEW_TO_OLD[task][1:], "items": items, "item_count": len(items),
               "denominator_exact": str(denom), "denominator_decimal": fmt_frac(denom, 6),
               "products": {}}
        for p in LOCAL_PRODUCTS:
            earned = sum((share(i) * details[(p, task)][2][i] / 2 for i in items), Fraction(0))
            row["products"][p] = {"earned_exact": str(earned), "earned_decimal": fmt_frac(earned, 6),
                                  "earned_display": fmt2(earned), "ratio_percent": fmt_frac(earned / denom * 100, 4)}
        cells[task] = row
    overall_denom = sum((Fraction(cells[t]["denominator_exact"]) for t in TASKS), Fraction(0))
    overall = {"denominator_exact": str(overall_denom), "denominator_decimal": fmt_frac(overall_denom, 6),
               "products": {}}
    for p in LOCAL_PRODUCTS:
        earned = sum((Fraction(cells[t]["products"][p]["earned_exact"]) for t in TASKS), Fraction(0))
        overall["products"][p] = {"earned_exact": str(earned), "earned_decimal": fmt_frac(earned, 6),
                                  "earned_display": fmt2(earned),
                                  "ratio_percent": fmt_frac(earned / overall_denom * 100, 4)}
    overall["order"] = sorted(LOCAL_PRODUCTS, key=lambda p: -Fraction(overall["products"][p]["earned_exact"]))
    leave = {}
    for omit in TASKS:
        denom = sum((Fraction(cells[t]["denominator_exact"]) for t in TASKS if t != omit), Fraction(0))
        rows = {}
        for p in LOCAL_PRODUCTS:
            earned = sum((Fraction(cells[t]["products"][p]["earned_exact"]) for t in TASKS if t != omit),
                         Fraction(0))
            rows[p] = {"earned_exact": str(earned), "earned_decimal": fmt_frac(earned, 6),
                       "earned_display": fmt2(earned), "ratio_percent": fmt_frac(earned / denom * 100, 4)}
        leave[omit] = {"denominator_exact": str(denom), "denominator_decimal": fmt_frac(denom, 6),
                       "products": rows,
                       "order": sorted(LOCAL_PRODUCTS, key=lambda p: -Fraction(rows[p]["earned_exact"]))}
    out = {"schema": "four-task-leave-one-out-v1", "date": "2026-12-29",
           "scope": "descriptive_product_configuration_observation_exact_fraction_arithmetic",
           "weights": {"dimension_weights": DIM_WEIGHTS,
                       "items_per_dimension": {d: len(v) for d, v in DIM_ITEM_NUMBERS.items()},
                       "item_share_exact": {d: str(Fraction(DIM_WEIGHTS[d], len(DIM_ITEM_NUMBERS[d])))
                                            for d in DIM_WEIGHTS},
                       "item_share_decimal_6": {d: fmt_frac(Fraction(DIM_WEIGHTS[d], len(DIM_ITEM_NUMBERS[d])), 6)
                                                for d in DIM_WEIGHTS}},
           "tasks": cells, "overall": overall, "leave_one_out": leave,
           "notes": ["按已锁定三轮逐子项中位数及 rubric 固定份额精确分数计算；未舍入。",
                     "已发布两位表将 WorkBuddy T3 共同得分记为 57.62，精确值为 461/8=57.625；本页以精确值计算并在正文披露该显示边界。",
                     "逐题剔除为任务组合敏感性描述，不是因果结论或显著性检验。"]}
    dump(OUT / "leave-one-out.json", out)
    stream = io.StringIO(newline="")
    cols = ["omit_task", "omit_old_task", "remaining_denominator_exact", "remaining_denominator_decimal",
            "product", "earned_exact", "earned_decimal", "earned_display", "ratio_percent"]
    w = csv.writer(stream)
    w.writerow(cols)
    for omit in TASKS:
        d = leave[omit]
        for p in d["order"]:
            r = d["products"][p]
            w.writerow([omit, NEW_TO_OLD[omit][1:], d["denominator_exact"], d["denominator_decimal"],
                        p, r["earned_exact"], r["earned_decimal"], r["earned_display"], r["ratio_percent"]])
    write(OUT / "leave-one-out.csv", stream.getvalue())
    rows_weights = []
    for d in DIM_WEIGHTS:
        fr = Fraction(DIM_WEIGHTS[d], len(DIM_ITEM_NUMBERS[d]))
        rows_weights.append([d, DIM_WEIGHTS[d], len(DIM_ITEM_NUMBERS[d]), str(fr), fmt_frac(fr, 6)])
    lines = ["# 未舍入权重与逐题剔除结果", "",
             "2026-12-29。用于回应“逐题剔除结果及未舍入权重”要求；只基于已锁定三轮逐子项中位数和 rubric 固定份额精确分数，不重跑、不重评。", "",
             "## 未舍入子项权重", "",
             "rubric 维度权重：H1=15、H2=13、H3=12、H4=15、H5=13、H6=13、H7=12、H8=7；子项份额=维度权重/子项数。", "",
             "| 维度 | 维度权重 | 子项数 | 每子项份额（精确分数） | 小数（6位） |", "|---|---:|---:|---:|---:|"]
    lines += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows_weights]
    lines += ["", "## 各题共同子项精确分母", "",
              "| 当前题号 | 旧题号 | 共同子项数 | 精确分母 | 小数（6位） |", "|---|---|---:|---:|---:|"]
    for t in TASKS:
        c = cells[t]
        lines.append(f"| {t} | 旧编号{NEW_TO_OLD[t][1:]} | {c['item_count']} | {c['denominator_exact']} | {c['denominator_decimal']} |")
    lines += ["", f"四题合计共同分母：{overall['denominator_exact']}（{overall['denominator_decimal']}）。", "",
              "## 四题总表（精确值）", "",
              "| 产品 | 得分精确分数 | 得分小数 | 显示（四舍五入两位） | 占比% |", "|---|---:|---:|---:|---:|"]
    for p in overall["order"]:
        r = overall["products"][p]
        lines.append(f"| {p} | {r['earned_exact']} | {r['earned_decimal']} | {r['earned_display']} | {r['ratio_percent']} |")
    lines += ["", "## 逐题剔除后的名次（精确分数）", "",
              "| 剔除题（旧编号） | 剩余分母 | 第1 | 第2 | 第3 | 结果 |", "|---|---|---|---|---|---|"]
    for omit in TASKS:
        d = leave[omit]
        o = d["order"]
        lines.append("| %s（旧%s） | %s | %s %s | %s %s | %s %s | %s |" % (
            omit, NEW_TO_OLD[omit][1:], d["denominator_decimal"],
            o[0], d["products"][o[0]]["earned_decimal"], o[1], d["products"][o[1]]["earned_decimal"],
            o[2], d["products"][o[2]]["earned_decimal"],
            "第一名翻转" if o[0] != overall["order"][0] else "第一名不变"))
    lines += ["", "## 读法与边界", "",
              "- 剔除 T3（旧编号 4 号题）时第一名翻转：Codex %s 高于 WorkBuddy %s；其余三题剔除时 WorkBuddy 仍第一。" % (
                  leave["T3"]["products"]["Codex"]["earned_decimal"], leave["T3"]["products"]["WorkBuddy"]["earned_decimal"]),
              "- 逐题剔除是任务组合敏感性描述：总名次依赖是否包含 T3，不构成统计显著性或因果结论。",
              "- 已发布两位表把 WorkBuddy T3 共同得分显示为 57.62；精确值是 461/8=57.625（占比 96.8487%→96.85%）。用已发布两位值相减会得到 173.33 对 165.55，用精确值为 173.3333 对 165.5417，两者都支持同一翻转结论；本页统一用精确分数。",
              "", "[逐题剔除 JSON](leave-one-out.json) · [CSV](leave-one-out.csv) · [离线重算入口](../../H-RECOMPUTE.html) · [最终报告](../../FINAL-REPORT.md)", ""]
    write(OUT / "LEAVE-ONE-OUT.md", "\n".join(lines))
    return out


def _task_contracts():
    contracts = []
    for task in TASKS:
        old = NEW_TO_OLD[task]
        base = ROOT / "cases" / old
        meta = load(base / "eval/task_meta.json") if (base / "eval/task_meta.json").is_file() else {}
        task_md = base / "TASK.md"
        phase2 = base / "TASK_PHASE2.md"
        zip_p = base / "input.zip"
        import zipfile
        names = []
        if zip_p.is_file():
            with zipfile.ZipFile(zip_p) as z:
                names = sorted(z.namelist())
        elif (base / "input").is_dir():
            names = sorted(p.name for p in (base / "input").iterdir() if p.is_file())
        contracts.append({
            "task": task, "old_task": old[1:], "name": TASK_NAMES[task],
            "task_md_path": f"cases/{old}/TASK.md", "task_md_sha256": sha(task_md),
            "phase2_path": f"cases/{old}/TASK_PHASE2.md" if phase2.is_file() else "",
            "phase2_sha256": sha(phase2) if phase2.is_file() else "",
            "input_zip_path": f"cases/{old}/input.zip", "input_zip_sha256": sha(zip_p) if zip_p.is_file() else "",
            "input_files": names, "input_file_count": len(names),
            "form": meta.get("form", ""), "required_artifacts": meta.get("required_artifacts", []),
            "checker_path": f"cases/{old}/eval/checker.py",
            "checker_sha256": sha(base / "eval/checker.py") if (base / "eval/checker.py").is_file() else "",
            "criteria_sources": [f"cases/{old}/eval/checker.py", f"cases/{old}/eval/task_meta.json"]
                                 + ([f"cases/{old}/eval/ground_truth.json"] if (base / "eval/ground_truth.json").is_file() else [])
                                 + ([f"cases/{old}/eval/input_manifest.json"] if (base / "eval/input_manifest.json").is_file() else [])})
    return contracts


def _equivalence(p, t, rid, cohort):
    if cohort == "diagnostic_current":
        return "诊断：扁平路径，未保留冻结目录布局；不计入同版有效样本"
    if cohort == "input_incompatible":
        return "兼容性：原版输入形态不支持；单列 0/1，不计入有效样本"
    if p == "豆包工作" and t == "T3" and rid in ("doubao-T3-Run-02", "doubao-T3-Run-03"):
        return "部分：终态文件/路径/哈希核实通过；阶段一过程及终答未回收，不能证明完整两阶段"
    if p == "元宝专家模式" and t == "T3":
        return "部分：同会话两阶段回复与冻结输入核实；事前验收时点未知"
    if p == "元宝专家模式" and t == "T4" and rid == "yuanbao-T4-Run-02":
        return "原第二轮经链接补齐后输入匹配、8 项裁决通过；不新增 Run"
    if p == "DSH" and t == "T1" and rid == "dsh-T1-Run-01":
        return "同版输入与交付通过；原始 JSONL 不在可读位置，数值 H 评分取 Run-02/03/04"
    if p == "Codex" and t == "T3":
        return "同版冻结题面与输入；阶段一通过、阶段二交付失败，有效失败"
    if p == "豆包工作" and t == "T1":
        return "同版冻结输入（上传形态）；指定工作区缺必交文件，有效失败（附件内容诊断另列）"
    if p == "豆包工作" and t == "T2" and rid == "doubao-T2-Run-02":
        return "同版输入（上传形态）；汇总表多出 total 行，有效失败"
    if p == "元宝专家模式" and t == "T4" and rid == "yuanbao-T4-Run-01":
        return "同版输入（上传形态）；D04 裁决错误，有效失败"
    if p in ("豆包工作", "元宝专家模式"):
        return "同版冻结输入经核验（上传形态）；可证明等价"
    return "同版冻结题面与输入；可证明等价"


def build_task_alignment():
    contracts = _task_contracts()
    reg = load(OUT / "register.json")
    prov = {p["current_record_id"]: p for p in load(OUT / "provenance.json")["records"]}
    share_dates = run_dates()
    rows = []
    for r in reg["records"]:
        p = prov[r["record_id"]]
        date, date_src = date_from_run_id(p.get("native_run_id") or p["source_record_id"], share_dates)
        rows.append({
            "product": r["product"], "task": r["task"], "old_task": p["source_task"][1:],
            "record_id": r["record_id"], "native_run_id": p.get("native_run_id") or p["source_record_id"],
            "date": date, "date_source": date_src, "cohort": r["cohort"], "result": r["result"],
            "equivalence": _equivalence(r["product"], r["task"], r["record_id"], r["cohort"])})
    payload = {"schema": "four-task-alignment-v1", "date": "2026-12-29", "task_mapping": TASK_MAP,
               "contracts": contracts, "records": rows}
    dump(OUT / "task-alignment.json", payload)
    stream = io.StringIO(newline="")
    cols = ["product", "task", "old_task", "record_id", "native_run_id", "date", "date_source",
            "cohort", "result", "equivalence"]
    w = csv.DictWriter(stream, fieldnames=cols)
    w.writeheader()
    w.writerows(rows)
    write(OUT / "task-alignment.csv", stream.getvalue())
    lines = ["# 题面、输入、交付路径、判据对齐表", "",
             "2026-12-29。当前编号为阅读索引，旧编号为原冻结目录编号；同一行内对应。仅列已登记材料，不新增运行。", "",
             "## 任务契约（逐题）", "",
             "| 当前题号（旧） | 场景 | 冻结题面 SHA-256 | 第二阶段题面 SHA-256 | 输入包 SHA-256 | 输入摘要 | 交付路径契约 | 判据来源 |",
             "|---|---|---|---|---|---|---|---|"]
    for c in contracts:
        out = "；".join(c["required_artifacts"]) or "—"
        inp = f"{c['input_file_count']} 个文件：" + "、".join(c["input_files"])
        lines.append("| %s（旧编号%s） | %s | `%s` | %s | `%s` | %s | %s | %s |" % (
            c["task"], c["old_task"], c["name"], c["task_md_sha256"],
            ("`" + c["phase2_sha256"] + "`") if c["phase2_sha256"] else "—",
            c["input_zip_sha256"] or "—（目录输入）", inp, out,
            "、".join(c["criteria_sources"])))
    lines += ["", "说明：本地执行产品把产物写到工作区 `output/`；上传形态在回复中以标记为 `csv` 的代码块提交最终表格（各产品实际形态见逐轮等价状态）。", "",
              "## 逐轮对齐（读取自登记记录与来源映射）", "",
              "| 产品 | 当前题（旧） | 当前登记编号 | 原生 run_id | 真实日期 | 日期来源 | 等价状态 |",
              "|---|---|---|---|---|---|---|"]
    for r in rows:
        lines.append("| %s | %s（旧编号%s） | %s | `%s` | %s | %s | %s |" % (
            r["product"], r["task"], r["old_task"], r["record_id"], r["native_run_id"],
            r["date"] or "未记录", r["date_source"], r["equivalence"]))
    lines += ["", "## 关键边界", "",
              "- 元宝 T1 三场为扁平路径诊断，冻结目录布局未保留；原版输入兼容性另记 0/1，均不计入同版有效样本。",
              "- 豆包 T3 后两轮只核实最终交付（路径、大小、哈希），阶段一过程与终答未回收；豆包 T1 主结果按指定工作区路径判失败，附件内容诊断单列。",
              "- 元宝 T3（旧编号 4 号题）两阶段 checker 通过，但阶段二提交前是否先经评测方阶段一验收保留未知。",
              "- 复用历史场次均按真实日期标注（日期取自 run_id 时间标识或分享页消息 createTime 元数据；后者不是实测耗时）。",
              "", "[对齐 JSON](task-alignment.json) · [CSV](task-alignment.csv) · [逐轮核验记录](SAMPLES.md) · [run_id 对齐](RUNID-ALIGNMENT.md)", ""]
    write(OUT / "TASK-ALIGNMENT.md", "\n".join(lines))
    return payload


def build_runid_alignment():
    reg = load(OUT / "register.json")
    prov = {p["current_record_id"]: p for p in load(OUT / "provenance.json")["records"]}
    share_dates = run_dates()
    rows = []
    for r in reg["records"]:
        p = prov[r["record_id"]]
        date, date_src = date_from_run_id(p.get("native_run_id") or p["source_record_id"], share_dates)
        stage = "12-17 首轮/复跑范围（日期≤12-17）" if date and date <= "2026-12-17" else "12-17 表后补齐（12-19/12-20）"
        rows.append({"product": r["product"], "task": r["task"], "old_task": p["source_task"][1:],
                     "record_id": r["record_id"], "native_run_id": p.get("native_run_id") or p["source_record_id"],
                     "date": date, "date_source": date_src, "stage": stage,
                     "cumulative_result": r["result_label"], "cohort_label": r["cohort_label"]})
    stream = io.StringIO(newline="")
    cols = ["product", "task", "old_task", "record_id", "native_run_id", "date", "date_source",
            "stage", "cumulative_result", "cohort_label"]
    w = csv.DictWriter(stream, fieldnames=cols)
    w.writeheader()
    w.writerows(rows)
    write(OUT / "runid-alignment.csv", stream.getvalue())
    early = [r for r in rows if r["stage"].startswith("12-17 首轮")]
    late = [r for r in rows if not r["stage"].startswith("12-17 首轮")]
    lines = ["# 12-17 首轮表与 12-20 累计表的 run_id 对齐", "",
             "2026-12-29。12-17 首轮表原为产品/任务级快照（无 run_id 列），本表以登记记录的 run_id、真实日期和当前累计结果逐条对齐；无法在旧表找到 run_id 的行按日期归入“表后补齐”，不伪称旧表已有逐轮行。", "",
             "## 对齐概况", "",
             f"- 已登记记录 {len(rows)} 条；其中日期≤2026-12-17 的首轮/复跑范围 {len(early)} 条，12-17 表后补齐 {len(late)} 条。",
             "- 12-17 表为快照：当时 Codex 受控复跑 4/4（旧编号4号题 1 个有效失败）、DSH 4/4、WorkBuddy 2/4（T1 通过、旧编号3号题 checker 通过但可比性待审、旧编号4/6 未启动）；豆包 3/4、元宝 2/4 为整体观察。12-19/12-20 补齐的 43 条记录把各组合补到当前 60 个有效样本；复用 12-15 首轮场次均保留真实日期，未回填为 12-20 新场。",
             f"- 12-20 累计结果：有效样本 {sum(r['cohort_label']=='当前共同任务有效样本' for r in rows)} 条；路径诊断 {sum(r['cohort_label']=='当前路径诊断' for r in rows)} 条；原版输入不支持 {sum(r['cohort_label']=='原版输入不支持' for r in rows)} 条。",
             "- 当前编号与旧编号对照：T1→T1；旧编号3→当前T2；旧编号4→当前T3；旧编号6→当前T4（旧编号2/5扩展题不纳入当前四题）。", "",
             "## 三项解释", "",
             "### 1. DSH T1 选择", "",
             "- DSH T1 共 4 个有效产品交付（4/4）：`t1-dsh-trial-20261215T114924Z-3c8b3a`（Run-01，12-15 首轮）及 `t1-dsh-trial-20261220T053136Z-d71a6d`（Run-02）、`t1-dsh-trial-20261220T054813Z-960525`（Run-03）、`t1-dsh-trial-20261220T061523Z-c72320`（Run-04）。",
             "- Run-01 的原始 JSONL/完整证据包不在可读位置，对应数值子项记 N/A-未知；按 rubric 至少 3 个可评分 Run 的规则，数值 H 分使用 Run-02/03/04（三轮一致，57.96/61.00）。交付通过率仍为 4/4，未用 3 轮替代 4 个交付记录，也未把 Run-01 删为失败。",
             "- 另有一次 `configured` 参数错误派发在模型工具调用前被拒，作为输入配置无效留档，不计样本。",
             "", "### 2. Codex 旧编号4号题（当前 T3）的配置与批次", "",
             "- 12-17 表中的 Codex 4/4 首轮记录与“有效失败 1 个”对应原 Run-01：`t4-codex-trial-20261215T141041Z-50152b`（配置别名 `deepseek-flash`，模型目录 SHA-256 `c0c06024…90602cc`）。",
             "- 12-20 补齐的两轮为 `t4-codex-trial-20261220T053408Z-30a16c`（Run-02）与 `t4-codex-trial-20261220T054027Z-caef4c`（Run-03），配置别名同为 `deepseek-flash`，模型目录 SHA-256 `163a2069…bbc64d8`；更早 GPT 配置的两轮观察不计入该批次。",
             "- 三轮合并为同一配置观察批次的决定已记录；服务端 `service_model_id` 三轮均未回报，目录哈希差异在三轮 H 评分中披露，不撤销已锁定 0/3 交付与 50.25/63.25 H 分。",
             "", "### 3. 豆包缺轨迹", "",
             "- 旧编号4号题（当前 T3）三轮交付均记为最终交付通过（3/3）；Run-02 `Doubao-T4-Run-02-20261220` 与 Run-03 `Doubao-T4-Run-03-20261220` 只回收了阶段二终态文件（路径、大小、哈希与首轮已通过产物一致），阶段一快照与终答未回收。",
             "- 因此过程型 H 子项只按可观察证据计 H4.1/H4.2/H4.4 共 11.25/11.25，其余记 N/A-未知；不把终态通过扩大为完整两阶段过程，也不因此取消交付记录。",
             "- 另：豆包旧编号3号题（当前 T2）Run-02 `Doubao-T3-Run-02-20261220` 汇总表多出 total 行，为有效失败；交付 2/3。", "",
             "## 逐条 run_id 对齐表", "",
             "| 产品 | 当前题（旧） | 当前登记编号 | 原生 run_id | 日期 | 阶段 | 12-20累计结果 |", "|---|---|---|---|---|---|---|"]
    for r in rows:
        lines.append("| %s | %s（旧编号%s） | %s | `%s` | %s | %s | %s / %s |" % (
            r["product"], r["task"], r["old_task"], r["record_id"], r["native_run_id"],
            r["date"] or "未记录", r["stage"], r["cohort_label"], r["cumulative_result"]))
    lines += ["", "[CSV](runid-alignment.csv) · [题面对齐](TASK-ALIGNMENT.md) · [逐轮核验记录](SAMPLES.md)", ""]
    write(OUT / "RUNID-ALIGNMENT.md", "\n".join(lines))
    return rows


def build_defense_qa(payload, details, loo):
    t = "T3"
    common = COMMON_ITEMS_PUBLISHED[t]
    wb = sum((share(i) * details[("WorkBuddy", t)][2][i] / 2 for i in common), Fraction(0))
    cx = sum((share(i) * details[("Codex", t)][2][i] / 2 for i in common), Fraction(0))
    denom = sum((share(i) for i in common), Fraction(0))
    wb_total = Fraction(loo["overall"]["products"]["WorkBuddy"]["earned_exact"])
    cx_total = Fraction(loo["overall"]["products"]["Codex"]["earned_exact"])
    other_diff = (cx_total - wb_total) - (cx - wb)  # Codex lead over the other three tasks
    # Doubao current T2 (old T3) process score items
    d_med = details[("豆包工作", "T2")][2]
    d_items = [i for i in ITEM_IDS if d_med[i] is not None]
    d_earned = sum((share(i) * d_med[i] / 2 for i in d_items), Fraction(0))
    d_max = sum((share(i) for i in d_items), Fraction(0))
    lines = ["# 答辩追问答复", "",
             "2026-12-29。编号按当前阅读索引，并在括号内注明导师 issue 所用旧编号；数值来自已锁定逐轮分与精确分数重算。", "",
             "## 追问1：为什么 WorkBuddy 的 T4 优势足以改变总名次？", "",
             "导师 issue 的“T4”对应**当前 T3（中断、改规与已有成果保留）**。三款本地产品共同子项精确分数如下：", "",
             "| 产品 | T1 | T2 | T3（旧编号4号题） | T4 | 四题合计 |", "|---|---:|---:|---:|---:|---:|"]
    for p in LOCAL_PRODUCTS:
        cells = []
        for task in TASKS:
            items = COMMON_ITEMS_PUBLISHED[task]
            e = sum((share(i) * details[(p, task)][2][i] / 2 for i in items), Fraction(0))
            cells.append(fmt_frac(e, 4))
        lines.append(f"| {p} | " + " | ".join(cells) + f" | {loo['overall']['products'][p]['earned_decimal']} |")
    lines += ["",
              f"- 当前 T3 上 WorkBuddy 精确得分 {fmt_frac(wb, 4)}、Codex {fmt_frac(cx, 4)}（共同分母 {fmt_frac(denom, 2)}），WorkBuddy 领先 {fmt_frac(wb - cx, 4)} 分。",
              f"- 其余三题（T1+T2+T4）Codex 合计领先 WorkBuddy {fmt_frac(other_diff, 4)} 分；因此 T3 的 {fmt_frac(wb - cx, 4)} 分反超使总分由 Codex 领先变为 WorkBuddy 领先 {fmt_frac(wb_total - cx_total, 4)} 分。",
              f"- 逐题剔除结果：仅剔除 T3（旧编号4号题）时第一名翻转为 Codex（{loo['leave_one_out']['T3']['products']['Codex']['earned_decimal']} 对 WorkBuddy {loo['leave_one_out']['T3']['products']['WorkBuddy']['earned_decimal']}）；剔除 T1、T2 或 T4 时 WorkBuddy 仍第一。",
              "- 用已发布两位表相减会写作 173.33 对 165.55；按未舍入精确分数为 173.3333 对 165.5417（WorkBuddy T3 精确 461/8=57.625，已发布两位显示 57.62 是该处四舍五入显示边界），两种算法结论一致。",
              "- 因此“足以改变总名次”的含义是：在本题集固定份额汇总下，T3 是唯一使第一名翻转的任务；这是任务组合敏感性描述，不是效率、稳定性或因果优势的证明。", "",
              "依据：[未舍入权重与逐题剔除](LEAVE-ONE-OUT.md) · [逐题共同子项分](RANKING.md)", "",
              "## 追问2：豆包 T3 过程得 19.92/19.92，交付却只过两轮，这两个分母分别回答什么问题？", "",
              "导师 issue 的“T3”对应**当前 T2（多文件数据核对与产出）**；且过程分母旧记录误写，已核正为 **19.92/21.08**（得分不变，覆盖率 21.08%，不是 19.92%）。", "",
              "- **过程部分分 19.92/21.08**：分子是 6 个可评分子项的三轮中位数按固定份额折算之和，分母 21.08 是这 6 项固定份额之和（设计总分 100 的 21.08%）；回答“在现有轨迹证据可观察到的机制动作里，做到了什么程度”。可评分子项与中位数：" + "、".join(f"{i}={d_med[i]}" for i in d_items) + "。",
              "- **交付 2/3**：分母是 3 个有效产品 Run，分子是冻结交付 checker 通过的轮数；回答“每轮产物是否满足冻结交付断言”。Run-02（`Doubao-T3-Run-02-20261220`）汇总表多出 total 行，checker 失败，属有效产品失败。",
              "- 两个分母不能互相换算：过程分是 3 轮逐子项中位数对部分权重覆盖的汇总，交付比例是逐轮通过计数；H 覆盖只有 21.08%，不代表完整机制；交付 2/3 也不否决已证实的机制得分（反向也成立，Run-02 的失败保留在交付中）。",
              "- 旧稿 19.92/19.92 是分母误写（把实得分当满分）；原始逐轮分、权重与样本准入均未改变。",
              "", "依据：[豆包核验报告](../Doubao/trials/2026-12-25-audit/REPORT.md) · [逐轮分数据](../Doubao/trials/2026-12-25-audit/h-score-data.json) · [离线重算入口](../../H-RECOMPUTE.html)", ""]
    write(OUT / "DEFENSE-QA.md", "\n".join(lines))


def build_blind_review():
    reg = load(OUT / "register.json")
    prov = {p["current_record_id"]: p for p in load(OUT / "provenance.json")["records"]}
    recs = reg["records"]
    failures = sorted([r for r in recs if r["cohort"] == "current_core" and r["result"] == "fail"],
                      key=lambda r: (ALL_PRODUCTS.index(r["product"]), TASKS.index(r["task"]), r["run_number"] or 0))
    dispute_ids = [
        ("doubao-T2-Run-02", "有效失败判定：汇总表多出 total 行；核对交付断言与产品行为边界"),
        ("doubao-T3-Run-02", "仅终态核实：阶段一过程与终答未回收；核对交付范围与部分 H 分的边界"),
        ("doubao-T3-Run-03", "仅终态核实：同上"),
        ("yuanbao-T2-Run-02", "旧转录字母 O/数字 0 误写已更正；核对原回复重放与 H6.3=2 更正"),
        ("yuanbao-T2-Run-03", "同上"),
        ("yuanbao-T3-Run-01", "两阶段 checker 通过但事前阶段验收时点未知；核对可证事实与未知项"),
        ("yuanbao-T3-Run-02", "同上"),
        ("yuanbao-T4-Run-01", "D04 使用 sample_20、冻结答案 sample_10；核对有效失败保留"),
        ("yuanbao-T4-Run-02", "原第二轮链接补齐后通过；核对不新增 Run 与原 Run 边界"),
        ("dsh-T1-Run-01", "4 个有效交付但数值 H 分取 Run-02/03/04；核对取样例外与证据缺失"),
        ("workbuddy-T2-Run-01", "H4.2 三轮均 0（额外 memory 写入）；核对 checker 通过不等于 H 满分"),
        ("codex-T3-Run-01", "阶段一通过、阶段二交付未更新 summary；核对有效失败不排除"),
    ]
    rec_by_id = {r["record_id"]: r for r in recs}
    disputes = []
    for rid, question in dispute_ids:
        if rid in rec_by_id:
            disputes.append((rec_by_id[rid], question))
    pass_ids = sorted([r["record_id"] for r in recs if r["cohort"] == "current_core" and r["result"] == "pass"
                       and r["record_id"] not in {r["record_id"] for r, _ in disputes}])
    rng = random.Random(20261229)
    success_ids = sorted(rng.sample(pass_ids, 10))
    cases = []
    def add(cat, r, question):
        cases.append((cat, r, question))
    for r in failures:
        add("failure", r, "核对失败判定、输入匹配与交付断言，独立判断通过/失败")
    for r, q in disputes:
        add("dispute", r, q)
    for rid in success_ids:
        add("preselected_success", rec_by_id[rid], "预抽成功样本：独立核对通过判定与证据链")
    BLIND.mkdir(parents=True, exist_ok=True)
    (BLIND / "case-sheets").mkdir(exist_ok=True)
    rows, key, sheets = [], [], []
    counters = Counter()
    for cat, r, question in cases:
        prefix = {"failure": "F", "dispute": "D", "preselected_success": "S"}[cat]
        counters[prefix] += 1
        blind_id = f"BR-{prefix}{counters[prefix]:02d}"
        p = prov[r["record_id"]]
        files = [e["path"] for e in p.get("source_files", [])]
        rows.append({"blind_id": blind_id, "category": cat, "product": r["product"], "task": r["task"],
                     "record_id_hidden": "", "question": question,
                     "material_note": "按项目内原始证据路径独立核对；不先看答案键"})
        key.append({"blind_id": blind_id, "category": cat, "product": r["product"], "task": r["task"],
                    "record_id": r["record_id"], "native_run_id": p.get("native_run_id"),
                    "recorded_result": r["result"], "recorded_cohort": r["cohort"],
                    "evidence_files": files})
        sheet = [f"# 盲核案例 {blind_id}", "",
                 f"- 类别：{cat}；当前任务：{r['task']}（旧编号{NEW_TO_OLD[r['task']][1:]}）",
                 f"- 冻结题面/输入/交付判据：见 [题面对齐](../../../preflight/current-20261229/TASK-ALIGNMENT.md) 与任务契约（cases 目录；项目内部）",
                 f"- 核对问题：{question}",
                 "- 原始证据路径（项目内部，不随阅读包分发）：",
                 ] + [f"  - `{f}`" for f in files] + ["",
                 "- 请核对冻结题面与输入哈希、交付产物/checker 断言、阶段范围与证据缺口，在 review-form 中填写独立结论。", ""]
        sheet_path = BLIND / "case-sheets" / (blind_id + ".md")
        write(sheet_path, "\n".join(sheet))
        sheets.append(sheet_path.relative_to(ROOT).as_posix())
    stream = io.StringIO(newline="")
    w = csv.DictWriter(stream, fieldnames=["blind_id", "category", "product", "task", "question", "material_note"])
    w.writeheader()
    for row in rows:
        w.writerow({k: row[k] for k in w.fieldnames})
    write(BLIND / "cases.csv", stream.getvalue())
    write(BLIND / "answer-key.sealed.json", json.dumps({
        "warning": "执行盲核前不要打开本文件；本文件只供完成独立判定后核对。",
        "seeded_success_sampling": {"seed": 20261229, "pool": "pass current_core excluding dispute cases",
                                    "method": "random.Random(20261229).sample(sorted_pool, 10)",
                                    "selected_ids": success_ids},
        "cases": key}, ensure_ascii=False, indent=2) + "\n")
    write(BLIND / "review-form-template.csv",
          "blind_id,reviewer,reviewed_at,independent_verdict,basis,evidence_checked,known_gaps,notes\n" +
          "".join(f"{row['blind_id']},,,,,\n" for row in rows))
    write(BLIND / "README.md", f"""# 非参与者盲核包（待执行）

2026-12-29。**状态：待非参与者执行（pending_non_participant_execution）。本人及 AI 未代行盲核，不把本包当作独立初判。**

## 范围

- 全部交付失败 {len([r for r in rows if r['category']=='failure'])} 条；
- 争议与边界样本 {len([r for r in rows if r['category']=='dispute'])} 条（失败、过程范围、H 分取样等争议/关键判例）；
- 预抽成功 {len([r for r in rows if r['category']=='preselected_success'])} 条：从通过样本池按固定种子 20261229 分层外随机抽取，抽样清单与可复现脚本见 answer-key.sealed.json / next_submission.py。

## 执行方法

1. 由非本项目参与者打开 `cases.csv` 与 `case-sheets/<blind_id>.md`，按冻结题面、输入哈希与 checker 断言核对原始材料（原始证据在项目工作区内部路径，未随离线阅读包分发）。
2. 在 `review-form-template.csv` 为每个 blind_id 填写独立判定（通过/失败/无法判定）、依据与已查证据；不要先打开 `answer-key.sealed.json`。
3. 完成后对照 answer-key 记录一致/不一致清单；不一致项进入复盘，不直接改判已锁定结果。

## 边界

- 本包不包含新的运行、不改动冻结题面与判据、不重评 H 分。
- 盲核实际执行者、时间与结果应在回填后单独留档；在完成前，E3/D3 仍按“单人评分、未完成独立初检”报告。
- 本包为内部工作材料，不进入离线阅读包。

[案例表](cases.csv) · [复查表模板](review-form-template.csv) · [密封答案键](answer-key.sealed.json) · [题面对齐](../../preflight/current-20261229/TASK-ALIGNMENT.md)
""")
    manifest = {"schema": "blind-review-kit-v1", "date": "2026-12-29",
                "status": "pending_non_participant_execution",
                "counts": dict(Counter(r["category"] for r in rows)),
                "seed": 20261229, "files": []}
    for p in sorted(BLIND.rglob("*")):
        if p.is_file() and p.name != "manifest.json":
            manifest["files"].append({"path": p.relative_to(ROOT).as_posix(),
                                      "size": p.stat().st_size, "sha256": sha(p)})
    dump(BLIND / "manifest.json", manifest)
    return manifest


def _html_escape(s):
    return html.escape(str(s), quote=True)


def build_recompute_html(payload):
    data_json = json.dumps(payload, ensure_ascii=False).replace("<", "\\u003c")
    page = """<!doctype html>
<html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>H 逐轮分到总表离线重算</title>
<style>body{font:15px/1.7 system-ui,'Microsoft YaHei',sans-serif;color:#17243b;background:#f5f7fb;margin:0}
main{max-width:1200px;margin:24px auto;padding:28px 34px;background:#fff;border:1px solid #e0e6ef;border-radius:14px}
h1{font-size:26px}h2{margin-top:30px;font-size:20px}table{border-collapse:collapse;width:100%;font-size:13px;margin:14px 0;display:block;overflow:auto}
th,td{padding:7px 9px;border:1px solid #dce3ed;vertical-align:top}th{background:#edf2fa;text-align:left}
code{background:#eef2f7;padding:1px 4px;border-radius:4px}.na{color:#8a94a6}.warn{background:#fff7e6;padding:10px 14px;border-left:4px solid #d48806}
select{padding:6px 10px;font-size:14px}label{margin-right:18px}b.ok{color:#1f7a3d}@media(max-width:700px){main{padding:16px;margin:0}}</style>
<main><h1>H 逐轮分 → 子项中位数 → 任务分 → 共同子项总表（离线重算）</h1>
<p>数据源：已锁定逐轮子项原始分（<code>h-subitems.json</code>）。重算规则：每个子项仅在至少 3 个有效 Run 有数值分时取中位数；N/A-未知或 N/A-不适用不记 0、不重分配固定份额；子项得分=固定份额×中位数/2；共同子项交集只含三款本地产品均有数值中位数的子项。</p>
<p class="warn">显示边界：已发布两位表把 WorkBuddy T3 共同得分记为 57.62，精确值为 461/8=57.625；本页用精确分数计算再按四舍五入显示两位。</p>
<p><label>产品 <select id="product"></select></label><label>任务 <select id="task"></select></label></p>
<div id="summary"></div><h2>逐轮子项明细（可现场核对）</h2><div id="detail"></div>
<h2>共同子项逐题重算（三款本地产品）</h2><div id="common"></div>
<h2>四题总表与逐题剔除重算</h2><div id="overall"></div>
<p>另见项目内 preflight/current-20261229/LEAVE-ONE-OUT.md、preflight/current-20261229/RANKING.md、FINAL-REPORT.md。</p>
</main>
<script id="h-data" type="application/json">__DATA__</script>
<script>
const DATA=JSON.parse(document.getElementById('h-data').textContent);
const Z=0n,ONE=1n;
function gcd(a,b){a=a<0n?-a:a;b=b<0n?-b:b;while(b){[a,b]=[b,a%b]}return a||ONE}
function fr(n,d){if(d<0n){n=-n;d=-d}const g=gcd(n,d);return [n/g,d/g]}
function add(a,b){return fr(a[0]*b[1]+b[0]*a[1],a[1]*b[1])}
function mul(a,b){return fr(a[0]*b[0],a[1]*b[1])}
function sub(a,b){return add(a,[-b[0],b[1]])}
function cmp(a,b){const x=a[0]*b[1],y=b[0]*a[1];return x>y?1:x<y?-1:0}
function decimal(a,places){const sign=a[0]<0n?'-':'';const n=a[0]<0n?-a[0]:a[0],d=a[1];const scale=10n**BigInt(places);
  let q=(n*scale*2n+d)/(2n*d);return sign+(q/scale)+(places?'.'+String(q%scale).padStart(places,'0'):'')}
function share(item){const info=DATA.items.find(x=>x.id===item);const [n,d]=info.share_exact.split('/');return [BigInt(n),BigInt(d||1)]}
function medianExact(vals){const nums=vals.filter(v=>v!==null&&v!==undefined).map(v=>BigInt(v)).sort((a,b)=>a<b?-1:a>b?1:0);
  if(nums.length<3)return null;const n=nums.length;return n%2? fr(nums[(n-1)/2],1n):fr(nums[n/2-1]+nums[n/2],2n)}
function cellKey(p,t){return p+'|'+t}
function cellData(p,t){return DATA.cells[cellKey(p,t)]}
function computeCell(p,t){const c=cellData(p,t);let earned=[Z,ONE],max=[Z,ONE],med={};
  for(const item of DATA.items){const m=medianExact(c.scores[item.id]);med[item.id]=m;if(m===null)continue;
    const s=mul(share(item.id),fr(m[0],m[1]*2n));earned=add(earned,s);max=add(max,share(item.id))}
  return {earned,max,med}}
const PRODUCTS=['Codex','WorkBuddy','DSH','豆包工作','元宝专家模式'],LOCAL=['Codex','WorkBuddy','DSH'],TASKS=['T1','T2','T3','T4'];
const selP=document.getElementById('product'),selT=document.getElementById('task');
function renderDetail(){const p=selP.value,t=selT.value,c=cellData(p,t),r=computeCell(p,t);
  let h='<p>产品：'+p+'；任务：'+t+'；来源：<code>'+c.source+'</code>。</p>';
  h+='<table><thead><tr><th>子项</th><th>名称</th><th>权重份额</th>'+c.runs.map(x=>'<th>Run-'+x.run_number+'<br><small>'+x.date+'</small></th>').join('')+'<th>中位数</th><th>得分（份额×中位数/2）</th></tr></thead><tbody>';
  for(const item of DATA.items){const vals=c.scores[item.id]||[],m=r.med[item.id];
    const sc=m===null?'<span class="na">N/A，不计入</span>':decimal(mul(share(item.id),fr(m[0],m[1]*2n)),4);
    h+='<tr><td>'+item.id+'</td><td>'+item.name+'</td><td>'+decimal(share(item.id),4)+'</td>'+
       vals.map(v=>'<td>'+(v===null?'<span class="na">N/A</span>':v)+'</td>').join('')+
       '<td>'+(m===null?'<span class="na">N/A</span>':decimal(m,2))+'</td><td>'+sc+'</td></tr>'}
  h+='</tbody></table><p><b>任务分：'+decimal(r.earned,2)+' / '+decimal(r.max,2)+'</b>（精确 '+decimal(r.earned,6)+' / '+decimal(r.max,6)+'） <b class="ok">与锁定显示一致：'+(decimal(r.earned,2)+'/'+decimal(r.max,2)===c.locked_display.replace('诊断 ','').replace('最终交付 ','')?'是':'否，检查')+'</b></p>';
  document.getElementById('detail').innerHTML=h;
  document.getElementById('summary').innerHTML='<p>当前选择：<b>'+p+' / '+t+'</b> — '+decimal(r.earned,2)+' / '+decimal(r.max,2)+'（覆盖率 '+decimal(fr(r.max[0]*100n,r.max[1]),2)+'%）</p>'}
function medianNonNumericPresent(){return true}
function renderCommon(){let h='<table><thead><tr><th>任务</th><th>共同子项数</th><th>共同分母</th>'+LOCAL.map(p=>'<th>'+p+' 得分/分母（占比）</th>').join('')+'</tr></thead><tbody>';
  const taskInfo={};
  for(const t of TASKS){let common=DATA.items.map(x=>x.id);for(const p of LOCAL){const r=computeCell(p,t);common=common.filter(id=>r.med[id]!==null)}
    let den=[Z,ONE];const got={};for(const p of LOCAL){let e=[Z,ONE];for(const id of common){const m=computeCell(p,t).med[id];e=add(e,mul(share(id),fr(m[0],m[1]*2n)))}got[p]=e}
    for(const id of common)den=add(den,share(id));taskInfo[t]={common,den,got};
    h+='<tr><td>'+t+'</td><td>'+common.length+'</td><td>'+decimal(den,4)+'</td>'+LOCAL.map(p=>'<td>'+decimal(got[p],2)+' / '+decimal(den,2)+'（'+decimal(fr(got[p][0]*100n*(den[1]),got[p][1]*den[0]),2)+'%）</td>').join('')+'</tr>'}
  document.getElementById('common').innerHTML=h+'</tbody></table>';return taskInfo}
function renderOverall(taskInfo){let h='<table><thead><tr><th>产品</th>'+TASKS.map(t=>'<th>'+t+'</th>').join('')+'<th>四题合计/满分</th><th>占比</th></tr></thead><tbody>';
  const totals={};for(const p of LOCAL){let e=[Z,ONE],d=[Z,ONE];for(const t of TASKS){e=add(e,taskInfo[t].got[p]);d=add(d,taskInfo[t].den)}totals[p]={e,d};
    h+='<tr><td>'+p+'</td>'+TASKS.map(t=>'<td>'+decimal(taskInfo[t].got[p],4)+'</td>').join('')+'<td>'+decimal(e,4)+' / '+decimal(d,4)+'</td><td>'+decimal(fr(e[0]*100n*d[1],e[1]*d[0]),4)+'%</td></tr>'}
  h+='</tbody></table><h3>逐题剔除重算</h3><table><thead><tr><th>剔除题</th><th>剩余分母</th>'+LOCAL.map(p=>'<th>'+p+'</th>').join('')+'<th>名次</th></tr></thead><tbody>';
  for(const omit of TASKS){let d=[Z,ONE];for(const t of TASKS)if(t!==omit)d=add(d,taskInfo[t].den);
    const got={};for(const p of LOCAL){let e=[Z,ONE];for(const t of TASKS)if(t!==omit)e=add(e,taskInfo[t].got[p]);got[p]=e}
    const order=LOCAL.slice().sort((a,b)=>cmp(got[b],got[a]));
    h+='<tr><td>剔除 '+omit+'</td><td>'+decimal(d,4)+'</td>'+LOCAL.map(p=>'<td>'+decimal(got[p],4)+'</td>').join('')+'<td>'+order.join(' > ')+'</td></tr>'}
  document.getElementById('overall').innerHTML=h+'</tbody></table>'}
for(const p of PRODUCTS){const o=document.createElement('option');o.value=p;o.textContent=p;selP.appendChild(o)}
for(const t of TASKS){const o=document.createElement('option');o.value=t;o.textContent=t;selT.appendChild(o)}
selP.value='WorkBuddy';selT.value='T3';
selP.addEventListener('change',renderDetail);selT.addEventListener('change',renderDetail);
renderDetail();renderOverall(renderCommon());
</script></html>
"""
    page = page.replace("__DATA__", data_json)
    write(ROOT / "H-RECOMPUTE.html", page)


def build_submission_index():
    text = """# 下一次提交：固定五件索引与分工

2026-12-29 · 交付版 1.4。固定五件材料如下；编号、口径与已锁定结果保持一致。

| 编号 | 材料 | 入口 | 用途 |
|---|---|---|---|
| 1 | 主报告与排名 | [最终报告](FINAL-REPORT.md)、[五产品交付观察排名](PRODUCT-RANKING.md)、[汇报稿](BRIEFING.md) | 结论、排名、证据边界 |
| 2 | 逐轮证据与题面对齐 | [逐轮核验记录](preflight/current-20261229/SAMPLES.md)、[题面对齐](preflight/current-20261229/TASK-ALIGNMENT.md) | 五款×四题题面/输入/交付路径/判据与逐轮等价状态、真实日期 |
| 3 | run_id 对齐与逐题剔除 | [run_id 对齐](preflight/current-20261229/RUNID-ALIGNMENT.md)、[未舍入权重与逐题剔除](preflight/current-20261229/LEAVE-ONE-OUT.md)、[答辩追问答复](preflight/current-20261229/DEFENSE-QA.md)、[扩展批次决定](preflight/current-20261229/EXTENSION-DECISION.md) | 12-17 首轮表与 12-20 累计表对齐；逐题剔除；两条答辩追问；重算后不启动扩展 |
| 4 | 盲核包 | [盲核包说明](preflight/blind-review-20261229/README.md) | 失败、争议、预抽成功样本；**待非参与者执行**，本包不冒充独立初判 |
| 5 | 离线重算入口 | [H-RECOMPUTE.html](H-RECOMPUTE.html)、[逐轮子项数据](preflight/current-20261229/h-subitems.json) | 逐轮分→子项中位数→任务分→共同子项总表→逐题剔除，可离线现场重算 |

## 本人与 AI 分工

| 事项 | 本人 | AI |
|---|---|---|
| 产品运行、提交与冻结证据回收 | 负责实际操作与现场判断 | 不启动新产品运行、不修改原始证据 |
| 评分口径确认与历史决定 | 确认口径与例外（如五产品交付汇总、DSH T1 取样） | 按已确认口径整理与校验，不擅自改判 |
| 逐轮分、H 分与证据边界 | 负责真实性判断 | 从已锁定来源结构化透传并核对一致 |
| 对齐表、逐题剔除、离线重算脚本 | 审阅并抽查 | 生成、计算、自检与回归测试 |
| 非参与者盲核 | 邀请并监督非参与者执行 | 只准备匿名材料与空白表，不代行独立初判 |
| 扩展题（旧编号2/5）决定 | 决定是否启动 | 记录阻塞与决定，不擅自扩批 |

## 本轮对应整改

- 导师 issue 中旧编号已逐处对应当前编号（旧编号3→当前T2，旧编号4→当前T3，旧编号6→当前T4；旧编号2/5为扩展题）。
- 豆包旧编号3号题（当前 T2）过程分母已按核验更正文稿为 19.92/21.08，见[答辩追问答复](preflight/current-20261229/DEFENSE-QA.md)。
- 对外措辞统一为“产品配置观察”；历史周报与旧记录保持原样。

[交付目录](DELIVERY.md) · [项目修正记录](PROJECT-AUDIT.md) · [逐轮重算数据](preflight/current-20261229/h-subitems.json)
"""
    write(ROOT / "SUBMISSION-INDEX.md", text)


def unify_wording(root, out):
    docs = [root / n for n in ["README.md", "FINAL-REPORT.md", "SUMMARY.md", "BRIEFING.md",
                               "PUBLIC-CONCLUSIONS.md", "DELIVERY.md", "RUNS.md", "TASKS.md",
                               "PRODUCT-RANKING.md", "PROJECT-AUDIT.md", "H-评分与排名现状.md",
                               "评测协议.md", "rubric-v1.0.md", "H1-H8抽样目标修订-2026-12-17.md",
                               "H1-H8评分与排名执行计划.md", "H-评分证据审计与补跑计划.md",
                               "SUBMISSION-INDEX.md", "H-RECOMPUTE.html"]]
    docs += list((out).glob("*.md")) + list((out).glob("*.html"))
    docs += list((root / "tasks").rglob("README.md"))
    patterns = [
        ("本地轨已锁定排名", "产品配置观察已锁定排名"),
        ("本地轨产品观察同题分数与排名", "产品配置观察同题分数与排名"),
        ("本地轨产品观察排名", "产品配置观察排名"),
        ("本地轨产品观察", "产品配置观察"),
        ("本地轨的产品观察排名", "产品配置观察排名"),
        ("本排名是本地轨产品配置观察排名", "本排名是产品配置观察排名"),
        ("上述综合名次仍是本地 Harness 轨的产品配置观察排名", "上述综合名次仍是产品配置观察排名"),
        ("本地产品观察排名", "产品配置观察排名"),
        ("含模型与配置贡献的产品观察", "含模型与配置贡献的产品配置观察"),
        ("含模型/配置贡献的产品观察", "含模型/配置贡献的产品配置观察"),
        ("整体产品观察", "整体产品配置观察"),
        ("产品观察排名", "产品配置观察排名"),
        ("描述性产品观察", "描述性产品配置观察"),
        ("产品观察结果", "产品配置观察结果"),
    ]
    for p in docs:
        if not p.is_file():
            continue
        text = p.read_text(encoding="utf-8-sig")
        for old, new in patterns:
            text = text.replace(old, new)
        # generic remaining "产品观察" not already 配置观察 or 交付观察
        text = re.sub(r"(?<!产品配置)(?<!交付)产品观察(?!排名)", "产品配置观察", text)
        text = text.replace("本地轨产品配置观察", "产品配置观察")
        p.write_text(text, encoding="utf-8", newline="\n")


def build_extension_decision(loo):
    t3 = loo["leave_one_out"]["T3"]
    text = f"""# 现场重算后对扩展批次的决定记录

2026-12-29。先按[离线重算入口](../../H-RECOMPUTE.html)与[逐题剔除](LEAVE-ONE-OUT.md)现场重算旧编号4号题（当前 T3）：三款本地产品共同子项分为 WorkBuddy 57.625、DSH 55.2917、Codex 46.5（分母 59.5），与已锁定 `RANKING.md` 两位显示一致；逐题剔除仅剔除当前 T3 时第一名翻转（Codex {t3['products']['Codex']['earned_decimal']} 对 WorkBuddy {t3['products']['WorkBuddy']['earned_decimal']}）。

## 决定

- **本轮不启动旧编号 2 与 5 扩展题的新批次**，不提交新 Run、不改变当前四题范围与已锁定结果。
- 理由：扩展批次的 VM 通道当前阻塞且新批次运行配置尚未冻结（见 [2026-12-27 扩展批次准备记录](../extension-20261227/README.md)）；同时当前四题已足以回答本轮整改与两条答辩追问，扩展不会补足本轮证据缺口（过程、计时、模型身份与独立盲核），反而引入新配置不可比样本。
- 后续若启动扩展，仍须按预登记条件逐 Run 冻结入口/版本/模型/权限/工作区并保留独立证据；本决定不追溯改变任何已有样本或评分。

[固定五件索引](../../SUBMISSION-INDEX.md) · [run_id 对齐](RUNID-ALIGNMENT.md) · [答辩追问答复](DEFENSE-QA.md)
"""
    write(OUT / "EXTENSION-DECISION.md", text)


def apply_next_submission(root, out, data):
    root, out = Path(root), Path(out)
    payload, details = build_h_subitems()
    loo = build_leave_one_out(payload, details)
    build_task_alignment()
    build_runid_alignment()
    build_defense_qa(payload, details, loo)
    build_extension_decision(loo)
    build_blind_review()
    build_recompute_html(payload)
    build_submission_index()
    unify_wording(root, out)
    # Version bump and cross-links applied after base publication generation.
    for name in ["README.md", "FINAL-REPORT.md", "SUMMARY.md", "BRIEFING.md", "PUBLIC-CONCLUSIONS.md",
                 "DELIVERY.md", "PROJECT-AUDIT.md", "SUBMISSION-INDEX.md"]:
        p = root / name
        if p.is_file():
            text = p.read_text(encoding="utf-8-sig")
            text = text.replace("交付版 1.3", "交付版 1.4").replace("交付版1.3", "交付版1.4")
            text = text.replace("修正版1.3", "修正版1.4")
            p.write_text(text, encoding="utf-8", newline="\n")
    p = root / "PRODUCT-RANKING.md"
    if p.is_file():
        t = p.read_text(encoding="utf-8-sig").replace("交付版1.3", "交付版1.4").replace("交付版 1.3", "交付版 1.4")
        p.write_text(t, encoding="utf-8", newline="\n")
    # Add new entry points to DELIVERY and README without disturbing locked results.
    p = root / "DELIVERY.md"
    text = p.read_text(encoding="utf-8-sig")
    marker = "## 完成状态"
    insert = """## 下一次提交材料（固定五件）

| 阅读目的 | 入口 |
|---|---|
| 固定五件索引与本人/AI 分工 | [五件索引与分工](SUBMISSION-INDEX.md) |
| 题面、输入、交付路径、判据对齐 | [题面对齐](preflight/current-20261229/TASK-ALIGNMENT.md) |
| 12-17 与 12-20 表 run_id 对齐 | [run_id 对齐](preflight/current-20261229/RUNID-ALIGNMENT.md) |
| 逐题剔除与未舍入权重 | [逐题剔除](preflight/current-20261229/LEAVE-ONE-OUT.md) |
| 两条答辩追问答复 | [答辩追问答复](preflight/current-20261229/DEFENSE-QA.md) |
| 现场重算后的扩展批次决定 | [扩展批次决定](preflight/current-20261229/EXTENSION-DECISION.md) |
| 离线现场重算（逐轮分→总表） | [H-RECOMPUTE.html](H-RECOMPUTE.html) |
| 非参与者盲核包（待执行） | [盲核包说明](preflight/blind-review-20261229/README.md) |

"""
    text = text.replace(marker, insert + marker, 1)
    text = text.replace("## 版本记录\n", "## 版本记录\n\n- 1.4：新增题面对齐、run_id 对齐、未舍入权重与逐题剔除、答辩追问答复、离线重算入口、盲核包（待非参与者）及固定五件索引；对外统一使用“产品配置观察”措辞；已有样本、冻结断言与 H 评分保持锁定。\n", 1)
    p.write_text(text, encoding="utf-8", newline="\n")
    p = root / "README.md"
    text = p.read_text(encoding="utf-8-sig")
    if "SUBMISSION-INDEX.md" not in text:
        text = text.replace("- [评测协议](评测协议.md)", "- [固定五件提交索引与分工](SUBMISSION-INDEX.md)\n- [离线 H 重算入口](H-RECOMPUTE.html)\n- [评测协议](评测协议.md)", 1)
    p.write_text(text, encoding="utf-8", newline="\n")
    p = root / "BRIEFING.md"
    text = p.read_text(encoding="utf-8-sig")
    add_rows = """| 为什么 WorkBuddy 的（旧编号4号题，今 T3）优势足以改变总名次？ | 三款本地产品其余三题 Codex 合计领先 WorkBuddy 7.7917 分；T3 上 WorkBuddy 精确领先 11.125 分（57.625 对 46.5），仅 T3 影响第一名翻转；用已发布两位值为 173.33 对 165.55，精确值为 173.3333 对 165.5417。这是任务组合敏感性，不是因果优势。 | [答辩追问答复](preflight/current-20261229/DEFENSE-QA.md) |
| 豆包（旧编号3号题，今 T2）过程 19.92/21.08 与交付 2/3 分别回答什么？ | 过程分是 6 个可评分子项中位数的部分机制覆盖（占设计总分 21.08%，旧分母 19.92 已更正）；交付 2/3 是三轮冻结 checker 通过数（Run-02 多 total 行失败）。两个分母不可互换，也不互相否定。 | [答辩追问答复](preflight/current-20261229/DEFENSE-QA.md) |
"""
    marker = "## 使用顺序"
    if "为什么 WorkBuddy" not in text:
        text = text.replace(marker, add_rows + "\n" + marker, 1)
    p.write_text(text, encoding="utf-8", newline="\n")
    p = root / "FINAL-REPORT.md"
    text = p.read_text(encoding="utf-8-sig")
    marker = "## 8. 复核入口"
    extra = """## 8. 复核入口
"""
    if "TASK-ALIGNMENT" not in text:
        text = text.replace("- [评测协议](评测协议.md)", "- [固定五件索引与分工](SUBMISSION-INDEX.md)、[题面对齐](preflight/current-20261229/TASK-ALIGNMENT.md)、[run_id 对齐](preflight/current-20261229/RUNID-ALIGNMENT.md)、[未舍入权重与逐题剔除](preflight/current-20261229/LEAVE-ONE-OUT.md)、[答辩追问答复](preflight/current-20261229/DEFENSE-QA.md)、[离线 H 重算](H-RECOMPUTE.html)。\n- [评测协议](评测协议.md)", 1)
    p.write_text(text, encoding="utf-8", newline="\n")
    unify_wording(root, out)
    return [root / "next_submission.py", root / "SUBMISSION-INDEX.md", root / "H-RECOMPUTE.html",
            root / "tests/test_next_submission.py",
            out / "h-subitems.json", out / "leave-one-out.json", out / "leave-one-out.csv",
            out / "LEAVE-ONE-OUT.md", out / "TASK-ALIGNMENT.md", out / "task-alignment.json",
            out / "task-alignment.csv", out / "RUNID-ALIGNMENT.md", out / "runid-alignment.csv",
            out / "DEFENSE-QA.md", out / "EXTENSION-DECISION.md"]


if __name__ == "__main__":
    payload, details = build_h_subitems()
    loo = build_leave_one_out(payload, details)
    build_task_alignment()
    build_runid_alignment()
    build_defense_qa(payload, details, loo)
    build_blind_review()
    build_recompute_html(payload)
    build_submission_index()
    print("OK", len(payload["cells"]), "cells")
    for omit in TASKS:
        print(omit, loo["leave_one_out"][omit]["order"])
