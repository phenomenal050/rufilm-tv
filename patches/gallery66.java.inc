    // Single window-sized background: no per-card bitmaps, no scaled text, no letterbox.
    private final Typeface[] onestFaces=new Typeface[4];
    private Typeface onest(int weight){
        int index=Math.max(0,Math.min(3,(weight-400)/100));
        if(onestFaces[index]==null){
            try{onestFaces[index]=Typeface.createFromAsset(getAssets(),"fonts/Onest-"+(400+100*index)+".ttf");}
            catch(RuntimeException ex){onestFaces[index]=Typeface.create(index>0?"sans-serif-medium":"sans-serif",index==3?Typeface.BOLD:Typeface.NORMAL);}
        }
        return onestFaces[index];
    }
    private static String formatGalleryMeta(String value){
        if(value==null)return "";
        return value.replaceAll("(?iu)(серия|серии|серий|сезон|сезона|выпуск|выпуска|эпизод|эпизода)((?:19|20)\\d{2})(?!\\d)","$1 $2");
    }
    private final java.util.HashMap<String,java.lang.ref.WeakReference<Bitmap>> sceneWides=new java.util.HashMap<>();
    private final java.util.HashSet<String> wideRequests=new java.util.HashSet<>();
    private volatile String wideWanted="";
    private Bitmap cinemaBitmap;
    private android.graphics.drawable.Drawable cinemaSurface;
    private int cinemaStyle=-1;
    private boolean cinemaDetail;
    private Bitmap sceneWide(String path){
        java.lang.ref.WeakReference<Bitmap> ref=sceneWides.get(path);
        return ref==null?null:ref.get();
    }
    private static float cinemaScale(int w,int h,int iw,int ih){
        return Math.max(w/(float)Math.max(1,iw),h/(float)Math.max(1,ih));
    }
    private android.graphics.drawable.Drawable cinemaSurface(Bitmap image,boolean detail){
        if(image==null)return galleryBackground();
        // Uniform cover scaling; image may be cropped but never stretched or letterboxed.
        android.graphics.drawable.BitmapDrawable photo=new android.graphics.drawable.BitmapDrawable(getResources(),image){
            final android.graphics.RectF dest=new android.graphics.RectF();
            @Override public void draw(android.graphics.Canvas canvas){
                android.graphics.Rect b=getBounds();
                float scale=cinemaScale(b.width(),b.height(),image.getWidth(),image.getHeight());
                float w=image.getWidth()*scale,h=image.getHeight()*scale;
                float x=b.left+(b.width()-w)*.5f,y=b.top+(b.height()-h)*.5f;
                dest.set(x,y,x+w,y+h);
                int saved=canvas.save();
                canvas.clipRect(b);
                canvas.drawBitmap(image,null,dest,getPaint());
                canvas.restoreToCount(saved);
            }
        };
        photo.setFilterBitmap(true);
        boolean light=galleryStyle==3;
        int tone=bg&0xffffff;
        GradientDrawable side=new GradientDrawable(GradientDrawable.Orientation.LEFT_RIGHT,
            light?new int[]{0xcc000000|tone,0x90000000|tone,0xb8000000|tone}:
                detail?new int[]{0xa8000000|tone,0x65000000|tone,0xaa000000|tone}:
                new int[]{0xc0000000|tone,0x68000000|tone,0x30000000|tone});
        GradientDrawable vertical=new GradientDrawable(GradientDrawable.Orientation.TOP_BOTTOM,
            new int[]{0x95000000|tone,0x09000000|tone,0xb0000000|tone});
        return new android.graphics.drawable.LayerDrawable(new android.graphics.drawable.Drawable[]{galleryBackground(),photo,side,vertical});
    }
    private void setCinemaBackdrop(Bitmap image,boolean detail,boolean force){
        if(!galleryDynamic)image=null;
        if(galleryShell==null)return;
        if(!force&&cinemaSurface!=null&&cinemaBitmap==image&&cinemaDetail==detail&&cinemaStyle==galleryStyle)return;
        android.graphics.drawable.Drawable old=cinemaSurface;
        boolean animate=!force&&cinemaStyle==galleryStyle&&cinemaBitmap!=null&&image!=null&&sceneDuration()>0;
        cinemaBitmap=image;cinemaDetail=detail;cinemaStyle=galleryStyle;
        cinemaSurface=cinemaSurface(image,detail);
        if(animate&&old!=null){
            android.graphics.drawable.TransitionDrawable transition=new android.graphics.drawable.TransitionDrawable(
                new android.graphics.drawable.Drawable[]{old,cinemaSurface});
            transition.setCrossFadeEnabled(true);
            galleryShell.setBackground(transition);
            transition.startTransition(sceneDuration());
            // Drop the previous bitmap once the transition ends; never nest transitions.
            final android.graphics.drawable.Drawable current=cinemaSurface;
            galleryClock.postDelayed(()->{
                if(galleryShell.getBackground()==transition&&cinemaSurface==current)galleryShell.setBackground(current);
            },sceneDuration()+30);
        }else galleryShell.setBackground(cinemaSurface);
    }
    private void showBackdrop(ImageView source){
        if(!galleryDynamic||source!=chosenPoster||nativeCatalogLayer==null||!nativeCatalogLayer.isShown())return;
        Bitmap image=sceneWide(previewPath);
        if(image==null)image=sceneCover(previewPath);
        if(image==null&&source.getDrawable() instanceof android.graphics.drawable.BitmapDrawable)
            image=((android.graphics.drawable.BitmapDrawable)source.getDrawable()).getBitmap();
        setCinemaBackdrop(image,false,false);
    }
    private void detailBackdrop(ScrollView scroll,Bitmap image){
        if(scroll.getParent()!=nativeFilmDetailLayer||galleryDetailScroll!=scroll||!nativeFilmDetailLayer.isShown())return;
        scroll.setBackground(null);
        setCinemaBackdrop(image,true,false);
    }
    private void requestPreviewWide(String title,String url,String meta){
        String path=coverPath(url);
        wideWanted=path;
        if(path.isEmpty()||sceneWide(path)!=null||!coversEnabled()||!wideRequests.add(path))return;
        int scene=mazeScene;
        MazeQuery query=new MazeQuery(title,url,meta);
        // Only the settled selection needs an additional landscape; skip obsolete queued requests.
        mazePool.execute(()->{
            if(!mazeCurrent(scene))return;
            if(!path.equals(wideWanted)){
                runOnUiThread(()->{if(mazeCurrent(scene))wideRequests.remove(path);});
                return;
            }
            CoverResult result=resolveCover(query,false,scene);
            runOnUiThread(()->{
                if(!mazeCurrent(scene)||isDestroyed())return;
                if(result.bitmap!=null){
                    sceneWides.put(path,new java.lang.ref.WeakReference<>(result.bitmap));
                    if(path.equals(previewPath)&&chosenPoster!=null)showBackdrop(chosenPoster);
                    if(galleryDetailPoster!=null&&path.equals(galleryDetailPoster.getTag())&&galleryDetailScroll!=null){
                        detailWide=result.bitmap;
                        detailBackdrop(galleryDetailScroll,detailWide);
                    }
                }
            });
        });
    }
    private void requestDetailPortrait(ScrollView scroll,ImageView poster,String path,String title,String meta){
        if(path.isEmpty()||!coversEnabled())return;
        int scene=mazeScene;
        String name=title,info=meta;
        if(galleryData!=null)for(int i=0;i<galleryData.length();i++){
            org.json.JSONObject item=galleryData.optJSONObject(i);
            if(item!=null&&path.equals(coverPath(item.optString("url")))){
                name=item.optString("title");info=item.optString("meta");break;
            }
        }
        MazeQuery query=new MazeQuery(name,path,info);
        mazePool.execute(()->{
            if(!mazeCurrent(scene))return;
            CoverResult result=resolveCover(query,true,scene);
            if(result.bitmap==null)return;
            runOnUiThread(()->{
                if(!mazeCurrent(scene)||isDestroyed()||galleryDetailScroll!=scroll||
                    !path.equals(poster.getTag())||!nativeFilmDetailLayer.isShown())return;
                rememberCover(path,result.bitmap);
            });
        });
    }
    private void previewClassic(ImageView image,String url){
        if(!galleryDynamic)return;
        cancelPreview();
        pendingPreview=()->{
            pendingPreview=null;
            if(!image.isShown()||galleryStyle!=4||!nativeCatalogLayer.isShown())return;
            chosenPoster=image;previewPath=coverPath(url);wideWanted=previewPath;
            showBackdrop(image);
        };
        if(sceneDuration()==0)pendingPreview.run();
        else galleryClock.postDelayed(pendingPreview,160);
    }
