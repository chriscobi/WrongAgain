from pathlib import Path
import subprocess,os,json
B=Path(__file__).resolve().parent
os.chdir(B)
cuts=[('B',0,54,'1104:622:88:48'),('A',0,73,''),('A',73,115,'704:396:576:66'),('A',115,191,'704:396:0:48'),('A',191,216,''),('B',66,168,'1104:622:88:48'),('C',252,480,''),('D',0,120,'1024:576:128:68')]
assert sum(e-s for _,s,e,_ in cuts)==720
plan={'fps':24,'cuadros':720,'planos':[]}
args=['ffmpeg','-y','-loglevel','error']
graph=[]
for i,(src,s,e,crop) in enumerate(cuts):
 p='originales/'+src+'.mp4'
 plan['planos'].append(dict(id='E03-P%02d'%(i+1),archivo=p,desde=s,hasta=e))
 args+=['-i',p]
 fx=('crop='+crop+',scale=1280:720:flags=lanczos,') if crop else ''
 graph.append(f'[{i}:v]trim=start_frame={s}:end_frame={e},setpts=PTS-STARTPTS,{fx}setsar=1,format=yuv420p[v{i}]')
graph.append(''.join(f'[v{i}]' for i in range(len(cuts)))+f'concat=n={len(cuts)}:v=1:a=0[out]')
Path('montaje.json').write_text(json.dumps(plan,indent=2))
args+=['-filter_complex',';'.join(graph),'-map','[out]','-c:v','libx264','-preset','fast','-crf','15','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-an','revision/imagen.mp4']
subprocess.run(args,check=True)
