from rodar import *
key=o._key()
for lang in ['es-MX','es-419']:
 doc=o._request(key,'/voices?language_code='+lang+'&page_size=100')
 items=doc.get('voices',[])
 save(B/'voces'/(lang+'.json'),items)
 print(lang,len(items),list(doc))
 for x in items[:28]:print(x.get('display_name'),x.get('gender'),x.get('pitch'),x.get('description','')[:180])
 if items:break
