"""Offline only. Reads existing WAVs; writes this directory only."""
from pathlib import Path
import sys, json, hashlib
ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT/'produccion/v3/voces'))
from comparar import decode, features, session, np

HERE = Path(__file__).resolve().parent
net, dlls = session()
out = {'method': 'Existing local WeSpeaker ResNet34 + YIN, mono 16kHz analysis; no source changes',
       'limitations': 'Different languages and text; short samples; ambience affects embeddings. Cosines are not identity probabilities.', 'actors': {}}
for actor, prefix in [('Leo','L2'),('Ana','A2')]:
    paths = list((ROOT/'produccion/v3/voces/registro'/actor).glob(actor+'-P*.wav'))
    paths += [ROOT/'produccion/pruebas-elevenlabs/fase-gratuita-api/entradas'/('Omni-'+actor+'.wav')]
    if actor == 'Leo':
        paths += [ROOT/'produccion/pruebas-elevenlabs/clon-Leo-limpio-STS/Leo-referencia-limpia-18s.wav']
    refs = {}
    for p in paths:
        f = features(decode(p),net)
        refs[p.stem] = f
    candidates=[]
    for p in sorted(HERE.parent.glob(prefix+'*.wav')):
        f=features(decode(p), net)
        cos={k:float(np.dot(f['embedding'],r['embedding'])) for k,r in refs.items()}
        flow=[v for k,v in cos.items() if '-P' in k]
        candidates.append({'file':p.name, 'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),
            'mean_flow_cosine':float(np.mean(flow)), 'cosines':cos,
            **{k:v for k,v in f.items() if k not in ['embedding','acoustic_vector']}})
    candidates.sort(key=lambda c:c['mean_flow_cosine'],reverse=True)
    out['actors'][actor]={'references':{k:{kk:vv for kk,vv in v.items() if kk not in ['embedding','acoustic_vector']} for k,v in refs.items()},'ranking':candidates}
    print(actor, json.dumps(candidates,ensure_ascii=False),flush=True)
(HERE/'comparacion-replicas.json').write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding='utf-8')
