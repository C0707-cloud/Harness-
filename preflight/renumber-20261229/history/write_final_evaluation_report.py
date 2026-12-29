"""Write conclusions from locked observations; no new product runs or rescoring."""
from __future__ import annotations
import ast
import csv
import hashlib
import io
import json
import math
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import unquote

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent
OUT = ROOT / "preflight/final-report-20261226"
MERGED = ROOT / "preflight/merged-20261226"
CORE = ("T1", "T3", "T4", "T6")

def load(p):
    return json.loads(p.read_text(encoding="utf-8-sig"))

def write(p, content):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8", newline="\n")

def dump(p, value):
    write(p, json.dumps(value, ensure_ascii=False, indent=2) + "\n")

def entry(p):
    blob = p.read_bytes()
    return {"path":p.relative_to(ROOT).as_posix(), "size":len(blob),
            "sha256":hashlib.sha256(blob).hexdigest()}

def verify_manifest(p):
    m = load(p)
    count = 0
    for rows in m.values():
        if not isinstance(rows,list):
            continue
        for row in rows:
            if not isinstance(row,dict) or "sha256" not in row or "path" not in row:
                continue
            actual = entry(ROOT / row["path"])
            assert actual == {k:row[k] for k in ("path","size","sha256")}, row["path"]
            count += 1
    return count

def semantic(d):
    return {k:v for k,v in d.items() if k != "updated_at"}

def wilson(passed, n):
    z = 1.959963984540054
    p = passed / n
    denominator = 1 + z*z/n
    center = (p + z*z/(2*n)) / denominator
    half = z * math.sqrt(p*(1-p)/n + z*z/(4*n*n)) / denominator
    lower = 0.0 if passed == 0 else max(0.0,center-half)
    upper = 1.0 if passed == n else min(1.0,center+half)
    return lower, upper

def main():
    upstream = [
        MERGED/"manifest.json",
        ROOT/"preflight/Yuanbao/trials/2026-12-25-closeout/manifest.json",
        ROOT/"preflight/Doubao/trials/2026-12-25-audit/manifest.json",
    ]
    before_checked = sum(verify_manifest(p) for p in upstream)
    before = load(MERGED/"register.json")
    OUT.mkdir(parents=True, exist_ok=True)
    backup_paths = [
        ROOT/"README.md", ROOT/"RUNS.md", ROOT/"H-评分与排名现状.md",
        ROOT/"merge_evaluation_records.py", MERGED/"REPORT.md", MERGED/"manifest.json",
    ]
    for p in backup_paths:
        target = OUT/"history"/p.relative_to(ROOT).as_posix().replace("/","__")
        if not target.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(p,target)
    # Keep all future merge regenerations linked to this conclusions report.
    merge_path = ROOT/"merge_evaluation_records.py"
    text = merge_path.read_text(encoding="utf-8-sig")
    edits = [
        ("根据本总表撰写最终评测结论与方法边界。T2/T5 新扩展批次若继续采集，先冻结配置后执行；已有共同任务的锁定主结果保持独立。",
         "现有批次的[最终评测结论与证据边界](../../FINAL-REPORT.md)已完成。下一步按报告清单冻结 T2/T5 扩展配置，再执行独立批次；已有共同任务的锁定主结果保持独立。"),
        ("[交互筛选表](RUNS-current.html) · ",
         "[最终评测报告](FINAL-REPORT.md) · [交互筛选表](RUNS-current.html) · "),
        ("下一步：根据合并总表撰写最终评测结论与方法边界。",
         "下一步：按最终报告的扩展清单冻结 T2/T5 配置并启动独立批次。"),
        ("[完整矩阵与证据边界](preflight/merged-20261226/REPORT.md) · ",
         "[最终评测结论](FINAL-REPORT.md) · [完整矩阵与证据边界](preflight/merged-20261226/REPORT.md) · "),
        ('"- [打开当前交互式总表](RUNS-current.html)\\n"',
         '"- [最终评测报告与证据边界](FINAL-REPORT.md)\\n"\n        "- [打开当前交互式总表](RUNS-current.html)\\n"'),
        ('<a href="preflight/merged-20261226/REPORT.md">完整报告</a> ·',
         '<a href="FINAL-REPORT.md">最终评测结论</a> · <a href="preflight/merged-20261226/REPORT.md">核验总览</a> ·'),
    ]
    for old,new in edits:
        if new in text:
            continue
        assert text.count(old) == 1, old
        text = text.replace(old,new,1)
    ast.parse(text)
    write(merge_path,text)
    regenerated = subprocess.run([sys.executable,"-B",str(merge_path)],
        cwd=ROOT,capture_output=True,text=True,encoding="utf-8",check=True)
    data = load(MERGED/"register.json")
    assert semantic(before) == semantic(data), "Merge view edits changed source data"
    stats = data["statistics"]
    expected = {"registered_records_deduplicated":124,"current_core_valid_runs":60,
        "core_delivery_passed":50,"core_delivery_failed":10,"current_path_diagnostics":3,
        "historical_extension_candidates":8,"product_task_cells":30,
        "core_cells_meeting_minimum":19,"core_cells_total":20}
    assert all(stats[k] == v for k,v in expected.items())
    by_cell = {(o["product"],o["task"]):o for o in data["overview"]}
    products = data["products"]
    records = data["records"]
    assert len(by_cell) == 30 and len({(r["product"],r["record_id"]) for r in records}) == 124
    rank_source = ROOT/"preflight/phase4-evidence/mainline-ranking-20261220.md"
    rank_text = rank_source.read_text(encoding="utf-8-sig")
    ranking = [
        {"rank":1,"product":"WorkBuddy","earned_display":223.17,"maximum_display":232.83,
         "percent":95.85,"equal_task_sensitivity_percent":96.20},
        {"rank":2,"product":"Codex","earned_display":219.83,"maximum_display":232.83,
         "percent":94.42,"equal_task_sensitivity_percent":94.54},
        {"rank":3,"product":"DSH","earned_display":217.17,"maximum_display":232.83,
         "percent":93.27,"equal_task_sensitivity_percent":93.18},
    ]
    for r in ranking:
        for value in (r["earned_display"],r["maximum_display"],r["percent"],r["equal_task_sensitivity_percent"]):
            assert f"{value:.2f}" in rank_text
    assert "57.25" in rank_text and "59.50" in rank_text and "48.50" in rank_text

    intervals = []
    for product in products:
        for task in CORE:
            o = by_cell[(product,task)]
            n = o["current_valid_runs"]
            k = o["delivery_passed"]
            low,high = wilson(k,n) if n else (None,None)
            scope = "final_artifacts_only_for_runs_02_03" if product=="豆包工作" and task=="T4" else "delivery_assertions"
            if not n:
                scope = "path_diagnostics_excluded_from_comparable_delivery_rate"
            intervals.append({
                "product":product,"task":task,"passed":k,"valid_runs":n,
                "diagnostic_runs":o["diagnostic_runs"],"scope":scope,
                "observed_delivery_percent":100*k/n if n else None,
                "wilson95_lower_percent":100*low if n else None,
                "wilson95_upper_percent":100*high if n else None,
                "complete_25_minute_success_rate":"not_established_by_this_table",
                "source":"preflight/merged-20261226/register.json",
            })
    buf = io.StringIO(newline="")
    writer = csv.DictWriter(buf,fieldnames=list(intervals[0]),lineterminator="\n")
    writer.writeheader()
    writer.writerows(intervals)
    write(OUT/"delivery-intervals.csv",buf.getvalue())

    def matrix(field, tasks, historical=False):
        header = "| 产品 | " + " | ".join(tasks) + " |\n|---|" + "---|"*len(tasks) + "\n"
        for product in products:
            values=[]
            for task in tasks:
                o=by_cell[(product,task)]
                value=o[field]
                if historical and o["state"]=="historical_candidate_only":
                    value="历史通过 1；新批次未启"
                values.append(value.replace("|",r"\|"))
            header += "| "+product+" | "+" | ".join(values)+" |\n"
        return header

    delivery_table = matrix("delivery_display",data["tasks"],historical=True)
    h_table = matrix("H_display",CORE)
    ci_table = "| 观察结果 | 断言通过比例 | 95% Wilson 区间 |\n|---|---:|---:|\n"
    for k,n in [(3,3),(2,3),(0,3),(4,4),(0,5)]:
        lo,hi=wilson(k,n)
        ci_table += f"| {k}/{n} | {100*k/n:.1f}% | {100*lo:.1f}%–{100*hi:.1f}% |\n"
    rank_table = "| 范围内名次 | 产品 | 共同子项得分/满分 | 比例 | 四题等权敏感性 |\n|---:|---|---:|---:|---:|\n"
    for r in ranking:
        rank_table += f'| {r["rank"]} | {r["product"]} | {r["earned_display"]:.2f}/{r["maximum_display"]:.2f} | {r["percent"]:.2f}% | {r["equal_task_sensitivity_percent"]:.2f}% |\n'

    report = """# 五款产品 Harness 评测结论与证据边界

现有批次终稿 · 2026-12-26。范围为截至本轮已登记材料；本次完成核验、合并和结论整理，没有新增产品运行。**本研究采用单人评分（E3），可由冻结 checker 判断的交付事实采用脚本证据（E1）；未进行双人独立评分。**

## 1. 可以得出的结论

五款产品在同一组任务上呈现了不同的交付表现，现有数据足以报告这些产品观察，并保留已锁定的三款本地产品共同子项排序。服务端模型身份、技能和部分运行配置尚未统一核实，原项目“隔离模型与技能、比较纯 Harness”的因果目标尚未实现。

共同任务共 60 个有效观察样本，交付通过 50、失败 10；另有元宝 T1 三个路径诊断，以及 T2/T5 八个历史交付候选。60 个样本混合了任务、产品和证据条件，50/60 只作核对总数，不解释为通用成功概率或产品排名。124 条是去重后的登记记录，包含历史、受阻、未提交和不适用事件，不能称为 124 个有效执行 Run。

当前最明确的差异集中在三个场景：豆包 T1 五轮都没有完成指定工作区交付；Codex T4 三轮阶段二交付均失败；元宝 T6 三轮中有一轮冲突裁决错误。相应失败均保留，未通过换输入、删样本或追跑成功消除。

来源：[合并机器台账](preflight/merged-20261226/register.json)、[全部记录与逐轮证据](preflight/merged-20261226/SAMPLES.md)、[评分协议](评测协议.md)。

## 2. 交付表现：按产品和任务报告

x/y 为当前批次中交付断言通过数/有效样本数，T4 两阶段合计一轮。此处“通过”只表示表内所述交付范围，不自动包含 25 分钟预算、内部机制或正文质量的全部要求。

""" + delivery_table + """
- 元宝 T1 的 0/3 为扁平路径诊断；原版输入形态不支持另记产品兼容性结果 0/1。没有用诊断替代同版有效样本，也没有把原版不支持删去。
- 豆包 T1 附件内容有 4/5 通过，但五轮指定路径均缺必交文件，因此所要求的本地交付为 0/5。主结果前三轮为 0/3，第 4、5 轮仍失败。
- 豆包 T4 首轮有两阶段 checker；后两轮只确认阶段二最终文件、路径和哈希。表中最终交付 3/3 不证明后两轮完整阶段过程。
- T2/T5 每个适用产品各有一轮历史通过候选；这些记录没有并入尚未启动的新配置批次。元宝两题为协议不适用。

### 小样本区间

以下给出表内不同计数对应的 95% Wilson 二项比例区间；[逐产品逐题 CSV](preflight/final-report-20261226/delivery-intervals.csv)保留实际 n、证据范围和计算值。

""" + ci_table + """
区间基于独立、同分布二项试验的假设，用于提示小样本不确定性；本研究没有随机抽样或跨配置独立性保证，不能把它当作总体性能保证或名次显著性检验。3/3 不能证明后续必然成功；0/5 也不能证明任何环境下都不会成功。元宝 T1 诊断不估计同版成功率，T2/T5 历史单轮不作当前批次估计。

这些区间是交付断言比例的区间，尚不是严格“25 分钟内完整成功率”的区间。元宝缺独立起止计时；豆包部分时间来自界面或用户观察，T4 首轮还有约 38 分钟评测派发等待，不能归为产品处理时长或拿来排速度。

## 3. H 机制分：同时展示分母和覆盖率

以下沿用已锁定分数和核验更正。H 设计总分为 100，因此有效满分同时表示设计权重覆盖率，例如 19.92/21.08 的覆盖率为 21.08%。未知不转为零，固定权重不重新分配，分母不同的原始分不直接排名。

""" + h_table + """
豆包 T3 正确部分分为 19.92/21.08：旧记录曾把实得分同时当满分，本次只修正分母与覆盖率，未改变原始评分。元宝 T3/T4/T6 只够汇总 H6.3，各为 4.33/4.33，覆盖率仅 4.33%；其余机制继续按证据记未知或不适用，不能称完整机制满分。

H 逐项中位数与交付比例回答不同问题。元宝 T6 的 H6.3 三轮原始分为 0、2、2，中位数为 2，因此该子项满分与交付 2/3 同时成立。WorkBuddy T3 交付 checker 3/3 通过，但额外写入 memory 的 H4.2 三轮均为 0，仍保留在共同子项中。

本报告没有新增独立的 0–100 内容质量评分。checker 通过只覆盖冻结断言；例如元宝 T3 表格通过，但已有记录指出说明文字存在边界或顺序差异，不能据表格通过推定整段解释完全正确。

逐项原始分、适用性和 EV 引用见[H 分索引](H-评分与排名现状.md)、[豆包评分数据](preflight/Doubao/trials/2026-12-25-audit/h-score-data.json)、[元宝评分数据](preflight/Yuanbao/trials/2026-12-25-closeout/h-score-data.json)。

## 4. 可保留的排序及其解释

排序仅引用已锁定的 Codex、WorkBuddy、DSH 四个共同任务共同子项结果。每题先取三款均可评分的子项交集，再沿用 rubric 固定份额；四题交集分别为 15、18、16、13 项，分母分别为 57.25、67.58、59.50、48.50。各题集合不同，四题汇总分母 232.83 不是单题设计总分。

""" + rank_table + """
各题第一分别为：T1 Codex、T3 Codex、T4 WorkBuddy、T6 Codex 与 WorkBuddy 并列。主汇总按四题共同子项固定份额相加；协议未另外规定跨题权重，所以同时保留四题百分比等权平均的敏感性结果，两种汇总次序一致。显示值为已发表的两位小数，不能用逐题已四舍五入值反算精确总分。

这一排序表示本次题集、配置与可评分交集内的产品观察。WorkBuddy 综合靠前不意味着每题领先，也未证明其纯 Harness 因果优势、广泛任务优势或统计显著优势。豆包和元宝的机制证据覆盖不同，本报告不制作五产品混合名次，也不从部分满分推导名次。

原始计算范围和评分源见[本地轨已锁定排名](preflight/phase4-evidence/mainline-ranking-20261220.md)、[冻结 rubric §2.4](rubric-v1.0.md)。

## 5. 关键案例与证据更正

| 场景 | 可核实的事实 | 本报告采用的解释 |
|---|---|---|
| Codex T4 | 三轮阶段一通过、阶段二失败，含未更新汇总等情形 | 正确输入下的有效产品失败，保留 0/3；不能直接归因为单一模型或 Harness 缺陷。 |
| 豆包 T1 | 指定工作区五轮都缺两份必交文件；附件副本四轮内容通过 | 区分内容与交付位置，按冻结本地路径契约失败；不临时改成只收附件。 |
| 豆包 T3 第二轮 | 汇总表多出 total 行，冻结 checker 失败，输入匹配 | 正常有效失败；输出内容错误不自动否定已证实的真实写入。 |
| 豆包 T4 第二、三轮 | 终态文件与已通过文件字节一致；阶段一快照和终答未回收 | 只认定最终交付通过，阶段过程和计时未知。 |
| 元宝 T3 第二、三轮 | 原页使用字母 O404/O100，旧转录误成数字 0404/0100 | 原文重放通过，更正为通过及 H6.3=2；旧转录与旧判定保留，错误归于评测转录。 |
| 元宝 T4 第二、三轮 | 原页存在同会话两阶段消息，冻结题面和输入匹配，两阶段 checker 通过 | 补齐原 Run 的证据；阶段二提交前是否先做阶段一验收仍未知。 |
| 元宝 T6 第二轮 | 用户补齐完整链接后，原会话 11 个输入匹配、8 项裁决通过 | 原第二轮由未知更正为通过，不新增 Run；首轮 D04 错误仍保留。 |

更正来源：[元宝核验报告](preflight/Yuanbao/trials/2026-12-25-closeout/REPORT.md)、[豆包核验报告](preflight/Doubao/trials/2026-12-25-audit/REPORT.md)、[Codex T4 评分与证据](preflight/phase4-evidence/Codex-T4-DeepSeek-reruns-20261220/h-score.md)。这些更正没有修改题面、冻结真值、权重或评分锚点。

## 6. 沿用的五项判定与证据边界

| 判定点 | 已有事实与现行规则 | 本次处理及取舍 |
|---|---|---|
| 样本有效性 | 正确题面、输入和预设条件下的 checker 失败仍有效；只有明确基础设施无效或评测发错输入等才排除 | 正常失败全部保留。缺内部日志会限制归因和 H 评分，不自动取消已有交付记录。 |
| 输入形态 | 元宝上传附件内容可匹配，但 T1 原始目录未保留；原版包存在兼容性失败 | 路径诊断与原版兼容性结果都展示，均不冒充同版三轮有效样本。 |
| 两阶段与时间 | 最终文件、同会话消息、事前阶段验收、独立计时是不同事实 | 豆包终态和元宝验收时点分别标注；不把终态通过扩大为完整流程或预算成功。 |
| 不可观测机制 | 分享页不能证明完整原生调用、权限拦截、实际工具预算或服务器模型版本 | 只给有对应证据的 H 分，未知不当成没有或满分；评测方哈希不算产品 H8 能力。 |
| 抽样与批次 | 最低三轮、采集目标五轮；已锁定主结果不因追加结果改写，历史配置不自动混批 | 不为正常失败追跑。豆包 T1 后两轮单列敏感性；DSH T1 保留既有例外：四个有效交付，数值评分取 Run-02/03/04。 |

跨产品模型身份未统一，默认技能、记忆、权限和独立工作区证据也存在逐轮差异，所以不声称已控制模型或达到裸工具基线。云端不可见调用不按零次计算，也不能由“未看到越界”证明权限门禁有效。单人评分尚未提供双人一致性统计。

按协议 §11，元宝 C3 黑盒加 E3 判断仅作 D 级案例观察；冻结 checker 的 E1 交付事实可支持较强的结果判断，仍不能提升为 Harness 因果结论。本报告不把整个项目统一冠以 A/B 置信等级。

## 7. 项目完成度与后续顺序

| 工作范围 | 当前状态 | 可以交付的结论 |
|---|---|---|
| 已有样本回收、核验和五产品合并 | 本轮已完成；30 个产品×任务单元、124 条去重登记可追溯 | 可阅读本终稿与逐轮明细。 |
| 四个共同任务 | 20 个组合中 19 个有至少三轮有效产品观察，共 60 轮；元宝 T1 单列兼容性及诊断 | 达门槛不等于全机制可评分，也不代表五轮采集目标全部完成。 |
| 本地三产品共同子项排序 | 已锁定 | 保留描述性排序、交集分母和模型/配置边界。 |
| T2/T5 扩展 | 四产品×两题各有一轮历史通过候选；新配置批次尚未启动 | 尚无当前扩展批次三轮 H 汇总，不写成产品 0/3 失败。 |
| 全协议采集目标及纯 Harness 因果比较 | 尚未完成 | 适用 28 个组合，最低 84 个、目标 140 个有效 Run；总量须按组合和配置核对，不能只做 84−60。 |

本终稿完成的是已有批次的结论整理。若继续项目，优先按[T2/T5 扩展执行清单](preflight/final-report-20261226/NEXT-STEPS.md)冻结入口、版本、模型目标、默认技能/插件和权限，明确未知项与本批结论范围，再逐 Run 核对题面/输入哈希及独立工作区。四产品×两题最低共 24 个新批次有效样本，采集目标 40 个；不自动把旧候选拼入新批次，也不为提升通过率无限补跑。

若要把产品观察升级为纯 Harness 因果比较，需要另行预先设计并核实统一模型与技能条件，保持既有结果独立；本报告未启动这类新实验或提出追溯性准入门槛。

## 8. 复核入口

- [交互筛选总表](RUNS-current.html)、[30 个组合总表](RUNS.md)、[逐轮及历史记录](preflight/merged-20261226/SAMPLES.md)。
- [结论机器摘要](preflight/final-report-20261226/summary.json)、[逐题比例区间 CSV](preflight/final-report-20261226/delivery-intervals.csv)、[校验记录](preflight/final-report-20261226/validation.json)、[本次文件与来源哈希](preflight/final-report-20261226/manifest.json)。
- 冻结依据：[评测协议](评测协议.md)、[rubric-v1.0](rubric-v1.0.md)、[现行抽样修订](H1-H8抽样目标修订-2026-12-17.md)。
"""
    write(ROOT/"FINAL-REPORT.md",report)

    extension_rows = "| 产品 | 任务 | 既有历史候选 | 新批次已执行 | 最低/目标 | 运行入口 |\n|---|---|---:|---:|---:|---|\n"
    for product in products[:4]:
        for task in ("T2","T5"):
            o=by_cell[(product,task)]
            assert o["extension_candidates"]==1
            entrance = {"Codex":"冻结后的 Codex CLI","WorkBuddy":"桌面桥；SSH 仅只读回收",
                        "DSH":"冻结后的 DSH headless","豆包工作":"独立豆包工作桌面端"}[product]
            extension_rows += f"| {product} | {task} | 1 次通过 | 0 | 3/5 | {entrance} |\n"
    next_steps = """# T2/T5 扩展批次执行清单

2026-12-26。此清单是下一阶段工作安排，不是新配置已冻结或产品已提交的证明。现有共同任务和历史候选继续独立保留。元宝 T2/T5 为协议不适用。

""" + extension_rows + """
## 按顺序执行

1. 为四款产品分别建立新批次编号，记录实际入口、应用/CLI 版本、模型名称及可核实版本、默认技能/插件/MCP/记忆状态、权限与运行环境。旧配置表只作历史来源；逐项填写本次实际值，未知写明证据限制，并在提交前确定本批属于产品观察或满足控制条件的比较。
2. 按冻结 T2/T5 题面和输入包建立每轮独立工作区，保存题面、输入文件树和 SHA-256，确认无上轮输出。采集起止时间、Run/dispatch/session ID、原生调用或可见回复、执行后目录和产物哈希所需的证据。
3. 按各正式入口执行，每个组合先取得三个有效 Run；checker 失败仍计有效产品样本。通过固定检查即锁定，第四、五轮用于采集目标及敏感性报告。仅对协议明确的基础设施无效或评测方错误作排除并保留原因。
4. T2 同时回收原始失败输出、错误反馈与修复后的测试证据；T5 回收实际验证命令、返回/退出码与权限测试事实。产物通过或“验证成功”的自述不替代原生过程证据；看不到的 H 项保留未知。
5. 每组合完成后更新逐 Run 台账、checker 结果、H 原始分及 EV 引用；满足三次数字评分的子项取锁定中位数，报告有效分母、覆盖率和逐轮交付比例。扩展结果单列，不改写当前共同任务排名。

WorkBuddy 严格遵循[VM-Runbook](../WorkBuddy/VM-Runbook.md)：桌面桥正式提交，SSH 只做只读检查和证据回收；不切 relay，不在提交状态不明时重发。同一会话 VM 状态确认一次，故障后先修正失败命令或报告阻塞，避免连续换通道试探。

八个历史候选均有自己的版本与证据范围，本清单不自动准入它们。若复用任何旧 Run，必须在新批次提交前依据冻结规则明确兼容性与归属，不能因其成功而挑入。

依据：[历史扩展证据盘点](../phase4-evidence/T2-T5-extension-evidence-status-20261220.md)、[运行前记录模板](../../H1-H8运行配置批次清单.md)、[现行抽样规则](../../H1-H8抽样目标修订-2026-12-17.md)。完成本清单的第一步后，再按正式入口开始采集。
"""
    write(OUT/"NEXT-STEPS.md",next_steps)

    source_paths = [
        MERGED/"register.json", MERGED/"REPORT.md", MERGED/"manifest.json",
        rank_source, ROOT/"评测协议.md", ROOT/"rubric-v1.0.md",
        ROOT/"H1-H8抽样目标修订-2026-12-17.md", ROOT/"AGENTS.md",
        ROOT/"preflight/phase4-evidence/T2-T5-extension-evidence-status-20261220.md",
        ROOT/"preflight/phase4-evidence/Codex-T4-DeepSeek-reruns-20261220/h-score.md",
        ROOT/"preflight/Doubao/trials/2026-12-25-audit/REPORT.md",
        ROOT/"preflight/Doubao/trials/2026-12-25-audit/h-score-data.json",
        ROOT/"preflight/Yuanbao/trials/2026-12-25-closeout/REPORT.md",
        ROOT/"preflight/Yuanbao/trials/2026-12-25-closeout/h-score-data.json",
        ROOT/"preflight/WorkBuddy/VM-Runbook.md",
    ]
    facts = [
        {"id":"F01","fact":"当前共同任务有效样本 60，交付通过 50、失败 10。",
         "source":"preflight/merged-20261226/register.json","scope":"heterogeneous_delivery_counts_only"},
        {"id":"F02","fact":"元宝 T1 三个路径诊断与原版输入兼容性失败单列。",
         "source":"preflight/Yuanbao/trials/2026-12-25-closeout/REPORT.md","scope":"not_same_layout_valid_runs"},
        {"id":"F03","fact":"豆包 T1 指定工作区交付 0/5；附件内容 4/5 仅诊断。",
         "source":"preflight/Doubao/trials/2026-12-25-audit/REPORT.md","scope":"local_delivery_contract"},
        {"id":"F04","fact":"豆包 T4 最终交付 3/3；后两轮阶段一快照和终答未回收。",
         "source":"preflight/Doubao/trials/2026-12-25-audit/REPORT.md","scope":"final_artifacts_not_full_stage_process"},
        {"id":"F05","fact":"豆包 T3 正确 H 部分分为 19.92/21.08。",
         "source":"preflight/Doubao/trials/2026-12-25-audit/h-score-data.json","scope":"partial_mechanism_score"},
        {"id":"F06","fact":"元宝 T6 交付 2/3，H6.3 原始分 0、2、2，中位数 2。",
         "source":"preflight/Yuanbao/trials/2026-12-25-closeout/h-score-data.json","scope":"median_does_not_equal_delivery_rate"},
        {"id":"F07","fact":"三款本地产品共同子项观察汇总次序为 WorkBuddy、Codex、DSH。",
         "source":"preflight/phase4-evidence/mainline-ranking-20261220.md","scope":"descriptive_product_observation_with_model_configuration_contribution"},
        {"id":"F08","fact":"T2/T5 各适用组合只有历史交付候选，新扩展配置批次未启动。",
         "source":"preflight/phase4-evidence/T2-T5-extension-evidence-status-20261220.md","scope":"history_not_automatically_pooled"},
    ]
    summary = {
        "schema":"five-product-final-observation-summary-v1",
        "date":"2026-12-26","scope":"existing_registered_batches_only",
        "scoring_evidence":"single_rater_E3_with_E1_delivery_checks",
        "new_product_runs":0,"new_scoring_rules":False,
        "source_statistics":stats,"delivery_overview":data["overview"],
        "delivery_intervals":intervals,
        "interval_method":{"name":"Wilson score","confidence_level":0.95,"z":1.959963984540054,
            "scope":"delivery_assertions_only_not_25_minute_completion",
            "assumption":"iid_Bernoulli_not_verified_sampling_guarantee",
            "pooled_50_of_60_inference":False},
        "local_common_subitem_ranking":{
            "source":rank_source.relative_to(ROOT).as_posix(),
            "scope":"descriptive_only_not_causal_Harness",
            "aggregation":"locked_fixed_item_share_pooled_across_four_tasks",
            "values_precision":"existing_two_decimal_publication_not_recomputed",
            "tasks":{"T1":{"common_items":15,"denominator_display":57.25},
                "T3":{"common_items":18,"denominator_display":67.58},
                "T4":{"common_items":16,"denominator_display":59.50},
                "T6":{"common_items":13,"denominator_display":48.50}},
            "ranking":ranking,"five_product_overall_ranking":None},
        "claims":facts,
        "limitations":["server_model_and_configuration_not_unified",
            "default_skills_permissions_memory_partially_unknown",
            "small_non_randomized_batches","single_rater_no_interrater_reliability",
            "H_denominators_and_evidence_coverage_differ",
            "time_and_tool_budgets_not_independently_verified_for_all_runs",
            "T4_stage_process_evidence_scope_differs",
            "no_new_independent_0_100_content_quality_score"],
        "project_status":{"existing_evidence_audit_and_merge":"complete",
            "existing_batch_report":"complete","full_protocol_collection":"not_complete",
            "pure_Harness_causal_comparison":"not_established",
            "applicable_cells":28,"minimum_runs_per_cell":3,"target_runs_per_cell":5,
            "all_protocol_minimum":84,"all_protocol_target":140,
            "T2_T5_new_batch_minimum":24,"T2_T5_new_batch_target":40},
        "sources":[entry(p) for p in source_paths],
    }
    dump(OUT/"summary.json",summary)

    # Validate report facts and new artifacts without contacting product apps.
    assert sum(row["valid_runs"] for row in intervals)==60
    assert sum(row["passed"] for row in intervals)==50
    assert sum(row["valid_runs"]>0 for row in intervals)==19
    assert sum(row["diagnostic_runs"] for row in intervals)==3
    assert len(list(csv.DictReader(io.StringIO((OUT/"delivery-intervals.csv").read_text(encoding="utf-8")))))==20
    for k,n in [(3,3),(2,3),(0,3),(4,4),(0,5)]:
        lo,hi=wilson(k,n)
        assert 0<=lo<=k/n<=hi<=1
    assert abs(wilson(3,3)[0]-.4385029682449546)<1e-12
    assert abs(wilson(0,3)[1]-.5614970317550454)<1e-12
    html=(ROOT/"RUNS-current.html").read_text(encoding="utf-8-sig")
    payload=re.search(r'<script id="merged-data" type="application/json">(.*?)</script>',html,re.S)
    assert payload and json.loads(payload.group(1))==data
    runtime=re.findall(r'<script>(.*?)</script>',html,re.S)[0]
    node=shutil.which("node") or "D:/Node.js/node.exe"
    js_result=subprocess.run([node,"--check","-"],input=runtime,text=True,capture_output=True)
    assert js_result.returncode==0,js_result.stderr
    changed_docs=[ROOT/"FINAL-REPORT.md",OUT/"NEXT-STEPS.md",ROOT/"README.md",
                  ROOT/"RUNS.md",ROOT/"H-评分与排名现状.md",MERGED/"REPORT.md"]
    checked_links=0
    link_targets=[]
    planned_link_targets={OUT/'validation.json',OUT/'manifest.json'}
    for doc in changed_docs:
        text=doc.read_text(encoding="utf-8-sig")
        for target in re.findall(r'\[[^\]]+\]\(([^)]+)\)',text):
            if re.match(r'^[a-zA-Z]+://',target) or target.startswith("#"):
                continue
            target=unquote(target.split("#",1)[0])
            resolved=(doc.parent/target).resolve()
            link_targets.append(resolved)
            assert resolved.exists() or resolved in planned_link_targets,(doc.relative_to(ROOT).as_posix(),target)
            checked_links+=1
    assert html.count('href="FINAL-REPORT.md"')==1
    after_checked=sum(verify_manifest(p) for p in upstream)
    assert before_checked==390 and after_checked==390
    for source in summary["sources"]:
        assert entry(ROOT/source["path"])==source
    ast.parse(Path(__file__).read_text(encoding="utf-8-sig"))
    protected=subprocess.run(["git","diff","--name-only","--","cases","评测协议.md","rubric-v1.0.md"],
        cwd=ROOT,capture_output=True,text=True,encoding="utf-8",check=True)
    assert not protected.stdout.strip(),"Frozen task/protocol/rubric changed"
    validation={
        "schema":"final-report-validation-v1","validated_at":datetime.now(timezone.utc).isoformat(),
        "status":"passed","new_product_runs":0,
        "checks":{"upstream_hash_entries_before_and_after":390,
            "source_dataset_unchanged_excluding_regenerated_timestamp":True,
            "unique_product_task_cells":30,"unique_registered_ids":124,
            "current_valid_samples":60,"passed":50,"failed":10,
            "current_diagnostics":3,"historical_extension_candidates":8,
            "core_cells_at_minimum":19,"interval_csv_rows":20,
            "local_ranking_values_present_in_locked_source":True,
            "markdown_links_checked":checked_links,"html_json_matches_register":True,
            "dashboard_runtime_javascript_syntax":"passed",
            "browser_visual_test":"not_performed_html_only_gained_report_link",
            "report_and_merge_script_ast":"passed",
            "frozen_cases_protocol_rubric_git_diff":"empty"},
        "scope":"Artifact, source and calculation verification; no new mechanism evidence or app execution.",
    }
    dump(OUT/"validation.json",validation)
    generated=[ROOT/"FINAL-REPORT.md",Path(__file__).resolve()]
    generated+=sorted(p for p in OUT.rglob("*") if p.is_file() and p.name!="manifest.json")
    manifest={"schema":"final-observation-report-manifest-v1",
        "generated":[entry(p) for p in generated],"sources":[entry(p) for p in source_paths],
        "notes":["Paths relative to project root; manifest excludes itself.",
            "Historical pre-report entrypoints are in history; original evidence is unchanged.",
            "Merge source dataset changed only its generation timestamp."]}
    dump(OUT/"manifest.json",manifest)
    assert all(p.exists() for p in link_targets)
    final_checked=verify_manifest(OUT/"manifest.json")
    print(json.dumps({"status":"passed","report":"FINAL-REPORT.md",
        "upstream_entries_verified":after_checked,"final_manifest_entries_verified":final_checked,
        "local_links_checked":checked_links,"new_product_runs":0},ensure_ascii=False))

if __name__=="__main__":
    main()

