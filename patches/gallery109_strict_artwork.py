from pathlib import Path
import sys
p=Path(sys.argv[1])
s=p.read_text(encoding="utf-8")
def once(a,b):
    global s
    assert s.count(a)==1,("Gallery109 anchor",a[:150],s.count(a))
    s=s.replace(a,b,1)

# Legacy metadata/resolved URLs for multiword titles may contain a match
# accepted by the old prefix rule. Re-resolve once using the stricter rule.
# Actual image bytes remain in their URL-based cache. Single-word names,
# local artwork, settings and the missing-poster list retain their keys.
once('''        String cacheId(){return kind+"|"+normalized+"|"+year+"|"+channel;}''',
'''        String cacheId(){return kind+"|"+normalized+"|"+year+"|"+channel;}
        String strictArtCacheId(){
            return cacheId()+(normalized.contains(" ")?"|exact109":"");
        }''')
for prefix,count in [("commons100|",2),("show100|",1),("poisk100|",1),("ku100|",1),("tmdb100|",1),("bd1|",1),("resolved102|",1)]:
    old='"'+prefix+'"+q.cacheId()'
    assert s.count(old)==count,(prefix,s.count(old))
    s=s.replace(old,'"'+prefix+'"+q.strictArtCacheId()')
# Keep year information consistent across providers for a known release.
# A release year in the site's actual metadata is not a date in an episode URL.
once('''            return titleScore(candidate)>0&&(year.isEmpty()||premiered.startsWith(year+"-"));''',
'''            String expected=kuYear.isEmpty()?year:kuYear;
            return titleScore(candidate)==1000&&(expected.isEmpty()||premiered.startsWith(expected+"-"));''')
once('''        if(!q.year.isEmpty()&&!q.year.equals(String.valueOf(doc.optInt("year"))))return -1;''',
'''        String expected=q.kuYear.isEmpty()?q.year:q.kuYear;
        if(!expected.isEmpty()&&!expected.equals(String.valueOf(doc.optInt("year"))))return -1;''')
once('''            if(delta>1)return -5;''','''            if(delta!=0)return -5;''')
once('''                android.util.Log.i("RuFilmTV-DIAG","GALLERY_ART107_APPLIED name="+q.name+" source="+source+" tall="+tall);''',
'''                android.util.Log.i("RuFilmTV-DIAG","GALLERY_ART109_APPLIED name="+q.name+" source="+source+" tall="+tall+" match=exact");''')
p.write_text(s,encoding="utf-8")
