
from pathlib import Path
import shutil,json,base64,hashlib,posixpath,collections
ROOT=Path.cwd();OUT=ROOT/"preflight/full-audit-20261229"
# Preserve the release and all changed maintenance sources before rebuilding.
for rel in ("deliverables/Harness-four-tasks-20261229.zip","deliverables/Harness-four-tasks-20261229.zip.sha256",
 "delivery_package.py","build_current_evaluation.py","publication_checks.py","cases/T2/eval/rehearse.py",
 "README.md","DELIVERY.md","PROJECT-AUDIT.md","DEVELOPMENT.md","preflight/current-20261229/manifest.json"):
 p=ROOT/rel
 if not p.exists():continue
 dest=ROOT/"deliverables/history/1.2.1"/rel
 if not dest.exists():dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dest)
for rel in ("cases/T2/eval/rehearse.py",):
 p=ROOT/rel;original=ROOT/"preflight/renumber-20261229/history"/rel
 if not original.exists():original.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,original)
 s=p.read_text(encoding="utf-8")
 s=s.replace("import json\n","import json\nimport os\n",1)
 s=s.replace("capture_output=True, text=True, timeout=10",
  'capture_output=True, text=True, encoding="utf-8",\n                env=dict(os.environ, PYTHONIOENCODING="utf-8"), timeout=10')
 p.write_text(s,encoding="utf-8")
p=ROOT/"build_current_evaluation.py";s=p.read_text(encoding="utf-8")
anchor='    write(ROOT/"rubric-v1.0.md",rubric)\n'
if 'rubric = rubric.replace("### 2.5 5 次中位数"' not in s:
 replacement='''    rubric = rubric.replace("### 2.5 5 次中位数","### 2.5 三轮主结果与补充观察")
    rubric = rubric.replace("对每个子项取 5 个有效 Run 的中位数，再算维度分。",
        "主结果按最先取得的 3 个有效 Run 逐子项取中位数，再算维度分；第 4、5 轮单列敏感性观察，不改写锁定主分。DSH 文件盘点任务沿用已登记的 Run-02/03/04 数值评分例外。")
    rubric = rubric.replace("5 次中位数在只剩 1–2 次时没有稳定性意义；",
        "三轮是正式评分最低门槛，五轮为采集目标。只剩 1–2 次时没有稳定性意义；")
'''
 assert anchor in s;s=s.replace(anchor,replacement+anchor,1)
 p.write_text(s,encoding="utf-8")
# Stage-specific verdicts must remain directly reachable from the current evidence index.
p=ROOT/"publication_checks.py";s=p.read_text(encoding="utf-8")
anchor='''        elif ref==primary:
'''
if 'for phase in ("phase1","phase2"):' not in s:
 s=s.replace(anchor,'''            for phase in ("phase1","phase2"):
                stage=target/phase
                if stage.is_dir():
                    candidates.extend(sorted(p for p in stage.iterdir()
                        if p.is_file() and "verdict" in p.name.lower() and p.suffix==".json"))
'''+anchor,1);p.write_text(s,encoding="utf-8")
# Keep the unsuccessful test run as part of the audit trail.
for rel in ("test-matrix.json","test-logs/native-T2.log"):
 p=OUT/rel;dest=OUT/("before-encoding-fix/"+rel)
 if p.exists() and not dest.exists():dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dest)
# Partition damaged JSONL into proven valid events and exact rejected bytes; never synthesize events.
findings=json.loads((OUT/"format-findings.json").read_text(encoding="utf-8"))
for entry in findings:
 if entry["kind"]!="jsonl_parse":continue
 p=ROOT/entry["path"];raw=p.read_bytes();parts=raw.splitlines(keepends=True);valid=[];rejected=[];all_bytes=[]
 for i,line in enumerate(parts,1):
  all_bytes.append(line)
  try:obj=json.loads(line);valid.append(obj)
  except (ValueError,UnicodeError):
   rejected.append({"line":i,"bytes_base64":base64.b64encode(line).decode("ascii"),"sha256":hashlib.sha256(line).hexdigest()})
 assert b"".join(all_bytes)==raw
 dest=OUT/"normalized"/(p.name+".valid-events.jsonl")
 dest.write_text("".join(json.dumps(x,ensure_ascii=False)+"\n" for x in valid),encoding="utf-8")
 rejects=OUT/"normalized"/(p.name+".rejected-lines.json")
 rejects.write_text(json.dumps(rejected,indent=2)+"\n",encoding="utf-8")
 entry.update(status="partial_events_preserved_with_rejected_bytes",valid_events=len(valid),rejected_physical_lines=len(rejected),
   derivative=dest.relative_to(ROOT).as_posix(),rejected_bytes=rejects.relative_to(ROOT).as_posix(),
   limitation="Incomplete historical capture. No rejected event is reconstructed or used to change a score.")
(OUT/"format-findings.json").write_text(json.dumps(findings,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
# Classify historical copied-document context and product-generated citations explicitly.
refdata=json.loads((OUT/"document-reference-resolution.json").read_text(encoding="utf-8"))
for row in refdata["references"]:
 if row["status"]!="historical_unresolved_reference":continue
 source,target=row["source"],row["target"]
 if "/previous-" in source:
  candidate=ROOT/target
  if candidate.exists():row.update(status="snapshot_root_context_resolved",resolved_path=target)
 elif "/history/before-T6-2-link-correction/" in source:
  logical=source.split("/history/",1)[0]+"/REPORT.md"
  candidate=(ROOT/logical).parent/target
  if candidate.exists():row.update(status="snapshot_original_context_resolved",resolved_path=candidate.relative_to(ROOT).as_posix())
 elif "/shares/" in source and "reply-source.md" in source:row["status"]="verbatim_product_file_citation"
 elif "/runtime-bundles/" in source:row["status"]="bundled_vendor_document_reference"
 elif source=="preflight/phase4-evidence/WorkBuddy-T1-three-runs-20261219/acceptance.md":
  fixed="preflight/phase4-evidence/WorkBuddy-T1/native/input-manifest.json"
  assert (ROOT/fixed).is_file()
  row.update(status="historical_link_erratum",resolved_path=fixed,reason="Original relative link goes up two extra directories; raw acceptance is retained.")
refdata["counts"]=collections.Counter(x["status"] for x in refdata["references"])
(OUT/"document-reference-resolution.json").write_text(json.dumps(refdata,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(json.dumps({"reference_counts":refdata["counts"],"changed":["legacy policy","synthetic rehearsal encoding","current rubric wording","phase evidence index"]},ensure_ascii=False))

