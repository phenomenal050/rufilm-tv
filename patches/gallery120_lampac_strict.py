from pathlib import Path
import sys
p=Path(sys.argv[1])
s=p.read_text(encoding="utf-8")
def once(a,b):
    global s
    assert s.count(a)==1,("Gallery120 anchor",a[:140],s.count(a))
    s=s.replace(a,b,1)
# For episodic entries, prefer no external artwork to an unverified foreign namesake.
once('''        if(score!=1000||lampacIdentity(row).isEmpty())return -1;
        org.json.JSONObject release=row.optJSONObject("release");''','''        if(score!=1000||lampacIdentity(row).isEmpty())return -1;
        if(q.episodic()&&(!"tv".equals(type)||!galleryDomesticCountries(row.optJSONArray("countries")))){
            android.util.Log.i("RuFilmTV-DIAG","GALLERY_LAMPAC120_REJECT_ORIGIN_OR_TYPE name="+q.name);
            return -1;
        }
        org.json.JSONObject release=row.optJSONObject("release");''')
once('''            if(delta>1&&(year>0||kpYear>0))return -1;
            rank+=delta==0?100:delta==1?50:0;''','''            if(q.episodic()&&delta!=0)return -1;
            if(delta>1&&(year>0||kpYear>0))return -1;
            rank+=delta==0?100:delta==1?50:0;''')
# Do not trust previously cached Lampac identity/role/positive mappings.
for old,new in [("lampac118|","lampac120|"),("lampac118role|","lampac120role|"),
                ("lampacPriority117|","lampacPriority120|"),("|lampac118=","|lampac120=")]:
    assert old in s,("Gallery120 namespace",old)
    s=s.replace(old,new)
# Old resolved records outside the new dedicated namespace cannot bypass validation.
once('''            }else if(source==COVER_LAMPAC&&lampacEnabled()&&!link.isEmpty()){
                image=cacheOnly?galleryCachedPixels119(link,tall,scene):lampacBitmap(link,tall,scene);''','''            }else if(source==COVER_LAMPAC&&lampacEnabled()&&!link.isEmpty()){
                if(!key.startsWith("lampacPriority120|"))return null;
                image=cacheOnly?galleryCachedPixels119(link,tall,scene):lampacBitmap(link,tall,scene);''')
p.write_text(s,encoding="utf-8")
