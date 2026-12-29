"""Five-product delivery observation ranking; original evidence and H scores stay locked."""
from __future__ import annotations
import csv, html, io, json, re
from collections import Counter
from fractions import Fraction
from pathlib import Path

VERSION = "1.4"
CLAIM = "按用户于2026-12-29确认的四题等权交付观察口径，WorkBuddy与DSH并列第1（100.00分），Codex第3（75.00分），豆包工作与元宝专家模式并列第4（66.67分）；元宝T1仅有一次原版输入不兼容观察，其综合名次暂定。"
METHOD = "交付观察分（0–100）=100×四题交付通过比例的等权平均，每题占25%。元宝T1采用已证实的原版输入不支持0/1；3个路径诊断不计分，兼容性记录仍不计入60个有效样本。并列采用竞赛名次，不以H分或计时破同分。"
BOUNDARY = "该分数描述已有样本的冻结交付断言与原版输入兼容性，含模型、工具、技能和配置贡献；不代表纯Harness能力、整体内容质量、速度、25分钟内完整成功率或统计显著优势。豆包T3后两轮只证实最终交付，元宝T1不足三轮；各题样本数和证据边界同时展示。"

def read(path):
    return path.read_text(encoding="utf-8-sig")

def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")

def dump(path, obj):
    write(path, json.dumps(obj, ensure_ascii=False, indent=2)+"\n")

def table(headers, rows):
    def cell(value):
        return str(value).replace("|", r"\|").replace("\n", " ")
    return "| "+" | ".join(headers)+" |\n| "+" | ".join("---" for _ in headers)+" |\n"+"".join(
        "| "+" | ".join(cell(v) for v in row)+" |\n" for row in rows)

def calculate_product_ranking(data):
    products, tasks = data["products"], data["tasks"]
    if not products or not tasks or len(set(products)) != len(products) or len(set(tasks)) != len(tasks):
        raise ValueError("Ranking requires distinct products and tasks")
    records = data["records"]
    if len({r["record_id"] for r in records}) != len(records):
        raise ValueError("Duplicate ranking evidence")
    rows = []
    for product in products:
        cells, ratios = [], []
        for task in tasks:
            core = [r for r in records if r["product"] == product and r["task"] == task and r["cohort"] == "current_core"]
            compat = [r for r in records if r["product"] == product and r["task"] == task and r["cohort"] == "input_incompatible"]
            selected = core or compat
            if not selected:
                raise ValueError("Unknown task result cannot be scored zero: "+product+"/"+task)
            if any(r["result"] not in ("pass", "fail") for r in selected):
                raise ValueError("Unresolved result cannot be scored: "+product+"/"+task)
            if not core and any(r["result"] != "fail" for r in compat):
                raise ValueError("Input-incompatible observation must be a verified failure")
            passed = sum(r["result"] == "pass" for r in selected)
            ratio = Fraction(passed, len(selected))
            ratios.append(ratio)
            cells.append({"task":task, "passed":passed, "observed":len(selected),
                "ratio_exact":str(ratio), "percent":round(float(ratio*100),2),
                "evidence_kind":"current_core" if core else "input_incompatible",
                "core_runs":len(core), "minimum_three_core_runs_met":len(core)>=3,
                "record_ids":[r["record_id"] for r in selected]})
        score = sum(ratios, Fraction(0))/len(tasks)
        rows.append({"product":product, "score_exact":str(score),
            "score":round(float(score*100),2),
            "provisional":any(not c["minimum_three_core_runs_met"] for c in cells),
            "tasks":cells})
    rows.sort(key=lambda r:-Fraction(r["score_exact"]))
    for row in rows:
        exact = Fraction(row["score_exact"])
        row["rank"] = 1+sum(Fraction(other["score_exact"]) > exact for other in rows)
        row["tied"] = sum(other["score_exact"] == row["score_exact"] for other in rows)>1
    cohorts = Counter(r["cohort"] for r in records)
    return {"schema":"five-product-delivery-observation-ranking-v1",
        "date":"2026-12-29", "source":"preflight/current-20261229/register.json",
        "decision_source":"preflight/current-20261229/RANKING-DECISION.md",
        "scope":"descriptive_product_delivery_not_causal_Harness",
        "aggregation":"equal_task_mean_of_observed_delivery_proportions",
        "task_weights":{task:str(Fraction(1,len(tasks))) for task in tasks},
        "tie_policy":"competition_rank_using_exact_fractions_no_secondary_metric",
        "input_compatibility_policy":"verified_incompatibility_included_without_reclassifying_as_core",
        "missing_result_policy":"reject_unknown_never_impute_zero",
        "population":{"valid_core_runs":cohorts["current_core"],
            "input_compatibility_observations":cohorts["input_incompatible"],
            "excluded_path_diagnostics":cohorts["diagnostic_current"]},
        "ranking":rows}

def rank_label(row):
    return ("并列 " if row["tied"] else "")+str(row["rank"])+("（暂定）" if row["provisional"] else "")

def ranking_table(ranking):
    return table(["名次","产品","四题等权交付观察分（0–100）","证据说明"], [
        [rank_label(r),r["product"],"%.2f"%r["score"],
         "T1输入不兼容0/1；不足三轮" if r["provisional"] else
         "T3后两轮仅证实最终交付" if r["product"]=="豆包工作" else "四题各至少三轮"]
        for r in ranking["ranking"]])

def validate_product_ranking(root, data, summary):
    expected = calculate_product_ranking(data)
    if summary.get("product_delivery_ranking") != expected:
        raise ValueError("Five-product ranking differs from individual records")
    published = json.loads(read(Path(root)/"preflight/current-20261229/product-ranking.json"))
    if published != expected:
        raise ValueError("Published five-product ranking drift")
    return {"five_product_delivery_ranking_verified":True,
        "five_products_included":len(expected["ranking"]),
        "task_weights_equal":True,"diagnostics_excluded_from_ranking":True,
        "compatibility_kept_outside_core":True}

def apply_product_ranking(root, out, data):
    root, out = Path(root), Path(out)
    ranking = calculate_product_ranking(data)
    summary = json.loads(read(out/"summary.json"))
    summary["product_delivery_ranking"] = ranking
    summary["local_common_subitem_ranking"].pop("five_product_overall_ranking",None)
    summary["publication"]["version"] = VERSION
    summary["publication"]["product_ranking"] = "PRODUCT-RANKING.md"
    summary["publication"]["new_aggregation_rule"] = "user_confirmed_20261229_equal_four_task_delivery"
    dump(out/"summary.json",summary)
    dump(out/"product-ranking.json",ranking)
    stream = io.StringIO(newline="")
    writer = csv.writer(stream)
    writer.writerow(["rank","product","score","score_exact","provisional"]+data["tasks"])
    for row in ranking["ranking"]:
        writer.writerow([row["rank"],row["product"],"%.2f"%row["score"],row["score_exact"],row["provisional"]]+
            ["%d/%d%s"%(c["passed"],c["observed"]," (input incompatible)" if c["evidence_kind"]=="input_incompatible" else "") for c in row["tasks"]])
    write(out/"product-ranking.csv",stream.getvalue())
    rt = ranking_table(ranking)
    details = table(["产品"]+data["tasks"],[[r["product"]]+[
        "%d/%d%s"%(c["passed"],c["observed"],"（输入不兼容）" if c["evidence_kind"]=="input_incompatible" else
        "（最终交付）" if r["product"]=="豆包工作" and c["task"]=="T3" else "") for c in r["tasks"]] for r in ranking["ranking"]])
    decision = """# 五产品交付观察排名：口径确认记录

2026-12-29，用户确认新增五产品四题交付观察排名，并再次明确元宝必须纳入。此处为看到已有结果后的新增描述性汇总口径，不追溯宣称预注册；原运行分类、冻结断言和H评分保持锁定。

| 校准点 | 用户已确认的处理 | 取舍 |
| --- | --- | --- |
| 排名对象 | Codex、WorkBuddy、DSH、豆包工作、元宝专家模式五款全部纳入产品交付排名 | 原三产品H子项排名保留，指标分别命名 |
| 排名指标 | 冻结交付断言的逐题通过比例 | 不加入缺乏统一证据的整体内容质量、速度或完整阶段过程 |
| 任务权重 | 四题各25%，再取0–100分 | 追加轮数不会增加某题权重；沿用已登记交付样本，不重算锁定H分 |
| 元宝T1 | 已证实的原版输入不兼容0/1纳入观察汇总；3个路径诊断排除 | 兼容性仍非有效Run，不凑三轮门槛；元宝名次暂定 |
| 并列 | 使用精确比例判断并列，采用竞赛名次 | 不以覆盖不同的H分、未知计时或主观判断破同分 |

有效样本仍为60个、交付50通过10失败；另有3个路径诊断和1个输入兼容性观察。61条原版产品交付/兼容性记录参与描述性汇总，不是61个有效Run。未知结果保持未知，不能填零。本次没有新增产品运行、改变题面、重判Run或修改评分锚点。

[五产品排名](../../PRODUCT-RANKING.md) · [机器排名](product-ranking.json) · [原始分类](register.json)
"""
    write(out/"RANKING-DECISION.md",decision)
    page = "# 五产品四题交付观察排名\n\n交付版1.3 · 2026-12-29。\n\n"+CLAIM+"\n\n"+rt+"\n"+METHOD+"\n\n"+BOUNDARY+"\n\n## 逐题依据\n\n"+details+"""
豆包T1主结果0/3、追加两轮仍失败；DSH T1已有4/4，采用已登记交付比例不改变其锁定H分的Run-02/03/04取样例外。追加样本没有增加单题权重，本批次前三轮与全部已登记交付结果的四题排序一致。

## 与H子项排名的关系

三款本地产品的共同H子项排序仍为WorkBuddy、Codex、DSH。五产品交付观察分衡量结果，H子项分衡量有证据的机制动作；两者按各自口径展示。五产品交付排名并非五产品H总分排名。

[口径确认记录](preflight/current-20261229/RANKING-DECISION.md) · [逐轮证据](preflight/current-20261229/SAMPLES.md) · [机器排名JSON](preflight/current-20261229/product-ranking.json) · [排名CSV](preflight/current-20261229/product-ranking.csv) · [原三产品H排名](preflight/current-20261229/RANKING.md)

下一步：汇报统一使用本版五产品交付观察排名，元宝保留暂定标记。
"""
    write(root/"PRODUCT-RANKING.md",page)
    # Existing generated prose is upgraded after the old editorial pipeline.
    names=["README.md","SUMMARY.md","FINAL-REPORT.md","PUBLIC-CONCLUSIONS.md","DELIVERY.md",
        "BRIEFING.md","H-评分与排名现状.md","H1-H8评分与排名执行计划.md","PROJECT-AUDIT.md"]
    replacements={
        "也不形成五产品综合排名。":"五产品交付观察排名另按四题等权口径报告。",
        "不制作五产品混合名次，也不把本地三产品观察排序解释为纯Harness因果优势。":"五款均纳入四题等权交付观察排名，元宝名次暂定；H子项排序另列，不作纯Harness因果解释。",
        "本报告不制作五产品混合名次，也不从部分满分推导名次。":"五款均纳入交付观察排名；H子项分保持原有可评分范围，不从部分满分推导H名次。",
        "保留本地三产品共同子项观察排序及其有效分母，不制作五产品混合名次。":"纳入五产品四题等权交付观察排名，元宝暂定；保留原三产品H子项排名及其有效分母。",
    }
    for name in names:
        text=read(root/name).replace("交付版 1.2.1","交付版 1.3").replace("交付版1.2.1","交付版1.3")
        for old,new in replacements.items():
            text=text.replace(old,new)
        write(root/name,text)
    text=read(root/"SUMMARY.md").replace("没有新增产品运行或调整评分规则。","没有新增产品运行或调整H评分规则；新增用户确认的五产品交付汇总口径。")
    write(root/"SUMMARY.md",text.replace("## 交付结果\n","## 五产品交付观察排名\n\n"+rt+"\n"+METHOD+"\n\n"+BOUNDARY+"\n\n[排名口径与逐题依据](PRODUCT-RANKING.md)\n\n## 交付结果\n",1))
    text=read(root/"PUBLIC-CONCLUSIONS.md")
    text=text.replace("## 排名数字的含义",CLAIM+"\n\n## 排名数字的含义\n\n### 五产品交付观察分\n\n"+rt+"\n"+METHOD+"\n\n"+BOUNDARY+"\n\n[新增汇总口径与证据](PRODUCT-RANKING.md)\n\n### 原三产品共同H子项分",1)
    write(root/"PUBLIC-CONCLUSIONS.md",text)
    quoted=text.split("## 可直接引用的结论\n",1)[1].split("## 排名数字的含义",1)[0].strip()
    brief=read(root/"BRIEFING.md")
    marker="今天汇报五款产品在四个共同任务上的观察，交付结果与共同子项评分分开说明。\n\n"
    head,tail=brief.split(marker,1)
    _,closing=tail.split("需要一并说明：",1)
    brief=head+marker+quoted+"\n\n需要一并说明："+closing
    brief=brief.replace("既有样本、评分与排序保持原样。","既有样本与H评分保持锁定；新增五产品交付观察排名。")
    write(root/"BRIEFING.md",brief)
    text=read(root/"FINAL-REPORT.md")
    text=text.replace("## 4. 可保留的排序及其解释","## 4. 五产品交付排名与H子项排名\n\n### 4.1 五产品交付观察排名\n\n"+rt+"\n"+METHOD+"\n\n"+BOUNDARY+"\n\n新增口径经用户于2026-12-29确认，是基于已有结果的描述性汇总；[确认记录](preflight/current-20261229/RANKING-DECISION.md)保留与原H主排名的区别。\n\n### 4.2 原三产品共同H子项排名",1)
    text=text.replace("## 1. 主要结论\n","## 1. 主要结论\n\n"+CLAIM+"\n",1)
    write(root/"FINAL-REPORT.md",text)
    for name in ["README.md","DELIVERY.md"]:
        text=read(root/name)
        marker="- [可直接照读的汇报稿与答疑]" if name=="README.md" else "| 现场照读与答疑 |"
        insertion="- [五产品交付观察排名](PRODUCT-RANKING.md)\n" if name=="README.md" else "| 查看五款产品的排名 | [五产品交付观察排名](PRODUCT-RANKING.md) |\n"
        text=text.replace(marker,insertion+marker,1)
        if name=="README.md":
            text=text.replace("已有60个有效样本",CLAIM+"\n\n已有60个有效样本",1)
        else:
            text=text.replace("## 版本记录\n","## 版本记录\n\n- 1.3：按用户确认的五点口径新增五产品交付观察排名；四题等权，元宝纳入并标暂定，并列保留。原Run分类、H评分及三产品H子项排名保持锁定。\n",1)
        write(root/name,text)
    for path in [root/"RUNS.md",out/"REPORT.md"]:
        text=read(path)
        pos=text.index("| 产品 |")
        text=text[:pos]+"## 五产品交付观察排名\n\n"+rt+"\n"+METHOD+"\n\n"+BOUNDARY+"\n\n## 逐题结果\n\n"+text[pos:]
        write(path,text)
    text=read(root/"H-评分与排名现状.md")
    write(root/"H-评分与排名现状.md",text+"\n五款产品均纳入[交付观察排名](PRODUCT-RANKING.md)；本页H分及原三产品H子项排序另列。\n")
    text=read(out/"RANKING.md")
    first,rest=text.split("\n",1)
    write(out/"RANKING.md",first+"\n\n本文件为原三产品H子项排名；五款产品的交付观察名次见[五产品排名](../../PRODUCT-RANKING.md)。\n"+rest)
    protocol_note="\n\n> 2026-12-29新增汇总口径（用户已确认）：五款产品均纳入四题等权交付观察排名，每题25%，同分并列。元宝T1原版输入不兼容0/1纳入产品交付观察，3个路径诊断排除；兼容性记录不改列有效Run，元宝综合名次暂定。此调整基于已有结果新增描述性产品排名；本协议下文“主排名”仍指H机制主排名。H评分锚点、原运行分类和已锁定H结果保持原样。详见[口径确认记录](preflight/current-20261229/RANKING-DECISION.md)及[五产品排名](PRODUCT-RANKING.md)。"
    for name in ["评测协议.md","rubric-v1.0.md"]:
        text=read(root/name)
        first,rest=text.split("\n",1)
        write(root/name,first+protocol_note+"\n"+rest)
    text=read(root/"PROJECT-AUDIT.md").replace("修正版1.2.1","修正版1.3")
    text=text.replace("| 离线总表逐轮证据 |","| 五产品排名 | 原文只报告三产品H子项排序，未满足五产品产品表现排名目标 | 经用户确认新增四题等权交付观察排名，元宝有名次并标暂定；保留原Run分类与H分 |\n| 离线总表逐轮证据 |",1)
    text=text.replace("- obs现有144项测试运行成功","- 前版记录：obs现有144项测试运行成功").replace("- 四个保留任务的既有检查器","- 前版记录：四个保留任务的既有检查器").replace("- 新增13项发布回归","- 前版记录：新增13项发布回归")
    write(root/"PROJECT-AUDIT.md",text)
    page=read(root/"RUNS-current.html")
    rows="".join("<tr><td>"+html.escape(rank_label(r))+"</td><td>"+html.escape(r["product"])+"</td><td>%.2f</td><td>%s</td></tr>"%(r["score"],"元宝T1不足三轮，名次暂定" if r["provisional"] else "已有观察") for r in ranking["ranking"])
    block='<section id="product-delivery-ranking"><h2>五产品四题交付观察排名</h2><p>'+html.escape(METHOD)+'</p><div class="scroll"><table><thead><tr><th>名次</th><th>产品</th><th>交付观察分（0–100）</th><th>说明</th></tr></thead><tbody>'+rows+'</tbody></table></div><p>'+html.escape(BOUNDARY)+'</p><p><a href="PRODUCT-RANKING.md">完整排名与口径</a></p></section>'
    page=page.replace("<section><h2>任务与评分覆盖",block+"\n<section><h2>任务与评分覆盖",1)
    page=page.replace("不同产品分母不同，不据此制作五产品名次。","H分母不同，H分不直接混排；五产品交付观察排名单独列示。")
    write(root/"RUNS-current.html",page)
    review=json.loads(read(out/"wording-review.json"))
    review["publication_version"]=VERSION
    review["new_product_delivery_aggregation"]=True
    review["reviews"].append({"id":"C06","scenario":"五产品交付观察排名",
        "wording":CLAIM,"evidence":"RANKING-DECISION.md",
        "rule":METHOD,"tradeoff":BOUNDARY,"status":"user_confirmed",
        "review_kind":"user_confirmed_descriptive_aggregation_of_locked_results"})
    for item in review["reviews"]:
        if item["id"]=="C02":
            item["wording"]=item["wording"].replace("也不形成五产品综合排名。","五产品交付观察排名另按四题等权口径报告。")
            item["tradeoff"]="保留原三产品H观察次序；五产品交付观察排名按另一套明确口径报告"
    dump(out/"wording-review.json",review)
    text=read(out/"CLAIM-REVIEW.md").replace("交付版1.2.1","交付版1.3").replace("不写五产品综合名次","另列经用户确认的五产品交付观察名次")
    write(out/"CLAIM-REVIEW.md",text+"\n新增五产品交付排名的五点口径已获用户确认，详见[确认记录](RANKING-DECISION.md)。原Run及H分保持锁定。\n")
    write(out/"NEXT-STEPS.md","# 五产品排名已统一\n\n五款产品均已纳入四题等权交付观察排名，元宝名次暂定；原Run分类及H评分保持锁定。\n\n下一步：汇报使用[五产品排名](../../PRODUCT-RANKING.md)和[汇报稿](../../BRIEFING.md)，保留元宝T1及豆包T3证据边界。\n")
    return [root/"product_ranking.py",root/"tests/test_product_ranking.py",root/"PRODUCT-RANKING.md",
        out/"product-ranking.json",out/"product-ranking.csv",out/"RANKING-DECISION.md"]
