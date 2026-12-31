"""Mezcla B02.01. No escribe en la apertura. Trabajar a 48 kHz sin cambio de tono."""
from pathlib import Path
import numpy as np,soundfile as sf,subprocess as sp,os,hashlib
from scipy.signal import butter,sosfilt
base=Path(__file__).resolve().parent
os.chdir(base)
sr=48000
def sec(s):return round(s*sr)
def read(file,channels=2):
    data=sp.check_output(['ffmpeg','-v','error','-i',file,'-vn','-ar',str(sr),'-ac',str(channels),'-f','f32le','-'])
    return np.frombuffer(data,'<f4').reshape(-1,channels).astype(float)
def filt(x,hz,mode):return sosfilt(butter(2,hz,btype=mode,fs=sr,output='sos'),x,axis=0)
def add(dest,src,t,db=0,att=.006,rel=.015):
    x=src.copy()*10**(db/20)
    a,b=sec(att),sec(rel)
    if a:x[:a]*=np.linspace(0,1,a)[:,None]
    if b:x[-b:]*=np.linspace(1,0,b)[:,None]
    n=min(len(x),len(dest)-sec(t))
    dest[sec(t):sec(t)+n]+=x[:n]
def level(x):
    p=(x[:len(x)//960*960].reshape(-1,960)**2).mean(1)
    return 10*np.log10(p[p>p.max()*.01].mean())
def line(file,start,a,b,target):
    x=read(file,1)[sec(a):sec(b)]
    gain=target-level(x)+3.34
    y=filt(x,77,'high')
    add(vox,y,start,gain,.004,.012)
    for delta,db in [(.023,-28),(.045,-33),(.067,-36)]:add(vox,filt(y,4500,'low'),start+delta,gain+db,.012,.025)
    print(file,start,start+len(y)/sr,gain)
def part(x,a,b):return x[sec(a):sec(b)]
amb=np.zeros((sr*6,2));vox=np.zeros_like(amb)
flow=read('E03-B02.01-Flow.mp4')
# Keep the real projector wind-down and cam click. Fill speech windows with nearby clean room tone.
add(amb,part(flow,0,2.568),0,-3, .018,.024)
add(amb,part(flow,2.917,3.685),2.52,1.5,.048,.18)
add(amb,part(flow,3.075,3.68),3.11,-2,.18,.145)
add(amb,part(flow,4.02,4.75),3.57,0,.145,.10)
add(amb,part(flow,4.21,4.735),4.20,0,.10,.13)
for t in (4.595,4.98,5.365,5.75):
    add(amb,part(flow,4.21,4.725),t,-.8,.13,.13)
amb[sec(2.39):sec(2.56),1]*=1.38
amb[-960:]*=np.linspace(1,0,960)[:,None]
line('../B02.01.R1-T01/Ana.wav',.32,0,.40,-18.8)
line('../B02.01.R2-T02/Leo.wav',2.65,0,.55,-19.1)
line('../B02.01.R2-T02/Leo.wav',3.53,1.55,2.97,-18.7)
for name,x in [('ambiente',amb),('dialogo',vox),('mezcla',amb+vox)]:
    sf.write(name+'.wav',x,sr,subtype='FLOAT')
source='E03-B02.01-Flow.mp4'
out='E03-B02.01-Google-TTS-MX.mp4'
def ff(*args): sp.run(['ffmpeg','-v','error','-xerror','-y',*args],check=True)
ff('-i',source,'-i','mezcla.wav','-map','0:v:0','-map','1:a','-c:v','copy','-af','alimiter=limit=0.81:level=false:attack=5:release=95:latency=1','-ar','48000','-c:a','aac','-b:a','256k','-metadata:s:a:0','language=spa','-movflags','+faststart','-t','6',out)
def vh(f):return hashlib.sha256(sp.check_output(['ffmpeg','-v','error','-i',f,'-map','0:v:0','-c:v','copy','-f','h264','-'])).hexdigest()
assert vh(source)==vh(out)
print('H264',vh(out))
ff('-i',out,'-vf',r'select=eq(n\,143)','-frames:v','1','fin-0863.png')
from revisar import revisar
revisar(out)
ff('-ss','25','-i','../../../entrega/E03-La-funcion-que-me-perdi-MX.mp4','-i',out,'-filter_complex','[0:a]atrim=end_sample=240000,asetpts=PTS-STARTPTS[a0];[a0][1:a]concat=n=2:v=0:a=1[a]','-map','[a]','-ar','24000','-ac','1','empalme.wav')
