from rodar import *
V=B/'voces'
reparto={x['id'][7:]:x for x in json.loads((V/'es-419.json').read_text()) if x['accent']=='Mexico Spanish'}
textos={
'L1':('Ana, ¿ese soy yo?', 'Startled, breathless and quiet. Pause briefly after her name. About 1.6 seconds.'),
'A1':('Sí.', 'A simple gentle confirmation, very soft.'),
'L2':('Pero si yo me bajé de esa nave antes del despegue.', 'Quiet urgent protest of disbelief in a single breath. Speak fairly quickly, about three seconds.'),
'L3':('Esa nave explotó.', 'An almost whispered memory, shaken and sad.'),
'A2':('¿Y si en otro mundo te quedaste a bordo?', 'Ask him to imagine a possibility, gently and very seriously. About 3 seconds.'),
'L4':('Pues ahí me morí.', 'A grim realization. Low, dry humor, very subdued.'),
'A3':('¿Y si en ese mundo la nave no explotó?', 'A hint of a smile, a very gentle challenge. Stress the word no lightly.'),
'A4':('Mira esas dos rendijas. Vamos a mandar un solo fotón.', 'An invitation to look closer, deliberate and intimate, in a little under 4 seconds.')}
def hablar(code,name):
 who=reparto[name]
 male=code.startswith('L')
 assert who['gender']==('male' if male else 'female')
 voice=who['id']
 target=V/(code+'_'+name)
 phrase,mood=textos[code]
 style='Live-action intimate film dialogue in natural contemporary central Mexican Spanish, speaking quietly to one friend a foot away in an empty movie theater. Close dry voice, conversational, no narration. '+('Mexican man, age 33. Warm mid-low register, very slight grain, thoughtful, vulnerable. ' if male else 'Mature adult woman. Warm, calm, clear medium-low female register. Effortlessly precise, tender, almost hushed. ')+mood
 payload={'model':'gemini-3.8-flash-tts','input':[{'type':'user_input','content':[{'type':'text','text':phrase,'annotations':[{'type':'speech_metadata','style':style}]}]}],'response_format':{'type':'audio'},'generation_config':{'speech_config':[{'voice':voice}]}}
 with target.with_suffix('.lock').open('x',encoding='utf8') as f:json.dump(payload,f,ensure_ascii=False,indent=2)
 r=o._request(key,'/interactions',payload)
 z=r['usage']
 info={k:r.get(k) for k in ['id','model','created','status','usage']}
 info['usd']=(z['total_input_tokens']*.5+z['total_output_tokens']*9+z.get('total_thought_tokens',0)*9)/1e6
 save(target.with_suffix('.json'),info)
 audio=[x for step in r['steps'] if step['type']=='model_output' for x in step['content'] if x['type']=='audio'][-1]
 data=base64.b64decode(audio['data'])
 assert data[:4]==b'RIFF'
 target.with_suffix('.wav').write_bytes(data)
 print(target.name,len(data),info['usd'],flush=True)
if __name__=='__main__':
 key=o._key()
 for arg in sys.argv[1:]:
  name,codes=arg.split(':')
  for code in codes.split(','):hablar(code,name)
