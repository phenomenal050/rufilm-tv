"""Gallery165: exact-page manual film artwork, before automatic lookup and cache."""
from pathlib import Path
import sys,json,zipfile,hashlib,re
p=Path(sys.argv[1]);s=p.read_text(encoding="utf-8")
archive=Path("manual_posters165.zip")
assets=p.parents[4]/"assets"/"manual-films165"
# MainActivity.java is app/src/main/java/tv/rufilm/app/MainActivity.java.
# Use the explicit app source root rather than guessing package depth.
assets=Path("rufilm-tv-2.9/app/src/main/assets/manual-films165")
expected={
"begleczy-film-2026-smotret-onlajn",
"teplyj-dom-u-holodnogo-morya-film-2026-smotret-onlajn",
"zhil-byl-dom-spektakl-04-01-2026-smotret-onlajn",
"eto-moj-papa-film-2025-smotret-onlajn",
"nasha-russia-8-marta-07-03-2025-film-smotret-onlajn",
"oshibka-film-2024-smotret-onlajn",
"prazdnik-2024-film-smotret-onlajn",
"angel-mesti-2023-film-smotret-onlajn"}
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None,"Manual artwork archive damaged"
    manifest=json.loads(z.read("manifest.json"))
    assert set(manifest)=={"/films/"+x+".html" for x in expected},"Wrong manual film list"
    assert len(z.namelist())==17,"Expected 16 images and manifest"
    for path,entry in manifest.items():
        slug=path[len("/films/"):-len(".html")]
        assert set(entry["images"])=={"poster","landscape"}
        for role,record in entry["images"].items():
            name=slug+"/"+role+".webp"
            assert record["file"]==name
            data=z.read(name)
            assert hashlib.sha256(data).hexdigest()==record["sha256"],name
            assert data[:4]==b"RIFF" and data[8:12]==b"WEBP",name
            assert 0<len(data)<=8*1024*1024,name
            assert (record["width"]<record["height"])==(role=="poster"),name
            target=assets/name
            target.parent.mkdir(parents=True,exist_ok=True)
            target.write_bytes(data)
    (assets/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False),encoding="utf-8")
def once(a,b):
    global s
    assert s.count(a)==1,("Gallery165 anchor",a[:140],s.count(a))
    s=s.replace(a,b,1)
cases="\n".join('            case '+json.dumps("/films/"+slug+".html")+':return '+json.dumps(slug)+';' for slug in sorted(expected))
methods=r'''
    private static String manual165Id(String url){
        if(url==null||url.isEmpty())return null;
        try{
            Uri uri=Uri.parse(url);
            String host=uri.getHost();
            if(host!=null&&!host.equalsIgnoreCase("rufilmtv.tv")&&!host.equalsIgnoreCase("www.rufilmtv.tv"))return null;
            String path=uri.getPath();
            if(path==null)return null;
            switch(path){
CASES
                default:return null;
            }
        }catch(Exception invalid){return null;}
    }
    private Bitmap manual165Bitmap(String url,boolean tall){
        String id=manual165Id(url);
        if(id==null)return null;
        String asset="manual-films165/"+id+"/"+(tall?"poster":"landscape")+".webp";
        String key="manual165://"+asset;
        Bitmap cached=posterMemory.get(key);
        if(cached!=null&&!cached.isRecycled())return cached;
        try{
            BitmapFactory.Options opts=new BitmapFactory.Options();
            opts.inJustDecodeBounds=true;
            try(java.io.InputStream in=getAssets().open(asset)){BitmapFactory.decodeStream(in,null,opts);}
            opts.inSampleSize=1;
            int max=tall?1600:1920;
            while(Math.max(opts.outWidth,opts.outHeight)/opts.inSampleSize>max*2)opts.inSampleSize*=2;
            opts.inJustDecodeBounds=false;
            Bitmap bitmap;
            try(java.io.InputStream in=getAssets().open(asset)){bitmap=BitmapFactory.decodeStream(in,null,opts);}
            if(bitmap!=null){posterMemory.put(key,bitmap);
                android.util.Log.i("RuFilmTV-DIAG","GALLERY165_MANUAL_ART "+id+" tall="+tall);}
            return bitmap;
        }catch(Exception unavailable){return null;}
    }
'''.replace("CASES",cases)
once('    private static final class MazeQuery{',methods+'\n    private static final class MazeQuery{\n        final String manual165Url;')
once('        MazeQuery(String title,String url,String meta){','        MazeQuery(String title,String url,String meta){\n            manual165Url=url;')
once('    private CoverResult resolveCover(MazeQuery q,boolean tall,int scene){','''    private CoverResult resolveCover(MazeQuery q,boolean tall,int scene){
        if(mazeCurrent(scene)){
            Bitmap manual=manual165Bitmap(q.manual165Url,tall);
            if(manual!=null)return new CoverResult(manual,COVER_PACK);
        }''')
once('    private CoverResult galleryFastCover119(MazeQuery query,boolean tall,int scene){','''    private CoverResult galleryFastCover119(MazeQuery query,boolean tall,int scene){
        if(mazeCurrent(scene)){
            Bitmap manual=manual165Bitmap(query.manual165Url,tall);
            if(manual!=null)return new CoverResult(manual,COVER_PACK);
        }''')
once('    private String galleryResolvedKey(MazeQuery q,boolean tall){','''    private String galleryResolvedKey(MazeQuery q,boolean tall){
        String manual=manual165Id(q.manual165Url);
        if(manual!=null)return "manual165|"+manual+"|"+tall;''')
# Let the usual overlay/async delivery operate even when remote providers
# have been disabled. Only the exact eight pages receive the exemption.
a=s.index('    private void mazeCover(FrameLayout art,ImageView original,String title,String url,String meta,boolean tall){')
b=s.index('ImageView layer=',a)
part=s[a:b]
assert 'if(!coversEnabled()' in part,part
part=part.replace('if(!coversEnabled()','if((manual165Id(url)==null&&!coversEnabled())',1)
if 'if(!mazeShow(url)' in part:
    part=part.replace('if(!mazeShow(url)','if(manual165Id(url)==null&&!mazeShow(url)',1)
s=s[:a]+part+s[b:]
# Immediately select the manual landscape on the detail page, so an older
# in-memory thumbnail cannot win and no remote requests are necessary.
once('        detailWide=sceneWide(detailPath);','''        detailWide=manual165Bitmap(detailPath,false);
        if(detailWide==null)detailWide=sceneWide(detailPath);''')
p.write_text(s,encoding="utf-8")
print("Gallery165: 8 exact film paths / 16 verified local images")
