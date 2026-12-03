import json, os, subprocess, sys, time
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KIT=sys.argv[2]; out=sys.argv[1]
qs={q['id']:q for q in json.load(open(os.path.join(ROOT,'data','questions_set4.json')))}
ids=[r['id'] for r in json.load(open(os.path.join(ROOT,'results','h6_4b.json'))) if r['type']=='memory']
rows=json.load(open(out)) if os.path.exists(out) else []; done={r['id'] for r in rows}
env=dict({k:v for k,v in os.environ.items() if not k.startswith(('ANTHROPIC_','CLAUDE_CODE_'))},CLAUDE_LOCAL_KIT=KIT,**({'CLAUDE_LOCAL_BACKEND':os.environ['BACKEND']} if os.environ.get('BACKEND') else {}))
for qid in ids:
    if qid in done: continue
    t=time.time()
    try:
        p=subprocess.run(['sh',os.path.expanduser('~/dev/_active/claude-local-kit/bin/claude-local'),'-p',qs[qid]['question'],'--max-turns','12','--output-format','json'],env=env,cwd=os.path.expanduser('~'),capture_output=True,text=True,timeout=900)
        try: ans=json.loads(p.stdout).get('result','')
        except Exception: ans=p.stdout[-2000:]
    except subprocess.TimeoutExpired: ans=''
    rows.append({'id':qid,'question':qs[qid]['question'],'gold':qs[qid]['answer'],'alt':qs[qid].get('alt_answers',[]),'answer':ans,'seconds':round(time.time()-t,1)})
    json.dump(rows,open(out,'w'),ensure_ascii=False,indent=1); print(qid,rows[-1]['seconds'],flush=True)
