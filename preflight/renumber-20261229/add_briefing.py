from pathlib import Path
import ast,shutil
root=Path.cwd()
history=root/"deliverables/history/1.1"
for name in ["deliverables/Harness-four-tasks-20261229.zip",
             "deliverables/Harness-four-tasks-20261229.zip.sha256",
             "delivery_package.py","PUBLIC-CONCLUSIONS.md","SUMMARY.md","FINAL-REPORT.md","DELIVERY.md",
             "preflight/current-20261229/manifest.json"]:
    src=root/name;dst=history/name
    if not dst.exists():
        dst.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(src,dst)
p=root/"delivery_package.py"
s=p.read_text(encoding="utf-8-sig")
helper=r'''
def prepare_briefing(root,out,data):
    public=read(root/"PUBLIC-CONCLUSIONS.md")
    quoted=public.split("## 可直接引用的结论\n",1)[1].split("## 排名数字的含义",1)[0].strip()
    closing="需要一并说明：19/20个产品与任务组合达到三轮最低门槛，五轮采集目标未全部达到；人工部分为单人评分。交付通过只表示冻结断言通过，部分阶段过程及计时证据仍有缺口，不能统一解释为25分钟内完整成功。元宝可评分机制仅覆盖4.33%，部分满分不代表完整机制满分。"
    qa=[
        ["WorkBuddy是否是五款中的综合第一？",
         "本次没有五产品综合排名。WorkBuddy只在三款本地产品的四题共同可评分子项汇总中靠前；排序含模型和配置贡献，不代表纯Harness因果优势或统计显著优势。",
         "[对外结论](PUBLIC-CONCLUSIONS.md)"],
        ["95.85%是否表示产品成功率？",
         "不是。它是223.17/232.83的共同子项得分占比。232.83是四题交集权重份额之和；交付断言通过数须另看逐题表。",
         "[排名范围](preflight/current-20261229/RANKING.md)"],
        ["元宝的部分满分是否说明机制完整？",
         "元宝可评分机制只覆盖设计权重的4.33%，其他项目依证据记未知或不适用。部分满分不能解释为完整机制满分。",
         "[H分与覆盖](H-评分与排名现状.md)"],
        ["60个有效样本是否意味着采集目标全部完成？",
         "当前19/20个组合达到三轮最低门槛，元宝T1诊断和原版输入兼容性结果单列。五轮目标未全部达到，不能仅凭总数认定全部完成。",
         "[逐题样本矩阵](RUNS.md)"],
        ["交付通过是否证明25分钟内完成、过程完整？",
         "冻结checker只覆盖指定交付断言。豆包T3后两轮仅证实最终交付，部分计时未知；人工部分为单人评分。阅读包内是核验摘要，完整原件仍在项目内部。",
         "[证据边界](FINAL-REPORT.md)"]
    ]
    briefing="""# 四任务评测汇报稿与答疑

交付版1.2 · 2026-12-29。结论正文逐字引用已定稿的对外结论，既有样本、评分与排序保持原样。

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

'''
if "def prepare_briefing(" not in s:
    marker='\ndef inline(text):'
    assert s.count(marker)==1
    s=s.replace(marker,"\n"+helper+marker,1)
    marker='    return [root/"PUBLIC-CONCLUSIONS.md",out/"CLAIM-REVIEW.md",out/"wording-review.json"]'
    assert s.count(marker)==1
    s=s.replace(marker,
        '    briefing_files=prepare_briefing(root,out,data)\n'+marker+'+briefing_files',1)
    s=s.replace('root_docs=["PUBLIC-CONCLUSIONS.md"',
        'root_docs=["BRIEFING.md","PUBLIC-CONCLUSIONS.md"',1)
    s=s.replace("- [可直接引用的对外结论](PUBLIC-CONCLUSIONS.md)\n- [一页摘要](SUMMARY.md)",
        "- [汇报稿与五项答疑](BRIEFING.md)\n- [可直接引用的对外结论](PUBLIC-CONCLUSIONS.md)\n- [一页摘要](SUMMARY.md)",1)
    marker='    home=read(destination/"SUMMARY.html")'
    assert s.count(marker)==1
    s=s.replace(marker,marker+'\n    home=home.replace("</nav>", \'<a href="BRIEFING.html">汇报稿与答疑</a></nav>\',1)',1)
s=s.replace("交付版1.1","交付版1.2").replace("交付版 1.1","交付版 1.2")
s=s.replace('"version":"1.1"','"version":"1.2"').replace('"publication_version":"1.1"','"publication_version":"1.2"')
ast.parse(s)
p.write_text(s,encoding="utf-8",newline="\n")

