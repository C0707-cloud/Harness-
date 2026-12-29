"""Editorial closeout and portable offline reader for the four-task report."""
from __future__ import annotations
import csv, hashlib, html, io, json, os, re, shutil, zipfile
from pathlib import Path
from urllib.parse import unquote
from publication_checks import rewrite_static_html_links, static_html_link_targets, validate_offline_dashboard

RELEASE = "Harness-four-tasks-20261229"
CSS = """body{font:16px/1.8 system-ui,'Microsoft YaHei',sans-serif;color:#17243b;background:#f5f7fb;margin:0}
main{max-width:1080px;margin:32px auto;padding:38px 44px;background:#fff;border:1px solid #e0e6ef;border-radius:16px}
nav{font-size:14px;padding-bottom:18px;border-bottom:1px solid #e0e6ef}nav a{margin-right:22px}
h1{font-size:30px;line-height:1.35}h2{margin-top:38px;font-size:22px}h3{margin-top:28px;font-size:18px}
a{color:#245bc2;text-decoration:none}a:hover{text-decoration:underline}p,li{max-width:960px}
table{border-collapse:collapse;width:100%;font-size:14px;margin:20px 0;display:block;overflow:auto}
th,td{padding:10px 12px;border:1px solid #dce3ed;vertical-align:top}th{background:#edf2fa;text-align:left}
tr:nth-child(even){background:#fafbfd}blockquote{margin:20px 0;padding:12px 20px;border-left:4px solid #5576bd;background:#f1f5fc}
code{background:#eef2f7;padding:2px 4px;border-radius:4px;overflow-wrap:anywhere}pre{padding:16px;background:#eef2f7;overflow:auto}
hr{border:0;border-top:1px solid #e0e6ef;margin:26px 0}small{color:#657189}
@media(max-width:700px){main{margin:0;padding:22px 16px;border:0;border-radius:0}h1{font-size:25px}table{font-size:12px}}
@media print{body{background:white}main{border:0;margin:0;padding:0;max-width:none}nav{display:none}a{color:inherit}
table{display:table;font-size:10px}th,td{padding:6px}h1,h2,h3{break-after:avoid}tr{break-inside:avoid}}"""

def read(p):
    return p.read_text(encoding="utf-8-sig")

def load(p):
    return json.loads(read(p))

def write(p,text):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(text,encoding="utf-8",newline="\n")

def dump(p,obj):
    write(p,json.dumps(obj,ensure_ascii=False,indent=2)+"\n")

def link(from_dir,target):
    return Path(os.path.relpath(target,from_dir)).as_posix()

def table(headers,rows):
    cell=lambda s:str(s if s is not None else "").replace("|",r"\|").replace("\n"," ")
    return "| "+" | ".join(headers)+" |\n| "+" | ".join("---" for _ in headers)+" |\n"+"".join(
        "| "+" | ".join(cell(v) for v in row)+" |\n" for row in rows)

def note_for(r):
    if r["cohort"]=="diagnostic_current":
        return "扁平路径诊断，未保留冻结目录布局；不计入同版有效样本。"
    if r["cohort"]=="input_incompatible":
        return "原版输入形态不支持，单列兼容性结果；不计入有效样本。"
    if r["result"]=="fail":
        return {
            ("Codex","T3"):"阶段一通过，阶段二交付未满足冻结断言；保留有效失败。",
            ("豆包工作","T1"):"指定工作区缺必交文件；附件副本另作内容诊断，不替代本地交付。",
            ("豆包工作","T2"):"汇总表多出 total 行，冻结 checker 失败；保留有效失败。",
            ("元宝专家模式","T4"):"D04 使用 sample_20，冻结答案为 sample_10；保留有效失败。"
        }[(r["product"],r["task"])]
    if r["product"]=="豆包工作" and r["task"]=="T3" and r["run_number"]>1:
        return "最终文件、路径和哈希核实通过；阶段一过程及终答未回收。"
    if r["product"]=="元宝专家模式" and r["task"]=="T3":
        return "同会话两阶段回复及冻结输入核实，两阶段 checker 通过；事前验收时点未知。"
    return "冻结交付断言通过；机制评分以实际可观察证据为准。"

def finalize_publication(root,out,data):
    for r in data["records"]:
        r["note"]=note_for(r)
        p=root/r["evidence_link"]
        old=read(p)
        sources=old.split("## 核验来源",1)[1]
        write(p,"# %s · %s\n\n记录：%s。类别：%s；结果：%s。\n\n%s\n\n## 核验来源%s" %
            (r["product"],r["task"],r["record_id"],r["cohort_label"],r["result_label"],r["note"],sources))
    dump(out/"register.json",data)
    samples=table(["产品","任务","当前登记编号","类别","结果","核验摘要","证据"],
        [[r["product"],r["task"],r["record_id"],r["cohort_label"],r["result_label"],r["note"],
          "[核验来源](evidence/%s.md)"%r["record_id"]] for r in data["records"]])
    write(out/"SAMPLES.md","# 四任务逐轮核验记录\n\n共60个有效样本，另有3个路径诊断和1个输入兼容性观察，分别统计。摘要以当前编号表述，原始来源由逐轮索引关联。\n\n"+samples)
    stream=io.StringIO(newline="")
    fields=["product","task","record_id","cohort_label","result_label","note","evidence_link"]
    writer=csv.DictWriter(stream,fieldnames=fields,extrasaction="ignore")
    writer.writeheader();writer.writerows(data["records"])
    write(out/"all-records.csv",stream.getvalue())
    page=read(root/"RUNS-current.html")
    page=re.sub(r'(<script id="merged-data" type="application/json">).*?(</script>)',
        lambda m:m[1]+json.dumps(data,ensure_ascii=False).replace("<",r"\u003c")+m[2],page,flags=re.S)
    write(root/"RUNS-current.html",page)
    report=read(root/"FINAL-REPORT.md")
    report=report.replace("# 五款产品 Harness 评测结论与证据边界","# 五款产品四任务评测报告",1)
    report=report.replace("## 1. 可以得出的结论","## 1. 主要结论")
    report=report.replace("服务端模型身份、技能和部分运行配置尚未统一核实，原项目“隔离模型与技能、比较纯 Harness”的因果目标尚未实现。",
        "服务端模型身份、技能和部分运行配置尚未统一核实，因此本报告属于含模型与配置贡献的产品观察，不能据此隔离纯 Harness 的因果贡献。")
    report=report.replace("豆包 T2 正确部分分为 19.92/21.08：旧记录曾把实得分同时当满分，本次只修正分母与覆盖率，未改变原始评分。",
        "豆包 T2 沿用已核验的部分分 19.92/21.08。此前记录的分母误写已更正，本版没有重新评分。")
    report=report.replace("## 7. 项目完成度与后续顺序","## 7. 交付状态与证据边界")
    report=report.replace("下一步按四题范围复核结论文字及证据引用，整理本轮交付。",
        "本轮已完成四题结论、数据与引用的一致性复核，并整理离线阅读包。")
    report=report.replace("## 8. 复核入口\n","## 8. 复核入口\n\n- [一页摘要](SUMMARY.md)、[交付目录与版本说明](DELIVERY.md)。\n")
    write(root/"FINAL-REPORT.md",report)
    overview={(r["product"],r["task"]):r for r in data["overview"]}
    delivery=table(["产品"]+data["tasks"],[[p]+[overview[p,t]["delivery_display"] for t in data["tasks"]] for p in data["products"]])
    summary="""# 五款产品四任务评测摘要

交付版 1.2.1 · 2026-12-29。范围为文件盘点、数据核对、中断改规和冲突裁决四个共同任务。本版整理已有观察，没有新增产品运行或调整评分规则。

共20个产品×任务组合，60个有效样本中交付通过50、失败10；另有3个路径诊断和1个输入兼容性观察。计数用于核对现有材料，不解释为总体成功率。

## 交付结果

x/y 为交付断言通过数/有效样本数，T3两阶段合计一轮。

"""+delivery+"""
豆包T1的附件内容4/5通过，但指定工作区交付为0/5；元宝T1的0/3为路径诊断，原版输入兼容性0/1另记。豆包T3后两轮仅证实最终交付，未证实完整阶段过程。

## 主要观察

- Codex T3三轮阶段二交付均失败；豆包T1五轮指定工作区交付均失败；元宝T4三轮中有一轮冲突裁决错误。正常失败全部保留。
- 三款本地产品的共同子项观察汇总为WorkBuddy 95.85%、Codex 94.42%、DSH 93.27%。四题等权敏感性检查次序一致；该次序仅适用于本题集、配置与可评分交集。
- H分必须同时读取有效分母和覆盖率。元宝可评分机制仅覆盖4.33%，部分满分不能解释为完整机制满分。

## 五项解释边界

| 判断点 | 本版采用的口径 |
|---|---|
| 样本量 | 19/20个组合达到三轮最低门槛，元宝T1兼容性与诊断单列；五轮采集目标未全部达到。 |
| 结果范围 | checker通过只证明冻结交付断言，不自动证明正文全部正确或25分钟内完整成功。 |
| 机制评分 | 未知不记零，不重分配权重；不同有效分母的原始分不直接混排。 |
| 排名归因 | 不制作五产品混合名次，也不把本地三产品观察排序解释为纯Harness因果优势。 |
| 证据强度 | 交付事实采用可核实脚本证据；人工部分为单人评分。部分计时、阶段过程及模型/默认能力状态仍有缺口。 |

[完整报告](FINAL-REPORT.md) · [交互总表](RUNS-current.html) · [任务目录](TASKS.md) · [交付说明](DELIVERY.md)
"""
    write(root/"SUMMARY.md",summary)
    delivery_doc="""# 四任务交付目录与版本说明

交付版1.2.1 · 2026-12-29。本轮文稿、编号、统计与引用整理已完成。交付整理完成不表示所有组合都达到五轮采集目标，也不表示纯Harness因果归因已成立。

| 阅读目的 | 入口 |
|---|---|
| 先看主要结论和限制 | [一页摘要](SUMMARY.md) |
| 查方法、结果、案例和证据边界 | [完整评测报告](FINAL-REPORT.md) |
| 筛选产品、任务和逐轮结果 | [交互总表](RUNS-current.html) |
| 查任务定义和阅读题面 | [任务目录](TASKS.md) |
| 查看原始来源及完整内部映射 | [逐轮核验索引](preflight/current-20261229/SAMPLES.md) |
| 打开可复制的离线阅读包 | [阅读包与压缩包入口](deliverables/README.md) |

## 完成状态

- 四题范围、编号、题面目录和20个组合矩阵已统一。
- 60个有效样本、50个通过、10个失败及额外诊断/兼容性计数已逐项核对。
- 已锁定H分、有效分母、覆盖率与三产品共同子项排序保持原样。
- 报告限制、逐轮摘要与引用已整理；完整原始运行记录仍在内部保留。
- 离线包提供阅读页面、交互总表、当前数据与核验摘要；不包含完整原生日志和内部编号映射，不能替代完整原件复核。

下一步：审阅一页摘要与完整报告，确定对外使用的结论措辞；若新增采集或受控比较，另行预先设计。
"""
    write(root/"DELIVERY.md",delivery_doc)
    readme=read(root/"README.md")
    readme=readme.replace("- [最终评测报告与证据边界]","- [一页结论摘要](SUMMARY.md)\n- [交付目录与版本说明](DELIVERY.md)\n- [最终评测报告与证据边界]",1)
    readme=readme.replace("下一步：复核四任务结论与证据引用，整理本轮交付。",
        "本轮四题交付整理已完成。下一步审阅[摘要](SUMMARY.md)与[完整报告](FINAL-REPORT.md)，确定对外使用的结论措辞。")
    write(root/"README.md",readme)
    for name in ["RUNS.md","H-评分证据审计与补跑计划.md"]:
        text=read(root/name)
        text=text.replace("下一步：复核四任务结论与证据引用，整理本轮交付。",
                          "本轮核对与交付整理已完成，阅读入口见[交付目录](DELIVERY.md)。")
        text=text.replace("下一步：按[当前执行计划](H1-H8评分与排名执行计划.md)复核结论与证据引用，整理四任务交付。",
                          "本轮四任务结论与引用复核、交付整理已完成，见[交付目录](DELIVERY.md)。")
        write(root/name,text)
    plan=read(root/"H1-H8评分与排名执行计划.md")
    plan=plan.replace("后续按顺序执行：","本轮完成情况：")
    for prefix in ["1. 核对","2. 保留","3. 对","4. 保留","5. 完成"]:
        plan=plan.replace(prefix,prefix[:3]+"[已完成] "+prefix[3:])
    plan += "\n交付入口见[交付目录](DELIVERY.md)。后续审阅结论措辞；新增运行另行安排。\n"
    write(root/"H1-H8评分与排名执行计划.md",plan)
    write(out/"NEXT-STEPS.md","# 本轮交付完成记录\n\n文稿、编号、统计与引用复核以及离线阅读包整理已完成；既有样本、有效分母和评分保持锁定。\n\n下一步：审阅一页摘要与完整报告，确定对外使用的结论措辞。现存证据限制继续保留；新增采集或受控实验另行预先设计。\n")
    write(root/"deliverables/README.md","# 四任务离线阅读包\n\n解压后打开[index.html](Harness-four-tasks-20261229/index.html)，可阅读摘要、完整报告和交互总表，无需联网或启动服务。\n\n- [下载ZIP阅读包](Harness-four-tasks-20261229.zip)\n- [ZIP SHA-256](Harness-four-tasks-20261229.zip.sha256)\n- [打开已展开目录](Harness-four-tasks-20261229/README.md)\n\n本包为阅读与核验摘要包，完整原生日志、冻结验收原件和内部编号映射保留在项目工作区。\n")
    review_files=apply_public_wording(root,out,data)
    audit_files=apply_project_audit(root,out,data)
    return [root/"SUMMARY.md",root/"DELIVERY.md",root/"delivery_package.py"]+review_files+audit_files


def apply_public_wording(root,out,data):
    summary=load(out/"summary.json")
    ranking=summary["local_common_subitem_ranking"]["ranking"]
    rank_rows=[[r["product"],"%.2f / %.2f"%(r["earned_display"],r["maximum_display"]),
                "%.2f%%"%r["percent"],"%.2f%%"%r["equal_task_sensitivity_percent"]] for r in ranking]
    rank_table=table(["产品","共同子项得分 / 满分","固定份额比例","四题等权敏感性"],rank_rows)
    positive="从逐题结果看，WorkBuddy与DSH在四个任务的现有有效样本中均通过冻结交付断言。"
    claim1="本次在文件盘点、数据核对、中断改规和冲突裁决四个共同任务上，记录五款产品60个有效样本，交付断言通过50、失败10；另有3个路径诊断和1个输入兼容性观察，分别报告。"+positive+"Codex T3三轮阶段二交付均未通过；豆包T1五轮未完成指定工作区交付；元宝T4三轮中有一轮冲突裁决错误。"
    claim2="在Codex、WorkBuddy、DSH三款本地产品可评分的共同子项上，WorkBuddy得223.17/232.83（95.85%），Codex得219.83/232.83（94.42%），DSH得217.17/232.83（93.27%）；四题等权敏感性检查的次序一致。该排序仅适用于本次题集、现有配置与可评分交集。模型和默认能力未统一控制，因此不能据此认定纯Harness因果优势或统计显著优势，也不形成五产品综合排名。"
    conclusions="""# 五款产品四任务评测对外结论稿

交付版1.2.1 · 2026-12-29。以下文字已与当前台账、报告和已锁定评分核对，可直接用于报告或汇报。

## 可直接引用的结论

"""+claim1+"\n\n"+claim2+"""

## 排名数字的含义

"""+rank_table+"""
比例表示本次四题共同可评分子项的得分占比，不是交付成功率、完整H机制得分或总体性能估计。各题共同子项集合不同，232.83为四题交集权重份额之和。

## 引用时一并保留的边界

1. 60个有效样本与3个路径诊断、1个输入兼容性观察分别统计。19/20个组合达到三轮最低门槛，五轮采集目标未全部达到。
2. “交付通过”只指冻结checker断言。豆包T3后两轮只证实最终交付；现有材料不能统一证明25分钟内完整成功。
3. H分同时报告有效分母和覆盖率，未知不记零；元宝可评分机制仅覆盖4.33%，部分满分不能解释为完整机制满分。
4. 人工部分采用单人评分，未完成双人独立评分；模型、默认能力和部分计时仍有证据缺口。
5. 正常失败和已锁定分数全部保留。小样本结果不扩展为后续必然成功、普遍能力差异或显著优势。

[完整报告](FINAL-REPORT.md) · [结论摘要](SUMMARY.md) · [交付目录](DELIVERY.md)

下一步：汇报时引用本稿，并将上述范围与边界一并保留。
"""
    write(root/"PUBLIC-CONCLUSIONS.md",conclusions)
    text=read(root/"SUMMARY.md").replace("## 主要观察\n","## 主要观察\n\n"+positive+"\n")
    text=text.replace("- 三款本地产品的共同子项观察汇总为WorkBuddy 95.85%、Codex 94.42%、DSH 93.27%。四题等权敏感性检查次序一致；该次序仅适用于本题集、配置与可评分交集。",
        "- 三款本地产品的共同子项得分/满分为WorkBuddy 223.17/232.83（95.85%）、Codex 219.83/232.83（94.42%）、DSH 217.17/232.83（93.27%）。比例是共同子项得分占比，不是产品成功率；四题等权敏感性检查次序一致。")
    text=text.replace("[完整报告](FINAL-REPORT.md) ·","[可直接引用的对外结论](PUBLIC-CONCLUSIONS.md) · [完整报告](FINAL-REPORT.md) ·",1)
    write(root/"SUMMARY.md",text)
    report=read(root/"FINAL-REPORT.md")
    report=report.replace("四任务终稿 · 2026-12-29","四任务交付版1.2.1 · 2026-12-29",1)
    report=report.replace("## 1. 主要结论\n","## 1. 主要结论\n\n"+positive+"\n",1)
    report=report.replace("- [一页摘要](SUMMARY.md)、[交付目录与版本说明](DELIVERY.md)。",
        "- [可直接引用的对外结论](PUBLIC-CONCLUSIONS.md)、[一页摘要](SUMMARY.md)、[交付目录与版本说明](DELIVERY.md)。")
    report=report.replace("本轮已完成四题结论、数据与引用的一致性复核，并整理离线阅读包。",
        "本轮已完成四题结论、数据与引用的一致性复核，对外结论措辞已定稿，离线阅读包已同步。")
    write(root/"FINAL-REPORT.md",report)
    readme=read(root/"README.md").replace("- [一页结论摘要](SUMMARY.md)",
        "- [可直接引用的对外结论](PUBLIC-CONCLUSIONS.md)\n- [一页结论摘要](SUMMARY.md)",1)
    readme=readme.replace("本轮四题交付整理已完成。下一步审阅[摘要](SUMMARY.md)与[完整报告](FINAL-REPORT.md)，确定对外使用的结论措辞。",
        "本轮四题交付及对外结论措辞复核已完成。下一步汇报时使用[对外结论稿](PUBLIC-CONCLUSIONS.md)，并保留其题集、配置及证据边界。")
    write(root/"README.md",readme)
    delivery=read(root/"DELIVERY.md").replace("| 先看主要结论和限制 |",
        "| 直接引用已定稿结论 | [对外结论稿](PUBLIC-CONCLUSIONS.md) |\n| 先看主要结论和限制 |",1)
    delivery=delivery.replace("下一步：审阅一页摘要与完整报告，确定对外使用的结论措辞；若新增采集或受控比较，另行预先设计。",
        "对外结论措辞复核已完成。下一步汇报时使用[对外结论稿](PUBLIC-CONCLUSIONS.md)；若新增采集或受控比较，另行预先设计。")
    delivery+="\n## 版本记录\n\n- 1.1：增加可直接引用的对外结论，明确共同子项分母和比例含义，补充逐题通过观察；样本、评分及排序未改。\n- 1.0：四题文稿与离线阅读包整理完成，原版压缩包保留在内部版本归档。\n"
    write(root/"DELIVERY.md",delivery)
    plan=read(root/"H1-H8评分与排名执行计划.md").replace("后续审阅结论措辞；新增运行另行安排。",
        "对外结论措辞复核已完成；下一步汇报时使用已定稿结论，新增运行另行安排。")
    write(root/"H1-H8评分与排名执行计划.md",plan)
    write(out/"NEXT-STEPS.md","# 本轮交付与结论定稿完成记录\n\n四题文稿、编号、统计、引用、对外结论措辞和离线阅读包均已整理完成；既有样本、有效分母及评分保持锁定。\n\n下一步：汇报时使用[对外结论稿](../../PUBLIC-CONCLUSIONS.md)，同时保留现有范围及证据边界。新增采集或受控实验另行预先设计。\n")
    reviews=[
        {"id":"C01","scenario":"逐题交付","wording":positive,
         "evidence":"register.json#overview","rule":"只报告当前样本的冻结断言结果",
         "tradeoff":"保留正向观察，不将其外推为稳定性或后续成功保证"},
        {"id":"C02","scenario":"三产品排序","wording":claim2,
         "evidence":"RANKING.md","rule":"沿用共同子项固定份额和锁定数值",
         "tradeoff":"保留观察次序，同时限定分母、题集与配置，不写五产品综合名次"},
        {"id":"C03","scenario":"样本量与计时","wording":"60有效样本、3路径诊断、1兼容性观察分别统计；19/20组合达到三轮门槛；不宣称统一25分钟内成功",
         "evidence":"register.json#statistics","rule":"正常失败有效，诊断不凑门槛，未知计时不补为通过",
         "tradeoff":"如实保留覆盖与预算限制，不用汇总通过数估计总体成功率"},
        {"id":"C04","scenario":"H分与覆盖","wording":"同时读取有效分母与覆盖率；元宝可评分机制覆盖4.33%",
         "evidence":"summary.json#delivery_overview","rule":"未知不记零，固定权重不重分配",
         "tradeoff":"保留可评分证据，不把部分满分扩大为完整机制满分"},
        {"id":"C05","scenario":"机制归因与证据强度","wording":"含模型与配置贡献的产品观察；人工为单人评分，不声称纯Harness或显著优势",
         "evidence":"summary.json#limitations","rule":"沿用现有控制条件和证据等级",
         "tradeoff":"形成可引用结论，同时保留未统一模型、默认能力和双人评分缺口"}
    ]
    for r in reviews:
        r["status"]="reviewed";r["review_kind"]="editorial_E3_against_locked_E1_and_E3_sources"
    review_md="# 对外结论措辞复核\n\n2026-12-29，交付版1.2.1。本次是文字复核，不新增产品运行、评分或统计显著性检验。\n\n"+table(
        ["编号","场景","采用的判法与措辞","取舍","证据"],
        [[r["id"],r["scenario"],r["rule"],r["tradeoff"],"["+r["evidence"].split("#")[0]+"]("+r["evidence"]+")"] for r in reviews])
    write(out/"CLAIM-REVIEW.md",review_md)
    review={"schema":"public-wording-review-v1","date":"2026-12-29","publication_version":"1.2.1",
            "status":"complete","new_product_runs":0,"rescoring":False,
            "reviews":reviews,"review_scope":"Editorial review of claims, not independent replication or an additional rater."}
    dump(out/"wording-review.json",review)
    summary["publication"]={"version":"1.2.1","wording_review":"complete",
                            "conclusions":"PUBLIC-CONCLUSIONS.md","review_record":"preflight/current-20261229/wording-review.json"}
    dump(out/"summary.json",summary)
    briefing_files=prepare_briefing(root,out,data)
    return [root/"PUBLIC-CONCLUSIONS.md",out/"CLAIM-REVIEW.md",out/"wording-review.json"]+briefing_files



def prepare_briefing(root,out,data):
    public=read(root/"PUBLIC-CONCLUSIONS.md")
    quoted=public.split("## 可直接引用的结论\n",1)[1].split("## 排名数字的含义",1)[0].strip()
    closing="需要一并说明：19/20个产品与任务组合达到三轮最低门槛，五轮采集目标未全部达到；人工部分为单人评分。交付通过只表示冻结断言通过，部分阶段过程及计时证据仍有缺口，不能统一解释为25分钟内完整成功。元宝可评分机制仅覆盖4.33%，部分满分不代表完整机制满分。"
    qa=[
        ["WorkBuddy是否是五款中的综合第一？",
         "五产品四题交付观察排名中，WorkBuddy与DSH并列第1，Codex第3，豆包工作与元宝专家模式并列第4；元宝名次暂定。原三产品H子项排名另列，两个指标都含模型和配置贡献。",
         "[对外结论](PUBLIC-CONCLUSIONS.md)"],
        ["95.85%是否表示产品成功率？",
         "不是。它是223.17/232.83的共同子项得分占比。232.83是四题交集权重份额之和；交付断言通过数须另看逐题表。",
         "[排名范围](preflight/current-20261229/RANKING.md)"],
        ["元宝的部分满分是否说明机制完整？",
         "元宝纳入五产品交付排名；T1采用一次原版输入不兼容0/1，3个路径诊断排除，因T1不足三轮，综合名次暂定。其H机制覆盖仍为4.33%，部分满分不能解释为完整机制满分。",
         "[H分与覆盖](H-评分与排名现状.md)"],
        ["60个有效样本是否意味着采集目标全部完成？",
         "当前19/20个组合达到三轮最低门槛，元宝T1诊断和原版输入兼容性结果单列。五轮目标未全部达到，不能仅凭总数认定全部完成。",
         "[逐题样本矩阵](RUNS.md)"],
        ["交付通过是否证明25分钟内完成、过程完整？",
         "冻结checker只覆盖指定交付断言。豆包T3后两轮仅证实最终交付，部分计时未知；人工部分为单人评分。阅读包内是核验摘要，完整原件仍在项目内部。",
         "[证据边界](FINAL-REPORT.md)"]
    ]
    briefing="""# 四任务评测汇报稿与答疑

交付版1.2.1 · 2026-12-29。结论正文逐字引用已定稿的对外结论，既有样本、评分与排序保持原样。

## 可直接照读

今天汇报五款产品在四个共同任务上的观察，交付结果与共同子项评分分开说明。

"""+quoted+"\n\n"+closing+"""

## 常见追问的答复口径

"""+table(["追问","答复","核对入口"],qa)+"""
## 使用顺序

1. 打开本稿，照读“可直接照读”部分，保留最后一段解释边界。
2. 展示[交互总表](RUNS-current.html)，按产品或任务定位具体结果。
3. 遇到追问时按上表答复，需要完整依据时打开[评测报告](FINAL-REPORT.md)和[逐轮核验索引](preflight/current-20261229/SAMPLES.md)。

[对外结论原文](PUBLIC-CONCLUSIONS.md) · [结论摘要](SUMMARY.md) · [交付目录](DELIVERY.md)

下一步：汇报时使用本稿；现场追问按上表核对证据后答复。
"""
    write(root/"BRIEFING.md",briefing)
    text=read(root/"README.md").replace("- [可直接引用的对外结论](PUBLIC-CONCLUSIONS.md)",
        "- [可直接照读的汇报稿与答疑](BRIEFING.md)\n- [可直接引用的对外结论](PUBLIC-CONCLUSIONS.md)",1)
    text=text.replace("下一步汇报时使用[对外结论稿](PUBLIC-CONCLUSIONS.md)，并保留其题集、配置及证据边界。",
        "汇报稿与五项答疑已备齐，下一步打开[汇报稿](BRIEFING.md)照读，并按附表答复追问。")
    write(root/"README.md",text)
    text=read(root/"DELIVERY.md").replace("| 直接引用已定稿结论 |",
        "| 现场照读与答疑 | [汇报稿与五项答疑](BRIEFING.md) |\n| 直接引用已定稿结论 |",1)
    text=text.replace("下一步汇报时使用[对外结论稿](PUBLIC-CONCLUSIONS.md)；",
        "汇报稿与五项答疑已备齐，下一步使用[汇报稿](BRIEFING.md)；")
    text=text.replace("## 版本记录\n",
        "## 版本记录\n\n- 1.2：新增逐字引用定稿结论的汇报稿及五项答疑，保留所有适用范围与证据边界；未新增运行或重新评分。\n",1)
    write(root/"DELIVERY.md",text)
    text=read(root/"SUMMARY.md").replace("[可直接引用的对外结论](PUBLIC-CONCLUSIONS.md) ·",
        "[汇报稿与答疑](BRIEFING.md) · [可直接引用的对外结论](PUBLIC-CONCLUSIONS.md) ·",1)
    write(root/"SUMMARY.md",text)
    public=public.replace("下一步：汇报时引用本稿，并将上述范围与边界一并保留。",
        "配套[汇报稿与答疑](BRIEFING.md)已按本文生成；汇报时一并保留上述范围与边界。")
    write(root/"PUBLIC-CONCLUSIONS.md",public)
    text=read(root/"FINAL-REPORT.md").replace("- [可直接引用的对外结论](PUBLIC-CONCLUSIONS.md)、",
        "- [汇报稿与答疑](BRIEFING.md)、[可直接引用的对外结论](PUBLIC-CONCLUSIONS.md)、",1)
    write(root/"FINAL-REPORT.md",text)
    write(out/"NEXT-STEPS.md","# 四任务汇报材料完成记录\n\n报告、摘要、对外结论、可直接照读的汇报稿、五项答疑及离线阅读包已备齐；既有样本与评分保持锁定。\n\n下一步：打开[汇报稿](../../BRIEFING.md)照读，展示交互总表；现场追问按答疑表核对证据。\n")
    summary=load(out/"summary.json")
    summary["publication"]["briefing"]="BRIEFING.md"
    summary["publication"]["briefing_questions"]=5
    dump(out/"summary.json",summary)
    assert quoted in read(root/"BRIEFING.md")
    return [root/"BRIEFING.md"]



def apply_project_audit(root,out,data):
    import zipfile
    from collections import Counter
    previous=root/"deliverables/history/1.2/deliverables/Harness-four-tasks-20261229.zip"
    with zipfile.ZipFile(previous) as archive:
        old_refs=json.loads(archive.read(RELEASE+"/data/source-fingerprints.json"))
    old_counts=Counter(r["record_id"] for r in old_refs)
    prov=load(out/"provenance.json")
    expanded=sum(len(r["source_files"])>old_counts[r["current_record_id"]] for r in prov["records"])
    audit="""# 四任务项目检查与修正记录

修正版1.2.1 · 2026-12-29。检查覆盖当前四题文稿、证据索引、离线阅读包及现有日志/评分代码。本次没有新增产品Run、修改冻结题面或重算已锁定评分。

| 场景 | 发现的问题 | 已执行的修正与取舍 |
|---|---|---|
| 离线总表逐轮证据 | 64个链接被静态链接替换逻辑改到同一个说明页 | 静态HTML替换跳过脚本与JSON，每条记录恢复到自身核验卡片；原始证据仍内部保留。 |
| 证据引用回收 | 目录引用被过滤，部分记录只剩汇总台账 | 保留主证据并收集目录中的验收/阶段verdict等指定材料，不遍历复制全部日志；不改变样本分类。 |
| 校验结论 | 只验证目标存在，无法发现“存在但指错”；部分保留评分标记为常量 | 新增逐行运行时检查，并逐记录、逐题、逐来源哈希和排名对照冻结来源；验证失败时停止生成压缩包。 |
| obs文档 | 首页称不计算H分，但同页已提供score命令 | 修正模块范围，明确已有证据计分与不可观察项的边界；评分引擎及锚点保持原样。 |
| 内部映射入口 | 标称可查看完整映射的入口只指向摘要 | 将原始核验索引与完整内部映射分别链接；对外阅读包继续不包含内部映射。 |

本次补充证据引用的记录数："""+str(expanded)+"""。补充的是原有材料的引用，未补造运行过程，也不把证据缺口改成通过。

## 验证范围

- obs现有144项测试运行成功，其中1项因系统不允许创建符号链接而跳过。
- 四个保留任务的既有检查器自测/演练分别通过70、5、12、5项。
- 新增13项发布回归覆盖脚本保护、阶段证据、来源越界、评分/统计漂移及错误证据目标。
- 生成时逐一核对64条记录与20个组合的冻结结果，核对原始来源哈希；实际运行离线总表脚本，检查每个证据目标及唯一性。
- [当前校验记录](preflight/current-20261229/validation.json)、[离线包检查](deliverables/Harness-four-tasks-20261229/PACKAGE-CHECKS.json)。

现有样本、计时、模型控制和单人评分限制继续保留。上述检查不替代真实产品运行或独立第二名评分者。

[维护说明](DEVELOPMENT.md) · [交付目录](DELIVERY.md)
"""
    write(root/"PROJECT-AUDIT.md",audit)
    development="""# 当前版本维护说明

当前文稿与题面阅读目录为tasks/；实际运行时的冻结原件仍按内部映射追溯，不按当前展示题号猜测原始路径。

生成与检查需要本机Python和Node.js命令可用。Node.js只执行离线总表脚本的合成DOM检查，不访问网络或启动产品。

- 生成当前文稿、语义校验和离线包：python -B build_current_evaluation.py
- 发布回归测试：python -B -m unittest discover -s tests -q
- 日志、工作区与评分测试：python -B -m unittest discover -s obs/tests -q

发布检查会对照冻结来源检查逐轮结果、H分、统计及排名，检查证据引用和指纹，并逐行运行总表脚本核对证据目标。原始证据与已锁定评分保持原样。

[项目修正记录](PROJECT-AUDIT.md) · [内部映射](preflight/current-20261229/provenance.json)
"""
    write(root/"DEVELOPMENT.md",development)
    delivery=read(root/"DELIVERY.md")
    delivery=delivery.replace("| 查看原始来源及完整内部映射 | [逐轮核验索引](preflight/current-20261229/SAMPLES.md) |",
        "| 追溯原始核验来源 | [逐轮核验索引](preflight/current-20261229/SAMPLES.md) |\n| 查看完整内部编号与运行映射 | [内部映射](preflight/current-20261229/provenance.json) |")
    delivery=delivery.replace("## 版本记录\n","## 版本记录\n\n- 1.2.1：修复逐轮证据路由、补齐原有证据引用、加强语义和运行时校验，修正文档及映射入口；原始结果与评分未改。\n",1)
    write(root/"DELIVERY.md",delivery)
    readme=read(root/"README.md")
    readme += "\n[项目检查与修正记录](PROJECT-AUDIT.md) · [维护说明](DEVELOPMENT.md)\n"
    write(root/"README.md",readme)
    return [root/"PROJECT-AUDIT.md",root/"DEVELOPMENT.md",root/"publication_checks.py",
            root/"tests/test_publication.py"]


def inline(text):
    held=[]
    def code(m):
        held.append("<code>"+html.escape(m[1])+"</code>")
        return "@@CODE%d@@"%(len(held)-1)
    tick=chr(96)
    text=re.sub(tick+"([^"+tick+"]+)"+tick,code,text)
    text=html.escape(text)
    def anchor(m):
        url=html.unescape(m[2])
        if url.lower().startswith(("javascript:","data:")):
            return m[1]
        url=re.sub(r"\.md(?=#|$)",".html",url)
        return '<a href="%s">%s</a>'%(html.escape(url,quote=True),m[1])
    text=re.sub(r"\[([^\]]+)\]\(([^)]+)\)",anchor,text)
    text=re.sub(r"\*\*(.+?)\*\*",r"<strong>\1</strong>",text)
    for i,value in enumerate(held):
        text=text.replace("@@CODE%d@@"%i,value)
    return text

def render_markdown(text,page_rel):
    lines=text.splitlines(); result=[]; i=0
    while i<len(lines):
        line=lines[i]
        if not line.strip():
            i+=1;continue
        if line.startswith(chr(96)*3):
            code=[];i+=1
            while i<len(lines) and not lines[i].startswith(chr(96)*3):
                code.append(lines[i]);i+=1
            result.append("<pre><code>"+html.escape("\n".join(code))+"</code></pre>");i+=1;continue
        heading=re.match(r"^(#{1,6})\s+(.+)$",line)
        if heading:
            n=len(heading[1]);slug=re.sub(r"[^\w -]","",heading[2]).strip().lower().replace(" ","-")
            result.append('<h%d id="%s">%s</h%d>'%(n,html.escape(slug),inline(heading[2]),n));i+=1;continue
        if line.startswith("|") and i+1<len(lines) and re.match(r"^\|[\s:|/-]+\|$",lines[i+1]):
            rows=[]
            while i<len(lines) and lines[i].startswith("|"):
                rows.append([c.strip().replace(r"\|","|") for c in re.split(r"(?<!\\)\|",lines[i].strip().strip("|"))]);i+=1
            header="<thead><tr>"+"".join("<th>"+inline(c)+"</th>" for c in rows[0])+"</tr></thead>"
            body="<tbody>"+"".join("<tr>"+"".join("<td>"+inline(c)+"</td>" for c in row)+"</tr>" for row in rows[2:])+"</tbody>"
            result.append("<table>"+header+body+"</table>");continue
        if re.match(r"^---+$",line.strip()):
            result.append("<hr>");i+=1;continue
        if line.startswith(">"):
            result.append("<blockquote>"+inline(line.lstrip("> "))+"</blockquote>");i+=1;continue
        if re.match(r"^\s*(?:[-*]|\d+\.)\s",line):
            ordered=bool(re.match(r"^\s*\d+\.",line));tag="ol" if ordered else "ul";items=[]
            while i<len(lines) and re.match(r"^\s*(?:[-*]|\d+\.)\s",lines[i]):
                items.append("<li>"+inline(re.sub(r"^\s*(?:[-*]|\d+\.)\s+","",lines[i]))+"</li>");i+=1
            result.append("<"+tag+">"+"".join(items)+"</"+tag+">");continue
        para=[line];i+=1
        while i<len(lines) and lines[i].strip() and not lines[i].startswith(chr(96)*3) and not re.match(r"^(?:#|>|\||---|\s*[-*]\s|\s*\d+\.\s)",lines[i]):
            para.append(lines[i]);i+=1
        result.append("<p>"+inline(" ".join(para))+"</p>")
    depth=len(Path(page_rel).parts)-1;prefix="../"*depth
    nav='<nav><a href="%sindex.html">阅读首页</a><a href="%sFINAL-REPORT.html">完整报告</a><a href="%sRUNS-current.html">交互总表</a></nav>'%(prefix,prefix,prefix)
    title=next((s.lstrip("# ") for s in lines if s.startswith("# ")),"四任务评测")
    return '<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+html.escape(title)+'</title><style>'+CSS+"</style><main>"+nav+"".join(result)+"</main></html>"

def assemble_delivery(root,out):
    destination=root/"deliverables"/RELEASE
    destination.mkdir(parents=True,exist_ok=True)
    written=set()
    def emit(name,content):
        p=destination/name;write(p,content);written.add(p)
    sources={}
    root_docs=["SUBMISSION-INDEX.md","PRODUCT-RANKING.md","PROJECT-AUDIT.md","BRIEFING.md","PUBLIC-CONCLUSIONS.md","SUMMARY.md","FINAL-REPORT.md","RUNS.md","TASKS.md","H-评分与排名现状.md",
               "评测协议.md","rubric-v1.0.md","H1-H8抽样目标修订-2026-12-17.md"]
    for name in root_docs:
        sources[(root/name).resolve()]=name
    for name in ["register.json","summary.json","overview.csv","all-records.csv","delivery-intervals.csv",
                 "validation.json","SAMPLES.md","RANKING.md","REPORT.md","CLAIM-REVIEW.md","wording-review.json",
                 "product-ranking.json","product-ranking.csv","RANKING-DECISION.md",
                 "h-subitems.json","leave-one-out.json","leave-one-out.csv","LEAVE-ONE-OUT.md",
                 "TASK-ALIGNMENT.md","task-alignment.json","task-alignment.csv",
                 "RUNID-ALIGNMENT.md","runid-alignment.csv","DEFENSE-QA.md","EXTENSION-DECISION.md"]:
        sources[(out/name).resolve()]="data/"+name
    for p in (root/"tasks").rglob("*"):
        if p.is_file():
            sources[p.resolve()]=p.relative_to(root).as_posix()
    sources[(root/"RUNS-current.html").resolve()]="RUNS-current.html"
    sources[(root/"H-RECOMPUTE.html").resolve()]="H-RECOMPUTE.html"
    sources[(out/"manifest.json").resolve()]="data/manifest.json"
    sources[(root/"DELIVERY.md").resolve()]="README.md"
    data=load(out/"register.json")
    prov=load(out/"provenance.json")
    for r in data["records"]:
        sources[(root/r["evidence_link"]).resolve()]="data/evidence/"+r["record_id"]+".md"
    def rewrite_md(text,src,dest_name):
        def replace(m):
            label,target=m[1],m[2]
            if re.match(r"https?://|#",target):
                return m[0]
            path,sep,fragment=unquote(target).partition("#")
            actual=(src.parent/path).resolve()
            if actual not in sources:
                return label+"（原件内部留存）"
            relpath=link((destination/dest_name).parent,destination/sources[actual])
            return "["+label+"]("+relpath+(sep+fragment if sep else "")+")"
        return re.sub(r"\[([^\]]+)\]\(([^)]+)\)",replace,text)
    def rewrite_paths(value):
        if isinstance(value,dict):
            return {k:rewrite_paths(v) for k,v in value.items()}
        if isinstance(value,list):
            return [rewrite_paths(v) for v in value]
        if isinstance(value,str) and (root/value).resolve() in sources:
            return sources[(root/value).resolve()]
        return value
    for src,name in list(sources.items()):
        if name in ("data/manifest.json","RUNS-current.html","README.md") or name.startswith("data/evidence/"):
            continue
        if src.suffix==".md":
            emit(name,rewrite_md(read(src),src,name))
        elif src.suffix==".json":
            emit(name,json.dumps(rewrite_paths(load(src)),ensure_ascii=False,indent=2)+"\n")
        elif src.suffix==".csv":
            text=read(src).replace("preflight/current-20261229/","data/")
            emit(name,text)
        else:
            p=destination/name;p.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,p);written.add(p)
    provenance={r["current_record_id"]:r for r in prov["records"]}
    norm_refs=[]
    for r in data["records"]:
        p=provenance[r["record_id"]]
        rows=[]
        for i,s in enumerate(p["source_files"],1):
            sid="SRC-%s-%02d"%(r["record_id"],i)
            rows.append([sid,s["size"],s["sha256"]])
            norm_refs.append({"source_id":sid,"record_id":r["record_id"],"size":s["size"],"sha256":s["sha256"]})
        emit("data/evidence/"+r["record_id"]+".md",
             "# %s · %s\n\n当前编号：%s。类别：%s；结果：%s。\n\n%s\n\n## 来源指纹\n\n%s\n\n这是归一化核验摘要，不是原生日志或原始checker输出。完整原件和内部映射保留在项目工作区。\n" %
             (r["product"],r["task"],r["record_id"],r["cohort_label"],r["result_label"],r["note"],
              table(["来源索引","字节数","SHA-256"],rows)))
    emit("data/source-fingerprints.json",json.dumps(norm_refs,ensure_ascii=False,indent=2)+"\n")
    emit("data/SOURCE-NOTES.md","# 核验摘要与完整原件的边界\n\n阅读包包含60个有效样本、3个路径诊断及1个输入兼容性观察的归一化核验摘要。结果、类别与来源字节指纹对应项目内部登记记录。\n\n完整原生日志、冻结检查器、逐轮验收原件、历史材料及内部编号映射保留在项目工作区，没有包含在阅读包中。核验摘要和指纹不能替代这些原件，也不能独立证明整个过程或时间预算。\n\n[逐轮摘要](SAMPLES.md) · [来源指纹](source-fingerprints.json)\n")
    page=read(root/"RUNS-current.html")
    public_data=rewrite_paths(data)
    page=re.sub(r'(<script id="merged-data" type="application/json">).*?(</script>)',
        lambda m:m[1]+json.dumps(public_data,ensure_ascii=False).replace("<",r"\u003c")+m[2],page,flags=re.S)
    def static_link(m):
        target=m[1];actual=(root/target).resolve()
        if actual not in sources:
            return 'href="data/SOURCE-NOTES.html"'
        return 'href="'+re.sub(r"\.md$",".html",sources[actual])+'"'
    page=rewrite_static_html_links(page,static_link)
    page=page.replace("esc(r.evidence_link)+'\">","esc(r.evidence_link.replace(/\\.md$/,'.html'))+'\">")
    emit("RUNS-current.html",page)
    emit("README.md","""# 四任务评测离线阅读包

交付版1.4 · 2026-12-29。解压整个文件夹后打开[index.html](index.html)，无需联网或启动服务。

- [五产品交付观察排名](PRODUCT-RANKING.md)
- [固定五件提交索引与分工](SUBMISSION-INDEX.md)
- [汇报稿与五项答疑](BRIEFING.md)
- [可直接引用的对外结论](PUBLIC-CONCLUSIONS.md)
- [一页摘要](SUMMARY.md)
- [完整报告](FINAL-REPORT.md)
- [交互总表](RUNS-current.html)
- [离线 H 逐轮分到总表重算](H-RECOMPUTE.html)
- [题面对齐](data/TASK-ALIGNMENT.md) · [run_id 对齐](data/RUNID-ALIGNMENT.md) · [未舍入权重与逐题剔除](data/LEAVE-ONE-OUT.md) · [答辩追问答复](data/DEFENSE-QA.md) · [扩展批次决定](data/EXTENSION-DECISION.md)
- [任务目录](TASKS.md)
- [逐轮核验摘要](data/SAMPLES.md)
- [核验摘要与完整原件的边界](data/SOURCE-NOTES.md)
- [文件校验清单](data/manifest.json)

本包只覆盖四个共同任务，保留60个有效样本的50通过、10失败，以及另列的3个路径诊断和1个输入兼容性观察。它是阅读与核验摘要包；完整原生日志、冻结验收原件及内部编号映射留在项目工作区。原始证据缺口、单人评分及模型/配置限制继续保留。

下一步：汇报时使用对外结论稿，并保留其题集、配置及证据边界。
""")
    version={"release":RELEASE,"version":load(out/"summary.json")["publication"]["version"],"date":"2026-12-29","scope":"four_task_product_observation_reader",
             "tasks":data["task_names"],"statistics":data["statistics"],"raw_native_logs_included":False,
             "new_product_runs":0,"rescoring":False,
             "project_manifest_sha256":hashlib.sha256((out/"manifest.json").read_bytes()).hexdigest()}
    emit("VERSION.json",json.dumps(version,ensure_ascii=False,indent=2)+"\n")
    for p in sorted(list(written)):
        if p.suffix==".md":
            name=p.relative_to(destination).as_posix()
            emit(str(Path(name).with_suffix(".html")),render_markdown(read(p),name))
    home=read(destination/"SUMMARY.html")
    home=home.replace("</nav>", '<a href="BRIEFING.html">汇报稿与答疑</a></nav>',1)
    home=home.replace("</nav>","<a href=\"README.html\">阅读包说明</a></nav>",1)
    emit("index.html",home)
    local_links=0
    alignment_exempt={"H-RECOMPUTE.html","data/h-subitems.json","data/LEAVE-ONE-OUT.md","data/LEAVE-ONE-OUT.html",
                      "data/TASK-ALIGNMENT.md","data/TASK-ALIGNMENT.html","data/task-alignment.json","data/task-alignment.csv",
                      "data/RUNID-ALIGNMENT.md","data/RUNID-ALIGNMENT.html","data/runid-alignment.csv","data/leave-one-out.json"}
    for p in list(written):
        if p.suffix not in (".md",".html",".json",".csv"):
            continue
        text=read(p)
        pkg_name=p.relative_to(destination).as_posix()
        if pkg_name not in alignment_exempt:
            assert not re.search(r"\bT[56]\b|错误回传与测试修复|权限边界与工具节制|t[56]-|preflight/extension",text,re.I),p
        if p.suffix not in (".md",".html"):
            continue
        targets=re.findall(r"\]\(([^)]+)\)",text) if p.suffix==".md" else static_html_link_targets(text)
        for target in targets:
            if re.match(r"https?://|#",target):
                continue
            target=html.unescape(unquote(target.split("#",1)[0].split("?",1)[0]))
            resolved=(p.parent/target).resolve()
            assert resolved.is_relative_to(destination.resolve()),(p,target)
            assert resolved.is_file() or resolved==destination/"data/manifest.json",(p,target)
            local_links+=1
    dashboard_checks=validate_offline_dashboard(page,destination)
    expected_rank=load(out/"product-ranking.json")["ranking"]
    assert load(destination/"data/product-ranking.json")["ranking"]==expected_rank
    assert load(destination/"data/summary.json")["product_delivery_ranking"]["ranking"]==expected_rank
    assert len(expected_rank)==5 and {r["product"] for r in expected_rank}==set(data["products"])
    dashboard_checks.update({"five_products_ranked":5,"product_ranking_matches_current_summary":True,
        "provisional_products":[r["product"] for r in expected_rank if r["provisional"]]})
    known={p.relative_to(destination).as_posix() for p in written}|{"data/manifest.json","PACKAGE-CHECKS.json"}
    unexpected=[p.relative_to(destination).as_posix() for p in destination.rglob("*") if p.is_file() and p.relative_to(destination).as_posix() not in known]
    assert not unexpected,unexpected
    checks={"status":"passed","release":RELEASE,"checks":{"local_links":local_links,"task_ids":data["tasks"],
             "product_task_cells":20,"valid_samples":60,"passed":50,"failed":10,
             "path_diagnostics":3,"input_compatibility_observations":1,
             "current_record_count":64,"native_logs_excluded":True,"package_paths_stay_inside_root":True,**dashboard_checks}}
    emit("PACKAGE-CHECKS.json",json.dumps(checks,ensure_ascii=False,indent=2)+"\n")
    entries=[]
    for p in sorted(written):
        b=p.read_bytes()
        entries.append({"path":p.relative_to(destination).as_posix(),"size":len(b),"sha256":hashlib.sha256(b).hexdigest()})
    emit("data/manifest.json",json.dumps({"schema":"four-task-reader-manifest-v1","files":entries,
         "note":"Manifest excludes itself. Source fingerprints refer to originals retained in the project workspace."},ensure_ascii=False,indent=2)+"\n")
    archive=root/"deliverables"/(RELEASE+".zip")
    with zipfile.ZipFile(archive,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for p in sorted(written):
            info=zipfile.ZipInfo(RELEASE+"/"+p.relative_to(destination).as_posix(),date_time=(2026,12,29,0,0,0))
            info.compress_type=zipfile.ZIP_DEFLATED;info.external_attr=0o100644<<16
            z.writestr(info,p.read_bytes())
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        for p in written:
            assert z.read(RELEASE+"/"+p.relative_to(destination).as_posix())==p.read_bytes()
    digest=hashlib.sha256(archive.read_bytes()).hexdigest()
    write(archive.with_suffix(".zip.sha256"),digest+"  "+archive.name+"\n")
    print(json.dumps({"delivery_status":"passed","archive":archive.relative_to(root).as_posix(),
          "files":len(written),"local_links":local_links,"zip_bytes":archive.stat().st_size,"sha256":digest},ensure_ascii=False))

