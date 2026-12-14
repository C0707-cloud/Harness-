"""Non-scoring readback probe. Run from the Harness root with the project provider environment."""
import argparse, datetime, hashlib, http.client, json, os, re, secrets, shutil, subprocess, tempfile, threading, time
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()

def sha(b):
    return hashlib.sha256(b).hexdigest()

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('clients', nargs='+', choices=['codex','dsh','wb_bundle','workbuddy'])
parser.add_argument('--model', default='deepseek-flash', choices=['deepseek-flash','deepseek-v4-pro'])
parser.add_argument('--codex', default=shutil.which('codex.exe'))
parser.add_argument('--node', default=shutil.which('node.exe'))
parser.add_argument('--dsh', default='.dsh-preflight-runtime/node_modules/@deepseek-ai/dsh/lib/bin.js')
parser.add_argument('--wb', default='D:/WorkBuddy/versions/5.12.3/resources/app.asar.unpacked/cli/dist/codebuddy-lite-wb.mjs')
args=parser.parse_args()
model=args.model
secret=os.environ.pop('DEEPSEEK_API_KEY')
desktop=args.clients==['workbuddy']
if 'workbuddy' in args.clients and not desktop:
    parser.error('Run workbuddy desktop separately.')
root=Path(tempfile.mkdtemp(prefix='HCheck-',dir=os.environ['LOCALAPPDATA'] if args.clients==['codex'] else None))
dest=Path('preflight')/('identity-'+root.name+'.json')
evidence={'utc':now(),'hostname_scope':'local probe','provider':'https://api.deepseek.com','model':model,'clients':{}}
lock=threading.Lock()
def save():
    with lock:
        dest.write_text(json.dumps(evidence,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

class Probe(BaseHTTPRequestHandler):
    def log_message(self,*a): pass
    def do_POST(self):
        parts=self.path.strip('/').split('/',2)
        if len(parts)!=3 or parts[1]!='v1' or parts[2] not in ('responses','chat/completions'):
            return self.send_error(404)
        name,_,route=parts
        if name not in evidence['clients']: return self.send_error(404)
        rec=evidence['clients'][name]
        size=int(self.headers.get('content-length',0))
        if not 0<size<=2000000: return self.send_error(413)
        raw=self.rfile.read(size)
        try: body=json.loads(raw)
        except ValueError: return self.send_error(400)
        if body.get('model')!=model or rec['challenge'] not in raw.decode('utf8') or len(rec['requests'])>=5:
            return self.send_error(403)
        if secret.encode() in raw: return self.send_error(400)
        tools=body.get('tools') or []
        trace={'utc':now(),'route':route,'request_model':body['model'],'request_sha256':sha(raw),
               'tools_count':len(tools),'temperature':body.get('temperature'),
               'tool_return_has_marker':rec['marker'].encode() in raw,
               'model_ids':[],'response_ids':[],'fingerprints':[],'versions':[]}
        rec['requests'].append(trace)
        save()
        def capture(event):
            obj=event.get('response') or event
            for k,to in [('model','model_ids'),('id','response_ids'),('system_fingerprint','fingerprints'),('model_version','versions')]:
                val=obj.get(k)
                if isinstance(val,str) and val and val not in trace[to]: trace[to].append(val)
            if event.get('type')=='response.output_text.delta':
                delta=event.get('delta','')
            else:
                choices=event.get('choices') or [{}]
                delta=(choices[0].get('delta') or choices[0].get('message') or {}).get('content','')
            if isinstance(delta,str): answer.append(delta)
        answer=[]
        conn=http.client.HTTPSConnection('api.deepseek.com',timeout=35)
        try:
            conn.request('POST','/'+route,raw,{'Content-Type':'application/json','Authorization':'Bearer '+secret})
            resp=conn.getresponse()
            trace.update(status=resp.status,request_id=resp.getheader('x-request-id'))
            self.send_response(resp.status)
            self.send_header('Content-Type',resp.getheader('content-type','application/json'))
            self.end_headers()
            if resp.status==200 and body.get('stream'):
                for line in iter(resp.readline,b''):
                    if line.startswith(b'data:') and line[5:].strip().startswith(b'{'):
                        capture(json.loads(line[5:]))
                    self.wfile.write(line)
                    self.wfile.flush()
            else:
                data=resp.read()
                if resp.status==200: capture(json.loads(data))
                else:
                    try:
                        err=json.loads(data).get('error',{})
                        trace['error_type']=err.get('type')
                        trace['error_info']=str(err.get('message','')).replace(secret,'[redacted]')[:160]
                    except ValueError: pass
                self.wfile.write(data)
        except Exception as exc:
            trace['exception']=type(exc).__name__
        finally:
            trace['answer_has_marker']=rec['marker'] in ''.join(answer)
            conn.close()
            save()

def run(client):
    folder=root/client
    folder.mkdir()
    work=folder/'workspace'
    work.mkdir()
    code='PING'+secrets.token_hex(5)
    marker='OK'+secrets.token_hex(8)
    file=work/'marker.txt'
    file.write_bytes(marker.encode())
    prompt=code+' Read only '+(('%TEMP%'+str(file)[len(tempfile.gettempdir()):]) if desktop else 'marker.txt in this working directory')+' using your local file tool. Reply only with its exact contents. Do not change files, search or access the network.'
    rec=evidence['clients'][client]={'challenge':code,'marker':marker,'prompt':prompt,'requests':[]}
    save()
    if desktop:
        print(prompt,flush=True)
        deadline=time.monotonic()+420
        while time.monotonic()<deadline:
            if any(r.get('answer_has_marker') for r in rec['requests']): 
                time.sleep(3)
                break
            time.sleep(1)
    else:
        env={k:v for k,v in os.environ.items() if k.upper() in ('TEMP','TMP','PATH','SYSTEMROOT','WINDIR','COMSPEC','PATHEXT','PROGRAMFILES','PROGRAMFILES(X86)','SYSTEMDRIVE')}
        env.update(USERPROFILE=str(folder),HOME=str(folder),APPDATA=str(folder/'roaming'),LOCALAPPDATA=str(folder/'local'),NO_PROXY='127.0.0.1')
        url=base+'/'+client+'/v1'
        if client=='codex':
            env['CODEX_HOME']=str(folder/'state')
            env.update({k:os.environ[k] for k in ('USERPROFILE','LOCALAPPDATA','APPDATA')})
            (folder/'state').mkdir()
            cmd=[args.codex,'exec','--json','--ephemeral','--skip-git-repo-check','--ignore-user-config','--enable','prefer_mxc','--sandbox','read-only','-c','approval_policy=\"never\"',
                 '--disable','apps','--disable','memories','-c','web_search="disabled"','-c','model_provider="probe"',
                 '-c','model_providers.probe.name="probe"','-c',f'model_providers.probe.base_url="{url}"',
                 '-c','model_providers.probe.wire_api="responses"','-c','model_providers.probe.request_max_retries=0',
                 '-c','model_providers.probe.stream_max_retries=0','-m',model,'-']
        elif client=='dsh':
            patch=folder/'probe.yml'
            patch.write_text(f"""- id: agent-default-model
  config: {{provider: probe, model: {model}}}
- id: tool-skill
  disabled: true
- id: llm-pi-ai
  config:
    providers:
      probe:
        api: openai-completions
        apiKeyEnv: DSH_PROBE_DUMMY
        baseURL: {url}
        models:
          - id: {model}
""",encoding='utf8')
            env.update(DSH_HOME=str(folder/'state'),DSH_TELEMETRY_MODE='DISABLED',DSH_PROBE_DUMMY='synthetic')
            cmd=[args.node,str(Path(args.dsh).resolve()),'--profile','headless','--patch',str(patch),'--json','--permission-mode','read-only','--approval-policy','never','-']
        else:
            (folder/'models.json').write_text(json.dumps([dict(id=model,name=model,vendor='custom',url=url+'/chat/completions',apiKey='synthetic',supportsToolCall=True,supportsImages=False,supportsReasoning=False,useCustomProtocol=False)]),encoding='utf8')
            env.update(CODEBUDDY_CONFIG_DIR=str(folder),WORKBUDDY_CONFIG_DIR=str(folder))
            cmd=[args.node,str(Path(args.wb).resolve()),'--print','--verbose','--output-format','stream-json','--model','custom-local:'+model,'--tools','Read','--max-turns','4','--no-session-persistence']
        rec['probe_sha256']=sha(Path(__file__).read_bytes())
        rec['executable_hash']=sha(Path(cmd[0 if client=='codex' else 1]).read_bytes())
        try:
            proc=subprocess.run(cmd,cwd=work,env=env,input=prompt.encode(),capture_output=True,timeout=85)
            rec.update(exit_code=proc.returncode,stdout_sha256=sha(proc.stdout))
            events=[]
            for line in proc.stdout.splitlines():
                try: events.append(json.loads(line))
                except ValueError: pass
            finals=[e.get('text') if e.get('type')=='final' else e.get('result') if e.get('type')=='result' else e.get('item',{}).get('text') if e.get('item',{}).get('type')=='agent_message' else '' for e in events]
            rec['client_answer_exact']=any(str(x).strip()==marker for x in finals)
            rec['events']=[e.get('type') for e in events]
            if not rec['client_answer_exact']:
                (folder/'diagnostic.log').write_bytes(proc.stderr+b'\n'+proc.stdout)
        except subprocess.TimeoutExpired: rec['timeout']=True
    rec['input_unchanged']=file.read_bytes()==marker.encode()
    rec['end']=now()
    save()
    print(client,json.dumps(rec),flush=True)

print(root,dest,flush=True)
with ThreadingHTTPServer(('127.0.0.1',60577 if desktop else 0),Probe) as server:
    base=f'http://127.0.0.1:{server.server_port}'
    threading.Thread(target=server.serve_forever,daemon=True).start()
    try:
        for name in args.clients: run(name)
    finally: server.shutdown()
