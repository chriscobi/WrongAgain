"""Montaje nativo 00:00 a 01:02. Recortes vinculados a 24 fps. No aplica efectos ni tratamiento vocal."""
import hashlib, json, subprocess as sp,sys,os
from pathlib import Path
E=Path(__file__).resolve().parents[2]
os.chdir(E)
delivery=Path('entrega')
b=Path('bloques/B02')
master=delivery/'E03-01m02s-Nativo.mp4'
starts=[0,30,36,44,52]
lengths=[30,6,8,8,10]
d=lambda i:b/('B02.0%d-V01'%i)
source=[delivery/'E03-La-funcion-que-me-perdi-Omni-ES.mp4',d(1)/'E03-B02.01-Flow.mp4']+[d(i)/'original.mp4' for i in range(2,5)]
dest=source[:2]+[delivery/('E03-B02.0%d-Flow.mp4'%i) for i in range(2,5)]
def ff(*args):
    sp.run(['ffmpeg','-v','error','-xerror','-n',*map(str,args)],check=True)
def probe(path):
    return json.loads(sp.check_output(['ffprobe','-v','error','-count_frames','-show_entries','stream=codec_name,width,height,r_frame_rate,nb_read_frames,duration,start_time,sample_rate,channels','-of','json',path]))['streams']
def describe(path):
    ff('-i',path,'-f','null','-')
    return dict(archivo=path.as_posix(),sha256=hashlib.sha256(path.read_bytes()).hexdigest(),streams=probe(path),bytes=path.stat().st_size,decodificado=True)
def save(p,record):p.write_text(json.dumps(record,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
def render(ids,out):
    graph=[];args=[];records=[]
    for n,i in enumerate(ids):
        f=source[i]
        v,a=probe(f)
        assert v['r_frame_rate']=='24/1' and (v['width'],v['height'])==(1280,720) and a['sample_rate']=='48000' and a['channels']==2
        total=int(v['nb_read_frames'])
        take=lengths[i]*24
        offset=total-take
        assert offset in [[0],[0],[0,144],[0],[0,192,336]][i],(f,total)
        records.append(dict(fuente=f.as_posix(),desde=offset,hasta=total,segundo_global=starts[i]))
        args+=['-i',f]
        graph+=[f'[{n}:v]trim=start_frame={offset}:end_frame={total},setpts=PTS-STARTPTS,setsar=1,format=yuv420p[v{n}]',f'[{n}:a]atrim=start_sample={offset*2000}:end_sample={total*2000},asetpts=PTS-STARTPTS[a{n}]']
    graph.append(''.join(f'[v{n}][a{n}]' for n in range(len(ids)))+f'concat=n={len(ids)}:v=1:a=1[v][a]')
    ff(*args,'-filter_complex',';'.join(graph),'-map','[v]','-map','[a]','-c:v','libx264','-crf','14','-preset','fast','-r','24','-c:a','aac','-b:a','320k','-metadata:s:a:0','language=spa','-movflags','+faststart',out)
    info=describe(out);info['montaje']=records
    v,a=info['streams'];duration=sum(lengths[i] for i in ids)
    assert int(v['nb_read_frames'])==duration*24 and float(v['duration'])==duration and abs(float(a['duration'])-duration)<.001,(v,a)
    return info
def shot(i):
    info=render([i],dest[i])
    last=(starts[i]+lengths[i])*24-1
    end=d(i)/('fin-%04d.png'%last)
    ff('-i',dest[i],'-vf','select=eq(n\\,%d)'%(lengths[i]*24-1),'-frames:v','1',end)
    info['empalme']=end.as_posix()
    save(d(i)/'qa.json',info)
    print(info)
def final():
    info=render(range(5),master)
    save(b/'qa-01m02s.json',info)
    print(info)
if __name__=='__main__':
    for arg in sys.argv[1:]:
        if arg=='final':final()
        else:shot(int(arg))
