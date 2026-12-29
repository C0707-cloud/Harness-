"""Compare installed runtime files with locally cached, integrity-pinned npm archives."""
from pathlib import Path
import base64,collections,csv,gzip,hashlib,json,tarfile,time,sys
ROOT=Path.cwd();OUT=ROOT/"preflight/full-audit-20261229"
sys.stdout.reconfigure(encoding="utf-8")
with gzip.open(OUT/"file-ledger.csv.gz","rt",encoding="utf-8") as f:
 ledger={r["path"].casefold():r for r in csv.DictReader(f)}
packages=[];compared=set();matched=set();different=[];missing=[];start=time.monotonic()
with gzip.open(OUT/"vendor-member-checks.csv.gz","wt",encoding="utf-8",newline="") as f:
 writer=csv.DictWriter(f,fieldnames=["path","status","expected_sha256","actual_sha256"]);writer.writeheader()
 for runtime in (".dsh-preflight-runtime",".doubao-preflight-runtime"):
  lock=ROOT/runtime/"node_modules/.package-lock.json"
  if not lock.exists():continue
  records=json.loads(lock.read_text(encoding="utf-8"))["packages"]
  for index,(name,meta) in enumerate(records.items(),1):
   item={"runtime":runtime,"package_path":name,"version":meta.get("version")}
   options=[v for v in meta.get("integrity","").split() if v.startswith(("sha512-","sha1-"))]
   if not options:item["status"]="no_integrity_declared";packages.append(item);continue
   algorithm,encoded=options[0].split("-",1);expected=base64.b64decode(encoded).hex()
   cache=ROOT/runtime/"cache/_cacache/content-v2"/algorithm/expected[:2]/expected[2:4]/expected[4:]
   if not cache.exists():item["status"]="cache_not_available";packages.append(item);continue
   digest=hashlib.new(algorithm)
   with cache.open("rb") as source:
    while b:=source.read(1024*1024):digest.update(b)
   if digest.hexdigest()!=expected:item["status"]="cached_integrity_mismatch";packages.append(item);continue
   item.update(status="verified",files=0,different=0,missing=0)
   try:
    with tarfile.open(cache,mode="r|*") as tar:
     for member in tar:
      if not member.isfile():continue
      parts=Path(member.name.replace("\\","/")).parts
      if not parts or parts[0] not in ("package",Path(name).name) or ".." in parts:
       item["status"]="archive_member_layout_unverified";continue
      rel=(Path(runtime)/name/Path(*parts[1:])).as_posix()
      row=ledger.get(rel.casefold())
      member_hash=hashlib.sha256()
      stream=tar.extractfile(member)
      while b:=stream.read(1024*1024):member_hash.update(b)
      digest=member_hash.hexdigest();item["files"]+=1
      if row is None:
       status="not_installed";item["missing"]+=1;missing.append(rel)
      elif row["sha256"]==digest:
       status="match";matched.add(rel.casefold());compared.add(rel.casefold())
      else:
       status="differs_from_cached_archive";item["different"]+=1;different.append(rel);compared.add(rel.casefold())
      writer.writerow({"path":rel,"status":status,"expected_sha256":digest,"actual_sha256":row["sha256"] if row else ""})
   except (tarfile.TarError,OSError,ValueError) as e:item["status"]="archive_read_error";item["error_type"]=type(e).__name__
   packages.append(item)
   if index%100==0:print(json.dumps({"runtime":runtime,"packages":index,"unique_compared":len(compared),"elapsed_seconds":round(time.monotonic()-start)}),flush=True)
summary={"packages":len(packages),"package_statuses":collections.Counter(p["status"] for p in packages),
 "unique_installed_files_compared":len(compared),"unique_installed_files_matching":len(matched),
 "different_file_references":len(different),"not_installed_member_references":len(missing),
 "differences":different,"not_installed_members":missing,
 "scope":"Local cache SRI plus byte comparison. Missing cache, generated files and post-install changes are retained as explicit limits, not automatically repaired."}
(OUT/"vendor-integrity.json").write_text(json.dumps({"summary":summary,"packages":packages},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(json.dumps({k:v for k,v in summary.items() if k not in ("differences","not_installed_members")},ensure_ascii=False,indent=2),flush=True)

