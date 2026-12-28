from pathlib import Path
import sys
p=Path(sys.argv[1]);s=p.read_text(encoding='utf-8')
def once(a,b):
    global s
    assert s.count(a)==1, ('Gallery113 anchor', a[:150],s.count(a))
    s=s.replace(a,b,1)
once('''        String[] searchNames(){return new String[]{name};}''','''        String[] searchNames(){return new String[]{name};}
        String subtitleSearch113(){return domesticSeries()?GalleryArtworkNames.subtitleSearch(name):"";}''')
once('''                        docs=normalizeKu(pkSearchFiltered(term,key,scene,true,1,filter));
                        match=galleryKuSelect(q,docs);
                        if(match==null&&docs.length()>=20){''','''                        docs=normalizeKu(pkSearchFiltered(term,key,scene,true,1,filter));
                        match=galleryKuSelect(q,docs);
                        String base113=q.subtitleSearch113();
                        if(match==null&&!base113.isEmpty()){
                            // Search by the franchise name only to retrieve candidates.
                            // The original query (full title, country, type, year) is
                            // still used by galleryKuSelect; no prefix is accepted.
                            android.util.Log.i("RuFilmTV-DIAG","GALLERY_KU113_SUBTITLE name="+q.name+" query="+base113);
                            org.json.JSONArray extra=normalizeKu(pkSearchFiltered(base113,key,scene,true,1,filter));
                            match=galleryKuSelect(q,extra);
                            if(match==null&&extra.length()>=20){
                                org.json.JSONArray next=normalizeKu(pkSearchFiltered(base113,key,scene,true,2,filter));
                                for(int j=0;j<next.length();j++)extra.put(next.opt(j));
                                match=galleryKuSelect(q,extra);
                            }
                            if(match!=null)docs=extra;
                        }
                        if(match==null&&docs.length()>=20){''')
once('''            if(!galleryMetadataFresh108(info,file,tall))info=null;
            if(info!=null&&(info.optInt("id")<1||tall||info.optBoolean("wideChecked")''','''            if(!galleryMetadataFresh108(info,file,tall)||info.optInt("id")<1&&!q.subtitleSearch113().isEmpty()&&!info.optBoolean("subtitleSearch113"))info=null;
            if(info!=null&&(info.optInt("id")<1||tall||info.optBoolean("wideChecked")''')
once('''                info.put("checked104",true).put("checked105",true).put("checked107",true).put("checked108",true);''','''                info.put("checked104",true).put("checked105",true).put("checked107",true).put("checked108",true).put("subtitleSearch113",true);''')
once('''                if(!row.optBoolean("checked108"))return null;
                long ttl=source==COVER_NONE?ART_MISSING111:5L*60000;''','''                if(!row.optBoolean("checked108")||kuEnabled()&&!q.subtitleSearch113().isEmpty()&&!row.optBoolean("subtitleSearch113"))return null;
                long ttl=source==COVER_NONE?ART_MISSING111:5L*60000;''')
once('''row.put("source",result.source).put("link",result.link).put("checked104",true).put("checked105",true).put("checked107",true).put("checked108",true).put("tmdbPriority112",true);''','''row.put("source",result.source).put("link",result.link).put("checked104",true).put("checked105",true).put("checked107",true).put("checked108",true).put("tmdbPriority112",true).put("subtitleSearch113",true);''')
p.write_text(s,encoding='utf-8')
