from pathlib import Path
import sys
p=Path(sys.argv[1]);s=p.read_text(encoding='utf-8')
def once(a,b):
    global s
    assert s.count(a)==1,('Gallery117 anchor',a[:150],s.count(a))
    s=s.replace(a,b,1)
once('RuFilm Posters, TMDB, Кинопоиск Unofficial, TVmaze, ПоискКино, Commons (где применимо), Kino API Lampac.', 'RuFilm Posters, Kino API Lampac, TMDB, Кинопоиск Unofficial, TVmaze, ПоискКино, Commons (где применимо).')
once('Сервис используется только для недостающих изображений.', 'Сервис проверяется первым среди онлайн-источников после RuFilm Posters.')
# Retry earlier Lampac misses once, without clearing any existing image bytes.
once('mazeFile("lampac116|"+q.strictArtCacheId())','mazeFile("lampac117|"+q.strictArtCacheId())')
once('mazeFile("lampac116role|"+q.strictArtCacheId()+"|"+tall)','mazeFile("lampac117role|"+q.strictArtCacheId()+"|"+tall)')
once('''        String resolvedKey=galleryResolvedKey(q,tall);
        CoverResult previous=galleryReadResolved(resolvedKey,q,tall,scene);''','''        String resolvedKey=galleryResolvedKey(q,tall);
        if(lampacEnabled()&&mazeCurrent(scene)){
            // Separate Lampac mapping preserves the earlier verified TMDB/KU/etc. mapping.
            String priorityKey="lampacPriority117|"+q.strictArtCacheId()+"|"+tall;
            CoverResult preferred=galleryReadResolved(priorityKey,q,tall,scene);
            if(preferred!=null&&preferred.bitmap!=null)return preferred;
            android.util.Log.i("RuFilmTV-DIAG","GALLERY_LAMPAC117_FIRST name="+q.name+" tall="+tall);
            preferred=lampacFallback(priorityKey,q,tall,scene,new CoverResult(null,COVER_NONE));
            if(preferred.bitmap!=null)return preferred;
            if(preferred.source==COVER_ERROR)failed=true;
            android.util.Log.i("RuFilmTV-DIAG","GALLERY_LAMPAC117_NEXT name="+q.name+" tall="+tall+" result="+preferred.source);
        }
        CoverResult previous=galleryReadResolved(resolvedKey,q,tall,scene);''')
once('''        if(previous!=null)return previous.bitmap==null?lampacFallback(resolvedKey,q,tall,scene,previous):
            galleryPreferTmdb112(resolvedKey,q,tall,scene,previous,false);''','''        if(previous!=null)return galleryPreferTmdb112(resolvedKey,q,tall,scene,previous,false);''')
once('''        return lampacFallback(resolvedKey,q,tall,scene,miss);''','''        return miss;''')
once('''        String key=galleryResolvedKey(q,tall)+"|pack="+packEnabled()+"|stamp="+GalleryArtworkStore.stamp(this);''','''        String key=galleryResolvedKey(q,tall)+"|lampac117="+lampacEnabled()+"|pack="+packEnabled()+"|stamp="+GalleryArtworkStore.stamp(this);''')
once('''                artMemo111.put(key,new ArtMemo111(result,ttl));''','''                if(lampacEnabled()&&result.source!=COVER_LAMPAC&&result.source!=COVER_PACK)
                    ttl=Math.min(ttl,5L*60000);
                artMemo111.put(key,new ArtMemo111(result,ttl));''')
once('''        String ticket=scene+"|"+galleryResolvedKey(query,tall);''','''        String ticket=scene+"|"+galleryResolvedKey(query,tall)+"|lampac117="+lampacEnabled();''')
once('''        if(!mazeShow(url)&&!tmdbEnabled()&&!pkEnabled()&&!kuEnabled()&&!bdEnabled()&&!wikiEnabled()){''','''        if(!mazeShow(url)&&!tmdbEnabled()&&!pkEnabled()&&!kuEnabled()&&!bdEnabled()&&!wikiEnabled()&&!lampacEnabled()){''')
p.write_text(s,encoding='utf-8')
