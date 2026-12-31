"""Offline pooled four-take MX voice comparison. Output only beside this recipe."""
from pathlib import Path
import sys, json, hashlib
ROOT=Path(__file__).resolve().parents[4]
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'produccion/v3/voces'))
from comparar import decode, features, session, np, SR
net,dlls=session()
out={'method':'Local existing WeSpeaker ResNet34 + YIN. Four takes concatenated in memory in take order, no added gaps; sources unchanged. Analysis mono 16kHz.', 'limitations':'Cross-language/text, short references, ambience and acting affect cosines; no identity probabilities. Pooled F0 across concatenated takes.', 'actors':{}}
windows={'Leo':[(1.15,2.9),(5.28,7.99),(14.12,15.1)], 'Ana':[(3.55,4.1),(11.3,13.6),(17.12,19.25)]}
cpath=ROOT/'episodios/E03/originales/C.mp4'
cy=decode(cpath)
def summary(f):return {k:v for k,v in f.items() if k not in ['embedding','acoustic_vector']}
for actor,prefix in [('Leo','MX-L'),('Ana','MX-A')]:
    refs={}
    flow_arrays=[]
    for p in sorted((ROOT/'produccion/v3/voces/registro'/actor).glob(actor+'-P*.wav')):
        y=decode(p); flow_arrays.append(y); refs[p.stem]=features(y,net)
    refs['Flow-pooled']=features(np.concatenate(flow_arrays),net)
    p=ROOT/'produccion/pruebas-elevenlabs/fase-gratuita-api/entradas'/('Omni-'+actor+'.wav')
    refs['Omni-historical']=features(decode(p),net)
    if actor=='Leo':
        p=ROOT/'produccion/pruebas-elevenlabs/clon-Leo-limpio-STS/Leo-referencia-limpia-18s.wav'
        refs['Omni-clean18s']=features(decode(p),net)
    parts=[cy[int(a*SR):int(b*SR)] for a,b in windows[actor]]
    refs['Omni-C-pooled']=features(np.concatenate(parts),net)
    for i,y in enumerate(parts,1):refs['Omni-C-'+str(i)]=features(y,net)
    groups={}
    for p in sorted(HERE.parent.glob(prefix+'*.wav')):groups.setdefault(p.stem.split('_',1)[1],[]).append(p)
    ranking=[]
    for name,paths in groups.items():
        ys=[decode(p) for p in paths]
        f=features(np.concatenate(ys),net)
        cos={k:float(np.dot(f['embedding'],v['embedding'])) for k,v in refs.items()}
        takes=[]
        for p,y in zip(paths,ys):
            tf=features(y,net)
            takes.append({'file':p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),**summary(tf), 'cosines':{k:float(np.dot(tf['embedding'],v['embedding'])) for k,v in refs.items() if k in ['Flow-pooled','Omni-historical','Omni-clean18s','Omni-C-pooled']}})
        ranking.append({'voice':name,'cosines':cos,'mean_individual_flow_cosine':float(np.mean([v for k,v in cos.items() if '-P' in k])),**summary(f),'takes':takes})
    ranking.sort(key=lambda r:r['cosines']['Flow-pooled'],reverse=True)
    out['actors'][actor]={'references':{k:summary(v) for k,v in refs.items()},'native_c_windows_s':windows[actor],'ranking':ranking}
    print(actor,json.dumps([{k:v for k,v in r.items() if k not in ['takes']} for r in ranking]),flush=True)
out['native_c_sha256']=hashlib.sha256(cpath.read_bytes()).hexdigest()
(HERE/'comparacion-MX-cuatro-tomas.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
