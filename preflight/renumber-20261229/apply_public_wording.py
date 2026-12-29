from pathlib import Path
import ast, shutil, hashlib
root=Path.cwd()
archive=root/"deliverables/history/1.0"
for name in ["deliverables/Harness-four-tasks-20261229.zip",
             "deliverables/Harness-four-tasks-20261229.zip.sha256",
             "delivery_package.py","SUMMARY.md","FINAL-REPORT.md","DELIVERY.md",
             "preflight/current-20261229/manifest.json"]:
    src=root/name
    dst=archive/name
    if not dst.exists():
        dst.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(src,dst)
p=root/"delivery_package.py"
s=(archive/"delivery_package.py").read_text(encoding="utf-8-sig")
helper=r'''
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

交付版1.1 · 2026-12-29。以下文字已与当前台账、报告和已锁定评分核对，可直接用于报告或汇报。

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
    report=report.replace("四任务终稿 · 2026-12-29","四任务交付版1.1 · 2026-12-29",1)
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
    review_md="# 对外结论措辞复核\n\n2026-12-29，交付版1.1。本次是文字复核，不新增产品运行、评分或统计显著性检验。\n\n"+table(
        ["编号","场景","采用的判法与措辞","取舍","证据"],
        [[r["id"],r["scenario"],r["rule"],r["tradeoff"],"["+r["evidence"].split("#")[0]+"]("+r["evidence"]+")"] for r in reviews])
    write(out/"CLAIM-REVIEW.md",review_md)
    review={"schema":"public-wording-review-v1","date":"2026-12-29","publication_version":"1.1",
            "status":"complete","new_product_runs":0,"rescoring":False,
            "reviews":reviews,"review_scope":"Editorial review of claims, not independent replication or an additional rater."}
    dump(out/"wording-review.json",review)
    summary["publication"]={"version":"1.1","wording_review":"complete",
                            "conclusions":"PUBLIC-CONCLUSIONS.md","review_record":"preflight/current-20261229/wording-review.json"}
    dump(out/"summary.json",summary)
    return [root/"PUBLIC-CONCLUSIONS.md",out/"CLAIM-REVIEW.md",out/"wording-review.json"]

'''
if "def apply_public_wording(" not in s:
    s=s.replace("\ndef inline(text):","\n"+helper+"\ndef inline(text):",1)
    s=s.replace('    return [root/"SUMMARY.md",root/"DELIVERY.md",root/"delivery_package.py"]',
        '    review_files=apply_public_wording(root,out,data)\n    return [root/"SUMMARY.md",root/"DELIVERY.md",root/"delivery_package.py"]+review_files',1)
    s=s.replace('root_docs=["SUMMARY.md","FINAL-REPORT.md"', 'root_docs=["PUBLIC-CONCLUSIONS.md","SUMMARY.md","FINAL-REPORT.md"',1)
    s=s.replace('"validation.json","SAMPLES.md","RANKING.md","REPORT.md"]:',
                '"validation.json","SAMPLES.md","RANKING.md","REPORT.md","CLAIM-REVIEW.md","wording-review.json"]:',1)
    s=s.replace('- [一页摘要](SUMMARY.md)\n- [完整报告]', '- [可直接引用的对外结论](PUBLIC-CONCLUSIONS.md)\n- [一页摘要](SUMMARY.md)\n- [完整报告]',1)
s=s.replace("交付版 1.0","交付版 1.1").replace("交付版1.0","交付版1.1")
s=s.replace('"version":"1.0"','"version":"1.1"')
s=s.replace("下一步：审阅摘要与完整报告，确定对外使用的结论措辞。",
            "下一步：汇报时使用对外结论稿，并保留其题集、配置及证据边界。")
ast.parse(s)
p.write_text(s,encoding="utf-8",newline="\n")

