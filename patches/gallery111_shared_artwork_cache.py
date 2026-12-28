from pathlib import Path
import sys
p=Path(sys.argv[1])
s=p.read_text(encoding="utf-8")
def once(a,b):
    global s
    assert s.count(a)==1,("Gallery111 anchor",a[:150],s.count(a))
    s=s.replace(a,b,1)

# Two independent titles can make progress, with one resolver per identity.
once("private final java.util.concurrent.ExecutorService mazePool=java.util.concurrent.Executors.newSingleThreadExecutor();",
     "private final java.util.concurrent.ExecutorService mazePool=java.util.concurrent.Executors.newFixedThreadPool(2);")
once("private long mazeNextQuery,mazeRetry;",
     "private long mazeNextQuery; private volatile long mazeRetry;\n    private final Object mazeRateLock111=new Object();")
once('''            if(mazeNextQuery>now)Thread.sleep(mazeNextQuery-now);
            mazeNextQuery=android.os.SystemClock.elapsedRealtime()+550;''',
'''            long delay;
            synchronized(mazeRateLock111){
                long start=Math.max(now,mazeNextQuery);
                mazeNextQuery=start+550;delay=start-now;
            }
            if(delay>0)Thread.sleep(delay);''')

# Episode suffixes are already removed by GalleryArtworkNames.searchTitle.
# A series uses one title/year identity regardless of the channel metadata
# attached to a particular episode. Keep existing keys for the usual case.
once('''        String strictArtCacheId(){
            return cacheId()+(normalized.contains(" ")?"|exact109":"");
        }''',
'''        String strictArtCacheId(){
            return (domesticSeries()?kind+"|"+normalized+"|"+kuYear+"|":cacheId())+
                (normalized.contains(" ")?"|exact109":"");
        }
        String previousArtCacheId(){
            return cacheId()+(normalized.contains(" ")?"|exact109":"");
        }''')
once('''        String[] searchNames(){return GalleryArtworkNames.searchTerms(name,episodic());}''',
'''        String[] searchNames(){return new String[]{name};}''')

# Positive identity and URL records stay until ordinary cache eviction.
# A missing image role does not invalidate the matching film/series.
a=s.index("    private static boolean galleryMetadataFresh108(")
b=s.index("    private CoverResult galleryRemoteCover(",a)
s=s[:a]+'''    private static final long ART_MISSING111=6L*3600000;
    private static boolean galleryMetadataFresh108(org.json.JSONObject row,java.io.File file,boolean tall){
        if(row==null)return false;
        if(row.optInt("id")>0)return true;
        long age=System.currentTimeMillis()-file.lastModified();
        return row.optBoolean("checked108")&&age>=0&&age<ART_MISSING111;
    }
    private static boolean artExpired111(long timestamp){
        long age=System.currentTimeMillis()-timestamp;
        return age<0||age>=ART_MISSING111;
    }
'''+s[b:]
for a,b in [
("mazeRead(file,4096,7L*86400000,scene)","mazeRead(file,4096,Long.MAX_VALUE,scene)"),
("mazeRead(file,12288,14L*86400000,scene)","mazeRead(file,12288,Long.MAX_VALUE,scene)"),
("mazeRead(file,32768,14L*86400000,scene)","mazeRead(file,32768,Long.MAX_VALUE,scene)"),
("mazeRead(file,12288,7L*86400000,scene)","mazeRead(file,12288,Long.MAX_VALUE,scene)")]:
    # There are two 12288/14-day readers (PK and BD); preserving both
    # cached identities is harmless, but no BD selection code is changed.
    assert a in s,a
    s=s.replace(a,b)
once('''            if(info!=null&&(info.optInt("id")<1||tall||info.optBoolean("wideChecked"))){''',
'''            if(info!=null&&(info.optInt("id")<1||tall||info.optBoolean("wideChecked")&&
               (!info.optString("backdrop").isEmpty()||!artExpired111(info.optLong("wideCheckedAt",file.lastModified()))))){''')
once('''            if(id>0&&!tall&&!info.optBoolean("wideChecked")){''',
'''            if(id>0&&!tall&&(!info.optBoolean("wideChecked")||
                info.optString("backdrop").isEmpty()&&artExpired111(info.optLong("wideCheckedAt",file.lastModified())))){''')
once('''                info.put("wideChecked",true);''',
'''                info.put("wideChecked",true).put("wideCheckedAt",System.currentTimeMillis());''')
once('''                if(links==null){
                    if(android.os.SystemClock.elapsedRealtime()<kuPause)''',
'''                if(links==null||links.length()==0&&artExpired111(info.optLong(field+"_at",galleryKuMetadata(q).lastModified()))){
                    if(android.os.SystemClock.elapsedRealtime()<kuPause)''')
once('''                    info.put(field,links);''',
'''                    info.put(field,links).put(field+"_at",System.currentTimeMillis());''')
once('''        if(id>0&&!info.has("wide")&&(!tall||info.optString("poster").isEmpty())){''',
'''        if(id>0&&(!info.has("wide")||info.optString("wide").isEmpty()&&
            artExpired111(info.optLong("imagesAt111",file.lastModified())))&&(!tall||info.optString("poster").isEmpty())){''')
once('''            info.put("wide",mazeLandscape(images));''',
'''            info.put("wide",mazeLandscape(images)).put("imagesAt111",System.currentTimeMillis());''')
once('''(!result.optBoolean("checked108")||System.currentTimeMillis()-file.lastModified()>15L*60000)''',
'''(!result.optBoolean("checked108")||artExpired111(file.lastModified()))''')

# Reuse an earlier, exact-name KU/PK mapping only if its saved identity
# and actual saved artwork URL agree. Do not reintroduce the prefix bug.
once('''    private CoverResult galleryReadResolved(String key,MazeQuery q,boolean tall,int scene){''',
'''    private CoverResult galleryOldExact111(MazeQuery q,boolean tall,int scene,String target){
        if(!q.domesticSeries()||!mazeCurrent(scene))return null;
        String[] ids={q.previousArtCacheId(),q.cacheId()};
        for(String oldId:ids)try{
            String oldKey=target.replace(q.strictArtCacheId(),oldId);
            if(oldKey.equals(target))continue;
            byte[] mapping=mazeRead(mazeFile(oldKey),8192,Long.MAX_VALUE,scene);
            if(mapping==null)continue;
            org.json.JSONObject row=new org.json.JSONObject(new String(mapping,"UTF-8"));
            int source=row.optInt("source");
            if(source!=COVER_KU&&source!=COVER_PK)continue;
            String link=row.optString("link");
            if(link.isEmpty())continue;
            byte[] meta=mazeRead(mazeFile((source==COVER_KU?"ku100|":"poisk100|")+oldId),32768,Long.MAX_VALUE,scene);
            if(meta==null)continue;
            org.json.JSONObject known=new org.json.JSONObject(new String(meta,"UTF-8"));
            if(known.optInt("id")<=0||q.titleScore(known.optString("name"))!=1000||
               !q.kuYear.isEmpty()&&!q.kuYear.equals(String.valueOf(known.optInt("year"))))continue;
            boolean verified=false;
            for(String field:tall?new String[]{"poster","posterSmall"}:new String[]{"backdrop","backdropSmall","wide0","wide1","wide2"})
                if(link.equals(known.optString(field)))verified=true;
            for(String type:tall?new String[]{"POSTER"}:new String[]{"COVER","WALLPAPER","STILL"}){
                org.json.JSONArray links=known.optJSONArray("gallery107_"+type);
                if(links!=null)for(int j=0;j<links.length();j++)if(link.equals(links.optString(j)))verified=true;
            }
            if(!verified)continue;
            CoverResult old=galleryReadResolved(oldKey,q,tall,scene);
            if(old!=null&&old.bitmap!=null){
                android.util.Log.i("RuFilmTV-DIAG","GALLERY_ART111_RESTORED name="+q.name+" id="+known.optInt("id"));
                return gallerySaveResolved(target,old,scene);
            }
        }catch(Exception ignored){}
        return null;
    }
    private CoverResult galleryReadResolved(String key,MazeQuery q,boolean tall,int scene){''')
once('''            byte[] bytes=mazeRead(file,8192,7L*86400000,scene);
            if(bytes==null||!mazeCurrent(scene))return null;''',
'''            byte[] bytes=mazeRead(file,8192,Long.MAX_VALUE,scene);
            if(bytes==null||!mazeCurrent(scene))return null;''')
once('''                long ttl=source==COVER_NONE?15L*60000:5L*60000;''',
'''                long ttl=source==COVER_NONE?ART_MISSING111:5L*60000;''')
once('''            if(image==null){file.delete();return null;}
            android.util.Log.i("RuFilmTV-DIAG","GALLERY_ART102_REUSED source="+source+" tall="+tall);''',
'''            if(image==null)return null;
            android.util.Log.i("RuFilmTV-DIAG","GALLERY_ART111_REUSED name="+q.name+" source="+source+" tall="+tall);''')
once('''            org.json.JSONObject row=new org.json.JSONObject();
            row.put("source",result.source).put("link",result.link)''',
'''            if(result.bitmap==null){
                byte[] prior=mazeRead(mazeFile(key),8192,Long.MAX_VALUE,scene);
                if(prior!=null&&!new org.json.JSONObject(new String(prior,"UTF-8")).optString("link").isEmpty())return result;
            }
            org.json.JSONObject row=new org.json.JSONObject();
            row.put("source",result.source).put("link",result.link)''')
# Accept a smaller genuine portrait if it is all an exactly matched provider
# has. Never stretch it or use it as an original wide image.
once('''tall?w>=240&&h>=360&&w/(float)h>=.55f&&w/(float)h<=.80f''',
'''tall?w>=120&&h>=180&&w/(float)h>=.45f&&w/(float)h<=.90f''')
once('''        if(original==null||original.isRecycled()||original.getWidth()>=original.getHeight()||!mazeCurrent(scene))return miss;''',
'''        if(original==null||original.isRecycled()||original.getWidth()>=original.getHeight()||!mazeCurrent(scene)){
            android.util.Log.i("RuFilmTV-DIAG","GALLERY_ART111_NO_PORTRAIT name="+q.name+" source="+portrait.source);
            return miss;
        }''')

# Serialize same-title metadata reads/writes across portrait and wide work.
# Share completed results for all episode cards; weak bitmap references
# avoid increasing the existing image memory budget.
once('''    private CoverResult resolveCover(MazeQuery q,boolean tall,int scene){
        Bitmap local=personalArtwork''',
'''    private final Object[] artLocks111=new Object[64];
    {
        for(int i=0;i<artLocks111.length;i++)artLocks111[i]=new Object();
    }
    private static final class ArtMemo111{
        final java.lang.ref.WeakReference<Bitmap> image;
        final int source;
        final String link;
        final long until;
        final boolean miss;
        ArtMemo111(CoverResult result,long ttl){
            image=new java.lang.ref.WeakReference<>(result.bitmap);
            source=result.source;link=result.link;miss=result.bitmap==null;
            until=System.currentTimeMillis()+ttl;
        }
        CoverResult read(){
            Bitmap bitmap=image.get();
            if(System.currentTimeMillis()>until||!miss&&(bitmap==null||bitmap.isRecycled()))return null;
            return new CoverResult(bitmap,source,link);
        }
    }
    private final android.util.LruCache<String,ArtMemo111> artMemo111=new android.util.LruCache<>(256);
    private CoverResult resolveCover(MazeQuery q,boolean tall,int scene){
        String id=q.strictArtCacheId();
        String key=galleryResolvedKey(q,tall)+"|pack="+packEnabled()+"|stamp="+GalleryArtworkStore.stamp(this);
        synchronized(artLocks111[(id.hashCode()&0x7fffffff)%artLocks111.length]){
            if(!mazeCurrent(scene))return new CoverResult(null,COVER_NONE);
            ArtMemo111 memo=artMemo111.get(key);
            CoverResult found=memo==null?null:memo.read();
            if(found!=null)return found;
            CoverResult result=resolveCoverOnce111(q,tall,scene);
            if(mazeCurrent(scene)){
                long ttl=result.bitmap==null?(result.source==COVER_ERROR?5L*60000:ART_MISSING111):
                    result.link.isEmpty()&&!tall?ART_MISSING111:365L*86400000;
                artMemo111.put(key,new ArtMemo111(result,ttl));
            }
            return result;
        }
    }
    private CoverResult resolveCoverOnce111(MazeQuery q,boolean tall,int scene){
        Bitmap local=personalArtwork''')
once('''        if(previous!=null)return !tall&&previous.bitmap==null?galleryPortraitWide110(q,scene,previous):previous;
        android.util.Log.i("RuFilmTV-DIAG","GALLERY_ART107_SEARCH''',
'''        if(previous==null||previous.bitmap==null){
            CoverResult restored=galleryOldExact111(q,tall,scene,resolvedKey);
            if(restored!=null)return restored;
        }
        if(previous!=null)return !tall&&previous.bitmap==null?galleryPortraitWide110(q,scene,previous):previous;
        android.util.Log.i("RuFilmTV-DIAG","GALLERY_ART107_SEARCH''')
# One job, many episode-card subscribers. All view bookkeeping stays
# on the UI thread, while image resolving runs in the two-worker pool.
a=s.index("    private void requestCover(ImageView view,int scene,String title,String url,String meta,boolean tall){")
b=s.index("\n    private static final String PACK_URL",a)
s=s[:a]+'''    private static final class ArtWaiter111{
        final java.lang.ref.WeakReference<ImageView> view;
        final String url;
        ArtWaiter111(ImageView view,String url){this.view=new java.lang.ref.WeakReference<>(view);this.url=url;}
    }
    private final java.util.HashMap<String,java.util.ArrayList<ArtWaiter111>> artWaiters111=new java.util.HashMap<>();
    private void requestCover(ImageView view,int scene,String title,String url,String meta,boolean tall){
        MazeQuery query=new MazeQuery(title,url,meta);
        String ticket=scene+"|"+galleryResolvedKey(query,tall);
        java.util.ArrayList<ArtWaiter111> waiting=artWaiters111.get(ticket);
        if(waiting!=null){
            waiting.add(new ArtWaiter111(view,url));
            android.util.Log.i("RuFilmTV-DIAG","GALLERY_ART111_JOIN name="+query.name+" tall="+tall);
            return;
        }
        waiting=new java.util.ArrayList<>();
        waiting.add(new ArtWaiter111(view,url));
        artWaiters111.put(ticket,waiting);
        mazePool.execute(()->{
            CoverResult value=new CoverResult(null,COVER_NONE);
            try{if(mazeCurrent(scene))value=resolveCover(query,tall,scene);}
            catch(Exception unavailable){value=new CoverResult(null,COVER_ERROR);}
            final CoverResult result=value;
            runOnUiThread(()->{
                java.util.ArrayList<ArtWaiter111> targets=artWaiters111.remove(ticket);
                if(targets==null||!mazeCurrent(scene)||isDestroyed())return;
                for(ArtWaiter111 target:targets){
                    ImageView layer=target.view.get();
                    if(layer==null||!layer.isAttachedToWindow())continue;
                    if(tall)recordCover(target.url,result.source);
                    if(result.bitmap==null)continue;
                    galleryCoverCompleted.put(layer,result.source);
                    layer.setImageBitmap(result.bitmap);
                    rememberCover(target.url,result.bitmap);
                }
            });
        });
    }
''' + s[b:]
once('''                posterMemory.evictAll();catalogSnapshots.evictAll();''',
'''                posterMemory.evictAll();artMemo111.evictAll();catalogSnapshots.evictAll();''')
# Do not let the 6-hour miss cache suppress the first portrait fallback
# permanently; it is still re-resolved from the already-known portrait.
p.write_text(s,encoding="utf-8")
