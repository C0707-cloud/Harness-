
"""Audit all local manifest path/hash assertions without assuming historical snapshots equal live files."""
from pathlib import Path
import collections,hashlib,json,re,zipfile
ROOT=Path.cwd();OUT=ROOT/"preflight/full-audit-20261229";HISTORY=ROOT/"preflight/renumber-20261229/history"
candidates=json.loads((OUT/"manifest-files.json").read_text(encoding="utf-8"))
candidates += [p.relative_to(ROOT).as_posix() for p in (ROOT/"deliverables/history/1.2.1").rglob("manifest.json")]
cache={}
def sha(p):
 if p not in cache:
  with p.open("rb") as f:cache[p]=hashlib.file_digest(f,"sha256").hexdigest()
 return cache[p]
def entries(obj,pointer=""):
 if isinstance(obj,dict):
  path=obj.get("path") or obj.get("archive_path")
  digest=obj.get("sha256")
  if isinstance(path,str) and isinstance(digest,str) and re.fullmatch(r"[0-9a-fA-F]{64}",digest):
   yield pointer,path,digest.lower()
  for k,v in obj.items():yield from entries(v,pointer+"/"+k)
 elif isinstance(obj,list):
  for i,v in enumerate(obj):yield from entries(v,pointer+"/"+str(i))
results=[]
for rel in dict.fromkeys(candidates):
 p=ROOT/rel
 if not p.is_file():continue
 try:obj=json.loads(p.read_text(encoding="utf-8-sig"))
 except (UnicodeError,ValueError):continue
 for pointer,path,expected in entries(obj):
  row={"manifest":rel,"pointer":pointer,"path":path,"expected_sha256":expected}
  name=path.replace("\\","/")
  if re.match(r"^[A-Za-z]:/",name):row["status"]="external_observed_path";results.append(row);continue
  bases=[ROOT,HISTORY,p.parent,p.parent/"workspace",p.parent/"workspace/input",p.parent/"input",
   p.parent/"review/workspace",p.parent/"review/workspace/input",p.parent.parent/"workspace",p.parent.parent/"workspace/input"]
  for version in ("1.0","1.1","1.2","1.2.1"):
   bases.append(ROOT/"deliverables/history"/version)
  existing=[]
  for base in bases:
   q=(base/name).resolve()
   if q.is_relative_to(ROOT) and q.is_file() and q not in existing:existing.append(q)
  matched=next((q for q in existing if sha(q)==expected),None)
  if matched:row.update(status="verified",resolved=matched.relative_to(ROOT).as_posix())
  elif any(x in p.name for x in ("pre.json","post.json","diff.json")):
   row["status"]="observed_snapshot_not_embedded"
  elif "/history/" in rel:
   row["status"]="historical_generated_reference_superseded"
  elif not existing:row["status"]="reference_not_embedded_at_portable_path"
  else:row.update(status="needs_context_review",candidate_paths=[q.relative_to(ROOT).as_posix() for q in existing])
  results.append(row)
zip_results=[]
archives=[ROOT/"deliverables/Harness-four-tasks-20261229.zip"]+sorted((ROOT/"deliverables/history").rglob("Harness-four-tasks-20261229.zip"))
for p in archives:
 with zipfile.ZipFile(p) as z:
  manifests=[n for n in z.namelist() if n.endswith("/data/manifest.json") or n=="data/manifest.json"]
  row={"archive":p.relative_to(ROOT).as_posix(),"crc_ok":z.testzip() is None,"files_checked":0,"mismatches":[]}
  for name in manifests:
   prefix=name[:-len("data/manifest.json")]
   obj=json.loads(z.read(name))
   for pointer,path,digest in entries(obj):
    row["files_checked"]+=1;target=prefix+path
    if target not in z.namelist() or hashlib.sha256(z.read(target)).hexdigest()!=digest:row["mismatches"].append(path)
  # Sidecar files describe exactly the archive next to them.
  sidecar=p.with_name(p.name+".sha256")
  if sidecar.is_file():row["sidecar_sha256_matches"]=(sidecar.read_text(encoding="utf-8-sig").split()[0].lower()==sha(p))
  zip_results.append(row)
summary={"manifest_files_examined":len(set(candidates)),"path_hash_assertions":len(results),"statuses":collections.Counter(r["status"] for r in results),
 "reader_zip_manifests":zip_results,
 "scope":"Portable hash assertions are verified against explicit local contexts. Historical generated references and observed VM snapshots remain separate; unresolved assertions are not counted as verified."}
(OUT/"manifest-reference-checks.json").write_text(json.dumps({"summary":summary,"assertions":results},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(json.dumps(summary,ensure_ascii=False))

