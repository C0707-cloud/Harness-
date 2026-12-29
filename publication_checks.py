"""Checks for publication integrity; never regrade or run products."""
from __future__ import annotations
import hashlib,json,re,subprocess
from collections import Counter
from pathlib import Path
from product_ranking import validate_product_ranking

def collect_evidence_paths(root,record):
    root=Path(root).resolve()
    primary=record.get("evidence_link")
    references=[primary]+record.get("evidence_paths",[])+record.get("source_files",[])
    found=[]
    for ref in references:
        if not ref:
            continue
        target=(root/str(ref).replace("\\","/")).resolve()
        if not target.is_relative_to(root):
            raise ValueError("Evidence reference escapes project root: "+str(ref))
        if target.is_file():
            candidates=[target]
        elif target.is_dir():
            candidates=sorted(p for p in target.iterdir() if p.is_file() and (
                "verdict" in p.name.lower() and p.suffix==".json" or
                p.name in ("acceptance.md","run-record.json","h-score.md")))
            for phase in ("phase1","phase2"):
                stage=target/phase
                if stage.is_dir():
                    candidates.extend(sorted(p for p in stage.iterdir()
                        if p.is_file() and "verdict" in p.name.lower() and p.suffix==".json"))
        elif ref==primary:
            raise ValueError("Primary evidence is missing: "+str(ref))
        else:
            continue
        for candidate in candidates:
            candidate=candidate.resolve()
            if not candidate.is_relative_to(root):
                raise ValueError("Evidence file escapes project root")
            name=candidate.relative_to(root).as_posix()
            if name not in found:
                found.append(name)
    return found

def rewrite_static_html_links(page,replacer):
    # JavaScript strings and JSON payloads are not HTML attributes.
    pieces=re.split(r"(<script\b[^>]*>.*?</script\s*>)",page,flags=re.I|re.S)
    return "".join(piece if i%2 else re.sub(r'href="([^"]+)"',replacer,piece)
                   for i,piece in enumerate(pieces))

def validate_current_publication(root,source,data,provenance,summary,baseline,task_map):
    root=Path(root)
    allowed={"current_core","diagnostic_current","input_incompatible"}
    expected={(r["product"],r["record_id"]):r for r in source["records"]
              if r["task"] in task_map and r["cohort"] in allowed}
    current={r["record_id"]:r for r in data["records"]}
    if len(current)!=len(data["records"]):
        raise ValueError("Duplicate publication record")
    mappings=provenance["records"]
    mapped={(current[p["current_record_id"]]["product"],p["source_record_id"]) for p in mappings}
    if mapped!=set(expected) or len(mappings)!=len(expected) or {p["current_record_id"] for p in mappings}!=set(current) or len({p["current_record_id"] for p in mappings})!=len(mappings):
        raise ValueError("Publication scope does not match locked source records")
    files=set()
    for p in mappings:
        r=current[p["current_record_id"]]
        original=expected[(r["product"],p["source_record_id"])]
        if (r["task"],r["result"],r["cohort"],r.get("run_number"),r["count_current_core"])!=(
                task_map[original["task"]],original["result"],original["cohort"],
                original.get("run_number"),original["cohort"]=="current_core"):
            raise ValueError("Record identity or result drift: "+r["record_id"])
        if p["native_run_id"]!=original.get("run_id") or p["source_task"]!=original["task"] or p["current_task"]!=r["task"]:
            raise ValueError("Native run identity drift: "+r["record_id"])
        collected=set(collect_evidence_paths(root,original))
        actual={e["path"] for e in p["source_files"]}
        if collected!=actual:
            raise ValueError("Evidence source references missing: "+r["record_id"])
        for entry in p["source_files"]:
            blob=(root/entry["path"]).read_bytes()
            if len(blob)!=entry["size"] or hashlib.sha256(blob).hexdigest()!=entry["sha256"]:
                raise ValueError("Evidence fingerprint mismatch: "+entry["path"])
            files.add(entry["path"])
    expected_cells={(o["product"],task_map[o["task"]]):o for o in source["overview"] if o["task"] in task_map}
    observed={(o["product"],o["task"]):o for o in data["overview"]}
    if set(observed)!=set(expected_cells) or len(observed)!=len(data["overview"]):
        raise ValueError("Task cells do not match source")
    fields=("delivery_display","H_display","H_design_coverage_percent","current_valid_runs",
            "delivery_passed","delivery_failed","diagnostic_runs","minimum_three_runs_met")
    for key,row in observed.items():
        prior=expected_cells[key]
        if any(row[f]!=prior[f] for f in fields):
            raise ValueError("Locked delivery or H score drift: "+str(key))
        for f in ("points","maximum"):
            if (row.get("H_score") or {}).get(f)!=(prior.get("H_score") or {}).get(f):
                raise ValueError("Locked H score value drift: "+str(key))
    cohorts=Counter(r["cohort"] for r in data["records"])
    valid=[r for r in data["records"] if r["cohort"]=="current_core"]
    calculated={"registered_records_deduplicated":len(current),"current_core_valid_runs":len(valid),
        "core_delivery_passed":sum(r["result"]=="pass" for r in valid),
        "core_delivery_failed":sum(r["result"]=="fail" for r in valid),
        "current_path_diagnostics":cohorts["diagnostic_current"],
        "input_compatibility_observations":cohorts["input_incompatible"],
        "product_task_cells":len(observed),"core_cells_total":len(observed),
        "core_cells_meeting_minimum":sum(o["current_valid_runs"]>=3 for o in observed.values()),
        "cohort_record_counts":dict(cohorts)}
    if any(data["statistics"].get(k)!=v for k,v in calculated.items()):
        raise ValueError("Publication statistics do not match individual records")
    if summary["source_statistics"]!=data["statistics"] or summary["delivery_overview"]!=data["overview"]:
        raise ValueError("Summary and register disagree")
    ranking=summary["local_common_subitem_ranking"]
    prior_ranking=baseline["local_common_subitem_ranking"]
    if ranking["ranking"]!=prior_ranking["ranking"] or ranking["tasks"]!={
            task_map[k]:v for k,v in prior_ranking["tasks"].items() if k in task_map}:
        raise ValueError("Locked common-item ranking drift")
    product_checks = validate_product_ranking(root,data,summary) if data.get("schema")=="four-task-observation-register-v1" else {}
    return {**product_checks,"source_record_result_and_cohort_preserved":True,"locked_H_values_preserved":True,
            "ranking_preserved":True,"source_references_verified":len(mappings),
            "unique_evidence_files_verified":len(files),"semantic_statistics_checked":True}


def static_html_link_targets(page):
    targets=[]
    def collect(match):
        targets.append(match[1])
        return match[0]
    rewrite_static_html_links(page,collect)
    return targets

DASHBOARD_CHECK_JS=r"""
const fs=require('fs'),vm=require('vm'),assert=require('assert'),path=require('path');
const input=JSON.parse(fs.readFileSync(0,'utf8'));
const page=input.page,root=input.root;
const payload=JSON.parse(page.match(/<script id="merged-data" type="application\/json">([\s\S]*?)<\/script>/)[1]);
const nodes={};
function element(){return {value:'',innerHTML:'',textContent:'',children:[],
 append(o){this.children.push(o)},addEventListener(){}}}
const document={getElementById(id){return nodes[id]??=(id==='merged-data'?
 Object.assign(element(),{textContent:JSON.stringify(payload)}):element())},
 createElement(){return element()}};
vm.runInNewContext(page.match(/<script>([\s\S]*?)<\/script>/)[1],{document});
assert.deepStrictEqual(nodes.task.children.map(o=>o.value),payload.tasks);
const actual=[...nodes.records.innerHTML.matchAll(/href="([^"]+)"/g)].map(m=>m[1]);
assert.strictEqual(actual.length,payload.records.length);
for(let i=0;i<actual.length;i++){
 const expected='data/evidence/'+payload.records[i].record_id+'.html';
 assert.strictEqual(actual[i],expected,'Wrong evidence target for row '+i);
 assert.ok(fs.existsSync(path.join(root,expected)),'Missing evidence card '+expected);
}
assert.strictEqual(new Set(actual).size,actual.length,'Evidence targets must be distinct');
process.stdout.write(JSON.stringify({dashboard_rows_checked:actual.length,
 dashboard_unique_evidence_targets:new Set(actual).size,dashboard_row_targets_verified:true}));
"""

def validate_offline_dashboard(page,package_root):
    result=subprocess.run(["node","-e",DASHBOARD_CHECK_JS],
        input=json.dumps({"page":page,"root":str(package_root)},ensure_ascii=False),
        capture_output=True,text=True,encoding="utf-8",timeout=20)
    if result.returncode:
        raise ValueError("Offline dashboard row-link check failed:\n"+result.stderr)
    return json.loads(result.stdout)

