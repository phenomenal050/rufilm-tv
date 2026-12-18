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
