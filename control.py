"""Libro de producción local. Únicamente lee activos y escribe JSON/Markdown."""
from preparar import BASE,ROOT,put,sha,read,obj,build,dump,check,tc
from datetime import datetime,timezone
from decimal import Decimal as D, ROUND_HALF_UP
import re,sys,json
def money(x):return float(D(str(x)).quantize(D('0.01'),rounding=ROUND_HALF_UP))
def positive(x):
    check(type(x) in (float,int) and D(str(x)).is_finite() and x>=0,'Importe desconocido o negativo')
    return D(str(x))
def safe(rel):
    p=(BASE/rel).resolve()
    check(p.is_relative_to(BASE/'bloques') and p.is_file(),'Falta evidencia de bloque: '+rel)
    return p
def validate():
    for p,data in build().items():check(read(p)==data,'Regenerar documentos: '+p)
    ref=obj('referencias.json')
    for path,h in ref['sha256_referencias'].items():check(sha(ROOT/path)==h,path)
    for a in ref['reparto'].values():
        check(sha(ROOT/a['registro'])==a['sha256_acumulado'],a['registro'])
        pr=json.loads((ROOT/a['perfil']).read_text(encoding='utf8'))
        check(a['respaldo_sound_v2']==pr['voz']['voice_id'],'Cambio de reparto Sound')
    cast=obj('VOCES-MX.json')
    for a in cast['actors'].values():
        for take in a['takes']:check(sha(BASE/take['file'])==take['sha256'],take['file'])
    qa=obj('revision/qa-final.json')
    check(sha(BASE/qa['file'])==qa['sha256'],'Máster de apertura')
    for key in 'ABCD':
        check(sha(BASE/f'originales/{key}.mp4')==obj(f'planos/{key}.json')['sha256'],key)
    for p,h in obj('plan/huellas-B01.json').items():check(sha(BASE/p)==h,p)
    return qa
def replay(events,shots,files=True):
    future={s['id']:{'estado':'pendiente','desde':s['desde'],'hasta':s['hasta']} for s in shots[8:]}
    ids=set(future)|{r['id'] for s in shots[8:] for r in s['dialogos']}
    ops={};closed={};notes={};charges={};approvals={}
    for e in events:
        kind=e['tipo'];b=e['bloque']
        check(b in ['B0'+str(i) for i in range(1,8)],'Bloque')
        check(e.get('nota','').strip(),'Falta nota')
        if kind=='inicio':
            k=e['id']
            check(e['unidad'] in ids and e['unidad'].startswith(b+'.'),'Unidad')
            check(k not in ops and re.fullmatch(re.escape(e['unidad'])+r'-[A-Z]+\d{2,}',k),'Intento usado o inválido')
            check(not any(v['estado']=='incierto' for v in ops.values()),'Conciliar primero la operación abierta')
            check(e.get('permiso') and e.get('modelo') and e.get('solicitud'),'Falta permiso, modelo o solicitud')
            positive(e['reserva_mxn'])
            ops[k]=dict(e,estado='incierto')
        elif kind=='resultado':
            k=e['id']
            check(k in ops and ops[k]['estado']=='incierto' and ops[k]['bloque']==b,'Intento ya resuelto o ajeno')
            check(e['estado'] in ('recibido','fallido','cancelado'),'Estado')
            positive(e['estimado_mxn'])
            if e['estado']=='recibido':check(e.get('archivo') and e.get('proveedor_id'),'Falta original o comprobante')
            ops[k].update(e)
        elif kind=='cargo':
            k=e['id']
            check(k in ops and ops[k]['bloque']==b and k not in charges,'Cargo duplicado o sin operación')
            charges[k]=positive(e['mxn'])
        elif kind=='toma':
            u=e['unidad']
            check(u in future and u.startswith(b+'.') and b not in closed,'Toma fuera del bloque activo')
            check(e.get('archivo') and e.get('empalme') and e.get('control'),'Falta evidencia de revisión')
            check(e.get('intentos') and all(k in ops and ops[k]['estado']=='recibido' and ops[k]['bloque']==b for k in e['intentos']),'Revisar intentos')
            future[u].update(estado='revisada',seleccion=e)
        elif kind=='cierre':
            check(b not in closed and b!='B01','Cierre repetido')
            check(all('B0'+str(i) in closed for i in range(2,int(b[1:]))),'Falta cierre anterior')
            check(all(v['estado']=='revisada' for k,v in future.items() if k.startswith(b+'.')),'Tomas incompletas')
            check(not any(v['estado']=='incierto' for v in ops.values()),'Solicitud pendiente')
            check(e.get('archivo') and e.get('empalme') and e.get('control'),'Falta máster, empalme o QA')
            closed[b]=e
        elif kind=='aprobacion':
            check(b=='B01' or b in closed,'Falta entrega')
            check(e.get('instruccion'),'Requiere instrucción explícita')
            approvals[b]=e['instruccion']
        elif kind=='corte':
            q=e['cuota_pct'];saldo=e['saldo_mxn']
            if q is not None:check(positive(q)<=100,'Porcentaje')
            if saldo is not None:positive(saldo)
            notes[b]=e
        else:raise ValueError(kind)
        if files:
            for field in ('archivo','control','empalme','solicitud'):
                if field in e:
                    p=safe(e[field])
                    check(p.is_relative_to(BASE/'bloques'/b),'Evidencia de otro bloque')
                    check(sha(p)==e['huellas'][field],'Cambió '+e[field])
    return future,ops,closed,notes,charges,approvals
def views(events,qa):
    shots=obj('plan/tomas.json')
    future,ops,closed,notes,charges,approvals=replay(events,shots)
    bands=obj('plan/bloques.json')
    active=next((k for k in list(bands)[1:]+['B07'] if k not in closed),None)
    nxt=next((k for k,v in future.items() if k[:3]==active and v['estado']=='pendiente'),None)
    pending=[k for k,v in ops.items() if v['estado']=='incierto']
    status={k:{'estado':('exportado' if k=='B01' or k in closed else 'pendiente de cierre' if k==active and not nxt else 'en curso' if any(x.startswith(k+'.') for x in ops) else 'planificado'),
          'aprobacion_usuario':approvals.get(k),'acumulado_objetivo_s':v[2]} for k,v in bands.items()}
    status['B07']={'estado':'exportado' if 'B07' in closed else 'pendiente','aprobacion_usuario':approvals.get('B07')}
    last=next((e for e in reversed(events) if e['tipo'] in ('toma','cierre')),None)
    frame=last['empalme'] if last else 'revision/fin-E03-La-funcion-que-me-perdi-MX.png'
    pointer={'bloque':active,'unidad':nxt,'ultimo_empalme_registrado':frame,'conciliar_antes_de_enviar':pending}
    state={'episodio':'E03','fps':24,'cuadros':7704,'duracion_s':321,'autorizacion':obj('plan/alcance.json'),
           'siguiente':pointer,'bloques':status,'apertura':{'archivo':qa['file'],'sha256':qa['sha256'],'cortes':obj('montaje.json')['planos']},
           'tomas':future,'operaciones':ops,'cierres':closed,'cuota_y_saldo_por_bloque':notes,'eventos':len(events)}
    budget=obj('plan/base-economica.json')
    budget['estimacion_apertura_mxn']=qa['total_planning_mxn']
    budget['plan_por_bloque_mxn']={}
    for k,(_,a,b,*_) in list(bands.items())[1:]:
        base=D('54.15')*(b-a)/30
        amounts=[charges.get(i,D(str(o.get('estimado_mxn',o['reserva_mxn'])))) for i,o in ops.items() if o['bloque']==k]
        budget['plan_por_bloque_mxn'][k]={'base':money(base),'con_margen':money(base*D('1.30')),'comprometido_con_reservas':money(sum(amounts))}
    budget['comprometido_nuevo_mxn']=money(sum(charges.get(i,D(str(o.get('estimado_mxn',o['reserva_mxn'])))) for i,o in ops.items()))
    budget['permiso_nuevo_mxn']=state['autorizacion']['tope_nuevo_mxn']
    flow={k:o['reserva_creditos_flow'] for k,o in ops.items() if 'reserva_creditos_flow' in o}
    if flow:
        budget['reservas_flow_por_intento']=flow
        budget['variacion_flow_por_intento']={k:ops[k].get('variacion_creditos_flow') for k in flow}
    budget['cargos_confirmados_mxn']={k:money(v) for k,v in charges.items()}
    budget['ultima_lectura_registrada']=next((e for e in reversed(events) if e['tipo']=='corte'),None)
    return state,budget

def resume(state):
    p=state['siguiente'];b=p['bloque']
    what='Integración terminada' if not b else (p['unidad'] or 'Cierre '+b)
    txt=['# E03 · Reanudación breve','**'+state['autorizacion']['instruccion']+'**',
      'Punto de trabajo previsto — **'+what+'**. Una posición en la cola no autoriza gastos. Mandan las instrucciones vigentes de Chris.',
      '[Empalme más reciente]('+p['ultimo_empalme_registrado']+') · [Apertura]('+'entrega/E03-La-funcion-que-me-perdi-Omni-ES.mp4'+') · [Progreso](PROGRESO.json) · [Presupuesto](PRESUPUESTO.json)',
      'Solicitudes a conciliar antes de cualquier envío — '+(', '.join(p['conciliar_antes_de_enviar']) or 'ninguna registrada')+'.',
      'Primero ejecutar desde la raíz del proyecto:  \n'+chr(96)+'python -B episodios/E03/control.py'+chr(96)+'. Si hay discrepancia, investigar y recuperar el registro.']
    if b:txt.append(f'Abrir [la ficha {b}](bloques/{b}/RODAJE.md) y [continuidad](CONTINUIDAD.md). Consultar sólo la toma que sigue, el último cierre y sus referencias. [Operación](OPERACION.md) explica los registros y el control de cuota.')
    txt.extend(['Rodaje con audio nativo de Flow u Omni. Incluir todas las voces fuera de campo. Sólo por encargo posterior de Chris se trabaja la voz. [Archivo histórico de TTS](VOCES-MX.json).',
        'El guion prevé 05:21. En B02 se parte de la placa del cine. El patrón de dos golpes y un arrastre distingue la señal de Inés y la respuesta terrestre. No añadir una tercera voz.',
        'No inferir cuota de Codex por el tamaño del contexto. Revisar el porcentaje disponible antes y después de cada bloque. Si no hay lectura fiable, anotarlo como desconocido. Un minuto es un máximo de planificación, se puede detener antes.'])
    if state['eventos']:txt.append('Eventos guardados — '+str(state['eventos'])+'. Consultar el último parte en registro/.')
    return '\n\n'.join(txt)+'\n'
def main(args):
    qa=validate()
    log=BASE/'registro'
    files=sorted(log.glob('[0-9]*.json'))
    check([x.name for x in files]==[f'{i:06}.json' for i in range(1,len(files)+1)],'Falta un evento')
    events=[obj(p) for p in files]
    append=len(args)==2 and args[0]=='registrar'
    check(append or args in ([],['reconstruir']),'Uso: control.py [registrar ruta.json | reconstruir]')
    if append:
        e=obj(args[1])
        if e['tipo']=='inicio':
            scope=obj('plan/alcance.json')
            check(scope['generacion'] is True,'Planificación sin permiso de generación')
            previous,prev_budget=views(events,qa)
            if 'intentos_permitidos' in scope:
                check(e['id'] in scope['intentos_permitidos'],'Intento fuera del encargo')
            if e['id'] in scope.get('limite_operativo_flow',{}):
                check(e['reserva_mxn']==0 and e.get('reserva_creditos_flow')==scope['limite_operativo_flow'][e['id']],'Revisar precio Flow')
            if 'reserva_creditos_flow' in e:
                check(positive(e['reserva_creditos_flow'])<=positive(scope['tope_creditos_flow_por_intento']),'Excede los créditos de Flow')
            check(previous['siguiente']['bloque']==e['bloque'],'Fuera del bloque actual')
            check(positive(prev_budget['comprometido_nuevo_mxn'])+positive(e['reserva_mxn'])<=positive(scope['tope_nuevo_mxn']),'Excede el tope autorizado')
        e['utc']=datetime.now(timezone.utc).isoformat()
        e['huellas']={k:sha(safe(e[k])) for k in ('solicitud','archivo','control','empalme') if k in e}
        events.append(e)
    state,budget=views(events,qa)
    if append:
        log.mkdir(exist_ok=True)
        with (log/f'{len(events):06}.json').open('x',encoding='utf8') as f:f.write(dump(e))
    outputs={'PROGRESO.json':dump(state),'PRESUPUESTO.json':dump(budget),'SESSION-HANDOFF.md':resume(state)}
    if args:
        for p,data in outputs.items():put(p,data)
    for p,data in outputs.items():check(read(p)==data,'Vista desactualizada. Revisar registro y usar reconstruir: '+p)
    print('OK | 7704 cuadros | B01 y reparto verificados |',state['siguiente'])
    print('MXN nuevos incluyendo reservas:',budget['comprometido_nuevo_mxn'],'|',state['autorizacion']['instruccion'])
if __name__=='__main__':main(sys.argv[1:])
