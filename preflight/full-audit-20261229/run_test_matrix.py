
"""Run each checker in an isolated process against synthetic inputs only."""
from pathlib import Path
import json,os,re,subprocess,sys,time
ROOT=Path.cwd();OUT=ROOT/"preflight/full-audit-20261229";(OUT/"test-logs").mkdir(exist_ok=True)
groups=[("publication",["-m","unittest","discover","-s","tests","-q"]),
 ("observability",["-m","unittest","discover","-s","obs/tests","-q"]),
 ("native-T1",["cases/T1/eval/test_checker.py"])]
groups += [(f"native-T{i}",[f"cases/T{i}/eval/rehearse.py"]) for i in range(2,7)]
results=[]
for name,args in groups:
 start=time.monotonic()
 process=subprocess.run([sys.executable,"-B",*args],cwd=ROOT,capture_output=True,timeout=180,
  env=dict(os.environ,PYTHONIOENCODING="utf-8"))
 text=(process.stdout+b"\n"+process.stderr).decode("utf-8",errors="replace")
 (OUT/"test-logs"/(name+".log")).write_text(text,encoding="utf-8")
 match=re.search(r"Ran (\d+) tests?",text) or re.search(r"ALL PASS \((\d+)/\d+\)",text)
 skip=re.search(r"skipped=(\d+)",text)
 row={"group":name,"command":[sys.executable,"-B",*args],"exit_code":process.returncode,
  "checks":int(match[1]) if match else None,"skipped":int(skip[1]) if skip else 0,"seconds":round(time.monotonic()-start,3),
  "log":f"test-logs/{name}.log"}
 results.append(row);print(json.dumps(row),flush=True)
summary={"total_checks":sum(r["checks"] or 0 for r in results),"skipped":sum(r["skipped"] for r in results),
 "failed_groups":[r["group"] for r in results if r["exit_code"]!=0],
 "scope":"Synthetic checker and code regression. No real product submission, VM access or regrading."}
(OUT/"test-matrix.json").write_text(json.dumps({"summary":summary,"groups":results},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(json.dumps(summary),flush=True)

