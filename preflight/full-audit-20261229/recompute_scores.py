"""Recompute score arithmetic from source raw scores and published medians."""
from pathlib import Path
from fractions import Fraction
from statistics import median
import json,re,sys
ROOT=Path.cwd();OUT=ROOT/"preflight/full-audit-20261229"
sys.stdout.reconfigure(encoding="utf-8")
W={"H1":15,"H2":13,"H3":12,"H4":15,"H5":13,"H6":13,"H7":12,"H8":7}
N={"H1":4,"H2":3,"H3":3,"H4":4,"H5":3,"H6":3,"H7":4,"H8":3}
ITEMS={f"{h}.{i}":Fraction(w,N[h]) for h,w in W.items() for i in range(1,N[h]+1)}
def read(name):return (ROOT/name).read_text(encoding="utf-8-sig")
def load(name):return json.loads(read(name))
def item(key):return key if key.startswith("H") else "H"+key
def value(cell):
 text=cell.strip().strip("*")
 if re.match(r"^[012](?:$|[^\d.])",text):return int(text[0])
 if text.startswith(("N/A","NA","null","None","未知","不适用")):return None
 raise ValueError("Unexpected raw score cell: "+cell)
def expand(cell):
 match=re.match(r"^(H[1-8])\.([1-4])(?:[–—-]H?[1-8]?\.?([1-4]))?",cell)
 if not match:return []
 a=int(match[2]);b=int(match[3] or a)
 return [f"{match[1]}.{i}" for i in range(a,b+1)]
def md_scores(name,columns,already_medians=False,replicate_original=False):
 result={}
 for line in read(name).splitlines():
  if not line.startswith("|"):continue
  cells=[s.strip() for s in re.split(r"(?<!\\)\|",line.strip().strip("|"))]
  keys=expand(cells[0])
  if not keys:continue
  vals=[value(cells[c]) for c in columns]
  for key in keys:
   if key in result:continue
   result[key]=vals[0] if already_medians else ([vals[0],vals[0],vals[1]] if replicate_original else vals)
 assert set(result)==set(ITEMS),(name,len(result),set(ITEMS)-set(result))
 return result
def aggregate(raw,level):
 if level=="published_medians":return raw
 result={}
 for k,scores in raw.items():
  valid=[s for s in scores if type(s) is int]
  assert all(s in (0,1,2) for s in valid),(k,scores)
  result[k]=median(valid) if len(valid)>=3 else None
 return result
cells={}
def add(product,task,raw,source,level="per_run_scores"):
 med=aggregate(raw,level)
 points=sum((Fraction(m,2)*ITEMS[k] for k,m in med.items() if m is not None),Fraction())
 maximum=sum((ITEMS[k] for k,m in med.items() if m is not None),Fraction())
 cells[product,task]={"product":product,"source_task":task,"source":source,"input_level":level,
   "numeric_items":sum(v is not None for v in med.values()),"medians":med,
   "earned_exact":str(points),"maximum_exact":str(maximum),
   "earned":float(points),"maximum":float(maximum)}
common="preflight/phase4-evidence/Codex-T1-T3-T6-h-score-20261220.md"
codex=md_scores(common,[1],True)
for task in ("T1","T3","T6"):add("Codex",task,codex,common,"published_medians")
p="preflight/phase4-evidence/Codex-T4-DeepSeek-reruns-20261220/h-score.md"
add("Codex","T4",md_scores(p,[2,3],replicate_original=True),p,"source_explicit_original_matches_first_rerun")
for product,task,p in [
 ("WorkBuddy","T1","preflight/phase4-evidence/WorkBuddy-T1-three-runs-20261219/h-score-data.json"),
 ("WorkBuddy","T4","preflight/phase4-evidence/WorkBuddy-T4-three-runs-20261219/h-score-data.json"),
 ("DSH","T1","preflight/phase4-evidence/DSH-T1/h-score-data-20261220.json")]:
 data=load(p);raw={item(k):v for k,v in data["raw_scores_by_run"].items()}
 add(product,task,raw,p)
p="preflight/phase4-evidence/WorkBuddy-T3-three-runs-20261220/h-score-data.json"
data=load(p);add("WorkBuddy","T3",{item(r["subitem"]):r["scores"] for r in data["subitems"]},p)
for product,task,p,cols in [
 ("WorkBuddy","T6","preflight/phase4-evidence/WorkBuddy-T6/h-score-evidence-matrix-20261219.md",[1,2,3]),
 ("DSH","T3","preflight/phase4-evidence/DSH-T3-three-runs-20261220/h-score.md",[2,3,4]),
 ("DSH","T4","preflight/phase4-evidence/DSH-T4-three-runs-20261220/h-score.md",[2,3,4]),
 ("DSH","T6","preflight/phase4-evidence/DSH-T6-h-score-20261220.md",[2,3,4])]:
 add(product,task,md_scores(p,cols),p)
for product,p in [
 ("豆包工作","preflight/Doubao/trials/2026-12-25-audit/h-score-data.json"),
 ("元宝专家模式","preflight/Yuanbao/trials/2026-12-25-closeout/h-score-data.json")]:
 data=load(p)
 for task in ("T1","T3","T4","T6"):
  runs=[r for r in data["runs"] if r["task"]==task]
  if all("run" in r for r in runs):runs=sorted(runs,key=lambda r:r["run"])
  chosen=runs[:3]
  add(product,task,{k:[r["subitems"].get(k,{}).get("raw") for r in chosen] for k in ITEMS},p)
register=load("preflight/merged-20261226/register.json")
mismatches=[]
for old in register["overview"]:
 key=(old["product"],old["task"])
 if key not in cells:continue
 actual=cells[key];prior=old.get("H_score") or {}
 for field,expected in [("earned",prior.get("points")),("maximum",prior.get("maximum"))]:
  if expected is None or abs(actual[field]-expected)>0.00501:
   mismatches.append({"product":key[0],"task":key[1],"field":field,"recomputed":actual[field],"registered":expected})
by_task={};totals={p:Fraction() for p in ("Codex","WorkBuddy","DSH")};denominator=Fraction();equal={p:[] for p in totals}
for task in ("T1","T3","T4","T6"):
 shared=set.intersection(*[{k for k,v in cells[p,task]["medians"].items() if v is not None} for p in totals])
 maximum=sum((ITEMS[k] for k in shared),Fraction());denominator+=maximum
 scores={}
 for product in totals:
  points=sum((Fraction(cells[product,task]["medians"][k],2)*ITEMS[k] for k in shared),Fraction())
  totals[product]+=points;equal[product].append(float(points/maximum)*100)
  scores[product]={"points_exact":str(points),"points":float(points),"percent":float(points/maximum)*100}
 by_task[task]={"shared_items":sorted(shared),"item_count":len(shared),"maximum_exact":str(maximum),"maximum":float(maximum),"scores":scores}
ranking=sorted([{"product":p,"earned_exact":str(points),"earned":float(points),"maximum_exact":str(denominator),"maximum":float(denominator),
    "percent":float(points/denominator)*100,"equal_task_sensitivity_percent":sum(equal[p])/4} for p,points in totals.items()],key=lambda r:r["earned"],reverse=True)
published=load("preflight/final-report-20261226/summary.json")["local_common_subitem_ranking"]
for row in ranking:
 expected=next(r for r in published["ranking"] if r["product"]==row["product"])
 for field,reference in [("earned","earned_display"),("maximum","maximum_display"),("percent","percent"),("equal_task_sensitivity_percent","equal_task_sensitivity_percent")]:
  if abs(row[field]-expected[reference])>0.00501:mismatches.append({"scope":"common_item_ranking","product":row["product"],"field":field,"recomputed":row[field],"published":expected[reference]})
result={"status":"passed" if not mismatches else "mismatch","rubric_weights":W,"item_count":len(ITEMS),
        "cells":list(cells.values()),"common_tasks":by_task,"ranking":ranking,"mismatches":mismatches,
        "scope":"Arithmetic and source transcription only. Does not replace original evidence judgements or reopen locked scores."}
OUT.mkdir(parents=True,exist_ok=True)
(OUT/"score-recomputation.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(json.dumps({"status":result["status"],"cells":len(cells),"ranking":ranking,"common_item_counts":{k:v["item_count"] for k,v in by_task.items()},"mismatches":mismatches},ensure_ascii=False,indent=2))

