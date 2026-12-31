import numpy as np, soundfile as sf,glob,subprocess
from pathlib import Path
def leer(p):
 return np.frombuffer(subprocess.check_output(['ffmpeg','-loglevel','error','-i',p,'-vn','-ac','1','-ar','48000','-f','f32le','-']),dtype='f4')
def medir(p):
 a=leer(p)
 print(p,len(a)/48000,20*np.log10(abs(a).max()).round(2))
 r=20*np.log10(np.mean(a[:len(a)//960*960].reshape(-1,960)**2,1)**.5+1e-7)
 for i in range(0,len(r),100):
  print('%04.1f'%(i*.02),''.join(' .~+-oX#@'[max(0,min(8,int((z+50)/5)))] for z in r[i:i+100]))
if __name__=='__main__':
 for n in ['originales/'+x+'.mp4' for x in 'BCD']+sorted(glob.glob('voces/MX*.wav')):medir(n)
