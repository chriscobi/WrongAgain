"""Pruebas de lectura y simulación en memoria. No escribe eventos ni llama a producción."""
from control import *
from urllib.parse import unquote
def reject(fn):
    try:fn()
    except ValueError:return
    raise AssertionError('Debía detenerse')
def exercise():
    shots=obj('plan/tomas.json')
    start=dict(tipo='inicio',bloque='B02',nota='Simulación',unidad='B02.01',id='B02.01-V01',permiso='simulado',modelo='prueba',solicitud='simulada',reserva_mxn=9)
    result=dict(tipo='resultado',bloque='B02',nota='Caso simulado',id=start['id'],estado='recibido',archivo='ejemplo',proveedor_id='simulado',estimado_mxn=7)
    event=dict(tipo='toma',bloque='B02',nota='Prueba',unidad='B02.01',archivo='ejemplo',control='qa',empalme='fin',intentos=[start['id']])
    charge=dict(tipo='cargo',bloque='B02',nota='Prueba',id=start['id'],mxn=8)
    run=lambda *events:replay(events,shots,files=False)
    check(run(start)[1][start['id']]['estado']=='incierto','Recuperación')
    reject(lambda:run(start,dict(start,id='B02.01-V02')))
    reject(lambda:run(start,result,start))
    reject(lambda:run(start,result,result))
    reject(lambda:run(start,result,charge,charge))
    reject(lambda:run(start,event))
    reject(lambda:run(start,result,event,dict(event,tipo='cierre')))
    check(run(start,result,event,charge)[0]['B02.01']['estado']=='revisada','Toma')
    reject(lambda:run(dict(start,tipo='corte',cuota_pct=101,saldo_mxn=None)))
    check(run(dict(start,tipo='corte',cuota_pct=None,saldo_mxn=None))[3]['B02']['cuota_pct'] is None,'Cuota desconocida')
    for path in list(BASE.glob('*.md'))+list(BASE.glob('bloques/*/*.md')):
        for rel in re.findall(r'\]\(([^)\n]+)\)',path.read_text(encoding='utf8')):
            if not rel.startswith(('https://','http://','#')):
                check((path.parent/unquote(rel.split('#')[0])).is_file(),f'{path} -> {rel}')
    check([s['desde'] for s in shots]==[0]+[s['hasta'] for s in shots[:-1]],'Cortes')
    check(all(s['hasta']>s['desde'] for s in shots),'Tomas')
    dialogs=[d for s in shots for d in s['dialogos']]
    check(len({d['id'] for d in dialogs})==len(dialogs),'IDs de réplica')
    check(all(a['fin_s']<=b['inicio_s'] for a,b in zip(dialogs,dialogs[1:])),'Superposición')
    check(dialogs[-1]['fin_s']<=319,'Cola')
    for s in shots[8:]:
        for d in s['dialogos']:
            check(d['texto'] in s['prompt_en'] and d['voz']=='Nativa Flow / Omni',d['id'])
        for ref in s['referencias']:check((ROOT/ref).is_file(),ref)
    print('OK | Enlaces, tiempos, casting, silencios, reanudación, cuota, duplicados y cierre incompleto')
if __name__=='__main__':
    main([])
    exercise()
