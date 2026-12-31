"""Dos réplicas de B02.01. Requiere Flow conciliado y permiso vigente, un envío por ID."""
from pathlib import Path
import sys, json,base64,os
here=Path(__file__).resolve().parent
e=here.parents[2]
sys.path.insert(0,str(e))
import control
from rodar import o
def write(p,x):
    with p.open('x',encoding='utf8') as f: json.dump(x,f,ensure_ascii=False,indent=2)
def record(folder,k,fields):
    p=folder/(k+'.json')
    write(p,dict(tipo=k,bloque='B02',id=folder.name,**fields))
    control.main(['registrar',p.relative_to(e).as_posix()])
def main():
    assert sys.argv[1:] in (['B02.01'],['B02.01.R2-T02'])
    alt=sys.argv[1]=='B02.01.R2-T02'
    assert control.obj('PROGRESO.json')['operaciones']['B02.01-V01']['estado']=='recibido'
    assert control.obj('plan/alcance.json')['generacion']
    shot=control.obj('plan/tomas.json')[8]
    assert shot['id']=='B02.01'
    os.environ.pop('GEMINI_API_KEY',None)
    key=o._key()
    for d,ref,expected in zip(shot['dialogos'],['MX-A3_assistant-6','MX-L2_concierge-8'],['Ahí va.', '¿Ya? Apenas se ve.']):
        code=d['id']
        if alt and code!='B02.01.R2':continue
        folder=here.parent/(code+('-T02' if alt else '-T01'))
        if folder.exists():
            assert control.obj('PROGRESO.json')['operaciones'][folder.name]['estado']=='recibido'
            continue
        payload=control.obj('voces/'+ref+'.lock')
        assert d['texto']==expected and d['voz']==payload['generation_config']['speech_config'][0]['voice']
        assert payload['model']=='gemini-3.8-flash-tts'
        c=payload['input'][0]['content'][0]
        c['text']=expected
        c['annotations'][0]['style']=d['estilo_en']
        if alt:
            c['annotations'][0]['style']=d['estilo_en'].split('Mildly disappointed')[0]+' Speak up clearly across the room. A quick, incredulous question. Then a small beat before the dry, slightly amused observation. Articulate the first vowel of apenas clearly, keep the words connected, and land on a falling note on ve. Confident and conversational. Two seconds.'
        folder.mkdir()
        path=folder/'solicitud.json'
        write(path,payload)
        record(folder,'inicio',dict(nota=d['actor']+' fuera de campo · '+d['voz'],unidad=code,permiso='Chris autorizó hasta 1 MXN para ambas voces de B02.01',modelo=payload['model'],solicitud=path.relative_to(e).as_posix(),reserva_mxn=0.50))
        result=o._request(key,'/interactions',payload)
        info={k:result.get(k) for k in ['id','model','created','status','usage']}
        z=info['usage']
        usd=(z['total_input_tokens']*.5+z['total_output_tokens']*9+z.get('total_thought_tokens',0)*9)/1e6
        info.update(usd_estimado=usd,mxn_estimado_a_20=usd*20)
        write(folder/'respuesta.json',info)
        raw=[p for s in result['steps'] if s['type']=='model_output' for p in s['content'] if p['type']=='audio'][-1]
        data=base64.b64decode(raw['data'])
        assert data[:4]==b'RIFF'
        file=folder/(d['actor']+'.wav')
        with file.open('xb') as f:f.write(data)
        record(folder,'resultado',dict(nota='Estimación con tarifas y cambio de B01, no liquidado.',estado='recibido',estimado_mxn=round(usd*20,7),archivo=file.relative_to(e).as_posix(),proveedor_id=info['id']))
        print(code,len(data),info['mxn_estimado_a_20'])
if __name__=='__main__':main()
