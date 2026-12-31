import json,hashlib,subprocess,os
from pathlib import Path
os.chdir(Path(__file__).parent)
def read(p):return Path(p).read_text(encoding='utf8')
def probe(p):
 return json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_entries','stream=codec_name,width,height,r_frame_rate,nb_read_frames,sample_rate,channels,duration,start_time','-of','json',p]))['streams']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
f=next(Path('entrega').glob('*.mp4'))
streams=probe(f)
v,a=streams
assert (v['width'],v['height'],v['r_frame_rate'],int(v['nb_read_frames']))==(1280,720,'24/1',720)
assert float(v['duration'])==float(a['duration'])==30
assert a['channels']==2 and int(a['sample_rate'])==48000
subprocess.run(['ffmpeg','-loglevel','error','-xerror','-i',f,'-f','null','-'],check=True)
for pic in [f,Path('originales/D.mp4')]:
 subprocess.run(['ffmpeg','-loglevel','error','-y','-i',pic,'-vf','select=eq(n\\,'+('719' if pic==f else '119')+')','-frames:v','1','revision/fin-'+pic.stem+'.png'],check=True)
assert all(sha(p)==json.loads(read('planos/'+p.stem+'.json'))['sha256'] for p in Path('originales').glob('*.mp4'))
bill={str(p):json.loads(read(p))['usd'] for d in ('planos','voces') for p in Path(d).glob('*.json') if p.with_suffix('.lock').exists()}
total=sum(bill.values())
assert len(bill)==26
data=dict(file=f.as_posix(),sha256=sha(f),bytes=f.stat().st_size,streams=streams,decoded=True,levels=json.loads(read('revision/niveles.json')),originals_verified=True,estimates_usd=bill,total_usd=total,planning_mxn_per_usd=20,total_planning_mxn=round(total*20,2),budget_mxn=150,prepaid_visible_mxn=[160.15,160.15],settled_mxn=None)
Path('revision/qa-final.json').write_text(json.dumps(data,indent=2))
print(data['sha256'],total)
catalog=json.loads(read('voces/es-419.json'))
actors={}
for name,prefix,voice in [('Leo','L','es-419-concierge-8'),('Ana','A','es-419-assistant-6')]:
 actors[name]=dict(character_id=json.loads(read('../../Personajes/'+name+'/perfil.json'))['id'],voice=next(i for i in catalog if i['id']==voice),takes=[dict(file=f.as_posix(),sha256=sha(f),direction=json.loads(read(f.with_suffix('.lock')))['input'][0]['content'][0]) for f in sorted(Path('voces').glob('MX-'+prefix+'*_'+voice[7:]+'.wav'))])
 assert len(actors[name]['takes'])==4
Path('voces/reparto-MX.json').write_text(json.dumps(dict(model='gemini-3.8-flash-tts',status='E03 para revisión',actors=actors),indent=2,ensure_ascii=False),encoding='utf8')
