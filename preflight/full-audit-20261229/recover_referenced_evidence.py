
"""Recover only three explicitly referenced local dispatch archives into an audit mirror."""
from pathlib import Path
import csv,json,hashlib,os,shutil
ROOT=Path.cwd();OUT=ROOT/"preflight/full-audit-20261229"
register=json.loads((ROOT/"preflight/merged-20261226/register.json").read_text(encoding="utf-8"))
results=[]
base=(Path(os.environ["LOCALAPPDATA"])/"HardnessVmDispatch/runs").resolve()
for record in register["records"]:
 if record["product"]!="DSH" or record["task"] not in ("T1","T3","T4") or record.get("run_number")!=1 or record["cohort"]!="current_core":continue
 reference=record["evidence_paths"][0]
 dispatch=reference.split("/runs/",1)[1].split("/",1)[0]
 folder=(base/dispatch).resolve()
 assert folder.parent==base and dispatch.startswith("dispatch-")
 item={"product":"DSH","task":record["task"],"run_id":record["run_id"],"original_reference":reference,"dispatch_id":dispatch,"archives":[]}
 if not folder.is_dir():item["status"]="referenced_local_dispatch_unavailable"
 else:
  candidates=sorted(folder.glob(record["run_id"]+"*.zip"))
  for archive in candidates:
   dest=OUT/"recovered-evidence"/dispatch/archive.name
   dest.parent.mkdir(parents=True,exist_ok=True)
   source_hash=hashlib.file_digest(archive.open("rb"),"sha256").hexdigest()
   if not dest.exists():shutil.copy2(archive,dest)
   with dest.open("rb") as stream:copied_hash=hashlib.file_digest(stream,"sha256").hexdigest()
   assert source_hash==copied_hash
   item["archives"].append({"path":dest.relative_to(ROOT).as_posix(),"sha256":source_hash,"size":dest.stat().st_size})
  item["status"]="archives_mirrored" if candidates else "referenced_archive_not_found"
 results.append(item)
(OUT/"external-reference-recovery.json").write_text(json.dumps(results,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(json.dumps([{"task":x["task"],"status":x["status"],"archives":len(x["archives"])} for x in results]))

