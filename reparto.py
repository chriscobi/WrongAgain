from hablar import *
import hablar
def grabar(name,code):
 who=reparto[name]
 male=code.startswith('L')
 assert who['gender']==('male' if male else 'female')
 target=V/('MX-'+code+'_'+name)
 phrase=textos[code][0]
 if code=='A4':phrase='¿Ves esas dos rendijas? Vamos a mandar un solo fotón.'
 direction={'L1':'Suddenly recognizes his own face. Say her name, a short pause, then ask incredulously with a rising finish. 1.6 seconds.',
 'L2':'Protest in disbelief with a quick connected flow of words. Stress bajé. 2.5 seconds.',
 'L3':'A painful fact he still cannot process. 1.5 seconds.',
 'L4':'A very short wry retort with a rueful half smile. One second.',
 'A1':'Simple direct gentle confirmation. A tiny hint of a smile, 0.4 seconds.',
 'A2':'Invite him to imagine a possibility. One fluid question in a single breath. Two seconds.',
 'A3':'Challenge him gently with a hint of a smile. Stress no. One flowing question in 2.4 seconds.',
 'A4':'Confidently invite him to look closer. Tiny beat between sentences. About 3.7 seconds.'}
 style='Natural native Mexican Spanish, Mexico City. Realistic live action film acting. Speak at NORMAL conversational volume with a fully voiced, clear, resonant speaking tone. Address a friend across a table. No whispering, no announcing, no vocal fry. '+('Man, age 33. Warm mid-low male register, curious, thoughtful, restrained, a little textured. ' if male else 'Mature woman speaking with calm conviction. Warm clear middle register, composed, gentle and matter of fact. ')+direction[code]
 payload={'model':'gemini-3.8-flash-tts','input':[{'type':'user_input','content':[{'type':'text','text':phrase,'annotations':[{'type':'speech_metadata','style':style}]}]}],'response_format':{'type':'audio'},'generation_config':{'speech_config':[{'voice':who['id']}]}}
 with target.with_suffix('.lock').open('x',encoding='utf8') as f:json.dump(payload,f,ensure_ascii=False,indent=2)
 r=o._request(key,'/interactions',payload)
 z=r['usage']
 info={k:r.get(k) for k in ['id','model','created','status','usage']}
 info['usd']=(z['total_input_tokens']*.5+z['total_output_tokens']*9+z.get('total_thought_tokens',0)*9)/1e6
 save(target.with_suffix('.json'),info)
 data=base64.b64decode([x['data'] for step in r['steps'] if step['type']=='model_output' for x in step['content'] if x['type']=='audio'][-1])
 assert data[:4]==b'RIFF'
 target.with_suffix('.wav').write_bytes(data)
 print(target.name,len(data),info['usd'],flush=True)
if __name__=='__main__':
 key=o._key()
 for arg in sys.argv[1:]:
  name,codes=arg.split(':')
  for code in codes.split(','):grabar(name,code)
