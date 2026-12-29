
"""Classify census findings and create lossless derivatives; never edit source evidence."""
from pathlib import Path
import collections,csv,hashlib,io,json,posixpath,re,sys
ROOT=Path.cwd();OUT=ROOT/"preflight/full-audit-20261229"
def save(n,x):(OUT/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
def sha(b):return hashlib.sha256(b).hexdigest()
findings=json.loads((OUT/"structural-issues.json").read_text(encoding="utf-8"))
results=[];(OUT/"normalized").mkdir(exist_ok=True)
for row in findings:
 p=ROOT/row["path"];entry=dict(row,raw_sha256=sha(p.read_bytes()),source_preserved=True)
 if row["kind"]=="jsonl_parse":
  try:
   text=p.read_text(encoding="utf-8-sig");decoder=json.JSONDecoder(strict=False);objects=[];cursor=0
   while cursor<len(text):
    while cursor<len(text) and text[cursor].isspace():cursor+=1
    if cursor==len(text):break
    obj,end=decoder.raw_decode(text,cursor);objects.append(obj);cursor=end
   derived=OUT/"normalized"/(p.name+".normalized.jsonl")
   data="".join(json.dumps(obj,ensure_ascii=False,separators=(",",":"))+"\n" for obj in objects).encode("utf-8")
   assert [json.loads(line) for line in data.decode().splitlines()]==objects
   derived.write_bytes(data)
   entry.update(status="lossless_json_stream_normalized",objects=len(objects),derivative=derived.relative_to(ROOT).as_posix(),derived_sha256=sha(data),
    limitation="Unescaped control characters were accepted only for recovery. Original capture syntax remains defective; this derivative does not repair missing events or prove provenance.")
  except (ValueError,UnicodeError) as e:entry.update(status="unrecoverable_without_assumptions",error=str(e)[:180])
 elif row["kind"]=="csv_row_width_variance":
  rows=list(csv.reader(io.StringIO(p.read_text(encoding="utf-8-sig"))))
  derived=OUT/"normalized/phase4-run-register.lossless.json"
  converted=[{"csv_record":i+2,"field_count":len(values),"stable_first_nine":dict(zip(rows[0][:9],values[:9])),"raw_tail_fields":values[9:]} for i,values in enumerate(rows[1:])]
  assert [list(v["stable_first_nine"].values())+v["raw_tail_fields"] for v in converted]==rows[1:]
  save("normalized/phase4-run-register.lossless.json",{"source":row["path"],"header":rows[0],"records":converted})
  entry.update(status="lossless_derivative_created",derivative=derived.relative_to(ROOT).as_posix(),derived_sha256=sha(derived.read_bytes()),records=len(converted),
   limitation="Unquoted historical tail fields are retained as a list, not guessed back into review_status/notes. Current merge intentionally relies on the first nine stable fields.")
 else:entry["status"]="pending_jsonc_check"
 results.append(entry)
save("format-findings.json",results)

refs=json.loads((OUT/"document-references.json").read_text(encoding="utf-8"))
def resolve_snapshot(source,target):
 source=source.replace("\\","/");original=None
 for prefix in ("preflight/renumber-20261229/history/","deliverables/history/1.0/","deliverables/history/1.1/","deliverables/history/1.2/"):
  if source.startswith(prefix):original=source[len(prefix):];break
 if source.startswith("preflight/final-report-20261226/history/"):
  original=source.split("/history/",1)[1].replace("__","/")
 candidates=[]
 if original:
  logical=posixpath.normpath(posixpath.join(posixpath.dirname(original),target))
  candidates.extend([ROOT/logical,ROOT/"preflight/renumber-20261229/history"/logical])
  for version in ("1.0","1.1","1.2"):candidates.append(ROOT/"deliverables/history"/version/logical)
 return next((p.relative_to(ROOT).as_posix() for p in candidates if p.is_file() or p.is_dir()),None)
for row in refs:
 if row["status"]=="missing":
  resolved=resolve_snapshot(row["source"],row["target"])
  if resolved:row.update(status="snapshot_original_context_resolved",resolved_path=resolved)
  elif not row["current"]:row["status"]="historical_unresolved_reference"
save("document-reference-resolution.json",{"counts":collections.Counter(x["status"] for x in refs),"references":refs})
print(json.dumps({"formats":[{k:v for k,v in r.items() if k in ("path","status","objects","records","error")} for r in results],
"reference_statuses":collections.Counter(x["status"] for x in refs)},ensure_ascii=False,indent=2))

