"""Apply Gallery.82 personal artwork after the existing Gallery.79 pipeline."""
from pathlib import Path
import hashlib,json,re,shutil,sys,unicodedata

p=Path(sys.argv[1])
s=p.read_text(encoding="utf-8")
def once(a,b):
    global s
    if s.count(a)!=1: raise ValueError(f"Artwork anchor {s.count(a)}: {a[:140]}")
    s=s.replace(a,b,1)

once("        final String name,normalized,year,kind,channel;",
     "        final String name,normalized,year,kind,channel,rawTitle;")
once('            kind=url.contains("/tv-show/")?', '            rawTitle=title;\n            kind=url.contains("/tv-show/")?')
once("        clearScene();\n        galleryClearHero();",
     "        clearScene();\n        scanPersonalArtworkPage(items);\n        galleryClearHero();")
once("    private CoverResult resolveCover(MazeQuery q,boolean tall,int scene){",
     Path(__file__).with_name("gallery82_artwork.java.inc").read_text(encoding="utf-8")+"\n"
     "    private CoverResult resolveCover(MazeQuery q,boolean tall,int scene){\n"
     "        Bitmap local=personalArtwork(q,tall?\"poster\":\"landscape\",scene);\n"
     "        if(local!=null)return new CoverResult(local,COVER_PACK);")
once("COVER_PACK,COVER_MAZE,COVER_TMDB,COVER_BD,COVER_KU,COVER_PK",
     "COVER_PACK,COVER_TMDB,COVER_MAZE,COVER_BD,COVER_KU,COVER_PK")
once("        setCinemaBackdrop(image,false,false);", 
     "        Bitmap personal=personalBackdrop(previewPath);\n"
     "        setCinemaBackdrop(personal!=null?personal:image,false,false);")
once("        setCinemaBackdrop(image,true,false);",
     "        Bitmap personal=galleryDetailPoster==null?null:personalBackdrop(String.valueOf(galleryDetailPoster.getTag()));\n"
     "        setCinemaBackdrop(personal!=null?personal:image,true,false);")
once("                if(vertical||journal)requestPreviewWide(title,url,meta);",
     "                requestPersonalBackdrop(title,url,meta,null);\n"
     "                if(vertical||journal)requestPreviewWide(title,url,meta);")
once("private void previewClassic(ImageView image,String url){",
     "private void previewClassic(ImageView image,String url,String title,String meta){")
once("            chosenPoster=image;previewPath=coverPath(url);wideWanted=previewPath;\n            showBackdrop(image);",
     "            chosenPoster=image;previewPath=coverPath(url);wideWanted=previewPath;\n"
     "            showBackdrop(image);\n            requestPersonalBackdrop(title,url,meta,null);")
once("if(focused)previewClassic(poster,target);","if(focused)previewClassic(poster,target,title,meta);")
once("        detailWide=sceneWide(detailPath);",
     "        detailWide=sceneWide(detailPath);\n"
     "        requestPersonalBackdrop(title,detailPath,meta,scroll);")
once("if(!detailPath.equals(previewPath))setCinemaBackdrop(detailWide,true,false);",
     "if(!detailPath.equals(previewPath)){\n"
     "            Bitmap personal=personalBackdrop(detailPath);\n"
     "            setCinemaBackdrop(personal!=null?personal:detailWide,true,false);\n        }")
once("verticalTargets.clear();sceneCovers.clear();sceneWides.clear();",
     "verticalTargets.clear();sceneCovers.clear();sceneWides.clear();personalBackdrops.clear();")
once("        packPool.shutdownNow();","        packPool.shutdownNow();\n        personalArtPool.shutdownNow();\n        personalReportPool.shutdownNow();")
once("Восемь передач уже в приложении. Каталог обновляется при запуске раз в 6 часов.",
     "158 передач с тремя локальными изображениями уже в приложении. Дополнительный каталог обновляется раз в 6 часов.")
s=s.replace("Сначала проверяем RuFilm Posters для ТВ и TVmaze для передач и сериалов. Затем TMDB, KinoBD, Кинопоиск Unofficial и ПоискКино.",
    "Сначала локальные изображения RuFilm Posters, затем TMDB, TVmaze, KinoBD, Кинопоиск Unofficial и ПоискКино.")
once('.setNeutralButton("Обновить сейчас",(d,w)->{', '.setNeutralButton("Коллекция",(d,w)->{')
once('if(packEnabled())updatePack(true);\n                else Toast.makeText(this,"Сначала включите коллекцию",Toast.LENGTH_SHORT).show();',
     'galleryDialog().setTitle("Коллекция изображений").setItems(new String[]{"Импорт ZIP","Обновить внешний каталог","Счётчик постеров / сохранить отчёт"},(dialog,choice)->{if(choice==0)startActivity(new android.content.Intent(this,GalleryArtworkImportActivity.class));else if(choice==2)showPersonalArtworkReport();else if(packEnabled())updatePack(true);else Toast.makeText(this,"Сначала включите коллекцию",Toast.LENGTH_SHORT).show();}).setNegativeButton("Закрыть",null).show();')
s,n=re.subn(r"(super\.onCreate\([^)]*\);)",r'\1\n        new Thread(()->{try{GalleryArtworkStore.ensure(getApplicationContext());}catch(Exception e){android.util.Log.w("RuFilmTV","Personal artwork storage unavailable",e);}},"gallery-artwork-storage").start();',s,count=1)
assert n==1,"Missing MainActivity onCreate"
p.write_text(s,encoding="utf-8")

if len(sys.argv)>2:
    source=Path(sys.argv[2])
    assets=Path(sys.argv[3])/"personal-artwork"
    index={}
    catalog=json.loads((source/"catalog.json").read_text())
    assert catalog["schema_version"]==2 and len(catalog["entries"])==158
    def normalize(x):
        x=unicodedata.normalize("NFKC",x).lower().replace("ё","е")
        return " ".join("".join(c if c.isalpha() or c.isdecimal() else " " for c in x).split())
    counts=0
    for row in catalog["entries"]:
        id=row["id"]
        assert re.fullmatch("[a-z0-9-]{1,80}",id)
        for alias in [row["title"],*row["aliases"]]:
            key=normalize(alias)
            assert key and index.get(key,id)==id,(key,id)
            index[key]=id
        for role in ("poster","landscape","backdrop"):
            info=row["artwork"][role]
            relative=f"images/{id}/{role}.webp"
            assert info["asset"]==relative
            src=source/relative
            assert hashlib.sha256(src.read_bytes()).hexdigest()==info["sha256"],relative
            dest=assets/relative
            dest.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(src,dest)
            counts+=1
    assert counts==474
    (assets/"index.json").write_text(json.dumps(index,ensure_ascii=False),encoding="utf-8")
    assert json.loads((source/"index.json").read_text())==index
    print(f"Gallery.82 Artwork verified: {counts} images, {len(index)} title keys")
