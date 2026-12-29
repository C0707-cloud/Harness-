const fs=require("fs"),path=require("path"),zlib=require("zlib");
const root=process.cwd(),out=path.join(root,"preflight/full-audit-20261229");
const acorn=require(path.join(root,".dsh-preflight-runtime/node_modules/acorn/dist/acorn.js"));
const list=JSON.parse(fs.readFileSync(path.join(out,"code-files.json"),"utf8"));
const code=list.filter(r=>[".js",".mjs",".cjs",".ts",".tsx",".mts",".cts",".jsx"].includes(r.language));
const results=[],cache=new Map();let parsed=0,typed=0,errors=0;
for(const row of code){
 let result={path:row.path,role:row.role,language:row.language};
 if([".ts",".tsx",".mts",".cts"].includes(row.language)){
  result.status="typed_source_integrity_only";typed++;
 }else{
  const key=row.language+":"+row.sha256;
  if(cache.has(key))result={...result,...cache.get(key),identical_content_reused:true};
  else{
   const text=fs.readFileSync(path.join(root,row.path),"utf8");
   const types=row.language===".mjs"?["module"]:row.language===".cjs"?["script"]:["module","script"];
   let err;
   for(const sourceType of types){
    try{
     acorn.parse(text,{ecmaVersion:"latest",sourceType,allowHashBang:true,allowReturnOutsideFunction:sourceType==="script"});
     result.status="ecmascript_syntax_ok";result.sourceType=sourceType;err=null;break;
    }catch(e){err=e}
   }
   if(err){result.status="syntax_diagnostic";result.line=err.loc?.line;result.message=String(err.message).replace(/\s+\(\d+:\d+\)$/,"")}
   cache.set(key,Object.fromEntries(Object.entries(result).filter(([k])=>!["path","role","language"].includes(k))));parsed++;
  }
  if(result.status==="syntax_diagnostic")errors++;
 }
 results.push(result);
 if(results.length%5000===0)process.stdout.write(JSON.stringify({code_files:results.length,unique_js_parsed:parsed,typed_integrity_only:typed})+"\n");
}
fs.writeFileSync(path.join(out,"node-syntax.json.gz"),zlib.gzipSync(JSON.stringify(results)));
const summary={code_files:code.length,unique_javascript_contents_parsed:parsed,typed_source_integrity_only:typed,
 syntax_diagnostics:errors,owned_syntax_diagnostics:results.filter(r=>r.status==="syntax_diagnostic"&&r.role!=="third_party_runtime"),
 third_party_diagnostic_examples:results.filter(r=>r.status==="syntax_diagnostic"&&r.role==="third_party_runtime").slice(0,25),
 scope:"ECMAScript syntax only; no audited modules are executed. TypeScript sources retain file-integrity coverage and are not claimed typechecked."};
fs.writeFileSync(path.join(out,"node-syntax-summary.json"),JSON.stringify(summary,null,2));
process.stdout.write(JSON.stringify(summary)+"\n");
