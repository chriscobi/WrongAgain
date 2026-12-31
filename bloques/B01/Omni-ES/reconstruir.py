"""E03 B01. Montaje de audio local, sin síntesis. No usa diálogo TTS."""
import hashlib,json,subprocess as sp
from pathlib import Path
import numpy as np
import soundfile as sf
P=Path(__file__).resolve().parent
E=P.parents[2]
src=E/'entrega/E03-La-funcion-que-me-perdi-MX.mp4'
out=E/'entrega/E03-La-funcion-que-me-perdi-Omni-ES.mp4'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def info(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def call(*args):return sp.check_output([str(x) for x in args])
def ff(*args):return call('ffmpeg','-nostdin','-loglevel','error','-xerror',*args)
def meta(path):
    return json.loads(call('ffprobe','-v','error','-count_frames','-show_entries','stream=codec_name,width,height,r_frame_rate,start_time,duration,channels,sample_rate,nb_read_frames','-of','json',path))['streams']
def video_sha(f):return hashlib.sha256(ff('-i',f,'-map','0:v:0','-c:v','copy','-f','h264','-')).hexdigest()
def meter(f):
    result=sp.run(['ffmpeg','-hide_banner','-i',str(f),'-vn','-af','loudnorm=I=-16:TP=-1.5:LRA=9:print_format=json','-f','null','-'],capture_output=True,check=True).stderr.decode(errors='replace')
    return json.loads(result[result.rfind('{'):result.rfind('}')+1])
def pcm(f):
    return np.frombuffer(ff('-i',f,'-vn','-ac','2','-ar','48000','-f','f32le','-'),'<f4').reshape(-1,2)
def sample(t):return round(48000*t)
def gain(db):return 10**(db/20)
def mix():
    assert not out.exists() or sha(out)=='cd702adec423d9a8849659938883e8b134dcebbfa1b5b323dcd37a4ad1c53cec', 'El máster de revisión ya existe'
    tmp=P/'revision-local.mp4'
    assert sha(src)==info(E/'revision/qa-final.json')['sha256']
    for tag in 'ABCD':
        assert sha(E/f'originales/{tag}.mp4')==info(E/f'planos/{tag}.json')['sha256']
    bed=E/'revision/ambiente.wav'
    x,sr=sf.read(bed)
    assert sr==48000 and x.shape==(1440000,2)
    # Mismo ambiente y foley de la apertura. Ya incluye la respiración inicial.
    # Cruzar a la pista directa de cada plano con el proyector original, sin duplicarlo.
    cuts=[]
    for tag,start,end,offset,db in [('A',1.01,8.60,54/24,-.15),('C',10.76,19.67,(372-252)/24,-1.1)]:
        raw=pcm(E/f'originales/{tag}.mp4')
        a,b,d=sample(start),sample(end),sample(offset)
        region=x[a+d:b+d]
        f=np.ones((b-a,1))
        n=sample(.105)
        f[:n,0]=np.sin(np.linspace(0,np.pi/2,n))**2
        f[-n:,0]=f[:n,0][::-1].copy()
        # «Sí» se acerca más al micrófono. Ajustar sólo su nivel.
        ride=np.interp(np.arange(a,b)/sr,[3.22,3.45,4.12,4.33],[0,-1.35,-1.35,0])
        region[:]=region*np.sqrt(1-f*f)+raw[a:b]*gain(db+ride[:,None])*f
        cuts.append(dict(origen=tag,inicio_s=start,fin_s=end,desplazamiento_s=offset,ganancia_db=db,cruce_s=.105))
    # La ganancia maestra y el limitador siguen el acabado de B01.
    wav=P/'mezcla-Omni.wav'
    sf.write(wav,x,sr,subtype='FLOAT')
    ff('-n','-i',src,'-i',wav,'-map','0:v:0','-map','1:a:0','-c:v','copy','-af','volume=3.34dB,alimiter=limit=0.81:level=false:attack=5:release=95:latency=1','-c:a','aac','-ar','48000','-b:a','256k','-metadata:s:a:0','language=spa','-movflags','+faststart','-t','30',tmp)
    assert video_sha(tmp)==video_sha(src)
    tmp.replace(out)
    ff('-i',out,'-f','null','-')
    streams=meta(out)
    v,a=streams
    assert v['r_frame_rate']=='24/1' and v['nb_read_frames']=='720' and v['width']==1280 and v['height']==720
    assert a['sample_rate']=='48000' and a['channels']==2 and float(a['duration'])==float(v['duration'])==30
    h=video_sha(src)
    assert video_sha(out)==h
    report=dict(archivo=out.name,sha256=sha(out),bytes=out.stat().st_size,video_h264_sha256_ambos=h,streams=streams,decodificado=True,ambiente_sha256=sha(bed),master_TTS_sha256=sha(src),cortes_nativos=cuts,dialogo_TTS=False,niveles=meter(out))
    (P/'qa.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    print(report)
if __name__=='__main__':mix()
