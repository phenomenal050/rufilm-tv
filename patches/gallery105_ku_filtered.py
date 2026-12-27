from pathlib import Path
import sys
p=Path(sys.argv[1])
s=p.read_text(encoding="utf-8")
def once(a,b):
    global s
    assert s.count(a)==1,("Gallery105 anchor",a[:150],s.count(a))
    s=s.replace(a,b,1)
def section(a,b,new):
    global s
    assert s.count(a)==1,("Gallery105 section",a,s.count(a))
    i=s.index(a);j=s.index(b,i+len(a));s=s[:i]+new+s[j:]

# Restrict the provider search before pagination; the first 40 global hits
# can omit the Russian series entirely. Keep the existing country/type checks.
once('''    private org.json.JSONArray pkSearchPage(String name,String key,int scene,boolean ku,int page) throws Exception{
        String endpoint=ku?KU_SEARCH.replace("page=1","page="+Math.max(1,Math.min(2,page))):PK_SEARCH;''',
'''    private org.json.JSONArray pkSearchPage(String name,String key,int scene,boolean ku,int page) throws Exception{
        return pkSearchFiltered(name,key,scene,ku,page,"");
    }
    private org.json.JSONArray pkSearchFiltered(String name,String key,int scene,boolean ku,int page,String filter) throws Exception{
        String endpoint=ku?KU_SEARCH.replace("page=1","page="+Math.max(1,Math.min(2,page))).replace("&keyword=",filter+"&keyword="):PK_SEARCH;''')
once('''        final String name,normalized,year,kind,channel,rawTitle,kuYear;''',
'''        final String name,normalized,year,kind,channel,rawTitle,kuYear;
        final int kuKnownId;''')
once('''            kuYear=hint;''',
'''            // Explicit, verified catalog identity, not a fuzzy match by name.
            // Scope to the 2026 RuFilm episode URLs so older namesakes remain distinct.
            String path=url==null?"":url.toLowerCase(java.util.Locale.ROOT);
            kuKnownId="series".equals(kind)&&"телохранитель".equals(mazeNormalize(clean))&&
                path.matches(".*[/]serials[/]telohranitel-.*-2026-smotret-onlajn[.]html(?:[?#].*)?")
                &&(hint.isEmpty()||"2026".equals(hint))?9332549:0;
            kuYear=kuKnownId>0?"2026":hint;''')
# Only re-evaluate a legacy KU mapping if it did not supply the requested
# format or contradicts the explicitly verified series identity. Resolved
# positive images still use the existing galleryReadResolved path.
once('''            if(info.optInt("id")<1&&(!info.optBoolean("checked104")&&q.domesticSeries()||
                System.currentTimeMillis()-file.lastModified()>6L*3600000))info=null;''',
'''            if(q.domesticSeries()&&!info.optBoolean("checked105")){
                boolean candidate=info.optInt("id")>0&&(tall?
                    !info.optString("poster").isEmpty()||!info.optString("posterSmall").isEmpty():
                    !info.optString("backdrop").isEmpty()||!info.optString("wide0").isEmpty()||
                    !info.optString("wide1").isEmpty()||!info.optString("wide2").isEmpty()||
                    !info.optString("extraWide1040").isEmpty());
                if(!candidate||q.kuKnownId>0&&q.kuKnownId!=info.optInt("id"))info=null;
            }
            if(info!=null&&info.optInt("id")<1&&(!info.optBoolean("checked104")&&q.domesticSeries()||
                System.currentTimeMillis()-file.lastModified()>6L*3600000))info=null;''')
once('''                for(String term:q.searchNames()){
                    docs=normalizeKu(pkSearch(term,key,scene,true));
                    match=galleryKuSelect(q,docs);
                    if(match==null&&q.domesticSeries()&&docs.length()>=20&&mazeCurrent(scene)){
                        org.json.JSONArray next=normalizeKu(pkSearchPage(term,key,scene,true,2));
                        for(int j=0;j<next.length();j++)docs.put(next.opt(j));
                        match=galleryKuSelect(q,docs);
                    }
                    if(match!=null)break;
                }
                info=new org.json.JSONObject();
                info.put("checked104",true);''',
'''                for(String term:q.searchNames()){
                    if(q.domesticSeries()){
                        String filter="&countries=34&order=YEAR&type=ALL";
                        if(!q.kuYear.isEmpty()){
                            int y=Integer.parseInt(q.kuYear);
                            filter+="&yearFrom="+(y-1)+"&yearTo="+(y+1);
                        }
                        docs=normalizeKu(pkSearchFiltered(term,key,scene,true,1,filter));
                        match=galleryKuSelect(q,docs);
                        if(match==null&&docs.length()>=20&&mazeCurrent(scene)){
                            org.json.JSONArray next=normalizeKu(pkSearchFiltered(term,key,scene,true,2,filter));
                            for(int j=0;j<next.length();j++)docs.put(next.opt(j));
                            match=galleryKuSelect(q,docs);
                        }
                        // Known current episode identity can be checked by ID
                        // if the search index omitted it. Verify provider data.
                        if(q.kuKnownId>0&&(match==null||match.optInt("id")!=q.kuKnownId)&&mazeCurrent(scene)){
                            try{
                                org.json.JSONObject detail=kuJson(String.valueOf(q.kuKnownId),key,scene);
                                org.json.JSONObject exact=normalizeKu(new org.json.JSONArray().put(detail)).optJSONObject(0);
                                match=exact!=null&&exact.optInt("id")==q.kuKnownId&&
                                    galleryKuScore(q,exact)>=0&&q.kuYear.equals(String.valueOf(exact.optInt("year")))&&
                                    q.titleScore(exact.optString("name"))>=1000?exact:null;
                                android.util.Log.i("RuFilmTV-DIAG","GALLERY_KU105_DIRECT name="+q.name+" id="+q.kuKnownId+" verified="+(match!=null));
                            }catch(PkFailure failure){
                                if(failure.code!=404)throw failure;
                                match=null;
                            }
                        }
                        // Keep support for Soviet productions if no Russian match.
                        if(match==null&&q.kuKnownId==0&&mazeCurrent(scene)&&
                            (q.kuYear.isEmpty()||Integer.parseInt(q.kuYear)<=1992)){
                            String soviet=filter.replace("countries=34","countries=33");
                            docs=normalizeKu(pkSearchFiltered(term,key,scene,true,1,soviet));
                            match=galleryKuSelect(q,docs);
                        }
                        android.util.Log.i("RuFilmTV-DIAG","GALLERY_KU105_FILTERED name="+q.name+" year="+q.kuYear+
                            " id="+(match==null?0:match.optInt("id")));
                    }else{
                        docs=normalizeKu(pkSearch(term,key,scene,true));
                        match=galleryKuSelect(q,docs);
                    }
                    if(match!=null||q.kuKnownId>0)break;
                }
                info=new org.json.JSONObject();
                info.put("checked104",true).put("checked105",true);''')
once('''                if(q.domesticSeries()&&!row.optBoolean("checked104"))return null;''',
'''                if(q.domesticSeries()&&!row.optBoolean("checked105"))return null;''')
once('''            row.put("source",result.source).put("link",result.link).put("checked104",true);''',
'''            row.put("source",result.source).put("link",result.link).put("checked104",true).put("checked105",true);''')
p.write_text(s,encoding="utf-8")
