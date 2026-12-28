from pathlib import Path
import sys
p=Path(sys.argv[1])
s=p.read_text(encoding="utf-8")
def once(a,b):
    global s
    assert s.count(a)==1,("Gallery108 anchor",a[:150],s.count(a))
    s=s.replace(a,b,1)

# The requested artwork role has its own result. A miss from one provider
# never locks another provider out. Do not invalidate successful image files.
once('''        final String name,normalized,year,kind,channel,rawTitle,kuYear;''',
'''        final String name,normalized,year,kind,channel,rawTitle,kuYear;
        int sharedKpId,sharedYear;
        String sharedImdb="";
        void rememberIdentity(org.json.JSONObject row){
            if(row==null||row.optInt("id")<=0||titleScore(row.optString("name"))<1000)return;
            int y=row.optInt("year");
            if(!kuYear.isEmpty()&&y!=Integer.parseInt(kuYear))return;
            if(sharedKpId>0&&sharedKpId!=row.optInt("id"))return;
            sharedKpId=row.optInt("id");sharedYear=y;
            String imdb=row.optString("imdb");
            if(imdb.matches("tt[0-9]{5,12}"))sharedImdb=imdb;
        }''')
once('''    private CoverResult galleryRemoteCover(MazeQuery q,boolean tall,int scene,int source){''',
'''    // Keep positive metadata, but retry a missing role after a short TTL.
    // Legacy missing-role entries are retried once without deleting images.
    private static boolean galleryMetadataFresh108(org.json.JSONObject row,java.io.File file,boolean tall){
        if(row==null)return false;
        if(row.optInt("id")>0){
            if(tall&&(!row.optString("poster").isEmpty()||!row.optString("posterSmall").isEmpty()||!row.optString("small").isEmpty()))return true;
            if(!tall&&(!row.optString("backdrop").isEmpty()||!row.optString("backdropSmall").isEmpty()||!row.optString("wide").isEmpty()
                ||!row.optString("wide0").isEmpty()||!row.optString("wide1").isEmpty()||!row.optString("wide2").isEmpty()))return true;
            if(!tall){
                for(String type:new String[]{"COVER","WALLPAPER","STILL"}){
                    org.json.JSONArray links=row.optJSONArray("gallery107_"+type);
                    if(links!=null&&links.length()>0)return true;
                }
            }
        }
        long age=System.currentTimeMillis()-file.lastModified();
        return row.optBoolean("checked108")&&age>=0&&age<15L*60000;
    }
    private CoverResult galleryRemoteCover(MazeQuery q,boolean tall,int scene,int source){''')

# The v2.1 index can contain titles omitted by the v2.2 filtered index.
# Normalize its filmId/year shape and retain the normal strict country/type
# validation. No hardcoded catalogue identities.
once('''    private org.json.JSONObject kuLookup(MazeQuery q,boolean tall,int scene)throws Exception{''',
'''    private org.json.JSONArray galleryKuKeyword108(String name,String key,int scene)throws Exception{
        javax.net.ssl.HttpsURLConnection c=(javax.net.ssl.HttpsURLConnection)new java.net.URL(
            "https://kinopoiskapiunofficial.tech/api/v2.1/films/search-by-keyword?page=1&keyword="+Uri.encode(name)).openConnection();
        try{
            c.setInstanceFollowRedirects(false);c.setUseCaches(false);
            c.setConnectTimeout(4000);c.setReadTimeout(5500);
            c.setRequestProperty("Accept","application/json");c.setRequestProperty("X-API-KEY",key);
            if(!mazeCurrent(scene)||!kuEnabled())throw new java.io.InterruptedIOException();
            int status=c.getResponseCode();
            android.util.Log.i("RuFilmTV-DIAG","GALLERY_KU108_KEYWORD name="+name+" status="+status);
            if(status!=200)throw new PkFailure(status,true);
            try(java.io.InputStream in=c.getInputStream()){
                org.json.JSONArray raw=new org.json.JSONObject(new String(mazeBytes(in,1048576,scene),"UTF-8")).getJSONArray("films");
                for(int i=0;i<raw.length();i++){
                    org.json.JSONObject row=raw.optJSONObject(i);if(row==null)continue;
                    row.put("kinopoiskId",row.optInt("filmId"));
                }
                return normalizeKu(raw);
            }
        }finally{c.disconnect();}
    }
    private org.json.JSONObject kuLookup(MazeQuery q,boolean tall,int scene)throws Exception{''')
once('''            if(q.domesticSeries()&&!info.optBoolean("checked107")){
                android.util.Log.i("RuFilmTV-DIAG","GALLERY_KU107_RECHECK name="+q.name+" oldId="+info.optInt("id"));
                info=null;
            }
            if(info!=null&&info.optInt("id")<1&&System.currentTimeMillis()-file.lastModified()>6L*3600000)info=null;''',
'''            if(!galleryMetadataFresh108(info,file,tall))info=null;''')
once('''                        if(match==null){
                            docs=normalizeKu(pkSearch(term,key,scene,true));
                            match=galleryKuSelect(q,docs);
                        }''',
'''                        if(match==null||q.kuYear.isEmpty()&&match.optInt("year")<java.util.Calendar.getInstance().get(java.util.Calendar.YEAR)-2){
                            try{
                                org.json.JSONArray alternate=galleryKuKeyword108(term,key,scene);
                                for(int j=0;j<alternate.length();j++)docs.put(alternate.opt(j));
                                match=galleryKuSelect(q,docs);
                            }catch(PkFailure failure){
                                if(failure.code==401||failure.code==402||failure.code==429)throw failure;
                                // A denied optional endpoint must not block other providers.
                            }
                        }
                        if(match==null){
                            docs=normalizeKu(pkSearch(term,key,scene,true));
                            match=galleryKuSelect(q,docs);
                        }''')
once('''                info.put("checked104",true).put("checked105",true).put("checked107",true);''',
'''                info.put("checked104",true).put("checked105",true).put("checked107",true).put("checked108",true);''')
once('''                    info.put("id",match.optInt("id")).put("year",match.optInt("year"));''',
'''                    info.put("id",match.optInt("id")).put("year",match.optInt("year")).put("name",match.optString("name")).put("imdb",match.optString("imdb"));''')
once('''                .put("enName",row.optString("nameEn")).put("alternativeName",row.optString("nameOriginal"))
                .put("countries",countries)''',
'''                .put("enName",row.optString("nameEn")).put("alternativeName",row.optString("nameOriginal"))
                .put("imdb",row.optString("imdbId")).put("countries",countries)''')
once('''                    info.put("backdrop",pkImage(detail.optString("coverUrl")));''',
'''                    org.json.JSONObject verified=normalizeKu(new org.json.JSONArray().put(detail)).optJSONObject(0);
                    if(verified!=null&&verified.optInt("id")==id&&galleryKuScore(q,verified)>=0&&
                       q.titleScore(verified.optString("name"))>=1000){
                        info.put("name",verified.optString("name")).put("year",verified.optInt("year")).put("imdb",verified.optString("imdb"));
                        info.put("backdrop",pkImage(detail.optString("coverUrl")));
                    }''')

# Independent providers share a *verified* KP/IMDb identity when possible.
# Lookup by ID never suppresses the ordinary title lookup on failure.
once('''    private org.json.JSONObject pkLookup(MazeQuery q,boolean tall,int scene,boolean ku) throws Exception{''',
'''    private org.json.JSONObject galleryPkIdentity108(MazeQuery q,String key,int scene)throws Exception{
        if(q.sharedKpId<=0||!pkEnabled()||!mazeCurrent(scene))return null;
        javax.net.ssl.HttpsURLConnection c=(javax.net.ssl.HttpsURLConnection)new java.net.URL(
            "https://api.poiskkino.dev/v1.5/movie/"+q.sharedKpId).openConnection();
        try{
            c.setInstanceFollowRedirects(false);c.setUseCaches(false);
            c.setConnectTimeout(4000);c.setReadTimeout(5500);
            c.setRequestProperty("Accept","application/json");c.setRequestProperty("X-API-KEY",key);
            int status=c.getResponseCode();
            android.util.Log.i("RuFilmTV-DIAG","GALLERY_PK108_ID name="+q.name+" id="+q.sharedKpId+" status="+status);
            if(status!=200){if(status==404)return null;throw new PkFailure(status,false);}
            try(java.io.InputStream in=c.getInputStream()){
                org.json.JSONObject row=new org.json.JSONObject(new String(mazeBytes(in,1048576,scene),"UTF-8"));
                if(row.optInt("id")!=q.sharedKpId||pkScore(q,row)<0||q.titleScore(row.optString("name"))<1000||
                   q.sharedYear>0&&row.optInt("year")!=q.sharedYear)return null;
                return row;
            }
        }finally{c.disconnect();}
    }
    private org.json.JSONObject pkLookup(MazeQuery q,boolean tall,int scene,boolean ku) throws Exception{''')
once('''        byte[] saved=mazeRead(file,12288,14L*86400000,scene);
        if(saved!=null)try{return new org.json.JSONObject(new String(saved,"UTF-8"));}catch(Exception ignored){}
        if(!tall&&(ku||!pkWide()))return null;''',
'''        byte[] saved=mazeRead(file,12288,14L*86400000,scene);
        if(saved!=null)try{
            org.json.JSONObject row=new org.json.JSONObject(new String(saved,"UTF-8"));
            if(galleryMetadataFresh108(row,file,tall)&&(q.sharedKpId<=0||row.optInt("id")==q.sharedKpId))return row;
        }catch(Exception ignored){}
        if(!tall&&(ku||!pkWide()))return null;''')
once('''            docs=new org.json.JSONArray();
            for(String term:q.searchNames()){
                docs=pkSearch(term,key,scene,ku);''',
'''            docs=new org.json.JSONArray();
            if(q.sharedKpId>0){
                org.json.JSONObject identified=galleryPkIdentity108(q,key,scene);
                if(identified!=null)docs.put(identified);
            }
            for(String term:docs.length()>0?new String[0]:q.searchNames()){
                docs=pkSearch(term,key,scene,ku);''')
once('''        org.json.JSONObject match=pkSelect(q,docs);
        org.json.JSONObject info=new org.json.JSONObject();
        if(match!=null){
            info.put("id",match.optInt("id"));''',
'''        org.json.JSONObject match=pkSelect(q,docs);
        org.json.JSONObject info=new org.json.JSONObject().put("checked108",true);
        if(match!=null){
            info.put("id",match.optInt("id")).put("year",match.optInt("year")).put("name",match.optString("name"));
            org.json.JSONObject external=match.optJSONObject("externalId");
            if(external!=null)info.put("imdb",external.optString("imdb"));''')

once('''        if(cached!=null)return new org.json.JSONObject(new String(cached,"UTF-8"));
        if(!tmdbEnabled()||!mazeCurrent(scene)||android.os.SystemClock.elapsedRealtime()<tmdbRetry)''',
'''        if(cached!=null)try{
            org.json.JSONObject row=new org.json.JSONObject(new String(cached,"UTF-8"));
            if(galleryMetadataFresh108(row,file,tall))return row;
        }catch(Exception ignored){}
        if(!tmdbEnabled()||!mazeCurrent(scene)||android.os.SystemClock.elapsedRealtime()<tmdbRetry)''')
once('''    private org.json.JSONObject tmdbLookup(MazeQuery q,int scene)throws Exception{''',
'''    private org.json.JSONObject tmdbLookup(MazeQuery q,boolean tall,int scene)throws Exception{''')
once('''            boolean cartoon=q.kind.equals("cartoon");
            for(int pass=0;pass<(cartoon?2:1);pass++){''',
'''            boolean cartoon=q.kind.equals("cartoon");
            if(q.sharedImdb.matches("tt[0-9]{5,12}")){
                try{
                    org.json.JSONObject found=tmdbJson("find/"+q.sharedImdb+"?external_source=imdb_id&language=ru-RU",key);
                    boolean movie=q.kind.equals("movie");
                    org.json.JSONArray rows=found.optJSONArray(movie?"movie_results":"tv_results");
                    if(rows!=null)match=tmdbSelect(q,rows,movie);
                    if(match!=null)matchMovie=movie;
                    android.util.Log.i("RuFilmTV-DIAG","GALLERY_TMDB108_ID name="+q.name+" matched="+(match!=null));
                }catch(Exception unavailable){
                    if(!mazeCurrent(scene))throw unavailable;
                }
            }
            for(int pass=0;match==null&&pass<(cartoon?2:1);pass++){''')
once('''        org.json.JSONObject info=new org.json.JSONObject();
        if(match!=null){
            info.put("id",match.optInt("id")).put("type",matchMovie?"movie":"tv");''',
'''        org.json.JSONObject info=new org.json.JSONObject().put("checked108",true);
        if(match!=null){
            info.put("id",match.optInt("id")).put("type",matchMovie?"movie":"tv");''')
once('''        if(saved!=null)try{info=new org.json.JSONObject(new String(saved,"UTF-8"));}catch(Exception ignored){}
        if(info==null){
            org.json.JSONObject show=null;''',
'''        if(saved!=null)try{
            info=new org.json.JSONObject(new String(saved,"UTF-8"));
            if(!galleryMetadataFresh108(info,file,tall))info=null;
        }catch(Exception ignored){info=null;}
        if(info==null){
            org.json.JSONObject show=null;''')
once('''            info=new org.json.JSONObject();
            if(show!=null){
                info.put("id",show.optInt("id"));''',
'''            info=new org.json.JSONObject().put("checked108",true);
            if(show!=null){
                info.put("id",show.optInt("id"));''')
once('''        if(saved!=null)result=new org.json.JSONObject(new String(saved,"UTF-8"));
        else{
            org.json.JSONObject all=tmdbJson''',
'''        result=saved==null?null:new org.json.JSONObject(new String(saved,"UTF-8"));
        if(result==null||result.optString(tall?"poster":"wide").isEmpty()&&
           (!result.optBoolean("checked108")||System.currentTimeMillis()-file.lastModified()>15L*60000)){
            org.json.JSONObject all=tmdbJson''')
once('''            result=new org.json.JSONObject().put("poster",bestTmdbArt(all.optJSONArray("posters"),true))
                .put("wide",bestTmdbArt(all.optJSONArray("backdrops"),false));''',
'''            result=new org.json.JSONObject().put("checked108",true).put("poster",bestTmdbArt(all.optJSONArray("posters"),true))
                .put("wide",bestTmdbArt(all.optJSONArray("backdrops"),false));''')
once('''            org.json.JSONObject info=source==COVER_TMDB?tmdbLookup(q,scene):source==COVER_MAZE?mazeLookup(q,tall,scene):pkLookup(q,tall,scene,source==COVER_KU);
            if(info==null)return new CoverResult(null,COVER_NONE);''',
'''            org.json.JSONObject info=source==COVER_TMDB?tmdbLookup(q,tall,scene):source==COVER_MAZE?mazeLookup(q,tall,scene):pkLookup(q,tall,scene,source==COVER_KU);
            if(info==null)return new CoverResult(null,COVER_NONE);
            if(source==COVER_KU||source==COVER_PK)q.rememberIdentity(info);
            android.util.Log.i("RuFilmTV-DIAG","GALLERY_ART108_PROVIDER name="+q.name+" source="+source+
                " id="+info.optInt("id")+" role="+(tall?"poster":"wide")+" hasPoster="+!info.optString("poster").isEmpty()+
                " hasWide="+(!info.optString("backdrop").isEmpty()||!info.optString("wide").isEmpty()));''')
once('''                if(!row.optBoolean("checked107"))return null;
                long ttl=source==COVER_NONE?6L*3600000:5L*60000;''',
'''                if(!row.optBoolean("checked108"))return null;
                long ttl=source==COVER_NONE?15L*60000:5L*60000;''')
once('''row.put("source",result.source).put("link",result.link).put("checked104",true).put("checked105",true).put("checked107",true);''',
'''row.put("source",result.source).put("link",result.link).put("checked104",true).put("checked105",true).put("checked107",true).put("checked108",true);''')
once('''            if(result.source==COVER_ERROR)failed=true;
        }
        // Commons has no reliable''',
'''            android.util.Log.i("RuFilmTV-DIAG","GALLERY_ART108_NEXT name="+q.name+" source="+source+
                " role="+(tall?"poster":"wide")+" result="+result.source);
            if(result.source==COVER_ERROR)failed=true;
        }
        // Commons has no reliable''')
once('''Приоритет для вертикальных и горизонтальных обложек: RuFilm Posters, TMDB, Кинопоиск Unofficial, TVmaze, ПоискКино.''',
'''Приоритет для вертикальных и горизонтальных обложек: RuFilm Posters, Кинопоиск Unofficial, TMDB, TVmaze, ПоискКино. Постер и фон выбираются независимо; найденный идентификатор может использоваться другими источниками.''')
p.write_text(s,encoding="utf-8")
