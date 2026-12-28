from pathlib import Path
import sys
p=Path(sys.argv[1]);s=p.read_text(encoding='utf-8')
def once(a,b):
    global s
    assert s.count(a)==1, ('Gallery114 anchor', a[:150],s.count(a))
    s=s.replace(a,b,1)
once('''    private CoverResult galleryPortraitWide110(MazeQuery q,int scene,CoverResult miss){
        if(!mazeCurrent(scene)||Thread.currentThread().isInterrupted())return miss;
        CoverResult portrait=resolveCover(q,true,scene);''',r'''    // Only for a missing landscape and a punctuated series subtitle. The
    // parent show is accepted only after the provider confirms the full
    // title in its season list (or official AKA list). No prefix matching.
    private CoverResult galleryMazeFamily114(MazeQuery q,int scene){
        if(!q.domesticSeries()||!mazeEnabled||!mazeCurrent(scene))return null;
        String[] parts=q.name.split("\\.\\s+|\\s*:\\s*|\\s+[–—-]\\s+",2);
        if(parts.length!=2||mazeNormalize(parts[0]).length()<3||mazeNormalize(parts[1]).isEmpty())return null;
        try{
            java.io.File file=mazeFile("family114|"+q.strictArtCacheId());
            byte[] saved=mazeRead(file,8192,Long.MAX_VALUE,scene);
            org.json.JSONObject info=saved==null?null:new org.json.JSONObject(new String(saved,"UTF-8"));
            if(info==null||info.optInt("id")<=0&&artExpired111(file.lastModified())){
                info=new org.json.JSONObject();
                org.json.JSONArray rows=new org.json.JSONArray(new String(mazeDownload("https://api.tvmaze.com/search/shows?q="+Uri.encode(parts[0].trim()),1048576,scene),"UTF-8"));
                int checked=0;
                for(int i=0;i<rows.length()&&checked<2&&mazeCurrent(scene);i++){
                    org.json.JSONObject row=rows.optJSONObject(i),show=row==null?null:row.optJSONObject("show");
                    if(show==null||show.optInt("id")<=0||!mazeNormalize(parts[0]).equals(mazeNormalize(show.optString("name")))||!"Scripted".equalsIgnoreCase(show.optString("type")))continue;
                    org.json.JSONObject network=show.optJSONObject("network");
                    if(network==null)network=show.optJSONObject("webChannel");
                    org.json.JSONObject country=network==null?null:network.optJSONObject("country");
                    if(country==null||!galleryDomesticCountry(country.optString("code")))continue;
                    if(!q.channel.isEmpty()&&!q.channel.equals(mazeNormalize(network.optString("name"))))continue;
                    checked++;
                    int id=show.optInt("id");
                    org.json.JSONArray seasons=new org.json.JSONArray(new String(mazeDownload("https://api.tvmaze.com/shows/"+id+"/seasons",1048576,scene),"UTF-8"));
                    org.json.JSONObject season=null;
                    for(int j=0;j<seasons.length();j++){
                        org.json.JSONObject candidate=seasons.optJSONObject(j);
                        if(candidate==null||q.titleScore(candidate.optString("name"))!=1000)continue;
                        if(!q.kuYear.isEmpty()&&!candidate.optString("premiereDate").startsWith(q.kuYear+"-"))continue;
                        if(season!=null){season=null;break;}
                        season=candidate;
                    }
                    boolean confirmed=season!=null;
                    if(!confirmed&&q.kuYear.isEmpty()){
                        org.json.JSONArray aliases=new org.json.JSONArray(new String(mazeDownload("https://api.tvmaze.com/shows/"+id+"/akas",1048576,scene),"UTF-8"));
                        for(int j=0;j<aliases.length();j++){
                            org.json.JSONObject alias=aliases.optJSONObject(j);
                            if(alias!=null&&q.titleScore(alias.optString("name"))==1000){confirmed=true;break;}
                        }
                    }
                    if(!confirmed)continue;
                    // Prefer the matching season's own art, then verified parent art.
                    // If two parent identities are plausible, do not guess.
                    if(info.optInt("id")>0){info=new org.json.JSONObject();break;}
                    info.put("id",id);
                    org.json.JSONObject seasonImage=season==null?null:season.optJSONObject("image");
                    org.json.JSONObject showImage=show.optJSONObject("image");
                    if(seasonImage!=null)info.put("season",mazeImageUrl(seasonImage.optString("original")));
                    if(showImage!=null)info.put("poster",mazeImageUrl(showImage.optString("original")));
                    org.json.JSONArray images=new org.json.JSONArray(new String(mazeDownload("https://api.tvmaze.com/shows/"+id+"/images",1048576,scene),"UTF-8"));
                    info.put("wide",mazeLandscape(images));
                    android.util.Log.i("RuFilmTV-DIAG","GALLERY_ART114_FAMILY name="+q.name+" id="+id+" season="+(season==null?0:season.optInt("number")));
                }
                if(mazeCurrent(scene))mazeSave(file,info.toString().getBytes("UTF-8"));
            }
            if(info.optInt("id")<=0)return null;
            for(String field:new String[]{"season","wide","poster"}){
                String link=info.optString(field);
                if(link.isEmpty())continue;
                for(boolean tall:new boolean[]{false,true})try{
                    Bitmap bitmap=coverBitmap(link,tall,COVER_MAZE,scene);
                    if(bitmap!=null){
                        android.util.Log.i("RuFilmTV-DIAG","GALLERY_ART114_FAMILY_IMAGE name="+q.name+" role="+field+" tall="+tall);
                        return new CoverResult(bitmap,COVER_MAZE,link);
                    }
                }catch(Exception unavailable){if(!mazeCurrent(scene))return null;}
            }
        }catch(Exception unavailable){android.util.Log.i("RuFilmTV-DIAG","GALLERY_ART114_FAMILY_ERROR name="+q.name+" error="+unavailable.getClass().getSimpleName());}
        return null;
    }
    private CoverResult galleryPortraitWide110(MazeQuery q,int scene,CoverResult miss){
        if(!mazeCurrent(scene)||Thread.currentThread().isInterrupted())return miss;
        CoverResult portrait=galleryMazeFamily114(q,scene);
        if(portrait!=null&&portrait.bitmap!=null&&portrait.bitmap.getWidth()>portrait.bitmap.getHeight())
            return new CoverResult(portrait.bitmap,portrait.source);
        if(portrait==null)portrait=resolveCover(q,true,scene);''')
once('''                    layer.setImageBitmap(result.bitmap);
                    rememberCover(target.url,result.bitmap);''','''                    layer.setImageBitmap(result.bitmap);
                    if(!tall&&result.link.isEmpty())android.util.Log.i("RuFilmTV-DIAG","GALLERY_ART114_FALLBACK_DISPLAY name="+query.name+" source="+result.source+" size="+result.bitmap.getWidth()+"x"+result.bitmap.getHeight());
                    rememberCover(target.url,result.bitmap);''')
p.write_text(s,encoding='utf-8')
