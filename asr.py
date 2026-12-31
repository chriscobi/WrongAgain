from pathlib import Path
import json,sys,os
os.environ['HF_HUB_OFFLINE']='1'
from faster_whisper import WhisperModel
b=Path(__file__).resolve().parent
m=WhisperModel('medium',device='cpu',compute_type='int8',cpu_threads=6,local_files_only=True)
for name in sys.argv[1:]:
 for path in b.glob(name):
  results=[]
  for seg in m.transcribe(str(path),language='es',beam_size=3,word_timestamps=True,condition_on_previous_text=False)[0]:
   for w in seg.words:results.append([round(w.start,2),round(w.end,2),w.word])
  print(path.stem,results,flush=True)
  (b/'revision'/(path.stem+'-asr.json')).write_text(json.dumps(results,ensure_ascii=False),encoding='utf8')
