"""Generador de documentos. No usa servicios, no procesa multimedia."""
from pathlib import Path
import hashlib, json, re, sys
BASE=Path(__file__).resolve().parent
ROOT=BASE.parents[1]
def read(p):return (BASE/p).read_text(encoding='utf-8-sig')
def obj(p):return json.loads(read(p))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def check(ok,msg):
    if not ok:raise ValueError(msg)
def put(p,data):
    dest=BASE/p
    dest.parent.mkdir(parents=True,exist_ok=True)
    tmp=dest.with_suffix(dest.suffix+'.tmp')
    tmp.write_text(data,encoding='utf8',newline='\n')
    tmp.replace(dest)
def dump(d):return json.dumps(d,indent=2,ensure_ascii=False)+'\n'
def tc(t):
    m,x=divmod(round(t*1000),60000)
    return f'{m:02}:{x//1000:02}'+(f'.{x%1000:03}' if x%1000 else '')
def span(a,b):return tc(a)+'–'+tc(b)
def parse():
    blocks=obj('plan/bloques.json')
    cast=obj('voces/reparto-MX.json')
    env=obj('plan/entornos.json')
    shots=[]
    t=0
    def speech(s,tag,a,b,line,mood=''):
        actor={'L':'Leo','A':'Ana'}[tag[0]]
        mode={'V':'en cuadro','O':'fuera de campo'}[tag[1]]
        who=cast['actors'][actor]
        style=who['takes'][0]['direction']['annotations'][0]['style']
        anchor='a little textured.' if actor=='Leo' else 'matter of fact.'
        check(anchor in style,'Base vocal')
        direction=style.split(anchor)[0]+anchor+' '+mood+f' Target {b-a:.2f} seconds.'
        s['dialogos'].append(dict(id=s['id']+'.R'+str(len(s['dialogos'])+1),actor=actor,modo=mode,inicio_s=round(a,3),fin_s=round(b,3),voz=('TTS histórico · '+who['voice']['id'] if s['bloque']=='B01' else 'Nativa Flow / Omni'),texto=line,estilo_en=mood,intencion=mood))
    opening=obj('montaje.json')['planos']
    for j,line in enumerate(read('plan/apertura.txt').splitlines()):
        idx,action,sound=line.split('|')
        cut=opening[j]
        end=t+cut['hasta']-cut['desde']
        check(j==int(idx),'Orden B01')
        shots.append(dict(id='B01.%02d'%(j+1),bloque='B01',desde=t,hasta=end,accion=action,sonido=sound,fuente=cut,dialogos=[]))
        t=end
    check(t==720,'Duración apertura')
    for j,chunk in enumerate(re.split(r'\n\s*\n',read('entrega/E03-La-funcion-que-me-perdi.es-MX.srt').strip())):
        _,interval,*lines=chunk.splitlines()
        a,b=[float(x.split(':')[-1].replace(',','.')) for x in interval.split(' --> ')]
        speech(shots[[1,2,3,5,6,6,6,7,7][j]],['LV','AV','LV','LO','AV','LV','AV','AO','AO'][j],a,b,' '.join(lines))
    for actor,voice in [('Leo','es-419-concierge-8'),('Ana','es-419-assistant-6')]:
        who=cast['actors'][actor]
        lines=[d['texto'] for s in shots for d in s['dialogos'] if d['actor']==actor]
        check(who['voice']['id']==voice and ' '.join(lines)==' '.join(take['direction']['text'] for take in who['takes']),actor+' B01')
    for src in ('guion','desenlace'):
        for raw in read('plan/'+src+'.txt').splitlines():
            if not raw or raw.startswith('#'):continue
            parts=raw.split('|')
            if len(parts)==6:
                code,dur,location,action,sfx,prompt=parts
                k='B'+code[:2]
                title,begin,finish,*_=blocks[k]
                check('B'+code==k+'.%02d'%(1+sum(s['bloque']==k for s in shots)),code)
                n=int(dur)
                check(3<=n<=10 and begin*24<=t<t+n*24<=finish*24,code+' duración')
                sh=dict(id='B'+code,bloque=k,desde=t,hasta=t+n*24,lugar=location,accion=action,sonido=sfx,direccion_en=prompt,dialogos=[])
                shots.append(sh)
                t+=n*24
            else:
                timing,line,mood=parts
                interval,tag=timing.split()
                a,b=map(float,interval.split('-'))
                start=sh['desde']/24
                check(0<=a<b<=n and (not sh['dialogos'] or round(a+start,3)>=sh['dialogos'][-1]['fin_s']),raw)
                check(len(line.split())*60/(b-a)<190,raw+' demasiado rápida')
                speech(sh,tag,start+a,start+b,line,mood)
    check(t==7704 and len(shots)==42,'Longitud del guion')
    for s in shots[8:]:
        code=s['id']
        scene=s['lugar']
        spoken=s['dialogos']
        actors=['Leo','Ana'] if scene=='sala' or code=='B05.04' else ['Leo'] if scene=='cabina' or code=='B04.01' else []
        s['referencias']=['Personajes/'+a+'/Toma.png' for a in actors]
        notes={'B02.01':'revision/fin-E03-La-funcion-que-me-perdi-MX.png',
               'B02.02':'B02.01 · vidrio al final','B02.04':'B02.02 · mismo visor',
               'B02.05':'B02.04 · conservar franjas','B02.06':'B02.05 · aguja fija',
               'B02.07':'B02.06 · vidrio nuevo','B03.02':'B02.05 · misma aguja',
               'B03.04':'B01.08 · ambas abiertas','B03.05':'B03.04 · muescas perpendiculares',
               'B03.06':'B03.05 · mano sobre ojos','B03.07':'B03.04 · posición cruzada',
               'B04.01':'B03.07 · barrido negro, introducir grabadora',
               'B04.06':'B04.05 · cámara y asientos idénticos','B05.02':'B01.01 · cabina y traje',
               'B06.01':'B05.07 · ambas manos','B06.03':'B04.01 · grabadora'}
        s['raccord']=notes.get(code,{'sala':'B01.07 · sala y eje, actualizar luz y manos según continuidad','cinta':'B04.01 · mesa y carrete','butacas':'B01.07 · tela y apliques'}.get(scene,'Conservar el último estado del objeto'))
        base='Clean photoreal live action, full-frame 16:9, 24 fps. Natural skin, tactile practical materials, controlled blacks. No letterbox, grain, writing, subtitles, typography, logos, graphic overlays or music.'
        if 'Leo' in actors:base+=' Match Leo to his individual portrait: angular olive face, tousled wavy dark hair, short beard and mustache.'+(' Open ochre jacket over charcoal sweater.' if scene!='cabina' else '')
        if 'Ana' in actors:base+=' Match Ana to her separate portrait: smooth elongated graphite blue head, no eyebrows, gold temple freckles, amber eyes, pleated midnight cloak with copper trim.'
        if scene=='sala':base+=(' Keep warm sconces and a subtle projector flicker.' if code<'B04.02' else ' Projector already off. Warm aisle lighting only.' if code>'B04.02' else '')
        if code=='B05.04':base+=' Hands only, never show faces.'
        words='No spoken words, no narration, location sound only.' if not spoken else 'Generate native Mexico City Spanish dialogue with the video. Lip sync only visible speakers. Offscreen speakers must stay out of view. No ad libs. Follow these local time windows: '+' '.join(f"{x['inicio_s']-s['desde']/24:.2f}-{x['fin_s']-s['desde']/24:.2f}s {x['actor']} ({'on camera' if x['modo']=='en cuadro' else 'offscreen'}, {x['intencion']}) “{x['texto']}”" for x in spoken)
        s['prompt_en']=f"{(s['hasta']-s['desde'])//24} seconds. "+base+' '+env[scene]+' '+s['direccion_en']+' '+words
    return blocks,shots,cast

def build():
    blocks,shots,cast=parse()
    out={'VOCES-MX.json':dump(cast),'plan/tomas.json':dump(shots)}
    master=['# La función que me perdí','*WrongAgain · E03 · Guion de trabajo 1 · 5 min 21 s · Español de México*',
      'En un cine vacío, Leo se ve en el vuelo que abandonó. Ana puede reconstruir la imagen. Hay unos segundos de sonido que sólo Leo puede reconocer.',
      'Leo y Ana son las únicas voces. Inés, hermana de Leo y comandante de la nave, se oye únicamente a través de una señal de golpes. Los tiempos futuros son objetivos de interpretación. El texto de B01 incluye las dos intervenciones históricas de postproducción ausentes de la versión nativa, en el cohete y las rendijas.',
      '[Plan de rodaje](PLAN-RODAJE.md) · [Continuidad](CONTINUIDAD.md) · [Dirección](DIRECCION-ARTISTICA.md)']
    plan=['# Plan de rodaje · E03','[Estado actual](SESSION-HANDOFF.md) · [Guion](GUION-MAESTRO.md) · [Procedimiento](OPERACION.md) · [Costos](PRESUPUESTO.json)',
          'B01 conserva ocho cortes de cuatro originales. B02 a B06 contienen 34 unidades de montaje. Cada ficha incluye prompts en inglés, frases y tiempos. Los códigos de montaje no son identificadores del proveedor. Una unidad puede necesitar varios insertos. Consultar el alcance vigente antes de enviar.',
          '| Bloque y ficha | Película | Duración | Cuadros [inicio, fin) | Unidades | Palabras |','|---|---|---:|---:|---:|']
    cols='id actor modo inicio_s fin_s voz texto'.split()
    rows=['\t'.join(cols)]
    total=0
    for k,(title,a,b,prev,last,test) in blocks.items():
        group=[s for s in shots if s['bloque']==k]
        n=sum(len(d['texto'].split()) for s in group for d in s['dialogos'])
        total+=n
        check(group[0]['desde']==a*24 and group[-1]['hasta']==b*24,k)
        plan.append(f'| [{k} · {title}](bloques/{k}/RODAJE.md) | {span(a,b)} | {b-a} s | {a*24}–{b*24} | {len(group)} | {n} |')
        master+=['## '+k+' · '+title+' · '+span(a,b)]
        page=['# '+k+' · '+title+' · '+span(a,b),'[Estado y permisos](../../SESSION-HANDOFF.md) · [Registro](../../PROGRESO.json) · [Operación](../../OPERACION.md)',
            '**Entrada.** '+prev,'**Salida prevista.** '+last,'**Control.** '+test,
            'El reloj es global. Dentro del prompt los segundos son locales. Generar todas las réplicas en español de México con el propio vídeo, incluidas las voces fuera de campo. Conservar audio nativo sin tratamiento. Postproducción de voz sólo por encargo posterior. Adjuntar retratos individuales de cada persona en el orden indicado. Verificar las referencias contra el material elegido antes de filmar.' if k!='B01' else 'El guion histórico incluye el doblaje. En la apertura nativa B01.06 y B01.08 sólo tienen efectos. Ver el [parte de la apertura](../../EPISODIO.md).']
        for s in group:
            label=s['id']+' · '+span(s['desde']/24,s['hasta']/24)
            master+=['### '+label,s['accion'],'*'+s['sonido']+'*']
            page+=['## '+label+f" · cuadros [{s['desde']}, {s['hasta']})",s['accion'],'**Sonido.** '+s['sonido']]
            if k=='B01':
                src=s['fuente']
                page.append(f"[{src['archivo']}](../../{src['archivo']}) · fuente [{src['desde']}, {src['hasta']})")
            else:
                page+=['**Empalme.** '+s['raccord'],'**Retratos.** '+(' · '.join('['+p+'](../../../../'+p+')' for p in s['referencias']) or 'Sin retratos.'),
                       '**Prompt de imagen y acción**','> '+s['prompt_en']]
            for d in s['dialogos']:
                text=f"**{d['actor']}"+(' (fuera de campo)' if d['modo'].startswith('fuera') else '')+'** — '+d['texto']
                master.append(text)
                page.append(f"{d['id']} · {span(d['inicio_s'],d['fin_s'])} · {text}")
                if k!='B01':page.append(d['voz']+' · '+d['estilo_en'])
                rows.append('\t'.join(str(d[q]) for q in cols))
            if not s['dialogos']:master.append('*(Sin diálogo.)*')
        page+=['## Al cerrar el bloque','Registrar cada operación y su costo. Conservar el último cuadro real, las colas de audio, las manos y la desviación respecto al guion. Comprobar el exportado completo. Anotar cuota y saldo con fecha o dejarlos como desconocidos. El punto de salida real prevalece sobre el previsto.']
        out[f'bloques/{k}/RODAJE.md']='\n\n'.join(page)+'\n'
    plan+=['| [B07 · integración](bloques/B07/RODAJE.md) | 00:00–05:21 | 0 s nuevos | 0–7704 | — | — |',
        f'\n**Total.** {total} palabras, {len(rows)-1} intervenciones, 321 segundos, 7704 cuadros. [Lista de diálogos](dialogos.tsv) · [Tomas y prompts](plan/tomas.json).',
        '\nTras cada bloque, revisar también el último segundo del anterior y el primero del nuevo. Las carpetas de bloque separan intentos, montajes y controles. Las vistas de este plan se reconstruyen con preparar.py.']
    master+=['*Corte. Fin.*']
    out['GUION-MAESTRO.md']='\n\n'.join(master)+'\n'
    out['PLAN-RODAJE.md']='\n\n'.join(plan[:3])+'\n\n'+'\n'.join(plan[3:])+'\n'
    out['dialogos.tsv']='\n'.join(rows)+'\n'
    return out
if __name__=='__main__':
    outputs=build()
    if sys.argv[1:]==['--escribir']:
        for path,data in outputs.items():put(path,data)
    for path,data in outputs.items():
        check(read(path)==data,'Vista desactualizada: '+path)
    print(outputs['PLAN-RODAJE.md'])
