
"""Replay retained content with frozen checkers, without running any product or submitted code."""
from pathlib import Path
import collections,csv,gzip,hashlib,json,os,subprocess,sys,tempfile,zipfile
ROOT=Path.cwd();OUT=ROOT/"preflight/full-audit-20261229";(OUT/"replayed-verdicts").mkdir(exist_ok=True)
source=json.loads((ROOT/"preflight/merged-20261226/register.json").read_text(encoding="utf-8"))
current=json.loads((ROOT/"preflight/current-20261229/provenance.json").read_text(encoding="utf-8"))["records"]
lookup={(r["product"],r["record_id"]):r for r in source["records"]}
with gzip.open(OUT/"file-ledger.csv.gz","rt",encoding="utf-8") as f:
 archives=[ROOT/r["path"] for r in csv.DictReader(f) if r["path"].endswith(".zip") and "node_modules" not in r["path"]]
archives+=list((OUT/"recovered-evidence").rglob("*.zip"))
archive_index=collections.defaultdict(list)
for p in archives:
 with zipfile.ZipFile(p) as z:
  if "trial.json" not in z.namelist():continue
  trial=json.loads(z.read("trial.json"))
  phase=2 if p.stem.endswith("-phase2") else trial.get("phase",1)
  archive_index[trial["run_id"]].append((phase,p))
results=[]
def local_workspaces(base):
 candidates=[base] if (base/"output").is_dir() else []
 for name in ("recovered-workspace","checker-workspace","review/workspace","workspace"):
  p=base/name
  if (p/"output").is_dir():candidates.append(p)
 return candidates
def response(base,phase=None):
 names=([f"phase{phase}-response.md",f"phase{phase}-response.txt","response-from-jsonl.txt"] if phase else [])+["response.md","response.txt","raw/final-response.txt","final-response.txt"]
 return next((base/n for n in names if (base/n).is_file()),None)
def invoke(task,rid,workspace=None,reply=None,phase=None,prior=None,suffix=""):
 target=OUT/"replayed-verdicts"/(rid+suffix+".json")
 command=[sys.executable,"-B",str(ROOT/"cases"/task/"eval/checker.py"),"--run-id",rid,"--out",str(target)]
 if task=="T1":
  input_dir=workspace/"input" if workspace and (workspace/"input").is_dir() else ROOT/"cases/T1/input"
  command+=["--input-dir",str(input_dir)]
  if workspace:
   command+=["--output-dir",str(workspace/"output")]
   if (workspace/"input").is_dir():command+=["--workspace",str(workspace)]
  else:command+=["--response",str(reply)]
 else:
  if workspace:command+=["--workspace",str(workspace)]
  if reply:command+=["--response",str(reply)]
  if phase:command+=["--phase",str(phase)]
  if prior:command+=["--prior",str(prior)]
 run=subprocess.run(command,cwd=ROOT,capture_output=True,timeout=45,env=dict(os.environ,PYTHONIOENCODING="utf-8"))
 if not target.is_file():return {"error":"checker_did_not_write_verdict","exit_code":run.returncode}
 value=json.loads(target.read_text(encoding="utf-8"))
 return {"overall_pass":value["overall_pass"],"exit_code":run.returncode,"verdict":target.relative_to(ROOT).as_posix(),
  "input_scope":"archived_workspace" if workspace and (workspace/"input").is_dir() else "frozen_reference_content_only",
  "source_workspace":workspace.relative_to(ROOT).as_posix() if workspace and workspace.is_relative_to(ROOT) else None}
with tempfile.TemporaryDirectory(prefix="harness-content-replay-") as tmp:
 temp=Path(tmp)
 for index,p in enumerate(current):
  r=next(r for r in source["records"] if r["record_id"]==p["source_record_id"] and r["task"]==p["source_task"])
  rid=p["current_record_id"];task=p["source_task"];bases=[];stages={};item={"record_id":rid,"native_run_id":p["native_run_id"],"source_task":task,"expected_result":p["source_result"],"replays":[]}
  for ref in r.get("evidence_paths",[]):
   candidate=ROOT/ref
   if candidate.is_dir():bases.append(candidate)
  primary=ROOT/r["evidence_link"]
  if primary.is_file() and ("verdict" in primary.name or primary.name=="acceptance.md"):bases.insert(0,primary.parent)
  if p["source_files"]:
   f=ROOT/p["source_files"][0]["path"]
   if "verdict" in f.name and f.parent not in bases:bases.insert(0,f.parent)
  if r["product"]=="豆包工作":
   number=r["run_number"];db=ROOT/"preflight/Doubao/trials"
   if task=="T3":
    bases.insert(0,db/"2026-12-09-T3-manual" if number==1 else db/"2026-12-20-T3-runs"/f"Run-{number:02d}")
   elif task=="T6":
    bases.insert(0,db/"2026-12-11-T6-manual" if number==1 else db/"2026-12-20-T6-runs"/f"Run-{number:02d}")
   elif task=="T4" and number==1:
    base=db/"2026-12-09-T4-manual"
    # The actual two checkpoint workspaces and transcribed replies are retained separately.
    for phase,wsname in ((1,"workspace"),(2,"phase2-workspace")):
     dest=temp/f"db-t4-{phase}";dest.mkdir()
     import shutil
     shutil.copytree(base/wsname,dest/"workspace")
     (dest/"response.txt").write_bytes((base/f"stage{phase}-response-visible-transcription.txt").read_bytes())
     stages[phase]=dest
  zipped=[]
  for phase,archive in archive_index.get(p["native_run_id"],[]):
   dest=temp/f"{index}-{len(zipped)}";dest.mkdir()
   with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    for member in z.infolist():
     resolved=(dest/member.filename.replace("\\","/")).resolve()
     assert resolved.is_relative_to(dest.resolve()) and not ((member.external_attr>>16)&0o170000)==0o120000
    z.extractall(dest)
   zipped.append(dest);bases.insert(0,dest)
   if task=="T4":stages.setdefault(phase,dest)
  if task=="T4":
   for base in bases:
    for phase in (1,2):
     if (base/f"phase{phase}").is_dir():stages.setdefault(phase,base/f"phase{phase}")
   for base in bases:
    for phase in (1,2):
     if (base/f"phase{phase}-response.md").is_file():stages.setdefault(phase,base)
   prior=None
   for phase in (1,2):
    if phase not in stages:continue
    base=stages[phase];workspaces=local_workspaces(base);reply=response(base,phase)
    if not reply or (phase==2 and prior is None):continue
    verdict=invoke(task,rid,workspace=workspaces[0] if workspaces else None,reply=reply,phase=phase,prior=prior,suffix=f"-phase{phase}")
    verdict["phase"]=phase;item["replays"].append(verdict)
    if phase==1 and "verdict" in verdict:prior=ROOT/verdict["verdict"]
   full=len(item["replays"])==2
  elif p["source_cohort"]!="input_incompatible":
   workspaces=[w for base in bases for w in local_workspaces(base)]
   if workspaces:
    item["replays"].append(invoke(task,rid,workspace=workspaces[0]));full=True
   else:
    reply=next((x for base in bases if (x:=response(base))),None)
    if reply:item["replays"].append(invoke(task,rid,reply=reply));full=True
    else:full=False
   # Attachment content is a separate observation and cannot turn an absent product workspace into a pass.
   if not full and task=="T1" and r["product"]=="豆包工作":
    attachment=next((base/"attachment-content-copy" for base in bases if (base/"attachment-content-copy").is_dir()),None)
    if attachment:
     ws=temp/f"attachment-{index}";(ws/"output").mkdir(parents=True)
     for child in attachment.iterdir():
      if child.is_file():(ws/"output"/child.name).write_bytes(child.read_bytes())
     item["attachment_content_replay"]=invoke(task,rid,workspace=ws,suffix="-attachment-content")
  else:full=False
  item["status"]="full_content_replay" if full else "partial_content_replay" if item["replays"] else "retained_evidence_only"
  if full and all("overall_pass" in x for x in item["replays"]) and p["source_result"] in ("pass","fail"):
   actual=all(x["overall_pass"] for x in item["replays"])
   item["matches_locked_result"]=(actual==(p["source_result"]=="pass"))
  results.append(item)
summary={"records":len(results),"status_counts":collections.Counter(r["status"] for r in results),
 "locked_result_matches":sum(r.get("matches_locked_result") is True for r in results),
 "mismatches":[r["record_id"] for r in results if r.get("matches_locked_result") is False],
 "checker_errors":[r["record_id"] for r in results if any("error" in v for v in r["replays"])],
 "limits":"Content replay does not re-establish original timing, environment or process visibility. Existing failures remain failures; attachment-only content is separate. Original evidence and locked scores are never modified."}
(OUT/"evidence-replay.json").write_text(json.dumps({"summary":summary,"records":results},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(json.dumps(summary),flush=True)

