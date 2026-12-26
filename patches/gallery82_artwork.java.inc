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
    private final java.util.concurrent.ExecutorService personalReportPool=java.util.concurrent.Executors.newSingleThreadExecutor();
    private GalleryArtworkNames.Match personalMatch(MazeQuery q)throws Exception{
        // Raw title retains descriptions and episode numbers; the matcher handles complete phrases.
        GalleryArtworkNames.Match match=GalleryArtworkNames.detect(personalArtIndex(),q.rawTitle);
        if(match.id==null&&!"ambiguous".equals(match.mode)&&!q.name.equals(q.rawTitle))
            match=GalleryArtworkNames.detect(personalArtIndex(),q.name);
        return match;
    }
    private String personalAvailability(String id,String role){
        if(id==null)return "no_match";
        try(java.io.InputStream in=GalleryArtworkStore.open(this,id,role)){
            BitmapFactory.Options o=new BitmapFactory.Options();o.inJustDecodeBounds=true;
            BitmapFactory.decodeStream(in,null,o);
            if(o.outWidth<100||o.outHeight<100||o.outWidth>8192||o.outHeight>8192)return "invalid_dimensions";
            if("poster".equals(role)?o.outWidth>o.outHeight:o.outWidth<=o.outHeight)return "wrong_orientation";
            return "available";
        }catch(Exception e){return "missing_or_unreadable";}
    }
    private void scanPersonalArtworkPage(org.json.JSONArray items){
        if(items==null||personalReportPool.isShutdown())return;
        final java.util.ArrayList<MazeQuery> queries=new java.util.ArrayList<>();
        for(int i=0;i<items.length();i++){
            org.json.JSONObject item=items.optJSONObject(i);
            if(item==null)continue;
            String url=item.optString("url"),title=item.optString("title"),meta=item.optString("meta");
            MazeQuery q=new MazeQuery(title,url,meta);
            if("show".equals(q.kind))queries.add(q);
        }
        personalReportPool.execute(()->{
            for(MazeQuery q:queries)try{
                GalleryArtworkNames.Match match=personalMatch(q);
                String[] status=new String[3];String[] roles={"poster","landscape","backdrop"};
                for(int i=0;i<roles.length;i++)status[i]=personalAvailability(match.id,roles[i]);
                GalleryArtworkReport.inspect(this,q.name,q.rawTitle,match.id,match.mode,status);
            }catch(Exception e){android.util.Log.w("RuFilmTV","Artwork report inspection failed",e);}
        });
    }
    private void showPersonalArtworkReport(){
        if(personalReportPool.isShutdown())return;
        personalReportPool.execute(()->{
            try{
                java.io.File report=GalleryArtworkReport.export(this);
                GalleryArtworkReport.Snapshot snapshot=GalleryArtworkReport.snapshot(this);
                runOnUiThread(()->{
                    if(isDestroyed())return;
                    galleryDialog().setTitle("Счётчик постеров и фонов")
                        .setMessage(snapshot.summary()+"\n\nОтчёт сохранён:\n"+report.getAbsolutePath())
                        .setPositiveButton("Закрыть",null)
                        .setNeutralButton("Скопировать путь",(d,w)->{
                            android.content.ClipboardManager cb=(android.content.ClipboardManager)getSystemService(CLIPBOARD_SERVICE);
                            if(cb!=null)cb.setPrimaryClip(android.content.ClipData.newPlainText("Отчёт RuFilmTV",report.getAbsolutePath()));
                        })
                        .setNegativeButton("Сбросить",(d,w)->galleryDialog().setTitle("Сбросить счётчик?")
                            .setMessage("Будут очищены только результаты проверки. Изображения останутся.")
                            .setNegativeButton("Отмена",null).setPositiveButton("Сбросить",(x,y)->{
                                GalleryArtworkReport.reset(this);
                                Toast.makeText(this,"Счётчик сброшен",Toast.LENGTH_SHORT).show();
                            }).show()).show();
                });
            }catch(Exception e){runOnUiThread(()->Toast.makeText(this,"Не удалось сохранить отчёт",Toast.LENGTH_LONG).show());}
        });
    }
    private Bitmap personalArtwork(MazeQuery q,String role,int scene){
        if(!packEnabled()||!"show".equals(q.kind)||!mazeCurrent(scene))return null;
        if(!"poster".equals(role)&&!"landscape".equals(role)&&!"backdrop".equals(role))return null;
        GalleryArtworkNames.Match match=null;
        try{
            match=personalMatch(q);
            String id=match.id;
            if(id==null){GalleryArtworkReport.loaded(this,q.name,q.rawTitle,null,match.mode,role,"no_match");return null;}
            String asset="personal-artwork/images/"+id+"/"+role+".webp";
            String key="personal://"+personalArtStamp+"/"+asset;
            Bitmap hit=posterMemory.get(key);
            if(hit!=null){GalleryArtworkReport.loaded(this,q.name,q.rawTitle,id,match.mode,role,"cache");return hit;}
            BitmapFactory.Options options=new BitmapFactory.Options();
            options.inJustDecodeBounds=true;
            try(java.io.InputStream in=GalleryArtworkStore.open(this,id,role)){BitmapFactory.decodeStream(in,null,options);}
            int w=options.outWidth,h=options.outHeight;
            if(w<100||h<100||w>8192||h>8192){GalleryArtworkReport.loaded(this,q.name,q.rawTitle,id,match.mode,role,"invalid_dimensions");return null;}
            boolean backdrop="backdrop".equals(role),poster="poster".equals(role);
            if(poster?w>h:w<=h){GalleryArtworkReport.loaded(this,q.name,q.rawTitle,id,match.mode,role,"wrong_orientation");return null;}
            int maxW=backdrop?3840:poster?1000:1600;
            int maxH=backdrop?2160:poster?1500:1000;
            options.inSampleSize=1;
            while(w/options.inSampleSize>maxW||h/options.inSampleSize>maxH)options.inSampleSize*=2;
            options.inJustDecodeBounds=false;
            options.inPreferredConfig=Bitmap.Config.RGB_565;
            Bitmap result;
            try(java.io.InputStream in=GalleryArtworkStore.open(this,id,role)){result=BitmapFactory.decodeStream(in,null,options);}
            if(result==null){GalleryArtworkReport.loaded(this,q.name,q.rawTitle,id,match.mode,role,"decode_failed");return null;}
            if(!mazeCurrent(scene))return null;
            posterMemory.put(key,result);
            GalleryArtworkReport.loaded(this,q.name,q.rawTitle,id,match.mode,role,"decoded");
            return result;
        }catch(Exception unavailable){if(match!=null)GalleryArtworkReport.loaded(this,q.name,q.rawTitle,match.id,match.mode,role,"read_failed");return null;}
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
