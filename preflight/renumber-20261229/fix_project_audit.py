from pathlib import Path
import ast,shutil
root=Path.cwd()
history=root/"deliverables/history/1.2"
for name in ["deliverables/Harness-four-tasks-20261229.zip",
             "deliverables/Harness-four-tasks-20261229.zip.sha256",
             "build_current_evaluation.py","delivery_package.py","obs/README.md",
             "preflight/current-20261229/manifest.json"]:
    src=root/name;dst=history/name
    if not dst.exists():
        dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
old_obs=root/"preflight/renumber-20261229/history/obs/README.md"
if not old_obs.exists():
    old_obs.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(root/"obs/README.md",old_obs)

p=root/"build_current_evaluation.py";s=p.read_text(encoding="utf-8-sig")
if "from publication_checks import" not in s:
    s=s.replace("from delivery_package import finalize_publication, assemble_delivery",
        "from delivery_package import finalize_publication, assemble_delivery\nfrom publication_checks import collect_evidence_paths, validate_current_publication",1)
    start='        evidence_paths = list(dict.fromkeys(r.get("evidence_paths",[])+r.get("source_files",[])))'
    end='        evidence_links = '
    a=s.index(start);b=s.index(end,a)
    s=s[:a]+'        evidence_paths = collect_evidence_paths(ROOT,r)\n'+s[b:]
    marker='    dump(OUT/"validation.json",'
    assert s.count(marker)==1
    s=s.replace(marker,'    semantic_checks = validate_current_publication(ROOT,source,data,load(OUT/"provenance.json"),load(OUT/"summary.json"),old_summary,MAP)\n'+marker,1)
    s=s.replace('"dashboard_payload_matches_register":True,"python_ast":"passed"},',
        '"dashboard_payload_matches_register":True,"python_ast":"passed",**semantic_checks},',1)
ast.parse(s);p.write_text(s,encoding="utf-8",newline="\n")

p=root/"delivery_package.py";s=p.read_text(encoding="utf-8-sig")
helper=r'''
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
- 新增12项发布回归覆盖脚本保护、阶段证据、来源越界、评分/统计漂移及错误证据目标。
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

'''
if "def apply_project_audit(" not in s:
    s=s.replace("from urllib.parse import unquote",
        "from urllib.parse import unquote\nfrom publication_checks import rewrite_static_html_links, validate_offline_dashboard",1)
    s=s.replace("\ndef inline(text):","\n"+helper+"\ndef inline(text):",1)
    s=s.replace('    return [root/"SUMMARY.md",root/"DELIVERY.md",root/"delivery_package.py"]+review_files',
        '    audit_files=apply_project_audit(root,out,data)\n    return [root/"SUMMARY.md",root/"DELIVERY.md",root/"delivery_package.py"]+review_files+audit_files',1)
    s=s.replace('page=re.sub(r\'href="([^"]+)"\',static_link,page)',
        'page=rewrite_static_html_links(page,static_link)',1)
    marker='    known={p.relative_to(destination).as_posix() for p in written}'
    assert s.count(marker)==1
    s=s.replace(marker,'    dashboard_checks=validate_offline_dashboard(page,destination)\n'+marker,1)
    s=s.replace('"native_logs_excluded":True,"package_paths_stay_inside_root":True}}',
        '"native_logs_excluded":True,"package_paths_stay_inside_root":True,**dashboard_checks}}',1)
    s=s.replace('root_docs=["BRIEFING.md"','root_docs=["PROJECT-AUDIT.md","BRIEFING.md"',1)
s=s.replace("交付版1.2","交付版1.2.1").replace("交付版 1.2","交付版 1.2.1")
s=s.replace('"version":"1.2"','"version":"1.2.1"').replace('"publication_version":"1.2"','"publication_version":"1.2.1"')
ast.parse(s);p.write_text(s,encoding="utf-8",newline="\n")

p=root/"obs/README.md";s=p.read_text(encoding="utf-8-sig")
s=s.replace("# obs-v1：工具调用日志采集与解析","# obs-v1：工具调用日志采集、解析与评分",1)
s=s.replace("本目录只做一件事：把「发生过什么」记成可复核的事件，并生成描述统计。它不评分、不评价产品，也不运行任何真实产品。",
    "本目录把日志与工作区证据整理为可复核事件、描述统计，并按rubric-v1.0对已提供证据计分。它不启动或运行真实产品，评分不替代必要的人工复核。",1)
s=s.replace("- 每 Run 摘要（JSON + CSV）。","- 每 Run 摘要（JSON + CSV）。\n- 工作区快照/差异，以及基于已有证据的H1–H8子项计分。",1)
s=s.replace("- 不计算 H1（工具执行保真度）至 H8（过程可追溯性）的分数。",
    "- 不从不可观察数据补造H分；缺少证据时按评分契约记N/A。",1)
s=s.replace("- 不读真实产品数据。","- 不主动连接产品；只处理显式提供的日志、产物和工作区证据。",1)
p.write_text(s,encoding="utf-8",newline="\n")

