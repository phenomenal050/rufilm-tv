from pathlib import Path
import sys
p=Path(sys.argv[1]);s=p.read_text(encoding="utf-8")
def once(a,b):
    global s
    assert s.count(a)==1,("Gallery149 anchor",a[:120],s.count(a))
    s=s.replace(a,b,1)
# Permit an earlier premiere for episodic content, never a future premiere.
once('        String strictArtCacheId(){','''        boolean artYear149(String expected,String actual){
            if(expected.isEmpty()||expected.equals(actual))return true;
            if(!episodic())return false;
            try{
                int e=Integer.parseInt(expected),a=Integer.parseInt(actual);
                return a>=1900&&a<=e;
            }catch(Exception invalid){return actual.isEmpty()||"0".equals(actual);}
        }
        String strictArtCacheId(){''')
s=s.replace('return cacheId()+(normalized.contains(" ")?"|exact109":"");','return cacheId()+"|year149"+(normalized.contains(" ")?"|exact109":"");')
s=s.replace('expected.isEmpty()||premiered.startsWith(expected+"-")','artYear149(expected,premiered.length()>=4?premiered.substring(0,4):"")')
s=s.replace('!expected.isEmpty()&&!expected.equals(String.valueOf(doc.optInt("year")))','!q.artYear149(expected,String.valueOf(doc.optInt("year")))')
s=s.replace('if(delta!=0)return -5;','if(delta!=0&&!q.episodic())return -5;')
s=s.replace('if(q.episodic()&&delta!=0)return -1;','if(q.episodic()&&delta!=0&&year>0&&kpYear>0&&year>kpYear)return -1;')
s=s.replace('if(delta>1&&(year>0||kpYear>0))return -1;','if(!q.episodic()&&delta>1&&(year>0||kpYear>0))return -1;')
# A provider exception cannot abort the remaining ordered search.
once('            CoverResult result;\n            if(source==COVER_LAMPAC){','''            CoverResult result;
            android.util.Log.i("RuFilmTV-DIAG","GALLERY_ART149_TRY name="+q.name+" source="+source+" tall="+tall);
            try{
            if(source==COVER_LAMPAC){''')
once('            if(result.bitmap!=null)return gallerySaveResolved(resolvedKey,result,scene);\n            if(result.source==COVER_ERROR)failed=true;','''            }catch(Exception unavailable){
                failed=true;
                android.util.Log.w("RuFilmTV-DIAG","GALLERY_ART149_ERROR name="+q.name+" source="+source,unavailable);
                continue;
            }
            if(result!=null&&result.bitmap!=null)return gallerySaveResolved(resolvedKey,result,scene);
            if(result==null){failed=true;continue;}
            if(result.source==COVER_ERROR)failed=true;''')
# New lookup metadata, keep URL-based image bytes.
s=s.replace("lampac120|","lampac149|").replace("lampac120role|","lampac149role|").replace("lampacPriority120|","lampacPriority149|").replace("resolved148|","resolved149|")
p.write_text(s,encoding="utf-8")
