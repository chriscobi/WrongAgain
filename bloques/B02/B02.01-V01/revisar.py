"""Control local de B02.01, sin conexión. Crea hojas de revisión y un informe por archivo."""
import subprocess as sp,sys,json,hashlib,re
from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np
folder=Path(__file__).resolve().parent
def run(*args):
    return sp.check_output([str(a) for a in args])
def revisar(path):
    path=Path(path).resolve()
    tag=folder/path.stem
    inf=json.loads(run('ffprobe','-v','error','-count_frames','-show_entries','stream=codec_name,width,height,r_frame_rate,start_time,duration,nb_read_frames,channels,sample_rate','-of','json',path))
    inf.update(bytes=path.stat().st_size,sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    sp.run(['ffmpeg','-v','error','-xerror','-i',path,'-f','null','-'],check=True)
    inf['decoded']=True
    data=run('ffmpeg','-v','error','-sseof','-6','-i',path,'-vf','scale=320:180','-pix_fmt','rgb24','-f','rawvideo','-')
    frames=np.frombuffer(data,'uint8').reshape(-1,180,320,3)
    contact=Image.new('RGB',(1280,1080))
    for i,n in enumerate(np.linspace(0,len(frames)-1,24).round().astype(int)):
        f=Image.fromarray(frames[n])
        ImageDraw.Draw(f).text((3,1),str(n),fill='white',stroke_width=1,stroke_fill='black')
        contact.paste(f,((i%4)*320,(i//4)*180))
    contact.save(str(tag)+'-revision.jpg',quality=94)
    if any('channels' in s for s in inf['streams']):
        meter=sp.run(['ffmpeg','-hide_banner','-i',path,'-vn','-af','loudnorm=I=-16:TP=-1.5:LRA=9:print_format=json','-f','null','-'],capture_output=True,check=True).stderr.decode(errors='replace')
        inf['levels']=json.loads(meter[meter.rfind('{'):meter.rfind('}')+1])
    Path(str(tag)+'-qa.json').write_text(json.dumps(inf,indent=2),encoding='utf8')
    print(inf)
if __name__=='__main__':
    for name in sys.argv[1:]: revisar(name)
