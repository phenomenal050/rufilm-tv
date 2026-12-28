from pathlib import Path
import sys
p=Path(sys.argv[1]);s=p.read_text(encoding='utf-8')
def once(a,b):
    global s
    assert s.count(a)==1,('Gallery118 anchor',a[:160],s.count(a))
    s=s.replace(a,b,1)
def section(a,b,new):
    global s
    x=s.index(a);y=s.index(b,x+len(a));s=s[:x]+new+s[y:]
once('mazePool=java.util.concurrent.Executors.newFixedThreadPool(2);','mazePool=java.util.concurrent.Executors.newFixedThreadPool(4);')
# A series category is not proof of Russian origin, and a short serial can
# legitimately be represented as a film. Keep full-title validation and ties.
once('if(type!=2&&type!=5)return -2;\n        if(!galleryDomesticCountries(doc.optJSONArray("countries")))return -3;',
     'if(type!=1&&type!=2&&type!=5)return -2;')
once('''            if(delta!=0)return -5;
            // Exact title remains the primary discriminator. An exact year
            // wins over a one-year difference among equivalent title matches.
            return title*100+(delta==0?50:10);''',
     '''            if(year>0&&delta>1)return -5;
            return title*100+(year<=0?0:delta==0?100:50)+(type==2||type==5?10:0)+
                (galleryDomesticCountries(doc.optJSONArray("countries"))?5:0);''')
once('''        int current=java.util.Calendar.getInstance().get(java.util.Calendar.YEAR);
        return title*100+(title>=1000&&year>=1900&&year<=current?year-1900:0);''',
     '''        return title*100+(type==2||type==5?10:0)+(galleryDomesticCountries(doc.optJSONArray("countries"))?5:0);''')
# Only change stale misses, not positive mappings.
once('''        return row.optBoolean("checked108")&&age>=0&&age<ART_MISSING111;''',
     '''        return row.optBoolean("checked118")&&age>=0&&age<ART_MISSING111;''')
# metadataFresh is called on several providers; persist checked118 alongside
# existing checked108 markers, including resolved misses.
s=s.replace('.put("checked108",true)', '.put("checked108",true).put("checked118",true)')
once('''                if(!row.optBoolean("checked108")||kuEnabled()&&!q.subtitleSearch113().isEmpty()&&!row.optBoolean("subtitleSearch113"))return null;''',
     '''                if(!row.optBoolean("checked118")||kuEnabled()&&!q.subtitleSearch113().isEmpty()&&!row.optBoolean("subtitleSearch113"))return null;''')
# Search broadly first; avoid many country-filtered requests before discovering
# that a show is classified as a movie. The existing candidate scorer decides.
once('''                        String filter="&countries=34&order=YEAR&type=ALL";''',
     '''                        String filter="&order=YEAR&type=ALL";''')
# Remove redundant Soviet duplicate request (no country restriction now).
once('''                        if(match==null&&(q.kuYear.isEmpty()||Integer.parseInt(q.kuYear)<=1992)){
                            docs=normalizeKu(pkSearchFiltered(term,key,scene,true,1,filter.replace("countries=34","countries=33")));
                            match=galleryKuSelect(q,docs);
                        }
''','')
# Match actual Lampac schema and permit the documented TMDB preset.
once('''    private static boolean lampacImageAllowed(String link){return validTmdbImage(link)||!pkImage(link).isEmpty();}''',
     '''    private static boolean lampacImageAllowed(String link){
        return link!=null&&(validTmdbImage(link)||!pkImage(link).isEmpty()||!mazeImageUrl(link).isEmpty()||
            link.matches("https://image[.]tmdb[.]org/t/p/(w[0-9]{2,4}|w[0-9]{2,4}_and_h[0-9]{2,4}_bestv2|original)/[A-Za-z0-9_-]{1,160}[.](jpg|jpeg|png|webp)"));
    }''')
once('''w>=640&&h>=360&&w/(float)h>=1.50f&&w/(float)h<=2.05f''','''w>=320&&h>=180&&w/(float)h>=1.35f&&w/(float)h<=2.20f''')
# Permit all documented stills in metadata, with a bounded network budget.
once('''Math.min(2,stills.length())''','''Math.min(20,stills.length())''')
once('''                int attempts=0;
                for(String link:links){
                    if(!lampacImageAllowed(link))continue;
                    if(++attempts>5||!mazeCurrent(scene))break;''',
     '''                int attempts=0;
                for(String link:links){
                    if(link.isEmpty()||"null".equals(link))continue;
                    if(!lampacImageAllowed(link)){android.util.Log.i("RuFilmTV-DIAG","GALLERY_LAMPAC118_REJECT_URL name="+q.name);continue;}
                    if(++attempts>7||!mazeCurrent(scene))break;''')
once('''                        if(image!=null){
                            android.util.Log.i("RuFilmTV-DIAG","GALLERY_LAMPAC116_APPLIED''',
     '''                        if(image==null)android.util.Log.i("RuFilmTV-DIAG","GALLERY_LAMPAC118_IMAGE_MISS name="+q.name+" tall="+tall);
                        if(image!=null){
                            android.util.Log.i("RuFilmTV-DIAG","GALLERY_LAMPAC116_APPLIED''')
# Add POST support to the existing rate-limited, authenticated request method.
once('''    private org.json.JSONObject lampacGet(String path,String key,int scene)throws Exception{
''','''    private org.json.JSONObject lampacGet(String path,String key,int scene)throws Exception{
        return lampacRequest118(path,key,scene,null);
    }
    private org.json.JSONObject lampacRequest118(String path,String key,int scene,org.json.JSONObject body)throws Exception{
''')
once('''            c.setRequestProperty("X-API-Key",key);
            int status=c.getResponseCode();
            android.util.Log.i("RuFilmTV-DIAG","GALLERY_LAMPAC116_HTTP status="+status);''',
     '''            c.setRequestProperty("X-API-Key",key);
            if(body!=null){
                c.setRequestMethod("POST");c.setDoOutput(true);c.setRequestProperty("Content-Type","application/json; charset=utf-8");
                byte[] bytes=body.toString().getBytes("UTF-8");c.setFixedLengthStreamingMode(bytes.length);
                try(java.io.OutputStream out=c.getOutputStream()){out.write(bytes);}
            }
            int status=c.getResponseCode();
            android.util.Log.i("RuFilmTV-DIAG","GALLERY_LAMPAC116_HTTP status="+status);''')
section('    private boolean lampacMatches(MazeQuery q,org.json.JSONObject row){',
        '    private static boolean lampacImageAllowed',r'''    private int lampacScore118(MazeQuery q,org.json.JSONObject row){
        if(row==null||row.optBoolean("adult",false))return -1;
        String type=row.optString("type");
        if(!(type.equals("tv")||type.equals("movie"))||q.kind.equals("movie")&&!type.equals("movie"))return -1;
        org.json.JSONObject title=row.optJSONObject("title");
        int score=0;
        if(title!=null){for(String field:new String[]{"ru","en","original","value","localized"})score=Math.max(score,q.titleScore(title.optString(field)));}
        else score=q.titleScore(row.optString("title"));
        if(score!=1000||lampacIdentity(row).isEmpty())return -1;
        org.json.JSONObject release=row.optJSONObject("release");
        String expected=q.kuYear.isEmpty()?q.year:q.kuYear;
        int year=release==null?row.optInt("year"):release.optInt("year",row.optInt("year"));
        int kpYear=release==null?0:release.optInt("yearKinopoisk");
        int rank=100;
        if(expected.matches("[0-9]{4}")){
            int wanted=Integer.parseInt(expected);
            int delta=Math.min(year>0?Math.abs(wanted-year):999,kpYear>0?Math.abs(wanted-kpYear):999);
            if(delta>1&&(year>0||kpYear>0))return -1;
            rank+=delta==0?100:delta==1?50:0;
        }
        org.json.JSONObject ids=row.optJSONObject("id");
        if(q.sharedKpId>0&&ids.optInt("kinopoisk")==q.sharedKpId)rank+=1000;
        if(!q.sharedImdb.isEmpty()&&q.sharedImdb.equals(ids.optString("imdb")))rank+=1000;
        if(q.episodic()&&type.equals("tv"))rank+=10;
        if(q.episodic()&&galleryDomesticCountries(row.optJSONArray("countries")))rank+=5;
        return rank;
    }
    private boolean lampacMatches(MazeQuery q,org.json.JSONObject row){return lampacScore118(q,row)>=0;}
    private org.json.JSONObject lampacDetail(org.json.JSONObject response){
        org.json.JSONObject data=response.optJSONObject("data");
        return data==null?response:data;
    }
    private String lampacIdentity(org.json.JSONObject row){
        if(row==null)return "";
        org.json.JSONObject ids=row.optJSONObject("id");
        if(ids==null)return "";
        if(ids.optInt("kinopoisk")>0)return "kinopoisk/"+ids.optInt("kinopoisk");
        String imdb=ids.optString("imdb");
        if(imdb.matches("tt[0-9]{5,12}"))return "imdb/"+imdb;
        if(ids.optInt("tmdb")>0)return "tmdb/"+ids.optInt("tmdb");
        return "";
    }
    private boolean lampacHasId118(org.json.JSONObject row,String path,String type){
        if(row==null)return false;
        org.json.JSONObject ids=row.optJSONObject("id");
        String[] pair=path.split("/",2);
        return ids!=null&&pair.length==2&&pair[1].equals(ids.optString(pair[0]))&&
            (!"tmdb".equals(pair[0])||type.equals(row.optString("type")));
    }
    private static final class LampacBatch118{
        final String path,type,key;final int scene;
        final java.util.concurrent.CompletableFuture<org.json.JSONObject> future=new java.util.concurrent.CompletableFuture<>();
        LampacBatch118(String p,String t,String k,int s){path=p;type=t;key=k;scene=s;}
    }
    private final Object lampacBatchLock118=new Object();
    private final java.util.ArrayList<LampacBatch118> lampacPending118=new java.util.ArrayList<>();
    private org.json.JSONObject lampacById118(String path,String type,String key,int scene)throws Exception{
        LampacBatch118 ticket=new LampacBatch118(path,type,key,scene);
        boolean leader;
        synchronized(lampacBatchLock118){leader=lampacPending118.isEmpty();lampacPending118.add(ticket);}
        if(leader){
            java.util.ArrayList<LampacBatch118> group;
            try{Thread.sleep(45);}catch(InterruptedException e){Thread.currentThread().interrupt();}
            synchronized(lampacBatchLock118){group=new java.util.ArrayList<>(lampacPending118);lampacPending118.clear();}
            try{
                if(group.size()>1&&mazeCurrent(scene)){
                    org.json.JSONArray items=new org.json.JSONArray();
                    for(LampacBatch118 t:group){
                        String[] id=t.path.split("/",2);
                        org.json.JSONObject item=new org.json.JSONObject().put("source",id[0]).put("id",id[1]);
                        if(!t.type.isEmpty())item.put("type",t.type);
                        items.put(item);
                    }
                    boolean same=true;
                    for(LampacBatch118 t:group)if(t.scene!=scene||!key.equals(t.key))same=false;
                    if(same){
                        org.json.JSONObject response=lampacRequest118("titles/batch?lang=ru",key,scene,new org.json.JSONObject().put("items",items));
                        org.json.JSONArray rows=response.optJSONArray("data");
                        if(rows==null)rows=response.optJSONArray("items");
                        if(rows==null&&response.optJSONObject("data")!=null)rows=response.optJSONObject("data").optJSONArray("items");
                        if(rows!=null)for(LampacBatch118 t:group){
                            for(int j=0;j<rows.length();j++){
                                org.json.JSONObject entry=rows.optJSONObject(j);
                                if(entry==null)continue;
                                org.json.JSONObject row=lampacDetail(entry);
                                if(row.optJSONObject("images")!=null&&lampacHasId118(row,t.path,t.type)){t.future.complete(row);break;}
                            }
                        }
                        android.util.Log.i("RuFilmTV-DIAG","GALLERY_LAMPAC118_BATCH count="+group.size()+" rows="+(rows==null?0:rows.length()));
                    }
                }
            }catch(Exception ignored){}finally{for(LampacBatch118 t:group)t.future.complete(null);}
        }
        org.json.JSONObject row=ticket.future.get(12,java.util.concurrent.TimeUnit.SECONDS);
        if(row!=null)return row;
        if(!mazeCurrent(scene))throw new java.io.InterruptedIOException();
        return lampacDetail(lampacGet("titles/by/"+path+"?include=images&lang=ru"+(type.isEmpty()?"":"&type="+type),key,scene));
    }
    private org.json.JSONObject lampacLookup(MazeQuery q,int scene)throws Exception{
        java.io.File file=mazeFile("lampac118|"+q.strictArtCacheId());
        byte[] saved=mazeRead(file,128*1024,ART_MISSING111,scene);
        if(saved!=null)return new org.json.JSONObject(new String(saved,"UTF-8"));
        String key=lampacRead();
        org.json.JSONObject match=null;
        java.util.LinkedHashMap<String,String> knownIds=new java.util.LinkedHashMap<>();
        if(q.sharedKpId<=0)try{
            byte[] known=mazeRead(galleryKuMetadata(q),32768,Long.MAX_VALUE,scene);
            if(known!=null)q.rememberIdentity(new org.json.JSONObject(new String(known,"UTF-8")));
        }catch(Exception ignored){}
        if(q.sharedKpId>0)knownIds.put("kinopoisk/"+q.sharedKpId,"");
        if(q.sharedImdb.matches("tt[0-9]{5,12}"))knownIds.put("imdb/"+q.sharedImdb,"");
        try{
            byte[] raw=mazeRead(mazeFile("tmdb100|"+q.strictArtCacheId()),12288,Long.MAX_VALUE,scene);
            if(raw!=null){
                org.json.JSONObject m=new org.json.JSONObject(new String(raw,"UTF-8"));
                String type=m.optString("type");
                if(m.optInt("id")>0&&(type.equals("tv")||type.equals("movie")))knownIds.put("tmdb/"+m.optInt("id"),type);
            }
        }catch(Exception ignored){}
        for(java.util.Map.Entry<String,String> known:knownIds.entrySet()){
            try{
                org.json.JSONObject row=lampacById118(known.getKey(),known.getValue(),key,scene);
                if(lampacMatches(q,row)&&lampacHasId118(row,known.getKey(),known.getValue())){match=row;break;}
            }catch(LampacFailure e){if(e.code!=404)throw e;}
        }
        if(match==null){
            // Do not filter movie/tv or premiere year on the server for series.
            String path="titles/search?q="+Uri.encode(q.name)+"&exact=true&limit=30&lang=ru"+(q.kind.equals("movie")?"&type=movie":"");
            org.json.JSONArray rows=lampacGet(path,key,scene).optJSONArray("data");
            if(rows==null)throw new java.io.IOException("Invalid Lampac search response");
            int best=-1;boolean tie=false;String identity="";
            for(int i=0;i<rows.length();i++){
                org.json.JSONObject row=rows.optJSONObject(i);
                int rank=lampacScore118(q,row);
                if(rank<0)continue;
                String candidate=lampacIdentity(row);
                if(rank>best){best=rank;match=row;identity=candidate;tie=false;}
                else if(rank==best&&!identity.equals(candidate))tie=true;
            }
            if(tie)match=null;
            android.util.Log.i("RuFilmTV-DIAG","GALLERY_LAMPAC118_SELECT name="+q.name+" candidates="+rows.length()+" rank="+best+" ambiguous="+tie);
            if(match!=null){
                String id=lampacIdentity(match);
                // Full search records may already contain images. Request the
                // detail only if a poster or landscape is missing.
                org.json.JSONObject art=match.optJSONObject("images");
                boolean needsDetail=art==null||art.optString("poster","").isEmpty()||
                    (art.optString("backdrop","").isEmpty()&&art.optString("cover","").isEmpty()&&art.optJSONArray("stills")==null);
                if(needsDetail&&!id.isEmpty())try{
                    String type=match.optString("type");
                    org.json.JSONObject row=lampacById118(id,type,key,scene);
                    if(lampacMatches(q,row)&&lampacHasId118(row,id,type))match=row;
                }catch(LampacFailure e){if(e.code!=404)throw e;}
            }
        }
        org.json.JSONObject result=new org.json.JSONObject();
        if(match!=null){
            org.json.JSONObject images=match.optJSONObject("images");
            if(images!=null)result.put("images",images);
            result.put("identity",lampacIdentity(match));
        }
        if(mazeCurrent(scene)&&lampacEnabled())mazeSave(file,result.toString().getBytes("UTF-8"));
        android.util.Log.i("RuFilmTV-DIAG","GALLERY_LAMPAC116_MATCH name="+q.name+" matched="+(match!=null));
        return result;
    }
''')
once('mazeFile("lampac117role|"+q.strictArtCacheId()+"|"+tall)','mazeFile("lampac118role|"+q.strictArtCacheId()+"|"+tall)')
# Keep successful images. Only unresolved roles enter the network search.
once('''        if(lampacEnabled()&&mazeCurrent(scene)){
            // Separate Lampac mapping preserves the earlier verified TMDB/KU/etc. mapping.''',
     '''        CoverResult previous=galleryReadResolved(resolvedKey,q,tall,scene);
        if(previous!=null&&previous.bitmap!=null)return previous;
        if(lampacEnabled()&&mazeCurrent(scene)){
            // Separate Lampac mapping preserves the earlier verified TMDB/KU/etc. mapping.''')
once('''        CoverResult previous=galleryReadResolved(resolvedKey,q,tall,scene);
        if(previous==null||previous.bitmap==null){''',
     '''        if(previous==null||previous.bitmap==null){''')
# New priority namespace only for memo keys; do not erase the existing
# lampacPriority117 positive mapping.
s=s.replace('|lampac117=','|lampac118=')
once('''                if(lampacEnabled()&&result.source!=COVER_LAMPAC&&result.source!=COVER_PACK)
                    ttl=Math.min(ttl,5L*60000);
''','')
p.write_text(s,encoding='utf-8')
