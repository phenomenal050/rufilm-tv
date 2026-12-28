from pathlib import Path
import sys
p=Path(sys.argv[1])
s=p.read_text(encoding='utf-8')
def once(a,b):
    global s
    assert s.count(a)==1,('Gallery112 anchor',a[:150],s.count(a))
    s=s.replace(a,b,1)
once('int[] galleryOnlineOrder={COVER_KU,COVER_TMDB,COVER_MAZE,COVER_PK};','int[] galleryOnlineOrder={COVER_TMDB,COVER_KU,COVER_MAZE,COVER_PK};')
once('RuFilm Posters, Кинопоиск Unofficial, TMDB, TVmaze, ПоискКино.','RuFilm Posters, TMDB, Кинопоиск Unofficial, TVmaze, ПоискКино.')
once('''    private CoverResult resolveCoverOnce111(MazeQuery q,boolean tall,int scene){''','''    // Only a previously resolved KU image needs a one-time priority review.
    // Keep its working URL if TMDB has no suitable image. No cache reset.
    private CoverResult galleryPreferTmdb112(String key,MazeQuery q,boolean tall,int scene,CoverResult previous,boolean restored){
        if(previous==null||previous.bitmap==null||previous.source!=COVER_KU||!tmdbEnabled()||!mazeCurrent(scene))return previous;
        if(!restored)try{
            byte[] raw=mazeRead(mazeFile(key),8192,Long.MAX_VALUE,scene);
            if(raw!=null&&new org.json.JSONObject(new String(raw,"UTF-8")).optBoolean("tmdbPriority112"))return previous;
        }catch(Exception ignored){}
        CoverResult preferred=galleryRemoteCover(q,tall,scene,COVER_TMDB);
        if(!mazeCurrent(scene)||Thread.currentThread().isInterrupted())return previous;
        boolean replaced=preferred.bitmap!=null;
        android.util.Log.i("RuFilmTV-DIAG","GALLERY_ART112_PRIORITY name="+q.name+" tall="+tall+" replaced="+replaced+" result="+preferred.source);
        return gallerySaveResolved(key,replaced?preferred:previous,scene);
    }
    private CoverResult resolveCoverOnce111(MazeQuery q,boolean tall,int scene){''')
once('''            if(restored!=null)return restored;
        }
        if(previous!=null)return !tall&&previous.bitmap==null?galleryPortraitWide110(q,scene,previous):previous;''','''            if(restored!=null)return galleryPreferTmdb112(resolvedKey,q,tall,scene,restored,true);
        }
        if(previous!=null)return !tall&&previous.bitmap==null?galleryPortraitWide110(q,scene,previous):
            galleryPreferTmdb112(resolvedKey,q,tall,scene,previous,false);''')
once('''row.put("source",result.source).put("link",result.link).put("checked104",true).put("checked105",true).put("checked107",true).put("checked108",true);''','''row.put("source",result.source).put("link",result.link).put("checked104",true).put("checked105",true).put("checked107",true).put("checked108",true).put("tmdbPriority112",true);''')
p.write_text(s,encoding='utf-8')
