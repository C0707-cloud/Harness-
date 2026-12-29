
from pathlib import Path
import os,json,hashlib,shutil,zipfile
ROOT=Path.cwd();OUT=ROOT/"preflight/full-audit-20261229"
dispatch="dispatch-e64890498e8344ae9f1b9531875b430d"
base=(Path(os.environ["LOCALAPPDATA"])/"HardnessVmDispatch/runs").resolve()
folder=(base/dispatch).resolve();assert folder.parent==base
result={"dispatch_id":dispatch,"source":"preflight/phase4-evidence/Codex-T1-Run02-20261219/acceptance.md","status":"archive_unavailable","logs":[]}
for p in sorted(folder.glob("t1-codex-trial-20261219T153102Z-6f3b45*.zip")):
 dest=OUT/"recovered-evidence"/dispatch/p.name;dest.parent.mkdir(parents=True,exist_ok=True)
 if not dest.exists():shutil.copy2(p,dest)
 assert hashlib.sha256(p.read_bytes()).digest()==hashlib.sha256(dest.read_bytes()).digest()
 result["archive"]={"path":dest.relative_to(ROOT).as_posix(),"sha256":hashlib.sha256(dest.read_bytes()).hexdigest()}
 with zipfile.ZipFile(dest) as z:
  assert z.testzip() is None
  result["status"]="original_archive_recovered"
  for name in ("raw/codex-cli.jsonl","raw/native-session.jsonl"):
   if name not in z.namelist():continue
   raw=z.read(name);errors=[]
   for i,line in enumerate(raw.splitlines(),1):
    try:json.loads(line)
    except ValueError:errors.append(i)
   output=dest.parent/"original-log-copies"/Path(name).name
   output.parent.mkdir(exist_ok=True);output.write_bytes(raw)
   result["logs"].append({"member":name,"path":output.relative_to(ROOT).as_posix(),"sha256":hashlib.sha256(raw).hexdigest(),"invalid_lines":errors,"bytes":len(raw)})
(OUT/"damaged-log-recovery.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(json.dumps(result))

