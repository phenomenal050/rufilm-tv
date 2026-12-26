import zipfile,io,json,hashlib,unicodedata,re,pathlib,collections
from PIL import Image,ImageOps
P=pathlib.Path('stage'); old=json.loads((P/'base-catalog.json').read_text()); 
def norm(s): return ' '.join(''.join(c if c.isalpha() or c.isdecimal() else ' ' for c in unicodedata.normalize('NFKC',s).lower().replace('ё','е')).split())
old_map={norm(k):x for x in old['entries'] for k in [x['title'],*x['aliases']]}
aliases={
'60 минут':['60 ṃинẏƫ','60 минут'],
'Синяя птица':['Синяя_nтицa'], 'Привет, Андрей!':['Привет Ąñдpей','Привет-Андрей','Привет Андрей'],
'Вечер с Владимиром Соловьевым':['Вечер с Соловьёвым','Вечер с Соловьевым'],
'Воскресный вечер с Владимиром Соловьёвым':['Воскресный вечер с Соловьёвым'],
'Москва. Кремль. Путин':['Москва. Кремль. Пýтин'],
'Песни от всей души':['Песни_от всей души'],
'10 самых':['10 самых. Время перемен'],
'Мужское  Женское':['Мужское / Женское','Мужское Женское'],
'Ч.Т.Д':['Ч.T.Д.','ЧТД'],
'Девяностые. 90-е':['Девяностые 90-е','90-е'],
'Человек и закон':['Человек и закон'],
'Закон и порядок':['Закон и порядок'],
'Чрезвычайное происшествие':['ЧП','ЧП Чрезвычайное происшествие'],
}
z=zipfile.ZipFile('upload/RuFilmTV-Artwork(1).zip'); groups=collections.defaultdict(dict)
for n in z.namelist():
 if n.endswith('/'): continue
 _,title,fn=n.split('/')
 role=fn.rsplit('.',1)[0]
 if title=='По секрету всему свету' and fn=='landscape.jpg':role='backdrop'
 assert role not in groups[title], n
 groups[title][role]=n
ent=[]; seen=set(); keys={}; sizes=collections.Counter()
with zipfile.ZipFile(P/'gallery81-pack.zip','w',compression=zipfile.ZIP_STORED) as out:
 for title,roles in sorted(groups.items()):
  assert set(roles)=={'poster','landscape','backdrop'}
  o=old_map.get(norm(title)); title0=o['title'] if o else title
  id=o['id'] if o else 'tv-'+hashlib.sha256(norm(title).encode()).hexdigest()[:18]
  assert id not in seen;seen.add(id)
  al=list(dict.fromkeys([*(o['aliases'] if o else []),title,*aliases.get(title,[]),*aliases.get(title0,[])]))
  al=[a for a in al if a!=title0]
  row={'id':id,'title':title0,'aliases':al,'channel':o['channel'] if o else None,'artwork':{}}
  for a in [title0,*al]:
   k=norm(a); assert keys.get(k,id)==id,(a,keys.get(k),id);keys[k]=id
  for role,n in roles.items():
   with Image.open(io.BytesIO(z.read(n))) as raw:
    im=ImageOps.exif_transpose(raw).convert('RGB'); original=im.size
    im.thumbnail({'poster':(1080,1620),'landscape':(1920,1080),'backdrop':(2560,1440)}[role],Image.Resampling.LANCZOS)
    b=io.BytesIO(); im.save(b,'WEBP',quality=83 if role=='backdrop' else 82,method=4); data=b.getvalue()
    relative=f'images/{id}/{role}.webp';out.writestr(relative,data)
    sizes[role]+=len(data)
    row['artwork'][role]={'asset':relative,'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data),'observed_dimensions':{'width':im.width,'height':im.height},'original_dimensions':{'width':original[0],'height':original[1]},'permission':'user_supplied_unverified'}
  ent.append(row)
 assert len(ent)==158
 assert set(x['id'] for x in old['entries'])<=seen, set(x['id'] for x in old['entries'])-seen
 catalog={'schema_version':2,'description':'Private user-supplied artwork; no public distribution.','entries':ent}
 out.writestr('catalog.json',json.dumps(catalog,ensure_ascii=False,separators=(',',':')))
 out.writestr('index.json',json.dumps(keys,ensure_ascii=False,separators=(',',':')))
print('images:',len(ent)*3,'keys:',len(keys),'counts:',sizes,'size:',(P/'gallery81-pack.zip').stat().st_size)
