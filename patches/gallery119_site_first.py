from pathlib import Path
import sys
p=Path(sys.argv[1]);s=p.read_text(encoding='utf-8')
def once(a,b):
    global s
    assert s.count(a)==1,('Gallery119 anchor',a[:150],s.count(a))
    s=s.replace(a,b,1)
# Site originals have their own workers, independent of metadata and external artwork.
once('private final ExecutorService catalogImagePool = Executors.newFixedThreadPool(3);','''private final ExecutorService catalogImagePool = Executors.newFixedThreadPool(3);
    private final ExecutorService gallerySitePool119 = Executors.newFixedThreadPool(4);
    private final ExecutorService galleryCachePool119 = Executors.newFixedThreadPool(2);''')
once('        catalogImagePool.shutdownNow();','''        gallerySitePool119.shutdownNow();
        galleryCachePool119.shutdownNow();
        catalogImagePool.shutdownNow();''')
# Keep the original view visible; an empty overlay must be transparent.
once('''        layer.setScaleType(ImageView.ScaleType.CENTER_CROP);
        FrameLayout.LayoutParams copy=(FrameLayout.LayoutParams)original.getLayoutParams();''','''        original.setVisibility(View.VISIBLE);
        layer.setBackgroundColor(Color.TRANSPARENT);
        layer.setScaleType(ImageView.ScaleType.CENTER_CROP);
        FrameLayout.LayoutParams copy=(FrameLayout.LayoutParams)original.getLayoutParams();''')
once('''                        // External miss never replaces the original site artwork.
                        layer.setImageDrawable(null);''','''                        // Do not clear either layer on a failed refresh.
                        // A successful previous image or site original remains visible.''')
# Local cache-only lookup: neither a missing file nor an evicted bitmap may
# start a network request on this fast path.
once('''    private CoverResult galleryReadResolved(String key,MazeQuery q,boolean tall,int scene){
        try{''','''    private CoverResult galleryReadResolved(String key,MazeQuery q,boolean tall,int scene){
        return galleryReadResolved(key,q,tall,scene,false);
    }
    private CoverResult galleryReadResolved(String key,MazeQuery q,boolean tall,int scene,boolean cacheOnly){
        try{''')
once('''                    if(cold)data=wikiGet(link,8*1024*1024,scene);
                    image=decodeCover(imageKey,data,tall,scene,cold,imageFile);''','''                    if(cold&&cacheOnly)return null;
                    if(cold)data=wikiGet(link,8*1024*1024,scene);
                    image=decodeCover(imageKey,data,tall,scene,cold,imageFile);''')
once('''                image=lampacBitmap(link,tall,scene);
            }else if((source==COVER_TMDB||source==COVER_KU||source==COVER_MAZE||source==COVER_PK)&&!link.isEmpty()){''','''                image=cacheOnly?galleryCachedPixels119(link,tall,scene):lampacBitmap(link,tall,scene);
            }else if((source==COVER_TMDB||source==COVER_KU||source==COVER_MAZE||source==COVER_PK)&&!link.isEmpty()){''')
once('''                image=coverBitmap(link,tall,source,scene);
            }else return null;''','''                if(source==COVER_TMDB&&!tmdbEnabled()||source==COVER_KU&&!kuEnabled()||source==COVER_PK&&!pkEnabled()||source==COVER_MAZE&&!mazeEnabled)return null;
                image=cacheOnly?galleryCachedPixels119(link,tall,scene):coverBitmap(link,tall,source,scene);
            }else return null;''')
once('''            if(image==null)return null;
            android.util.Log.i("RuFilmTV-DIAG","GALLERY_ART111_REUSED''','''            if(image==null||galleryPlaceholder115(image))return null;
            android.util.Log.i("RuFilmTV-DIAG","GALLERY_ART111_REUSED''')
once('''    private Bitmap packBitmap(MazeQuery q,boolean tall,int scene)throws Exception{
        if(!packEnabled()''','''    private Bitmap packBitmap(MazeQuery q,boolean tall,int scene)throws Exception{
        return packBitmap(q,tall,scene,false);
    }
    private Bitmap packBitmap(MazeQuery q,boolean tall,int scene,boolean cacheOnly)throws Exception{
        if(!packEnabled()''')
once('''            if(bytes==null){cold=true;bytes=packDownload(relative,limit,scene);}''','''            if(bytes==null){if(cacheOnly)return null;cold=true;bytes=packDownload(relative,limit,scene);}''')
once('''    private static final class ArtWaiter111{''','''    private Bitmap galleryCachedPixels119(String link,boolean tall,int scene)throws Exception{
        Bitmap hit=posterMemory.get(link);
        if(hit!=null&&!hit.isRecycled()&&!galleryPlaceholder115(hit)&&
                (tall?hit.getHeight()>hit.getWidth():hit.getWidth()>hit.getHeight()))return hit;
        java.io.File file=mazeFile(link);
        byte[] data=mazeRead(file,12*1024*1024,Long.MAX_VALUE,scene);
        if(data==null)return null;
        Bitmap pixels=decodeCover(link,data,tall,scene,false,file,true);
        return galleryPlaceholder115(pixels)?null:pixels;
    }
    private CoverResult galleryFastCover119(MazeQuery query,boolean tall,int scene){
        if(!mazeCurrent(scene))return null;
        String key=galleryResolvedKey(query,tall);
        String memoKey=key+"|lampac118="+lampacEnabled()+"|pack="+packEnabled()+"|stamp="+GalleryArtworkStore.stamp(this);
        ArtMemo111 memo=artMemo111.get(memoKey);
        CoverResult remembered=memo==null?null:memo.read();
        if(remembered!=null&&remembered.bitmap!=null&&
            (remembered.source==COVER_PACK||!galleryPlaceholder115(remembered.bitmap)))return remembered;
        try{
            Bitmap local=personalArtwork(query,tall?"poster":"landscape",scene);
            if(local!=null)return new CoverResult(local,COVER_PACK);
            local=packBitmap(query,tall,scene,true);
            if(local!=null)return new CoverResult(local,COVER_PACK);
        }catch(Exception ignored){}
        CoverResult saved=galleryReadResolved(key,query,tall,scene,true);
        if(saved!=null&&saved.bitmap!=null)return saved;
        if(lampacEnabled()){
            saved=galleryReadResolved("lampacPriority117|"+query.strictArtCacheId()+"|"+tall,query,tall,scene,true);
            if(saved!=null&&saved.bitmap!=null)return saved;
        }
        return null;
    }
    private static final class ArtWaiter111{''')
# Run the cached path on a dedicated executor, then enqueue only unresolved
# titles in the existing online executor. Keep the waiter deduplication.
once('''        artWaiters111.put(ticket,waiting);
        mazePool.execute(()->{
            CoverResult value=new CoverResult(null,COVER_NONE);
            try{if(mazeCurrent(scene))value=resolveCover(query,tall,scene);}
            catch(Exception unavailable){value=new CoverResult(null,COVER_ERROR);}
            final CoverResult result=value;
            runOnUiThread(()->{''','''        artWaiters111.put(ticket,waiting);
        galleryCachePool119.execute(()->{
            CoverResult cached=null;
            try{cached=galleryFastCover119(query,tall,scene);}catch(Exception ignored){}
            if(cached!=null&&cached.bitmap!=null){
                android.util.Log.i("RuFilmTV-DIAG","GALLERY_ART119_CACHE name="+query.name+" tall="+tall);
                galleryDeliver119(ticket,query,tall,scene,cached);
                return;
            }
            if(!mazeCurrent(scene)||mazePool.isShutdown()){
                runOnUiThread(()->artWaiters111.remove(ticket));return;
            }
            try{mazePool.execute(()->{
                CoverResult value=new CoverResult(null,COVER_NONE);
                try{if(mazeCurrent(scene))value=resolveCover(query,tall,scene);}
                catch(Exception unavailable){value=new CoverResult(null,COVER_ERROR);}
                galleryDeliver119(ticket,query,tall,scene,value);
            });}catch(java.util.concurrent.RejectedExecutionException ignored){
                runOnUiThread(()->artWaiters111.remove(ticket));
            }
        });
    }
    private void galleryDeliver119(String ticket,MazeQuery query,boolean tall,int scene,CoverResult result){
        runOnUiThread(()->{''')
once('''                    layer.setImageBitmap(result.bitmap);
                    rememberCover(target.url,result.bitmap);
                }
            });
        });
    }

    private static final String PACK_URL''','''                    layer.setImageBitmap(result.bitmap);
                    rememberCover(target.url,result.bitmap);
                    android.util.Log.i("RuFilmTV-DIAG","GALLERY_ART119_REPLACED name="+query.name+" tall="+tall);
                }
            });
    }

    private static final String PACK_URL''')
# Show the original immediately from RAM when available. Disk/network work
# is isolated from detail art, cache maintenance and external provider searches.
once('''    private void galleryLoadPoster(ImageView poster,String imageUrl,int generation){
        if(imageUrl!=null)gallerySiteTargets.put(poster,imageUrl);
        if (imageUrl != null && (imageUrl.startsWith("https://") || imageUrl.startsWith("http://"))) {''','''    private void galleryLoadPoster(ImageView poster,String imageUrl,int generation){
        galleryLoadPoster119(poster,imageUrl,generation,0);
    }
    private void galleryLoadPoster119(ImageView poster,String imageUrl,int generation,int attempt){
        if(imageUrl!=null)gallerySiteTargets.put(poster,imageUrl);
        if (imageUrl != null && (imageUrl.startsWith("https://") || imageUrl.startsWith("http://"))) {
            poster.setVisibility(View.VISIBLE);''')
once('''            galleryPosterWaiters.put(requestKey,targets);
            catalogImagePool.execute(() -> {''','''            galleryPosterWaiters.put(requestKey,targets);
            gallerySitePool119.execute(() -> {''')
once('''                    connection = (java.net.HttpURLConnection) new URL(imageUrl).openConnection();
                    connection.setConnectTimeout(12000);
                    connection.setReadTimeout(18000);''','''                    String address=imageUrl.startsWith("http://")?"https://"+imageUrl.substring(7):imageUrl;
                    connection = (java.net.HttpURLConnection) new URL(address).openConnection();
                    connection.setConnectTimeout(5000);
                    connection.setReadTimeout(7500);''')
once('''                        String cookie = android.webkit.CookieManager.getInstance().getCookie(imageUrl);''','''                        String cookie = android.webkit.CookieManager.getInstance().getCookie(address);''')
once('''                    if(result==null || completedTargets==null)return;
                    posterMemory.put(imageUrl,result);''','''                    if(completedTargets==null||isDestroyed())return;
                    if(result==null){
                        if(attempt==0&&generation==nativeCatalogGeneration&&!galleryCatalogHidden){
                            galleryClock.postDelayed(()->{
                                if(isDestroyed()||generation!=nativeCatalogGeneration||galleryCatalogHidden)return;
                                for(java.lang.ref.WeakReference<ImageView> ref:completedTargets){
                                    ImageView image=ref.get();
                                    if(image!=null&&image.getParent()!=null&&image.getDrawable()==null&&imageUrl.equals(gallerySiteTargets.get(image))){
                                        Object overlay=image.getTag();
                                        if(!(overlay instanceof ImageView)||((ImageView)overlay).getDrawable()==null)
                                            galleryLoadPoster119(image,imageUrl,generation,1);
                                    }
                                }
                            },350);
                        }
                        return;
                    }
                    posterMemory.put(imageUrl,result);''')
once('''                            image.setImageBitmap(result);
                            if(image==chosenPoster) showBackdrop(image);''','''                            image.setImageBitmap(result);
                            android.util.Log.i("RuFilmTV-DIAG","GALLERY_ART119_SITE_READY");
                            if(image==chosenPoster) showBackdrop(image);''')
p.write_text(s,encoding='utf-8')
