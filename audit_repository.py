"""Full repository census and structural checks. Never execute audited files."""
from __future__ import annotations
import ast,collections,csv,gzip,hashlib,json,os,re,sys,time,zipfile
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parent
OUT=ROOT/"preflight/full-audit-20261229"
TEXT={".py",".ps1",".cmd",".bat",".js",".cjs",".mjs",".ts",".tsx",".mts",".cts",".jsx",
      ".json",".jsonl",".csv",".md",".html",".txt",".log",".yml",".yaml",".xml",".svg",".css"}
CODE={".py",".ps1",".cmd",".bat",".js",".cjs",".mjs",".ts",".tsx",".mts",".cts",".jsx"}
NODE_CODE=CODE-{".py",".ps1",".cmd",".bat"}
def role(name):
    if name.startswith(".git/"):return "git_metadata"
    if name.startswith((".dsh-preflight-runtime/",".doubao-preflight-runtime/")):return "third_party_runtime"
    if name.startswith("deliverables/"):return "release_or_release_history"
    if name.startswith("preflight/"):return "evidence_history_or_evaluator_code"
    if name.startswith("cases/"):return "frozen_task_material"
    if name.startswith("tasks/"):return "current_task_reading_copy"
    if name.startswith("obs/") or name.endswith((".py",".ps1",".cmd")):return "project_code"
    return "project_document_or_auxiliary"
def main():
    OUT.mkdir(parents=True,exist_ok=True)
    counts=collections.Counter();formats=collections.Counter();issues=[];code=[];manifests=[];archives=[]
    total_bytes=0;count=0;start=time.monotonic();last=start
    path=OUT/"file-ledger.csv.gz"
    with gzip.open(path,"wt",encoding="utf-8",newline="") as stream:
        writer=csv.DictWriter(stream,fieldnames=["path","role","bytes","sha256","read_status","structure","notes"])
        writer.writeheader()
        for base,dirs,names in os.walk(ROOT,followlinks=False):
            dirs[:]=sorted(d for d in dirs if (Path(base)/d).resolve()!=OUT.resolve())
            for d in list(dirs):
                p=Path(base)/d
                if p.is_symlink() or getattr(p,"is_junction",lambda:False)():
                    issues.append({"path":p.relative_to(ROOT).as_posix(),"kind":"directory_link_not_followed"})
                    dirs.remove(d)
            for name in sorted(names):
                p=Path(base)/name;relative=p.relative_to(ROOT).as_posix();category=role(relative)
                row={"path":relative,"role":category,"bytes":0,"sha256":"","read_status":"ok","structure":"hash_only","notes":""}
                try:
                    before=p.stat();digest=hashlib.sha256();chunks=[];capture=p.suffix.lower() in TEXT and before.st_size<=20_000_000
                    with p.open("rb") as source:
                        while block:=source.read(1024*1024):
                            digest.update(block)
                            if capture:chunks.append(block)
                    after=p.stat()
                    row.update(bytes=after.st_size,sha256=digest.hexdigest())
                    if (before.st_size,before.st_mtime_ns)!=(after.st_size,after.st_mtime_ns):
                        raise ValueError("changed_while_reading")
                    total_bytes+=after.st_size
                    ext=p.suffix.lower()
                    if ext in CODE:
                        code.append({"path":relative,"role":category,"language":ext,"sha256":row["sha256"]})
                    if ext==".zip":
                        try:
                            with zipfile.ZipFile(p) as archive:
                                bad=archive.testzip()
                                unsafe=[n for n in archive.namelist() if n.startswith(("/","\\")) or ".." in Path(n.replace("\\","/")).parts]
                                row["structure"]="zip_crc_ok" if bad is None and not unsafe else "zip_issue"
                                if bad or unsafe:issues.append({"path":relative,"kind":"zip_issue","bad_member":bad,"unsafe_member_count":len(unsafe)})
                                archives.append({"path":relative,"members":len(archive.namelist()),"crc_ok":bad is None,"unsafe_members":len(unsafe)})
                        except (OSError,zipfile.BadZipFile,RuntimeError) as e:
                            row["structure"]="zip_error";issues.append({"path":relative,"kind":"zip_error","error_type":type(e).__name__})
                    if capture:
                        raw=b"".join(chunks)
                        try:
                            text=raw.decode("utf-8-sig")
                        except UnicodeDecodeError:
                            row["structure"]="non_utf8_text"
                            text=None
                        if text is not None:
                            if ext==".py":
                                try:ast.parse(text,filename=relative);row["structure"]="python_ast_ok"
                                except SyntaxError as e:
                                    row["structure"]="python_syntax_error";issues.append({"path":relative,"kind":"python_syntax","line":e.lineno,"detail":e.msg})
                            elif ext==".json":
                                try:
                                    value=json.loads(text);row["structure"]="json_ok"
                                    if isinstance(value,dict) and any(isinstance(v,list) and any(isinstance(e,dict) and "sha256" in e and "path" in e for e in v) for v in value.values()):
                                        manifests.append(relative)
                                except ValueError as e:
                                    row["structure"]="json_error";issues.append({"path":relative,"kind":"json_parse","line":getattr(e,"lineno",None)})
                            elif ext==".jsonl":
                                bad=[];lines=0
                                for i,line in enumerate(text.splitlines(),1):
                                    if not line.strip():continue
                                    lines+=1
                                    try:json.loads(line)
                                    except ValueError:bad.append(i)
                                row["structure"]="jsonl_ok" if not bad else "jsonl_parse_errors"
                                if bad:issues.append({"path":relative,"kind":"jsonl_parse","bad_lines":bad[:20],"bad_line_count":len(bad),"nonempty_lines":lines})
                            elif ext==".csv":
                                try:
                                    rows=list(csv.reader(text.splitlines(),strict=True))
                                    row["structure"]="csv_syntax_ok"
                                    if rows:
                                        sizes=collections.Counter(len(r) for r in rows if r)
                                        if len(sizes)>1:
                                            issues.append({"path":relative,"kind":"csv_row_width_variance","width_counts":dict(sizes)})
                                except csv.Error:
                                    row["structure"]="csv_parse_error";issues.append({"path":relative,"kind":"csv_parse"})
                            elif ext in (".xml",".svg"):
                                try:ET.fromstring(raw);row["structure"]="xml_ok"
                                except ET.ParseError:row["structure"]="xml_error";issues.append({"path":relative,"kind":"xml_parse"})
                            else:row["structure"]="utf8_text_ok"
                except (OSError,ValueError) as e:
                    row["read_status"]="error";row["notes"]=type(e).__name__
                    issues.append({"path":relative,"kind":"read_error","error_type":type(e).__name__})
                writer.writerow(row);count+=1;counts[category]+=1;formats[row["structure"]]+=1
                now=time.monotonic()
                if now-last>=20:
                    stream.flush();print(json.dumps({"files_read":count,"bytes_read":total_bytes,"elapsed_seconds":round(now-start)}),flush=True);last=now
    for name,value in [("structural-issues.json",issues),("code-files.json",code),("manifest-files.json",manifests),("archives.json",archives)]:
        (OUT/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    summary={"files_read":count,"bytes_read":total_bytes,"roles":counts,"format_status":formats,"structural_findings":len(issues),
             "code_files":len(code),"manifest_candidates":len(manifests),"archives":len(archives),"elapsed_seconds":round(time.monotonic()-start),
             "scope_note":"All regular files, including hidden runtimes and Git metadata. Audit output directory excluded from its own ledger; generated audit artifacts are recorded separately."}
    (OUT/"census-summary.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(summary,ensure_ascii=False,indent=2),flush=True)
if __name__=="__main__":main()

