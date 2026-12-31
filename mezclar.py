from pathlib import Path
import subprocess,json,numpy as np,soundfile as sf,os,sys
from scipy.signal import butter,sosfilt
B=Path(__file__).resolve().parent
os.chdir(B)
from medir import leer
sr=48000
def sec(t):return round(sr*t)
def db(v):return 10**(v/20.)
def load(n):
 return np.frombuffer(subprocess.check_output(['ffmpeg','-loglevel','error','-i','originales/'+n+'.mp4','-vn','-ac','2','-ar','48000','-f','f32le','-']),'<f4').reshape(-1,2)
def part(x,a,b):return x[sec(a):sec(b)].copy()
def add(dest,x,t,level=0,fadein=.01,fadeout=.01):
 x=x.copy().astype(float)*db(level)
 i,j=min(sec(fadein),len(x)),min(sec(fadeout),len(x))
 if i:x[:i]*=np.linspace(0,1,i)[:,None]
 if j:x[-j:]*=np.linspace(1,0,j)[:,None]
 start=sec(t);n=min(len(x),len(dest)-start)
 dest[start:start+n]+=x[:n]
def rb(x,speed):
 if speed==1:return x
 return np.frombuffer(subprocess.check_output(['ffmpeg','-loglevel','error','-f','f32le','-ar',str(sr),'-ac','1','-i','-','-af',f'rubberband=tempo={speed}:pitch=1:transients=mixed:detector=soft:window=short','-f','f32le','-'],input=x.astype('<f4').tobytes()),'<f4')
def band(x,f,mode):return sosfilt(butter(2,f,btype=mode,fs=sr,output='sos'),x,axis=0)
def level(x):
 a=x[:len(x)//960*960].reshape(-1,960)
 return 10*np.log10(np.mean((a**2).mean(1)[(a**2).mean(1)>np.max((a**2).mean(1))*.01]))
amb=np.zeros((sr*30,2))
vox=amb.copy()
C,R,D=map(load,'CBD')
# Projector-only section, overlapping tails across cuts
room=part(C,8.25,11.16)
for t in np.arange(0,26,2.76):
 add(amb,room,t,-3.5,.15,.15)
add(amb,part(C,.06,1.06),2.2,-4,.12,.18)
add(amb,part(R,0,2.65),0,-8,.05,.42)
add(amb,part(R,2.4,7),10.9,-14,.52,.52)
add(amb,part(D,0,5),25,-7,.12,.35)
# short foreground movement and low pressure impacts
rng=np.random.default_rng(42)
for onset,dur,freq,amp in [(2.23,.64,68,-22),(13.10,1.13,82,-15),(26.42,.68,73,-22),(28.97,.73,59,-19)]:
 t=np.arange(sec(dur))/sr
 w=np.sin(2*np.pi*(freq*.51*t+freq*.49*.11*(1-np.exp(-t/.11))))*np.exp(-4*t/dur)
 add(amb,np.column_stack((w,w)),onset,amp,.014,.08)
for t in [11.7,24.83]:
 noise=band(band(rng.normal(size=(sec(.69),2)),480,'low'),85,'high')
 pan=np.linspace(.15,1,len(noise))
 add(amb,noise*np.stack((pan,pan[::-1]),axis=1),t,-8,.32,.37)
# Clear projection booth to hear the last consonant
amb*=np.interp(np.arange(len(amb))/sr,[0,2,2.28,10.9,12.94,13.16,15.55,24.8,25.48,29.65,30],[1,1,.84,.84,.62,1.18,.85,.85,.73,.74,.35])[:,None]
cast={'L':'concierge-8','A':'assistant-6'}
timings=[]
def line(k,chunks,target):
 path='voces/MX-'+k+'_'+cast[k[0]]+'.wav'
 src=leer(path)
 pieces=[(t,rb(part(src,a,b),speed)) for a,b,t,speed in chunks]
 gain=target-level(np.concatenate([x for t,x in pieces]))
 for t,x in pieces:
  sig=band(x,77,'high')
  stereo=np.stack((sig,sig),axis=1)
  add(vox,stereo,t,gain,.004,.012)
  for delta,vol in [(.023,-28),(.045,-33),(.067,-36)]:
   add(vox,band(stereo,4500,'low'),t+delta,gain+vol,.012,.025)
  timings.append([k,path,round(t,3),round(t+len(x)/sr,3),round(gain,2)])
line('L1',[(0,.45,3.35,1),(1.70,2.59,4.16,1)],-19)
line('A1',[(0,.36,5.70,1)],-20)
line('L2',[(.21,2.53,7.48,.914)],-18.6)
line('L3',[(0,1.99,11.09,1.015)],-19)
line('A2',[(0,1.34,16.21,1.13),(1.665,2.86,17.37,1.115)],-19.3)
line('L4',[(.68,1.94,19.055,1.18)],-18.6)
line('A3',[(0,2.19,21.98,1.025)],-19.1)
line('A4',[(0,4.27,25.38,1)],-18.8)
Path('revision/dialogo.json').write_text(json.dumps(timings,indent=2))
for name,x in [('ambiente',amb),('dialogo',vox),('mezcla',amb+vox)]:
 sf.write('revision/'+name+'.wav',x,sr,subtype='FLOAT')
 print(name,np.max(np.abs(x)))
def run(args):return subprocess.run(['ffmpeg','-y','-hide_banner']+args,capture_output=True,check=True).stderr.decode(errors='replace')
def meter(f):
 v=run(['-i',f,'-af','loudnorm=I=-16:TP=-1.5:LRA=9:print_format=json','-f','null','-'])
 return json.loads(v[v.rfind('{'):v.rfind('}')+1])
info=meter('revision/mezcla.wav')
print(info)
g=-16-float(info['input_i'])
out='entrega/E03-La-funcion-que-me-perdi-MX.mp4'
run(['-i','revision/imagen.mp4','-i','revision/mezcla.wav','-map','0:v','-map','1:a','-c:v','copy','-af',f'volume={g}dB,alimiter=limit=0.81:level=false:attack=5:release=95:latency=1','-ar','48000','-c:a','aac','-b:a','256k','-metadata:s:a:0','language=spa','-movflags','+faststart','-t','30',out])
final=meter(out)
print(final)
Path('revision/niveles.json').write_text(json.dumps(final,indent=2))
