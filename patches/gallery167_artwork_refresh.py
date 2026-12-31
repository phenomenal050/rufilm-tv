"""Gallery167: responsive site thumbnails, bounded next-page prefetch and manual artwork refresh."""
from pathlib import Path
import sys
p=Path(sys.argv[1]);s=p.read_text(encoding="utf-8")
def once(a,b):
    global s
    assert s.count(a)==1,("Gallery167 anchor",a[:160],s.count(a))
    s=s.replace(a,b,1)

# Keep online metadata concurrency bounded; the TV needs enough resources
# for the native UI. The independent site pool handles original thumbnails.
once('gallerySitePool119 = Executors.newFixedThreadPool(4);',
     'gallerySitePool119 = Executors.newFixedThreadPool(6);')
once('galleryCachePool119 = Executors.newFixedThreadPool(2);',
     '''galleryCachePool119 = Executors.newFixedThreadPool(3);
    private final ExecutorService gallery167PrefetchPool=Executors.newSingleThreadExecutor();''')
once('        gallerySitePool119.shutdownNow();',
     '''        gallery167PrefetchPool.shutdownNow();
        gallerySitePool119.shutdownNow();''')

# Avoid a full directory scan and sort for every small cache write.
# Explicit clear/trim settings still use the existing immediate path.
a=s.index('    private void mazeSave(java.io.File file,byte[] bytes){')
b=s.index('    private byte[] mazeRead(',a)
part=s[a:b]
assert part.count('                trimArtCache(false);')==1
part=part.replace('                trimArtCache(false);','''                long now=android.os.SystemClock.elapsedRealtime();
                if(++gallery167CacheWrites>=8||now-gallery167LastTrim>=4000L){
                    gallery167CacheWrites=0;gallery167LastTrim=now;trimArtCache(false);
                }''')
s=s[:a]+'''    private int gallery167CacheWrites;
    private long gallery167LastTrim;
'''+part+s[b:]

# Use a smaller decoded thumbnail in RAM; keep the original encoded bytes
# on disk, so detail artwork and other consumers retain their original quality.
methods=r'''
    private Bitmap gallery167DecodeSite(byte[] data){
        BitmapFactory.Options opts=new BitmapFactory.Options();
        opts.inJustDecodeBounds=true;
        BitmapFactory.decodeByteArray(data,0,data.length,opts);
        if(opts.outWidth<1||opts.outHeight<1||opts.outWidth>8192||opts.outHeight>8192)return null;
        opts.inSampleSize=1;
        while(Math.max(opts.outWidth,opts.outHeight)/opts.inSampleSize>1280)opts.inSampleSize*=2;
        opts.inJustDecodeBounds=false;opts.inPreferredConfig=Bitmap.Config.RGB_565;
        return BitmapFactory.decodeByteArray(data,0,data.length,opts);
    }
    private Bitmap gallery167SiteBitmap(String imageUrl,String referer,int generation,boolean prefetch){
        if(imageUrl==null||(!imageUrl.startsWith("https://")&&!imageUrl.startsWith("http://")))return null;
        if(generation!=nativeCatalogGeneration||galleryCatalogHidden)return null;
        Bitmap memory=posterMemory.get(imageUrl);
        if(memory!=null&&!memory.isRecycled())return memory;
        java.net.HttpURLConnection connection=null;
        try{
            java.io.File file=mazeFile("site68|"+imageUrl);
            byte[] data=mazeRead(file,8*1024*1024,30L*86400000,-1);
            if(data!=null){
                Bitmap cached=gallery167DecodeSite(data);
                if(cached!=null)return cached;
            }
            String address=imageUrl.startsWith("http://")?"https://"+imageUrl.substring(7):imageUrl;
            connection=(java.net.HttpURLConnection)new java.net.URL(address).openConnection();
            connection.setConnectTimeout(prefetch?3000:4500);
            connection.setReadTimeout(prefetch?4500:6500);
            connection.setInstanceFollowRedirects(true);
            String ua=cachedWebViewUserAgent;
            connection.setRequestProperty("User-Agent",ua==null||ua.isEmpty()?
                "Mozilla/5.0 (Linux; Android 11; Android TV) AppleWebKit/537.36 Chrome/120 Safari/537.36":ua);
            connection.setRequestProperty("Accept","image/webp,image/avif,image/*,*/*;q=0.8");
            connection.setRequestProperty("Referer",referer);
            try{
                String cookie=android.webkit.CookieManager.getInstance().getCookie(address);
                if(cookie!=null&&!cookie.isEmpty())connection.setRequestProperty("Cookie",cookie);
            }catch(Exception ignored){}
            connection.connect();
            try(java.io.InputStream in=connection.getInputStream()){
                data=mazeBytes(in,8*1024*1024,-1);
            }
            Bitmap pixels=gallery167DecodeSite(data);
            if(pixels!=null)mazeSave(file,data);
            return pixels;
        }catch(Exception unavailable){
            android.util.Log.d("RuFilmTV-DIAG","GALLERY167_SITE_MISS "+unavailable.getClass().getSimpleName());
            return null;
        }finally{if(connection!=null)connection.disconnect();}
    }
    private String gallery167Referer(){
        String page=web==null?null:web.getUrl();
        try{
            if(page!=null&&java.util.Objects.equals(Uri.parse(page).getHost(),Uri.parse(BASE).getHost()))return page;
        }catch(Exception ignored){}
        return BASE+"/films";
    }
    private void gallery167Prefetch(org.json.JSONArray items,String page,int generation,int attempt){
        if(items==null||generation!=nativeCatalogGeneration||galleryCatalogHidden||
            gallery167PrefetchPool.isShutdown()||!prefs.getBoolean("gallery_prefetch",true))return;
        java.util.concurrent.ThreadPoolExecutor site=(java.util.concurrent.ThreadPoolExecutor)gallerySitePool119;
        if(site.getActiveCount()>1||!site.getQueue().isEmpty()){
            if(attempt<4)galleryClock.postDelayed(()->gallery167Prefetch(items,page,generation,attempt+1),1200);
            return;
        }
        final java.util.ArrayList<String> urls=new java.util.ArrayList<>();
        for(int i=0;i<Math.min(4,items.length());i++){
            org.json.JSONObject row=items.optJSONObject(i);
            if(row!=null&&!row.optString("image").isEmpty()&&!urls.contains(row.optString("image")))urls.add(row.optString("image"));
        }
        gallery167PrefetchPool.execute(()->{
            for(String url:urls){
                if(generation!=nativeCatalogGeneration||galleryCatalogHidden||site.getActiveCount()>1||!site.getQueue().isEmpty())break;
                Bitmap image=gallery167SiteBitmap(url,page,generation,true);
                if(image!=null)posterMemory.put(url,image);
            }
        });
    }
'''
once('    private void galleryLoadPoster(ImageView poster,String imageUrl,int generation){',
     methods+'\n    private void galleryLoadPoster(ImageView poster,String imageUrl,int generation){')
a=s.index('    private void galleryLoadPoster119(')
b=s.index('            gallerySitePool119.execute(() -> {',a)
start=s.index('                android.graphics.Bitmap bitmap = null;',b)
end=s.index('                final android.graphics.Bitmap result = bitmap;',start)
s=s[:start]+'''                android.graphics.Bitmap bitmap=gallery167SiteBitmap(imageUrl,referer167,generation,false);
'''+s[end:]
once('            gallerySitePool119.execute(() -> {',
     '''            final String referer167=gallery167Referer();
            gallerySitePool119.execute(() -> {''')
once('                        catalogSnapshots.put(catalogKey(requestedCatalogUrl,requestedStyle,actualPage),new CatalogSnapshot(items,pages,0));',
     '''                        catalogSnapshots.put(catalogKey(requestedCatalogUrl,requestedStyle,actualPage),new CatalogSnapshot(items,pages,0));
                        gallery167Prefetch(items,requestedCatalogUrl,generation,0);''')

# Remember the exact rendered image targets, independent of title matching.
# Refresh never recreates the catalog or erases displayed images.
methods=r'''
    private static final class Gallery167ArtTarget{
        final String title,url,meta;final boolean tall;
        Gallery167ArtTarget(String t,String u,String m,boolean v){title=t;url=u;meta=m;tall=v;}
    }
    private final java.util.WeakHashMap<ImageView,Gallery167ArtTarget> gallery167Targets=new java.util.WeakHashMap<>();
    private final java.util.WeakHashMap<ImageView,Long> gallery167MissAt=new java.util.WeakHashMap<>();
    private final ThreadLocal<Long> gallery167Forced=new ThreadLocal<>();
    private int gallery167RefreshScene=-1;
    private long gallery167RefreshAt;
    private boolean gallery167Visible(View v){
        return v!=null&&v.isAttachedToWindow()&&v.isShown()&&v.getGlobalVisibleRect(new android.graphics.Rect());
    }
    private boolean gallery167InCatalog(View v){
        if(nativeCatalogLayer==null)return false;
        while(v!=null){
            if(v==nativeCatalogLayer)return true;
            android.view.ViewParent parent=v.getParent();
            v=parent instanceof View?(View)parent:null;
        }
        return false;
    }
    private void gallery167RefreshPage(){
        if(nativeCatalogLayer==null||!nativeCatalogLayer.isShown()||galleryCatalogHidden){
            Toast.makeText(this,"Откройте страницу каталога",Toast.LENGTH_SHORT).show();return;
        }
        java.util.ArrayList<ImageView> views=new java.util.ArrayList<>();
        for(ImageView v:new java.util.ArrayList<>(gallery167Targets.keySet())){
            if(v!=null&&v.isAttachedToWindow()&&v.isShown()&&gallery167InCatalog(v))views.add(v);
        }
        if(views.isEmpty()){
            Toast.makeText(this,"Нет карточек для обновления",Toast.LENGTH_SHORT).show();return;
        }
        // Invalidate only in-flight work belonging to this catalog scene.
        mazeScene++;closeCoverCheck();wideRequests.clear();
        final int scene=mazeScene;
        gallery167RefreshScene=scene;gallery167RefreshAt=System.currentTimeMillis();
        views.sort((x,y)->Boolean.compare(!gallery167Visible(x),!gallery167Visible(y)));
        for(ImageView v:views){
            Gallery167ArtTarget t=gallery167Targets.get(v);
            if(t==null)continue;
            galleryCoverCompleted.remove(v);gallery167MissAt.remove(v);
            requestCover(v,scene,t.title,t.url,t.meta,t.tall);
        }
        Toast.makeText(this,"Обновление постеров: "+views.size(),Toast.LENGTH_SHORT).show();
        android.util.Log.i("RuFilmTV-DIAG","GALLERY167_REFRESH_PAGE count="+views.size());
    }
    private boolean gallery167CanRetry(ImageView v,int requested,int scene){
        if(!gallery167Visible(v)||v.getDrawable()!=null)return false;
        Integer completed=galleryCoverCompleted.get(v);
        Long at=gallery167MissAt.get(v);
        if(completed!=null&&completed!=COVER_NONE&&completed!=COVER_ERROR)return false;
        if(at!=null){
            long delay=completed!=null&&completed==COVER_ERROR?5L*60000:ART_MISSING111;
            if(android.os.SystemClock.elapsedRealtime()-at<delay)return false;
            galleryCoverCompleted.remove(v);gallery167MissAt.remove(v);
            return true;
        }
        return requested!=scene;
    }
'''
once('    private void mazeCover(FrameLayout art,ImageView original,String title,String url,String meta,boolean tall){',
     methods+'\n    private void mazeCover(FrameLayout art,ImageView original,String title,String url,String meta,boolean tall){')
once('''                if(galleryCatalogHidden||requestedScene==scene||!mazeCurrent(scene)||!isShown()
                    ||getDrawable()!=null||galleryCoverCompleted.containsKey(this))return;''',
     '''                if(galleryCatalogHidden||!mazeCurrent(scene)||!gallery167CanRetry(this,requestedScene,scene))return;''')
once('        original.setTag(layer);',
     '''        original.setTag(layer);
        gallery167Targets.put(layer,new Gallery167ArtTarget(title,url,meta,tall));''')

# Force lookup only on the worker performing a requested page refresh.
# Positive mappings and actual image bytes are retained, but old metadata,
# resolved hits/misses and tiny negative markers cannot short-circuit it.
once('    private byte[] mazeRead(java.io.File file,int max,long ttl,int scene){',
     '''    private byte[] mazeRead(java.io.File file,int max,long ttl,int scene){
        return gallery167Read(file,max,ttl,scene);
    }
    private byte[] gallery167Read(java.io.File file,int max,long ttl,int scene){''')
once('''        try(java.io.FileInputStream in=new java.io.FileInputStream(file)){return mazeBytes(in,max,scene);}
        catch(java.io.IOException ignored){return null;}''',
     '''        try(java.io.FileInputStream in=new java.io.FileInputStream(file)){
            byte[] data=mazeBytes(in,max,scene);
            Long force=gallery167Forced.get();
            if(force!=null&&file.lastModified()<force&&data.length>0){
                if(data.length<=32&&data[0]==1)return null;
                if(data[0]=='{'||data[0]=='['){
                    // Preserve successful resolved links for the existing
                    // gallerySaveResolved guard; lookup itself bypasses them.
                    try{
                        if(data[0]!='{'||new org.json.JSONObject(new String(data,"UTF-8")).optString("link").isEmpty())return null;
                    }catch(Exception ignored){return null;}
                }
            }
            return data;
        }catch(java.io.IOException ignored){return null;}''')
a=s.index('    private CoverResult galleryReadResolved(String key,MazeQuery q,boolean tall,int scene,boolean cacheOnly){')
b=s.index('            byte[] bytes=mazeRead(file,8192,Long.MAX_VALUE,scene);',a)
s=s[:b]+'''            Long force167=gallery167Forced.get();
            if(force167!=null&&file.lastModified()<force167)return null;
'''+s[b:]
a=s.index('    private CoverResult resolveCover(MazeQuery q,boolean tall,int scene){')
b=s.index('    private CoverResult resolveCoverOnce111(',a)
part=s[a:b]
assert part.count('            if(found!=null)return found;')==1
part=part.replace('            if(found!=null)return found;',
'''            boolean force167=gallery167Forced.get()!=null;
            if(found!=null&&!force167)return found;''')
part=part.replace('            if(mazeCurrent(scene)){\n                long ttl=', '''            if(mazeCurrent(scene)&&(!force167||result.bitmap!=null||found==null||found.bitmap==null)){
                long ttl=''')
s=s[:a]+part+s[b:]
once('''        artWaiters111.put(ticket,waiting);
        galleryCachePool119.execute(()->{''',
     '''        artWaiters111.put(ticket,waiting);
        final long force167=gallery167RefreshScene==scene?gallery167RefreshAt:0L;
        galleryCachePool119.execute(()->{''')
once('            try{cached=galleryFastCover119(query,tall,scene);}catch(Exception ignored){}',
     '            try{if(force167==0)cached=galleryFastCover119(query,tall,scene);}catch(Exception ignored){}')
once('''                try{if(mazeCurrent(scene))value=resolveCover(query,tall,scene);}
                catch(Exception unavailable){value=new CoverResult(null,COVER_ERROR);}
                galleryDeliver119(ticket,query,tall,scene,value);''',
     '''                try{
                    if(force167>0)gallery167Forced.set(force167);
                    if(mazeCurrent(scene))value=resolveCover(query,tall,scene);
                }catch(Exception unavailable){value=new CoverResult(null,COVER_ERROR);}
                finally{gallery167Forced.remove();}
                galleryDeliver119(ticket,query,tall,scene,value);''')
# Allow automatic rechecks of completed misses on retained catalog views.
# Do not erase the last good overlay if forced lookup finds nothing.
a=s.index('    private void galleryDeliver119(')
b=s.index('    private static final String PACK_URL',a)
part=s[a:b]
anchor='                    if(result.bitmap==null||result.source!=COVER_PACK&&galleryPlaceholder115(result.bitmap)){'
assert part.count(anchor)==1
part=part.replace(anchor,anchor+'''
                        galleryCoverCompleted.put(layer,result.source==COVER_ERROR?COVER_ERROR:COVER_NONE);
                        gallery167MissAt.put(layer,android.os.SystemClock.elapsedRealtime());''')
part=part.replace('                    galleryCoverCompleted.put(layer,result.source);','''                    gallery167MissAt.remove(layer);
                    galleryCoverCompleted.put(layer,result.source);''')
s=s[:a]+part+s[b:]
once('"Порядок источников","Как подбираются обложки"};',
     '"Порядок источников","Обновить постеры текущей страницы","Как подбираются обложки"};')
once('            else if(i==10)artOrderSettings148();',
     '''            else if(i==10)artOrderSettings148();
            else if(i==11)gallery167RefreshPage();''')
p.write_text(s,encoding="utf-8")
print("Gallery167: site image priority, bounded prefetch and per-page forced refresh")
