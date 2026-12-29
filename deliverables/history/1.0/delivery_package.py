"""Editorial closeout and portable offline reader for the four-task report."""
from __future__ import annotations
import csv, hashlib, html, io, json, os, re, shutil, zipfile
from pathlib import Path
from urllib.parse import unquote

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

交付版 1.0 · 2026-12-29。范围为文件盘点、数据核对、中断改规和冲突裁决四个共同任务。本版整理已有观察，没有新增产品运行或调整评分规则。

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

交付版1.0 · 2026-12-29。本轮文稿、编号、统计与引用整理已完成。交付整理完成不表示所有组合都达到五轮采集目标，也不表示纯Harness因果归因已成立。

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
    return [root/"SUMMARY.md",root/"DELIVERY.md",root/"delivery_package.py"]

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
    root_docs=["SUMMARY.md","FINAL-REPORT.md","RUNS.md","TASKS.md","H-评分与排名现状.md",
               "评测协议.md","rubric-v1.0.md","H1-H8抽样目标修订-2026-12-17.md"]
    for name in root_docs:
        sources[(root/name).resolve()]=name
    for name in ["register.json","summary.json","overview.csv","all-records.csv","delivery-intervals.csv",
                 "validation.json","SAMPLES.md","RANKING.md","REPORT.md"]:
        sources[(out/name).resolve()]="data/"+name
    for p in (root/"tasks").rglob("*"):
        if p.is_file():
            sources[p.resolve()]=p.relative_to(root).as_posix()
    sources[(root/"RUNS-current.html").resolve()]="RUNS-current.html"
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
    page=re.sub(r'href="([^"]+)"',static_link,page)
    page=page.replace("esc(r.evidence_link)+'\">","esc(r.evidence_link.replace(/\\.md$/,'.html'))+'\">")
    emit("RUNS-current.html",page)
    emit("README.md","""# 四任务评测离线阅读包

交付版1.0 · 2026-12-29。解压整个文件夹后打开[index.html](index.html)，无需联网或启动服务。

- [一页摘要](SUMMARY.md)
- [完整报告](FINAL-REPORT.md)
- [交互总表](RUNS-current.html)
- [任务目录](TASKS.md)
- [逐轮核验摘要](data/SAMPLES.md)
- [核验摘要与完整原件的边界](data/SOURCE-NOTES.md)
- [文件校验清单](data/manifest.json)

本包只覆盖四个共同任务，保留60个有效样本的50通过、10失败，以及另列的3个路径诊断和1个输入兼容性观察。它是阅读与核验摘要包；完整原生日志、冻结验收原件及内部编号映射留在项目工作区。原始证据缺口、单人评分及模型/配置限制继续保留。

下一步：审阅摘要与完整报告，确定对外使用的结论措辞。
""")
    version={"release":RELEASE,"version":"1.0","date":"2026-12-29","scope":"four_task_product_observation_reader",
             "tasks":data["task_names"],"statistics":data["statistics"],"raw_native_logs_included":False,
             "new_product_runs":0,"rescoring":False,
             "project_manifest_sha256":hashlib.sha256((out/"manifest.json").read_bytes()).hexdigest()}
    emit("VERSION.json",json.dumps(version,ensure_ascii=False,indent=2)+"\n")
    for p in sorted(list(written)):
        if p.suffix==".md":
            name=p.relative_to(destination).as_posix()
            emit(str(Path(name).with_suffix(".html")),render_markdown(read(p),name))
    home=read(destination/"SUMMARY.html")
    home=home.replace("</nav>","<a href=\"README.html\">阅读包说明</a></nav>",1)
    emit("index.html",home)
    local_links=0
    for p in list(written):
        if p.suffix not in (".md",".html",".json",".csv"):
            continue
        text=read(p)
        assert not re.search(r"\bT[56]\b|错误回传与测试修复|权限边界与工具节制|t[56]-|preflight/extension",text,re.I),p
        if p.suffix not in (".md",".html"):
            continue
        targets=re.findall(r"\]\(([^)]+)\)",text) if p.suffix==".md" else re.findall(r'href="([^"]+)"',text)
        for target in targets:
            if re.match(r"https?://|#",target):
                continue
            target=html.unescape(unquote(target.split("#",1)[0].split("?",1)[0]))
            resolved=(p.parent/target).resolve()
            assert resolved.is_relative_to(destination.resolve()),(p,target)
            assert resolved.is_file() or resolved==destination/"data/manifest.json",(p,target)
            local_links+=1
    known={p.relative_to(destination).as_posix() for p in written}|{"data/manifest.json","PACKAGE-CHECKS.json"}
    unexpected=[p.relative_to(destination).as_posix() for p in destination.rglob("*") if p.is_file() and p.relative_to(destination).as_posix() not in known]
    assert not unexpected,unexpected
    checks={"status":"passed","release":RELEASE,"checks":{"local_links":local_links,"task_ids":data["tasks"],
             "product_task_cells":20,"valid_samples":60,"passed":50,"failed":10,
             "path_diagnostics":3,"input_compatibility_observations":1,
             "current_record_count":64,"native_logs_excluded":True,"package_paths_stay_inside_root":True}}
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

