"""Non-blocking integration probe. Uses only a fixed public show title."""
import json, re, time, urllib.request, urllib.parse

def get(url,limit=1048576):
    req=urllib.request.Request(url,headers={"User-Agent":"RuFilmTV-Gallery/4.3 Android TV"})
    with urllib.request.urlopen(req,timeout=7) as response:
        assert response.geturl()==url
        return response.read(limit)

name='Маска'
result=json.loads(get('https://api.tvmaze.com/search/shows?q='+urllib.parse.quote(name)))
shows=[item['show'] for item in result if item['show']['name'].casefold()==name.casefold()]
print('TVmaze exact matches:',len(shows),flush=True)
show=next(item for item in shows if item['id']==46383)
url=show['image']['original']
assert re.fullmatch(r'https://static\.tvmaze\.com/uploads/images/[a-z_]+/[0-9]+/[0-9]+\.(jpg|jpeg|png|webp)',url)
assert get(url,16).startswith((bytes.fromhex('ffd8'),bytes.fromhex('89504e47'),b'RIFF'))
print('TVmaze poster OK for',name,flush=True)
time.sleep(.6)
images=json.loads(get('https://api.tvmaze.com/shows/46383/images'))
print('TVmaze backgrounds:',sum(1 for img in images if img.get('type')=='background'))

# Check the documented fallback contract without credentials or sending any catalogue data.
def verify_contract():
    spec=json.loads(get('https://api.poiskkino.dev/documentation-json',4194304))
    routes=spec['paths']
    path=routes['/v1.5/movie/search']['get']
    assert {'query','limit','page'}<={p['name'] for p in path['parameters']}
    schemas=spec['components']['schemas']
    def schema(node):
        return schemas[node['$ref'].split('/')[-1]] if '$ref' in node else node
    response=schema(path['responses']['200']['content']['application/json']['schema'])
    movie=schema(response['properties']['docs']['items'])
    poster=movie['properties']['poster']
    image=schema(poster['allOf'][0] if 'allOf' in poster else poster)
    assert 'url' in image['properties']
    print('PoiskKino public schema OK: search, docs, poster.url',flush=True)
try:
    verify_contract()
except Exception as err:
    print("PoiskKino schema probe unavailable:",type(err).__name__,str(err)[:100],flush=True)

# A deliberately small, fixed selection of well-known Russian series and TV shows.
for title,expected in [('Пусть говорят',25595),('Голос',5109),('Битва экстрасенсов',5000),('Кухня',3353),('Интерны',3391)]:
    time.sleep(.65)
    try:
        hits=json.loads(get('https://api.tvmaze.com/search/shows?q='+urllib.parse.quote(title)))
        records=[r['show'] for r in hits if r['show']['name'].casefold()==title.casefold()]
        exact=next(t for t in records if t['id']==expected)
        link=exact['image']['original']
        assert re.fullmatch(r'https://static\.tvmaze\.com/uploads/images/[a-z_]+/[0-9]+/[0-9]+\.(jpg|jpeg|png|webp)',link)
        assert get(link,16).startswith((bytes.fromhex('ffd8'),bytes.fromhex('89504e47'),b'RIFF'))
        print('TVmaze sample',title,'image OK, exact options',len(records),flush=True)
    except Exception as err:
        print('TVmaze sample',title,'unconfirmed:',type(err).__name__,flush=True)
