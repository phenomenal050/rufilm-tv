from pathlib import Path
import sys
p=Path(sys.argv[1])
s=p.read_text(encoding="utf-8")
def once(a,b):
    global s
    assert s.count(a)==1,("Gallery147 anchor",a[:120],s.count(a))
    s=s.replace(a,b,1)
once('int[] galleryOnlineOrder={COVER_TMDB,COVER_KU,COVER_MAZE,COVER_PK};','int[] galleryOnlineOrder={COVER_KU,COVER_MAZE,COVER_PK,COVER_TMDB};')
# New selection namespace, not a deletion of downloaded image bytes.
once('return "resolved102|"+q.strictArtCacheId()', 'return "resolved147|"+(lampacEnabled()?"lampac|":"noLampac|")+q.strictArtCacheId()')
# Never promote TMDB above a successful earlier source.
a=s.index('    private CoverResult galleryPreferTmdb112(')
b=s.index('    private CoverResult resolveCoverOnce111(',a)
s=s[:a]+'''    private CoverResult galleryPreferTmdb112(String key,MazeQuery q,boolean tall,int scene,CoverResult previous,boolean restored){
        return previous;
    }
'''+s[b:]
# Revalidate old misses; retain strict domestic matching.
s=s.replace('lampac120|','lampac147|').replace('lampac120role|','lampac147role|')
# Cached selection belongs to the new ordered resolver; own artwork first.
once('''        if(remembered!=null&&remembered.bitmap!=null&&
            (remembered.source==COVER_PACK||!galleryPlaceholder115(remembered.bitmap)))return remembered;
        try{''','''        try{''')
once('''        CoverResult saved=galleryReadResolved(key,query,tall,scene,true);''','''        if(remembered!=null&&remembered.bitmap!=null&&
            (remembered.source==COVER_PACK||!galleryPlaceholder115(remembered.bitmap)))return remembered;
        CoverResult saved=galleryReadResolved(key,query,tall,scene,true);''')
# Save Lampac success under the ordered selection key as well.
once('''            if(preferred!=null&&preferred.bitmap!=null)return preferred;''','''            if(preferred!=null&&preferred.bitmap!=null)return gallerySaveResolved(resolvedKey,preferred,scene);''')
once('''            if(preferred.bitmap!=null)return preferred;''','''            if(preferred.bitmap!=null)return gallerySaveResolved(resolvedKey,preferred,scene);''')
# Permit only new ordered Lampac mappings in addition to its validated dedicated mapping.
once('if(!key.startsWith("lampacPriority120|"))return null;', 'if(!key.startsWith("lampacPriority120|")&&!key.startsWith("resolved147|lampac|"))return null;')
# Do not bypass ordered lookup through old per-title mapping.
once('''            CoverResult restored=galleryOldExact111(q,tall,scene,resolvedKey);
            if(restored!=null)return galleryPreferTmdb112(resolvedKey,q,tall,scene,restored,true);''','''            // Legacy mappings remain on disk; ordered lookup reuses provider metadata and pixels.''')
once('RuFilm Posters, Kino API Lampac, TMDB, Кинопоиск Unofficial, TVmaze, ПоискКино, Commons (где применимо).','RuFilm Posters, Kino API Lampac, Кинопоиск Unofficial, TVmaze, ПоискКино, TMDB.')
p.write_text(s,encoding="utf-8")
