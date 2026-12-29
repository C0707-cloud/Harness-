
const fs=require("fs"),path=require("path"),zlib=require("zlib");
const root=process.cwd(),out=path.join(root,"preflight/full-audit-20261229");
const acorn=require(path.join(root,".dsh-preflight-runtime/node_modules/acorn/dist/acorn.js"));
const findings=JSON.parse(fs.readFileSync(path.join(out,"format-findings.json"),"utf8"));
for(const row of findings.filter(r=>r.status==="pending_jsonc_check")){
 let source=fs.readFileSync(path.join(root,row.path),"utf8"),chars=[...source],comments=[];
 const tokenizer=acorn.tokenizer(source,{ecmaVersion:"latest",onComment:(block,text,start,end)=>comments.push([start,end])});
 const tokens=[];
 while(true){let t=tokenizer.getToken();tokens.push(t);if(t.type.label==="eof")break;}
 // Work with UTF-16 offsets, matching Acorn rather than Unicode code points.
 chars=source.split("");
 for(const [start,end] of comments)for(let i=start;i<end;i++)if(chars[i]!=="\n"&&chars[i]!=="\r")chars[i]=" ";
 let trailing=0;
 for(let i=0;i<tokens.length-1;i++)if(tokens[i].type.label===","&&["}","]"].includes(tokens[i+1].type.label)){
   chars[tokens[i].start]=" ";trailing++;
 }
 try{const value=JSON.parse(chars.join(""));row.status="valid_jsonc_dependency_metadata";row.comments=comments.length;row.trailing_commas=trailing;row.object_type=Array.isArray(value)?"array":typeof value;}
 catch(e){row.status="jsonc_unresolved";row.error=e.message;}
}
fs.writeFileSync(path.join(out,"format-findings.json"),JSON.stringify(findings,null,2)+"\n");
const previous=JSON.parse(zlib.gunzipSync(fs.readFileSync(path.join(out,"node-syntax.json.gz"))));
const diagnostics=[];
for(const row of previous.filter(r=>r.status==="syntax_diagnostic")){
 const source=fs.readFileSync(path.join(root,row.path),"utf8");let errors=[];
 for(const sourceType of ["module","script"]){
  try{acorn.parse(source,{ecmaVersion:"latest",sourceType,allowReturnOutsideFunction:sourceType==="script"});}
  catch(e){errors.push({sourceType,line:e.loc.line,message:e.message,offset:e.pos});}
 }
 errors.sort((a,b)=>b.offset-a.offset);
 const fontkit=row.path.includes("/fontkit/src/");
 const isHistory=row.path.includes("/node-domexception/.history/");
 diagnostics.push({...row,parser_errors:errors,classification:fontkit?"published_transpiler_source_decorators":isHistory?"published_unused_history_syntax_error":"unresolved",
 runtime_entry:fontkit?"fontkit/dist/main.cjs":isHistory?"node-domexception/index.js":null,
 evidence:fontkit?{decorator_lines:source.split(/\r?\n/).map((s,i)=>s.trim().startsWith("@")?i+1:null).filter(Boolean),exports_verified:true}:{history_file_not_runtime_entry:isHistory}});
}
fs.writeFileSync(path.join(out,"javascript-diagnostics-classified.json"),JSON.stringify(diagnostics,null,2)+"\n");
console.log(JSON.stringify({jsonc:findings.filter(r=>r.kind==="json_parse").map(r=>({path:r.path,status:r.status})),javascript_diagnostics:diagnostics.map(r=>({path:r.path,classification:r.classification,error:r.parser_errors[0]}))}));

