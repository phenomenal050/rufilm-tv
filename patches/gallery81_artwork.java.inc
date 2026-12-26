    // Personal artwork is read solely from the APK's assets. Never send tokens or titles to GitHub.
    private volatile java.util.Map<String,String> personalArtIndex;
    private volatile long personalArtStamp=-1;
    private final java.util.concurrent.ExecutorService personalArtPool=java.util.concurrent.Executors.newSingleThreadExecutor();
    private final java.util.HashMap<String,java.lang.ref.WeakReference<Bitmap>> personalBackdrops=new java.util.HashMap<>();
    private java.util.Map<String,String> personalArtIndex() throws Exception {
        java.util.Map<String,String> ready=personalArtIndex;
        if(ready!=null&&personalArtStamp==GalleryArtworkStore.stamp(this))return ready;
        synchronized(this){
            if(personalArtIndex!=null&&personalArtStamp==GalleryArtworkStore.stamp(this))return personalArtIndex;
            org.json.JSONObject rows;
            try(java.io.InputStream in=GalleryArtworkStore.index(this)){
                rows=new org.json.JSONObject(new String(mazeBytes(in,524288,-1),"UTF-8"));
            }
            java.util.Map<String,String> parsed=new java.util.HashMap<>();
            java.util.Iterator<String> keys=rows.keys();
            while(keys.hasNext()){
                String key=keys.next(),id=rows.getString(key);
                if(id.matches("[a-z0-9-]{1,80}"))parsed.put(key,id);
            }
            personalArtIndex=java.util.Collections.unmodifiableMap(parsed);
            personalArtStamp=GalleryArtworkStore.stamp(this);
            return personalArtIndex;
        }
    }
    private Bitmap personalArtwork(MazeQuery q,String role,int scene){
        if(!packEnabled()||!"show".equals(q.kind)||!mazeCurrent(scene))return null;
        if(!"poster".equals(role)&&!"landscape".equals(role)&&!"backdrop".equals(role))return null;
        try{
            String id=GalleryArtworkNames.match(personalArtIndex(),q.name);
            if(id==null)return null;
            String asset="personal-artwork/images/"+id+"/"+role+".webp";
            String key="personal://"+personalArtStamp+"/"+asset;
            Bitmap hit=posterMemory.get(key);
            if(hit!=null)return hit;
            BitmapFactory.Options options=new BitmapFactory.Options();
            options.inJustDecodeBounds=true;
            try(java.io.InputStream in=GalleryArtworkStore.open(this,id,role)){BitmapFactory.decodeStream(in,null,options);}
            int w=options.outWidth,h=options.outHeight;
            if(w<100||h<100||w>8192||h>8192)return null;
            boolean backdrop="backdrop".equals(role),poster="poster".equals(role);
            if(poster?w>h:w<=h)return null;
            int maxW=backdrop?3840:poster?1000:1600;
            int maxH=backdrop?2160:poster?1500:1000;
            options.inSampleSize=1;
            while(w/options.inSampleSize>maxW||h/options.inSampleSize>maxH)options.inSampleSize*=2;
            options.inJustDecodeBounds=false;
            options.inPreferredConfig=Bitmap.Config.RGB_565;
            Bitmap result;
            try(java.io.InputStream in=GalleryArtworkStore.open(this,id,role)){result=BitmapFactory.decodeStream(in,null,options);}
            if(result==null||!mazeCurrent(scene))return null;
            posterMemory.put(key,result);
            return result;
        }catch(Exception unavailable){return null;}
    }
    private Bitmap personalBackdrop(String path){
        if(!packEnabled())return null;
        java.lang.ref.WeakReference<Bitmap> ref=personalBackdrops.get(path);
        return ref==null?null:ref.get();
    }
    private void requestPersonalBackdrop(String title,String url,String meta,ScrollView detail){
        if(!galleryDynamic||!packEnabled()||!mazeShow(url)||personalArtPool.isShutdown())return;
        String path=coverPath(url);
        if(path.isEmpty())return;
        int scene=mazeScene;
        String name=title,info=meta;
        if(detail!=null&&galleryData!=null)for(int i=0;i<galleryData.length();i++){
            org.json.JSONObject item=galleryData.optJSONObject(i);
            if(item!=null&&path.equals(coverPath(item.optString("url")))){
                name=item.optString("title");info=item.optString("meta");break;
            }
        }
        if(name==null)return;
        MazeQuery query=new MazeQuery(name,url,info==null?"":info);
        if(!"show".equals(query.kind))return;
        personalArtPool.execute(()->{
            if(!mazeCurrent(scene)||detail==null&&!path.equals(wideWanted))return;
            Bitmap background=personalArtwork(query,"backdrop",scene);
            if(background==null)return;
            runOnUiThread(()->{
                if(!mazeCurrent(scene)||isDestroyed()||!packEnabled())return;
                if(detail!=null&&(galleryDetailScroll!=detail||!nativeFilmDetailLayer.isShown()))return;
                personalBackdrops.put(path,new java.lang.ref.WeakReference<>(background));
                if(path.equals(previewPath)&&chosenPoster!=null)showBackdrop(chosenPoster);
                if(galleryDetailScroll!=null&&galleryDetailPoster!=null&&path.equals(galleryDetailPoster.getTag()))
                    detailBackdrop(galleryDetailScroll,background);
            });
        });
    }
