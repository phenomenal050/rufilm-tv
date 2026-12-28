from pathlib import Path
import sys
p=Path(sys.argv[1])
s=p.read_text(encoding="utf-8")
def once(a,b):
    global s
    assert s.count(a)==1,("Gallery107 anchor",a[:150],s.count(a))
    s=s.replace(a,b,1)
def section(a,b,new):
    global s
    assert s.count(a)==1,("Gallery107 section",a,s.count(a))
    i=s.index(a);j=s.index(b,i+len(a))
    s=s[:i]+new+s[j:]

# No title-specific overrides. Preserve the original positive resolved keys.
once("        final int kuKnownId;\n","")
section("            // Explicit, verified catalog identity, not a fuzzy match by name.",
        '            String station="";',
        "            kuYear=hint;\n")
once('        return mazeFile("ku100|"+q.cacheId()+(q.kuKnownId>0?"|verified106|"+q.kuKnownId:""));',
     '        return mazeFile("ku100|"+q.cacheId());')
once('        return "resolved102|"+q.cacheId()+"|"+tall+"|"+providers+(q.kuKnownId>0?"|verified106|"+q.kuKnownId:"");',
     '        return "resolved102|"+q.cacheId()+"|"+tall+"|"+providers;')
once('''        int[] galleryOnlineOrder=q.kuKnownId>0?new int[]{COVER_KU,COVER_TMDB,COVER_MAZE,COVER_PK}:
            new int[]{COVER_TMDB,COVER_KU,COVER_MAZE,COVER_PK};''',
     '        int[] galleryOnlineOrder={COVER_KU,COVER_TMDB,COVER_MAZE,COVER_PK};')

# Re-evaluate legacy metadata only when a successful resolved image could
# not be used. This leaves the existing disk image files and good mappings.
section('            if(q.domesticSeries()&&!info.optBoolean("checked105")){',
        '            if(info!=null&&(info.optInt("id")<1||tall||info.optBoolean("wideChecked"))){',
'''            if(q.domesticSeries()&&!info.optBoolean("checked107")){
                android.util.Log.i("RuFilmTV-DIAG","GALLERY_KU107_RECHECK name="+q.name+" oldId="+info.optInt("id"));
                info=null;
            }
            if(info!=null&&info.optInt("id")<1&&System.currentTimeMillis()-file.lastModified()>6L*3600000)info=null;
''')
once('if(q.domesticSeries()&&!row.optBoolean("checked105"))return null;',
     'if(!row.optBoolean("checked107"))return null;')
once('row.put("source",result.source).put("link",result.link).put("checked104",true).put("checked105",true);',
     'row.put("source",result.source).put("link",result.link).put("checked104",true).put("checked105",true).put("checked107",true);')
once('''        }catch(Exception unavailable){
            return mazeCurrent(scene)?new CoverResult(null,COVER_ERROR):null;
        }
    }
    private CoverResult gallerySaveResolved''',
'''        }catch(Exception unavailable){
            // A stale cached URL is not a terminal negative result.
            android.util.Log.i("RuFilmTV-DIAG","GALLERY_ART107_CACHE_RETRY name="+q.name+" error="+unavailable.getClass().getSimpleName());
            return null;
        }
    }
    private CoverResult gallerySaveResolved''')

# Search the domestic catalog, not the first global pages of namesakes.
# In the normal case one request suffices. Only on a miss try the explicit
# serial/miniseries types, then the USSR catalog or global keyword search.
section('                if(q.kuKnownId>0){',
        '                info=new org.json.JSONObject();',
'''                for(String term:q.searchNames()){
                    if(!mazeCurrent(scene))throw new java.io.InterruptedIOException();
                    if(q.domesticSeries()){
                        String filter="&countries=34&order=YEAR&type=ALL";
                        if(!q.kuYear.isEmpty()){
                            int y=Integer.parseInt(q.kuYear);
                            filter+="&yearFrom="+(y-1)+"&yearTo="+(y+1);
                        }
                        docs=normalizeKu(pkSearchFiltered(term,key,scene,true,1,filter));
                        match=galleryKuSelect(q,docs);
                        if(match==null&&docs.length()>=20){
                            org.json.JSONArray next=normalizeKu(pkSearchFiltered(term,key,scene,true,2,filter));
                            for(int j=0;j<next.length();j++)docs.put(next.opt(j));
                            match=galleryKuSelect(q,docs);
                        }
                        if(match==null){
                            for(String type:new String[]{"TV_SERIES","MINI_SERIES"}){
                                if(!mazeCurrent(scene))throw new java.io.InterruptedIOException();
                                org.json.JSONArray extra=normalizeKu(pkSearchFiltered(term,key,scene,true,1,filter.replace("type=ALL","type="+type)));
                                for(int j=0;j<extra.length();j++)docs.put(extra.opt(j));
                            }
                            match=galleryKuSelect(q,docs);
                        }
                        if(match==null&&(q.kuYear.isEmpty()||Integer.parseInt(q.kuYear)<=1992)){
                            docs=normalizeKu(pkSearchFiltered(term,key,scene,true,1,filter.replace("countries=34","countries=33")));
                            match=galleryKuSelect(q,docs);
                        }
                        if(match==null){
                            docs=normalizeKu(pkSearch(term,key,scene,true));
                            match=galleryKuSelect(q,docs);
                        }
                    }else{
                        docs=normalizeKu(pkSearch(term,key,scene,true));
                        match=galleryKuSelect(q,docs);
                    }
                    if(match!=null)break;
                }
''')
once('info.put("checked104",true).put("checked105",true);',
     'info.put("checked104",true).put("checked105",true).put("checked107",true);')
once('                    info.put("id",match.optInt("id"));\n                    for(String field:new String[]{"poster","backdrop"}){',
     '                    info.put("id",match.optInt("id")).put("year",match.optInt("year"));\n                    for(String field:new String[]{"poster","backdrop"}){')

# Skip the image-list request if the selected film already has a cover URL.
# If pixels subsequently fail validation, galleryKuAlternative handles it.
section('                // Try a small bounded set of actual landscape candidates.',
        '                info.put("wideChecked",true);',
        '')
once('''                android.util.Log.i("RuFilmTV-DIAG","GALLERY_KU_WIDE id="+id+" cover="+!info.optString("backdrop").isEmpty()+" alternatives="+count);''',
     '''                android.util.Log.i("RuFilmTV-DIAG","GALLERY_KU107_WIDE name="+q.name+" id="+id+" cover="+!info.optString("backdrop").isEmpty());''')
# Lazy fallback: each gallery type is tried and decoded before the next is
# requested. Avoid the old bug where five rejected images prevented STILL.
section('    private CoverResult galleryKuAlternative(MazeQuery q,boolean tall,int scene,org.json.JSONObject info){',
        '    private CoverResult galleryRemoteCover(MazeQuery q,boolean tall,int scene,int source){',
'''    private CoverResult galleryKuAlternative(MazeQuery q,boolean tall,int scene,org.json.JSONObject info){
        int id=info.optInt("id");
        if(id<=0||!mazeCurrent(scene)||!kuEnabled())return new CoverResult(null,COVER_NONE);
        boolean failed=false;
        String[] types=tall?new String[]{"POSTER"}:new String[]{"COVER","WALLPAPER","STILL"};
        java.util.HashSet<String> seen=new java.util.HashSet<>();
        for(String field:new String[]{"poster","posterSmall","backdrop","backdropSmall","wide0","wide1","wide2"})
            seen.add(info.optString(field));
        try{
            for(String type:types){
                if(!mazeCurrent(scene)||Thread.currentThread().isInterrupted())return new CoverResult(null,COVER_NONE);
                String field="gallery107_"+type;
                org.json.JSONArray links=info.optJSONArray(field);
                if(links==null){
                    if(android.os.SystemClock.elapsedRealtime()<kuPause)return new CoverResult(null,COVER_ERROR);
                    String key=pkRead(true);
                    org.json.JSONArray images=kuJson(id+"/images?type="+type+"&page=1",key,scene).optJSONArray("items");
                    links=new org.json.JSONArray();
                    if(images!=null)for(int j=0;j<images.length()&&links.length()<6;j++){
                        org.json.JSONObject row=images.optJSONObject(j);if(row==null)continue;
                        String link=pkImage(row.optString("imageUrl"));
                        if(!link.isEmpty()&&!seen.contains(link))links.put(link);
                    }
                    info.put(field,links);
                    if(mazeCurrent(scene))mazeSave(galleryKuMetadata(q),info.toString().getBytes("UTF-8"));
                }
                for(int j=0;j<links.length()&&mazeCurrent(scene);j++){
                    String link=pkImage(links.optString(j));if(link.isEmpty()||!seen.add(link))continue;
                    try{
                        Bitmap pixels=coverBitmap(link,tall,COVER_KU,scene);
                        if(pixels!=null){
                            android.util.Log.i("RuFilmTV-DIAG","GALLERY_KU107_ALTERNATIVE name="+q.name+" id="+id+" type="+type+" index="+j);
                            return new CoverResult(pixels,COVER_KU,link);
                        }
                    }catch(Exception badImage){failed=true;}
                }
            }
        }catch(PkFailure failure){
            kuMessage=failure.getMessage();
            kuPause=android.os.SystemClock.elapsedRealtime()+(failure.code==402?3600000:failure.code==401?3600000:failure.code==403?900000:failure.code==429?60000:15000);
            android.util.Log.w("RuFilmTV-DIAG","GALLERY_KU107_HTTP name="+q.name+" status="+failure.code);
            failed=true;
        }catch(Exception unavailable){failed=true;}
        return new CoverResult(null,failed?COVER_ERROR:COVER_NONE);
    }
''')
# Quota and search diagnostics, never log the API key.
once('super(providerName(ku)+(status==401?" · ключ отклонён":status==403?" · проверьте доступ и суточный лимит":',
     'super(providerName(ku)+(status==402?" · исчерпан лимит запросов":status==401?" · ключ отклонён":status==403?" · проверьте доступ и суточный лимит":')
once('''            kuMessage=failure.getMessage();
            long pause=failure.code==401?3600000:failure.code==403?900000:failure.code==429?60000:15000;''',
'''            kuMessage=failure.getMessage();
            long pause=failure.code==402?3600000:failure.code==401?3600000:failure.code==403?900000:failure.code==429?60000:15000;''')
once('''            int status=c.getResponseCode();
            if(status!=200)throw new PkFailure(status,ku);
            try(java.io.InputStream in=c.getInputStream()){
                return new org.json.JSONObject(new String(mazeBytes(in,1048576,scene),"UTF-8")).getJSONArray(ku?"items":"docs");''',
'''            int status=c.getResponseCode();
            if(ku)android.util.Log.i("RuFilmTV-DIAG","GALLERY_KU107_HTTP name="+name+" page="+page+" filter="+filter+" status="+status);
            if(status!=200)throw new PkFailure(status,ku);
            try(java.io.InputStream in=c.getInputStream()){
                return new org.json.JSONObject(new String(mazeBytes(in,1048576,scene),"UTF-8")).getJSONArray(ku?"items":"docs");''')
once('''        if(previous!=null)return previous;
        int[] galleryOnlineOrder''',
'''        if(previous!=null)return previous;
        android.util.Log.i("RuFilmTV-DIAG","GALLERY_ART107_SEARCH name="+q.name+" kind="+q.kind+" year="+q.kuYear+" tall="+tall);
        int[] galleryOnlineOrder''')
once('''            if(result.bitmap!=null)return gallerySaveResolved(resolvedKey,result,scene);
            if(result.source==COVER_ERROR)failed=true;''',
'''            if(result.bitmap!=null){
                android.util.Log.i("RuFilmTV-DIAG","GALLERY_ART107_APPLIED name="+q.name+" source="+source+" tall="+tall);
                return gallerySaveResolved(resolvedKey,result,scene);
            }
            if(result.source==COVER_ERROR)failed=true;''')
assert "kuKnownId" not in s
p.write_text(s,encoding="utf-8")
