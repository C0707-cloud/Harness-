from pathlib import Path
import ast,hashlib,io,json,os,re,sys,zipfile
ROOT=Path.cwd();OUT=ROOT/"preflight/full-audit-20261229"
sys.path.insert(0,str(ROOT))
sys.path.insert(0,str(OUT/"audit-libs"))
import pycdlib
from compression import zstd
def save(n,d):(OUT/n).write_text(json.dumps(d,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
def sha(b):return hashlib.sha256(b).hexdigest()
files=[]
for base,dirs,names in os.walk(ROOT):
 dirs[:]=[d for d in dirs if d not in (".git",".dsh-preflight-runtime",".doubao-preflight-runtime","__pycache__") and (Path(base)/d).resolve()!=OUT.resolve()]
 files.extend(Path(base)/n for n in names)
syntax=[]
for p in files:
 if p.suffix==".py":
  try:
   t=ast.parse(p.read_text(encoding="utf-8-sig"));compile(t,str(p),"exec")
   syntax.append({"path":p.relative_to(ROOT).as_posix(),"status":"passed"})
  except (SyntaxError,UnicodeError) as e:syntax.append({"path":p.relative_to(ROOT).as_posix(),"status":"failed","type":type(e).__name__,"line":getattr(e,"lineno",None)})
save("owned-python.json",syntax)
from build_current_evaluation import MAP,alias
assets=[]
for native,current in MAP.items():
 base=ROOT/"cases"/native;reading=ROOT/"tasks"/current
 expected={p.relative_to(base/"input").as_posix():p.read_bytes() for p in (base/"input").rglob("*") if p.is_file()}
 with zipfile.ZipFile(base/"input.zip") as z:actual={n:z.read(n) for n in z.namelist() if not n.endswith("/")}
 if actual and all(n.startswith("input/") for n in actual):actual={n[6:]:b for n,b in actual.items()}
 assets.append({"path":str((base/"input.zip").relative_to(ROOT)),"status":"passed" if actual==expected else "mismatch","files":len(actual)})
 for name in ("TASK.md","TASK_PHASE2.md"):
  if (base/name).exists():
   exact=alias((base/name).read_text(encoding="utf-8-sig"))==(reading/name).read_text(encoding="utf-8-sig")
   assets.append({"path":str((reading/name).relative_to(ROOT)),"status":"passed" if exact else "mismatch"})
 assets.append({"path":str((reading/"input.zip").relative_to(ROOT)),"status":"passed" if (reading/"input.zip").read_bytes()==(base/"input.zip").read_bytes() else "mismatch"})
save("task-assets.json",assets)
iso_results=[]
for p in [p for p in files if p.suffix==".iso"]:
 iso=pycdlib.PyCdlib();entries=[]
 try:
  iso.open(str(p))
  for dirname,dirs,names in iso.walk(joliet_path="/"):
   for n in names:
    member=dirname.rstrip("/")+"/"+n;buf=io.BytesIO();iso.get_file_from_iso_fp(buf,joliet_path=member);blob=buf.getvalue()
    entries.append({"path":member,"bytes":len(blob),"sha256":sha(blob)})
  iso_results.append({"path":p.relative_to(ROOT).as_posix(),"status":"passed","entries":entries})
 except Exception as e:iso_results.append({"path":p.relative_to(ROOT).as_posix(),"status":"failed","error_type":type(e).__name__,"message":str(e)[:160]})
 finally:
  try:iso.close()
  except Exception:pass
save("iso-readback.json",iso_results)
compressed=[]
for base in (ROOT/"preflight",ROOT/".doubao-preflight-runtime"):
 for p in base.rglob("*"):
  if p.suffix not in (".zst",".zstd") or p.is_relative_to(OUT):continue
  count=0
  try:
   with zstd.open(p,"rb") as f:
    while b:=f.read(1024*1024):count+=len(b)
   compressed.append({"path":p.relative_to(ROOT).as_posix(),"status":"passed","decompressed_bytes":count})
  except Exception as e:compressed.append({"path":p.relative_to(ROOT).as_posix(),"status":"failed","error_type":type(e).__name__})
save("zstd-integrity.json",compressed)
active={"README.md","FINAL-REPORT.md","SUMMARY.md","BRIEFING.md","PUBLIC-CONCLUSIONS.md","DELIVERY.md","TASKS.md","PROJECT-AUDIT.md","DEVELOPMENT.md","rubric-v1.0.md","评测协议.md","H-评分与排名现状.md","H1-H8抽样目标修订-2026-12-17.md","H1-H8评分与排名执行计划.md","H-评分证据审计与补跑计划.md"}
refs=[];bad=[]
for p in files:
 if p.suffix!=".md":continue
 rel=p.relative_to(ROOT).as_posix();current=rel in active or rel.startswith(("tasks/","preflight/current-20261229/","deliverables/Harness-four-tasks-20261229/"))
 mark=chr(96)+r"{3,}";text=re.sub(r"(?ms)^"+mark+r".*?^"+mark+r"\s*$","",p.read_text(encoding="utf-8-sig"))
 for target in re.findall(r"\[[^\]]*\]\(([^)]+)\)",text):
  if re.match(r"https?://|mailto:|#",target):continue
  target=target.split("#",1)[0].split("?",1)[0]
  if not target:continue
  if re.match(r"[A-Za-z]:[/\\]",target):status="external_local_reference"
  elif any(x in target for x in ("<",">","*",chr(36)+"{","{run","{task")):status="template_reference"
  else:status="exists" if (p.parent/target).exists() else "missing"
  row={"source":rel,"target":target,"status":status,"current":current};refs.append(row)
  if current and status=="missing":bad.append(row)
save("document-references.json",refs)
summary={"owned_python_files":len(syntax),"python_failures":[r for r in syntax if r["status"]!="passed"],
 "task_checks":len(assets),"task_mismatches":[r for r in assets if r["status"]!="passed"],
 "iso_files":len(iso_results),"iso_failures":[r for r in iso_results if r["status"]!="passed"],
 "zstd_files":len(compressed),"zstd_failures":[r for r in compressed if r["status"]!="passed"],
 "references":len(refs),"current_missing_references":bad,"historical_missing_references":sum(r["status"]=="missing" and not r["current"] for r in refs)}
save("owned-assets-summary.json",summary)
print(json.dumps(summary,ensure_ascii=False,indent=2),flush=True)

