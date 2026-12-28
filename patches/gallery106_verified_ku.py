from pathlib import Path
import sys
p=Path(sys.argv[1])
s=p.read_text(encoding="utf-8")
def once(a,b):
    global s
    assert s.count(a)==1,("Gallery106 anchor",a[:150],s.count(a))
    s=s.replace(a,b,1)

# A verified episode identity must not share negative metadata with namesakes.
# All other catalog entries keep their current cache keys.
once('''            kuKnownId="series".equals(kind)&&"телохранитель".equals(mazeNormalize(clean))&&
                path.matches(".*[/]serials[/]telohranitel-.*-2026-smotret-onlajn[.]html(?:[?#].*)?")
                &&(hint.isEmpty()||"2026".equals(hint))?9332549:0;''',
'''            kuKnownId="series".equals(kind)&&"телохранитель".equals(mazeNormalize(clean))&&
                path.matches(".*[/]serials[/]telohranitel(?:-.*)?-2026(?:-.*)?[.]html(?:[?#].*)?")
                &&(hint.isEmpty()||"2026".equals(hint))?9332549:0;
            if("series".equals(kind)&&"телохранитель".equals(mazeNormalize(clean)))
                android.util.Log.i("RuFilmTV-DIAG","GALLERY_KU106_IDENTITY name="+clean+" path="+path+
                    " hint="+hint+" id="+kuKnownId);''')
once('''        return "resolved102|"+q.cacheId()+"|"+tall+"|"+providers;''',
'''        return "resolved102|"+q.cacheId()+"|"+tall+"|"+providers+(q.kuKnownId>0?"|verified106|"+q.kuKnownId:"");''')
# Use the same metadata file for lookup and alternative images.
once('''    private org.json.JSONObject kuLookup(MazeQuery q,boolean tall,int scene)throws Exception{
        java.io.File file=mazeFile("ku100|"+q.cacheId());''',
'''    private java.io.File galleryKuMetadata(MazeQuery q)throws Exception{
        return mazeFile("ku100|"+q.cacheId()+(q.kuKnownId>0?"|verified106|"+q.kuKnownId:""));
    }
    private org.json.JSONObject kuLookup(MazeQuery q,boolean tall,int scene)throws Exception{
        java.io.File file=galleryKuMetadata(q);''')
once('''                if(mazeCurrent(scene))mazeSave(mazeFile("ku100|"+q.cacheId()),info.toString().getBytes("UTF-8"));''',
'''                if(mazeCurrent(scene))mazeSave(galleryKuMetadata(q),info.toString().getBytes("UTF-8"));''')
# Do not run a generic keyword search before the exact ID lookup. In particular
# a failed search request or a namesake cannot prevent the verified request.
once('''                for(String term:q.searchNames()){
                    if(q.domesticSeries()){
                        String filter="&countries=34&order=YEAR&type=ALL";''',
'''                if(q.kuKnownId>0){
                    android.util.Log.i("RuFilmTV-DIAG","GALLERY_KU106_REQUEST name="+q.name+" id="+q.kuKnownId+" tall="+tall);
                    org.json.JSONObject detail=kuJson(String.valueOf(q.kuKnownId),key,scene);
                    docs=normalizeKu(new org.json.JSONArray().put(detail));
                    org.json.JSONObject exact=docs.optJSONObject(0);
                    match=exact!=null&&exact.optInt("id")==q.kuKnownId&&galleryKuScore(q,exact)>=0&&
                        q.kuYear.equals(String.valueOf(exact.optInt("year")))&&
                        q.titleScore(exact.optString("name"))>=1000?exact:null;
                    android.util.Log.i("RuFilmTV-DIAG","GALLERY_KU106_DETAIL id="+q.kuKnownId+
                        " title="+detail.optString("nameRu")+" year="+detail.optInt("year")+
                        " type="+detail.optString("type")+" countries="+detail.optJSONArray("countries")+
                        " cover="+!detail.optString("coverUrl").isEmpty()+" verified="+(match!=null));
                }
                for(String term:q.kuKnownId>0?new String[0]:q.searchNames()){
                    if(q.domesticSeries()){
                        String filter="&countries=34&order=YEAR&type=ALL";''')
# Only for the confirmed episode, try KU before generic online providers.
# Local art/pack and valid resolved metadata retain their original priority.
once('''        for(int source:new int[]{COVER_TMDB,COVER_KU,COVER_MAZE,COVER_PK}){''',
'''        int[] galleryOnlineOrder=q.kuKnownId>0?new int[]{COVER_KU,COVER_TMDB,COVER_MAZE,COVER_PK}:
            new int[]{COVER_TMDB,COVER_KU,COVER_MAZE,COVER_PK};
        for(int source:galleryOnlineOrder){''')
p.write_text(s,encoding="utf-8")
