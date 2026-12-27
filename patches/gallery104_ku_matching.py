from pathlib import Path
import sys
p=Path(sys.argv[1])
s=p.read_text(encoding="utf-8")
def once(a,b):
    global s
    assert s.count(a)==1,("Gallery104 anchor",a[:150],s.count(a))
    s=s.replace(a,b,1)
def section(a,b,new):
    global s
    assert s.count(a)==1,("Gallery104 section",a,s.count(a))
    i=s.index(a);j=s.index(b,i+len(a));s=s[:i]+new+s[j:]

# Use catalog year for KU disambiguation without changing the existing
# resolved-image keys (successful posters must survive the upgrade).
once('        final String name,normalized,year,kind,channel,rawTitle;',
     '        final String name,normalized,year,kind,channel,rawTitle,kuYear;')
once('            else year=kind.equals("movie")&&fromMeta.find()?fromMeta.group(1):"";',
'''            else year=kind.equals("movie")&&fromMeta.find()?fromMeta.group(1):"";
            String hint=year;
            if(hint.isEmpty()&&"series".equals(kind)){
                java.util.regex.Matcher explicit=java.util.regex.Pattern.compile("(?iu)(?:год(?:\\\\s+выпуска)?\\\\s*[:–-]?\\\\s*|^\\\\s*)((?:19|20)\\\\d{2})(?=\\\\s*(?:[,;•|–—-]|г\\\\.?\\\\b|$))").matcher(meta);
                if(explicit.find())hint=explicit.group(1);
                if(hint.isEmpty()){
                    java.util.regex.Matcher bracket=java.util.regex.Pattern.compile("[\\\\[(]((?:19|20)\\\\d{2})[)\\\\]]").matcher(title);
                    if(bracket.find())hint=bracket.group(1);
                }
            }
            kuYear=hint;''')
once('    private org.json.JSONArray pkSearch(String name,String key,int scene,boolean ku) throws Exception{\n        javax.net.ssl.HttpsURLConnection c=(javax.net.ssl.HttpsURLConnection)new java.net.URL((ku?KU_SEARCH:PK_SEARCH)+Uri.encode(name)).openConnection();',
'''    private org.json.JSONArray pkSearch(String name,String key,int scene,boolean ku) throws Exception{
        return pkSearchPage(name,key,scene,ku,1);
    }
    private org.json.JSONArray pkSearchPage(String name,String key,int scene,boolean ku,int page) throws Exception{
        String endpoint=ku?KU_SEARCH.replace("page=1","page="+Math.max(1,Math.min(2,page))):PK_SEARCH;
        javax.net.ssl.HttpsURLConnection c=(javax.net.ssl.HttpsURLConnection)new java.net.URL(endpoint+Uri.encode(name)).openConnection();''')

# Do not weaken domestic/type checks. For same-title domestic series,
# prefer explicit release year, then an adjacent year, otherwise only an
# unambiguous newest exact match. Never choose an arbitrary tied ID.
once('    private static org.json.JSONArray normalizeKu(org.json.JSONArray items)throws Exception{',
'''    private static int galleryKuScore(MazeQuery q,org.json.JSONObject doc){
        if(!q.domesticSeries())return pkScore(q,doc);
        if(doc.optInt("id")<1||doc.optBoolean("adult",false))return -1;
        int type=doc.optInt("typeNumber");
        if(type!=2&&type!=5)return -2;
        if(!galleryDomesticCountries(doc.optJSONArray("countries")))return -3;
        int title=q.titleScore(doc.optString("name"));
        for(String field:new String[]{"enName","alternativeName"})
            if(!doc.isNull(field))title=Math.max(title,q.titleScore(doc.optString(field)));
        if(title<=0)return -4;
        int year=doc.optInt("year");
        if(!q.kuYear.isEmpty()){
            int delta=Math.abs(Integer.parseInt(q.kuYear)-year);
            if(delta>1)return -5;
            // Exact title remains the primary discriminator. An exact year
            // wins over a one-year difference among equivalent title matches.
            return title*100+(delta==0?50:10);
        }
        int current=java.util.Calendar.getInstance().get(java.util.Calendar.YEAR);
        return title*100+(title>=1000&&year>=1900&&year<=current?year-1900:0);
    }
    private static org.json.JSONObject galleryKuSelect(MazeQuery q,org.json.JSONArray docs){
        if(!q.domesticSeries())return pkSelect(q,docs);
        org.json.JSONObject found=null;int best=-1;boolean tie=false;
        for(int i=0;i<docs.length();i++){
            org.json.JSONObject d=docs.optJSONObject(i);if(d==null)continue;
            int score=galleryKuScore(q,d);
            String reason=score>=0?"eligible":score==-2?"type":score==-3?"country":score==-4?"title":score==-5?"year":"invalid";
            android.util.Log.i("RuFilmTV-DIAG","GALLERY_KU104_CANDIDATE query="+q.name+" expectedYear="+q.kuYear+
                " id="+d.optInt("id")+" title="+d.optString("name")+" year="+d.optInt("year")+
                " countries="+d.optJSONArray("countries")+" result="+reason+" score="+score);
            if(score<0)continue;
            if(score>best){found=d;best=score;tie=false;}
            else if(score==best&&found.optInt("id")!=d.optInt("id"))tie=true;
        }
        android.util.Log.i("RuFilmTV-DIAG","GALLERY_KU104_SELECT name="+q.name+" year="+q.kuYear+
            " result="+(tie?"ambiguous":found==null?"none":String.valueOf(found.optInt("id"))));
        return tie?null:found;
    }
    private static org.json.JSONArray normalizeKu(org.json.JSONArray items)throws Exception{''')
# Only invalidate legacy negative KU results; preserve all successful IDs.
once('            if(info.optInt("id")<1&&System.currentTimeMillis()-file.lastModified()>6L*3600000)info=null;',
'''            if(info.optInt("id")<1&&(!info.optBoolean("checked104")&&q.domesticSeries()||
                System.currentTimeMillis()-file.lastModified()>6L*3600000))info=null;''')
once('''                    docs=normalizeKu(pkSearch(term,key,scene,true));
                    match=pkSelect(q,docs);
                    if(match!=null)break;''',
'''                    docs=normalizeKu(pkSearch(term,key,scene,true));
                    match=galleryKuSelect(q,docs);
                    if(match==null&&q.domesticSeries()&&docs.length()>=20&&mazeCurrent(scene)){
                        org.json.JSONArray next=normalizeKu(pkSearchPage(term,key,scene,true,2));
                        for(int j=0;j<next.length();j++)docs.put(next.opt(j));
                        match=galleryKuSelect(q,docs);
                    }
                    if(match!=null)break;''')
once('''                android.util.Log.i("RuFilmTV-DIAG","GALLERY_KU_SEARCH name="+q.name+" kind="+q.kind+" results="+docs.length()+" matched="+(match!=null));''',
'''                info.put("checked104",true);
                android.util.Log.i("RuFilmTV-DIAG","GALLERY_KU_SEARCH name="+q.name+" kind="+q.kind+" year="+q.kuYear+" results="+docs.length()+" matched="+(match!=null));''')
once('''                    images=kuJson(id+"/images?type=WALLPAPER&page=1",key,scene).optJSONArray("items");
                    if(images!=null)''',
'''                    images=kuJson(id+"/images?type=WALLPAPER&page=1",key,scene).optJSONArray("items");
                    info.put("wallpaperChecked104",true);
                    if(images!=null)''')
# The image-list fallback must run after actual pixel validation, not just
# when coverUrl is absent. One extra bounded gallery request per format.
once('    private CoverResult galleryRemoteCover(MazeQuery q,boolean tall,int scene,int source){',
'''    private CoverResult galleryKuAlternative(MazeQuery q,boolean tall,int scene,org.json.JSONObject info){
        int id=info.optInt("id");
        if(id<=0||!mazeCurrent(scene)||!kuEnabled()||android.os.SystemClock.elapsedRealtime()<kuPause)
            return new CoverResult(null,COVER_NONE);
        String prefix=tall?"extraPoster104":"extraWide104";
        String checked=prefix+"Checked";
        String[] types=tall?new String[]{"POSTER"}:new String[]{"WALLPAPER","STILL"};
        boolean failed=false;
        try{
            if(!info.optBoolean(checked)){
                String key=pkRead(true);
                java.util.HashSet<String> seen=new java.util.HashSet<>();
                for(String field:new String[]{"poster","posterSmall","backdrop","backdropSmall","wide0","wide1","wide2"})
                    seen.add(info.optString(field));
                int count=0;
                for(String type:types){
                    if(!mazeCurrent(scene)||Thread.currentThread().isInterrupted())return new CoverResult(null,COVER_NONE);
                    if(type.equals("WALLPAPER")&&info.optBoolean("wallpaperChecked104"))continue;
                    org.json.JSONArray images=kuJson(id+"/images?type="+type+"&page=1",key,scene).optJSONArray("items");
                    if(images==null)continue;
                    for(int j=0;j<images.length()&&count<5;j++){
                        org.json.JSONObject row=images.optJSONObject(j);if(row==null)continue;
                        String link=pkImage(row.optString("imageUrl"));
                        if(!link.isEmpty()&&seen.add(link))info.put(prefix+count++,link);
                    }
                    if(count>=5)break;
                }
                info.put(checked,true);
                if(mazeCurrent(scene))mazeSave(mazeFile("ku100|"+q.cacheId()),info.toString().getBytes("UTF-8"));
            }
            for(int j=0;j<5&&mazeCurrent(scene);j++){
                String link=info.optString(prefix+j);if(link.isEmpty())continue;
                try{
                    Bitmap pixels=coverBitmap(link,tall,COVER_KU,scene);
                    if(pixels!=null){
                        android.util.Log.i("RuFilmTV-DIAG","GALLERY_KU104_ALTERNATIVE name="+q.name+" id="+id+" tall="+tall+" index="+j);
                        return new CoverResult(pixels,COVER_KU,link);
                    }
                    failed=true;
                }catch(Exception badImage){failed=true;}
            }
        }catch(PkFailure failure){
            kuMessage=failure.getMessage();
            kuPause=android.os.SystemClock.elapsedRealtime()+(failure.code==401?3600000:failure.code==403?900000:failure.code==429?60000:15000);
            failed=true;
        }catch(Exception unavailable){failed=true;}
        return new CoverResult(null,failed?COVER_ERROR:COVER_NONE);
    }
    private CoverResult galleryRemoteCover(MazeQuery q,boolean tall,int scene,int source){''')
once('''            if(source==COVER_TMDB&&mazeCurrent(scene)&&!Thread.currentThread().isInterrupted()){''',
'''            if(source==COVER_KU&&info.optInt("id")>0&&mazeCurrent(scene)&&!Thread.currentThread().isInterrupted()){
                CoverResult alternative=galleryKuAlternative(q,tall,scene,info);
                if(alternative.bitmap!=null)return alternative;
                if(alternative.source==COVER_ERROR)failed=true;
            }
            if(source==COVER_TMDB&&mazeCurrent(scene)&&!Thread.currentThread().isInterrupted()){''')
# Recheck legacy failures once, not positive mappings or the entire cache.
once('''            if(source==COVER_NONE||source==COVER_ERROR){
                long ttl=source==COVER_NONE?6L*3600000:5L*60000;''',
'''            if(source==COVER_NONE||source==COVER_ERROR){
                if(q.domesticSeries()&&!row.optBoolean("checked104"))return null;
                long ttl=source==COVER_NONE?6L*3600000:5L*60000;''')
once('''            row.put("source",result.source).put("link",result.link);''',
'''            row.put("source",result.source).put("link",result.link).put("checked104",true);''')
# A retained view with failed artwork must be eligible on the next visit;
# the existing disk negative TTL prevents repeated provider traffic.
once('''                if(completed!=null)galleryCoverCompleted.put(completed,result.source);''',
'''                if(completed!=null&&result.bitmap!=null)galleryCoverCompleted.put(completed,result.source);''')
once('Подключённые онлайн-сервисы проверяются параллельно.','Подключённые онлайн-сервисы проверяются последовательно до первого подходящего изображения.')
p.write_text(s,encoding="utf-8")
