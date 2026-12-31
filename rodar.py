import os,sys,json,time,hashlib,importlib.util,datetime,base64,re,subprocess
from pathlib import Path
B=Path(__file__).resolve().parent
R=B.parents[1]
p=Path.home()/'AppData/Local/Temp/ChrisCobi-Omni-API-Standalone-28dic/omni.py'
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(p.read_bytes())=='cd0fedfb06d945d1789826897a6312562b25cf3029471ca08ccca8c426ec576c'
s=importlib.util.spec_from_file_location('omni',p); o=importlib.util.module_from_spec(s);sys.modules['omni']=o;s.loader.exec_module(o)
o.shutil.which=lambda n:str(Path.home()/'AppData/Local/Google/Cloud SDK/google-cloud-sdk/bin/gcloud.cmd') if n=='gcloud.cmd' else None
def save(p,d):
 p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf8')
def main(ids):
 key=o._key()
 for i in ids:
  assert i in ['A','B','C','D']
  n={'A':10,'B':7,'C':10,'D':5}[i]
  f=B/'planos'/i
  prompt=f.with_suffix('.txt').read_text(encoding='utf8').strip()
  imgs=[R/'Personajes'/actor/'Toma.png' for actor in {'A':['Leo','Ana'],'B':['Leo'],'C':[],'D':[]}[i]]
  shot=o.Shot(prompt,n,references=imgs)
  payload=shot.payload()
  if i=='C':
   prev=json.loads((B/'planos/A.json').read_text()) 
   assert prev['status']=='completed' and prev['sha256']==sha((B/'originales/A.mp4').read_bytes())
   payload['previous_interaction_id']=prev['id']
  dest=B/'originales'/(i+'.mp4')
  assert not dest.exists()
  with f.with_suffix('.lock').open('x') as h:json.dump(dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),sha_prompt=sha(prompt.encode()),refs={x.parent.name:sha(x.read_bytes()) for x in imgs},seconds=n,model=o.MODEL,previous=payload.get('previous_interaction_id')),h)
  print(i,'enviando',flush=True)
  r=o._request(key,'/interactions',payload)
  for _ in range(125):
   info={k:r.get(k) for k in ['id','status','model','usage','created']}
   save(f.with_suffix('.json'),info)
   if info['status']=='completed':break
   assert info['status'] in ('in_progress','queued','pending','running','processing')
   time.sleep(4);r=o._request(key,'/interactions/'+info['id'])
  assert info['status']=='completed'
  raw=o._collect(key,r)
  assert raw[4:8]==b'ftyp' and b'moov' in raw
  with dest.open('xb') as h:h.write(raw)
  z=info['usage']
  info.update(sha256=sha(raw),bytes=len(raw),usd=(z['total_input_tokens']*1.5+z['total_output_tokens']*12+z['total_thought_tokens']*9)/1e6)
  save(f.with_suffix('.json'),info)
  print(i,info['bytes'],info['usd'],flush=True)
if __name__=='__main__':main(sys.argv[1:])
