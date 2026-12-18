    private String coverSources(){
        return mazeEnabled?(pkEnabled()?"TVmaze + ПоискКино":"TVmaze"):(pkEnabled()?"ПоискКино":"исходные");
    }
    private void coverSettings(){
        String status=pkEnabled()?"подключён":"подключить";
        String[] items={"Проверить вертикальные постеры","TVmaze · "+(mazeEnabled?"вкл":"выкл"),
            "ПоискКино · "+status,"Как подбираются обложки"};
        galleryDialog().setTitle("Обложки").setItems(items,(d,i)->{
            if(i==0)showCoverCheck();
            else if(i==1)mazeDialog();
            else if(i==2)poiskSettings();
            else galleryDialog().setTitle("Источники изображений").setMessage(
                "Для сериалов и передач сначала проверяем TVmaze. Если нет подходящей картинки, ищем в ПоискКино. "+
                "Фильмы и мультфильмы ищем в ПоискКино. При совпадении нескольких названий учитываем тип, год и канал, если они известны.\n\n"+
                "Вертикальные карточки есть в стилях «Афиша», «Галерея» и «Премьера». Широкие фоны из ПоискКино по умолчанию берём только из кеша.\n\n"+
                "Источники данных — TVmaze.com (CC BY-SA) и poiskkino.dev. Неизвестные названия и ошибки загрузки оставляют исходную обложку.")
                .setPositiveButton("Закрыть",null).show();
        }).show();
    }
    // All coverage state is owned by the UI thread. Do not count a URL until pixels were decoded.
    private static final int COVER_NONE=0,COVER_MAZE=1,COVER_PK=2,COVER_ERROR=3;
    private final java.util.Map<String,Integer> coverSession=new java.util.HashMap<>();
    private final java.util.Set<String> checkingCovers=new java.util.HashSet<>();
    private AlertDialog coverCheck;
    private volatile int checkSerial;
    private void closeCoverCheck(){
        checkSerial++;checkingCovers.clear();
        if(coverCheck!=null){coverCheck.dismiss();coverCheck=null;}
    }
    private void resetCoverTotals(){
        mazeScene++;closeCoverCheck();coverSession.clear();sceneCovers.clear();
    }
    private static String coverSummary(int[] counts,int total){
        int checked=0;
        for(int n:counts)checked+=n;
        int hits=counts[COVER_MAZE]+counts[COVER_PK];
        return hits+" из "+total+"  ·  "+(total>0?Math.round(100f*hits/total):0)+"%"+
            "\nTVmaze — "+counts[COVER_MAZE]+"    ПоискКино — "+counts[COVER_PK]+
            "\nИсходные — "+counts[COVER_NONE]+"    Ошибки — "+counts[COVER_ERROR]+
            (checked<total?"\nЕщё не проверено — "+(total-checked):"");
    }
    private String coverReport(){
        int[] page=new int[4],all=new int[4];
        int total=0;
        if(galleryData!=null)for(int i=0;i<galleryData.length();i++){
            org.json.JSONObject item=galleryData.optJSONObject(i);
            if(item==null)continue;
            Integer source=coverSession.get(item.optString("url"));
            if(source!=null)page[source]++;
            total++;
        }
        for(int source:coverSession.values())all[source]++;
        return "Эта страница  ·  "+coverSummary(page,total)+
            "\n\nЗа сеанс  ·  "+coverSummary(all,coverSession.size())+
            (pkMessage.isEmpty()?"":"\n\n"+pkMessage)+
            (checkingCovers.isEmpty()?"\n\nПроверка загружает постеры всей страницы и может расходовать лимит API.":"\n\nИдёт проверка…");
    }
    private void refreshCoverReport(){
        if(coverCheck!=null&&coverCheck.isShowing()){
            coverCheck.setMessage(coverReport());
            coverCheck.getButton(AlertDialog.BUTTON_POSITIVE).setEnabled(checkingCovers.isEmpty());
        }
    }
    private void showCoverCheck(){
        if(galleryData==null||galleryData.length()==0||(!mazeEnabled&&!pkEnabled())){
            Toast.makeText(this,"Откройте каталог и включите источник обложек",Toast.LENGTH_LONG).show();return;
        }
        closeCoverCheck();
        AlertDialog dialog=galleryDialog().setTitle("Вертикальные постеры")
            .setMessage(coverReport()).setPositiveButton("Проверить страницу",null)
            .setNegativeButton("Закрыть",null).show();
        coverCheck=dialog;
        dialog.setOnDismissListener(d->{if(coverCheck==dialog){coverCheck=null;checkingCovers.clear();checkSerial++;}});
        dialog.getButton(AlertDialog.BUTTON_POSITIVE).setOnClickListener(v->{
            if(galleryData==null||!checkingCovers.isEmpty())return;
            int scene=mazeScene,ticket=++checkSerial;
            for(int i=0;i<galleryData.length();i++){
                org.json.JSONObject item=galleryData.optJSONObject(i);
                if(item==null)continue;
                String url=item.optString("url");
                Integer previous=coverSession.get(url);
                if(previous!=null&&previous!=COVER_ERROR)continue;
                if(!checkingCovers.add(url))continue;
                MazeQuery query=new MazeQuery(item.optString("title"),url,item.optString("meta"));
                mazePool.execute(()->{
                    if(ticket!=checkSerial||!mazeCurrent(scene))return;
                    CoverResult result=resolveCover(query,true,scene);
                    runOnUiThread(()->{
                        if(ticket!=checkSerial||!mazeCurrent(scene))return;
                        checkingCovers.remove(url);
                        recordCover(url,result.source);
                        if(result.bitmap!=null)applyCheckedPoster(url,result.bitmap);
                    });
                });
            }
            refreshCoverReport();
        });
    }
    private void recordCover(String url,int source){
        coverSession.put(url,source);
        refreshCoverReport();
    }
    private final java.util.Map<String,java.lang.ref.WeakReference<ImageView>> verticalTargets=new java.util.HashMap<>();
    private void applyCheckedPoster(String url,Bitmap bitmap){
        java.lang.ref.WeakReference<ImageView> target=verticalTargets.get(url);
        ImageView layer=target==null?null:target.get();
        if(layer!=null&&layer.isAttachedToWindow())layer.setImageBitmap(bitmap);
        rememberCover(url,bitmap);
    }
    // Reuse decoded pixels from the current catalogue only. A URL, not a title, identifies the selection.
    private final java.util.HashMap<String,java.lang.ref.WeakReference<Bitmap>> sceneCovers=new java.util.HashMap<>();
    private String previewPath="";
    private static String coverPath(String url){
        if(url==null)return "";
        String path=Uri.parse(url).getPath();
        return path==null?"":path;
    }
    private Bitmap sceneCover(String path){
        java.lang.ref.WeakReference<Bitmap> ref=sceneCovers.get(path);
        return ref==null?null:ref.get();
    }
    private void rememberCover(String url,Bitmap bitmap){
        String path=coverPath(url);
        if(path.isEmpty())return;
        Bitmap prior=sceneCover(path);
        if(prior!=null&&prior.getHeight()>prior.getWidth()&&bitmap.getHeight()<=bitmap.getWidth())return;
        sceneCovers.put(path,new java.lang.ref.WeakReference<>(bitmap));
        if(chosenPoster!=null&&path.equals(previewPath))showBackdrop(chosenPoster);
        if(galleryDetailPoster!=null&&path.equals(galleryDetailPoster.getTag())&&galleryDetailScroll!=null&&
                galleryDetailScroll.getParent()==nativeFilmDetailLayer&&nativeFilmDetailLayer.isShown()){
            galleryDetailPoster.setImageBitmap(bitmap);
            detailBackdrop(galleryDetailScroll,bitmap);
        }
    }
    private static final class CoverResult{
        final Bitmap bitmap;
        final int source;
        CoverResult(Bitmap bitmap,int source){this.bitmap=bitmap;this.source=source;}
    }
    private byte[] pkImageBytes(String link,int limit,int scene)throws Exception{
        if(pkImage(link).isEmpty()||!pkEnabled()||!mazeCurrent(scene))throw new java.io.IOException();
        javax.net.ssl.HttpsURLConnection c=(javax.net.ssl.HttpsURLConnection)new java.net.URL(link).openConnection();
        try{
            c.setInstanceFollowRedirects(false);c.setConnectTimeout(3500);c.setReadTimeout(4500);
            if(c.getResponseCode()!=200||c.getContentLength()>limit)throw new java.io.IOException();
            try(java.io.InputStream in=c.getInputStream()){return mazeBytes(in,limit,scene);}
        }finally{c.disconnect();}
    }
    private Bitmap coverBitmap(String url,boolean tall,boolean poisk,int scene)throws Exception{
        if((poisk?pkImage(url):mazeImageUrl(url)).isEmpty())return null;
        Bitmap hit=posterMemory.get(url);
        if(hit!=null)return (tall?hit.getWidth()<hit.getHeight():hit.getWidth()>hit.getHeight())?hit:null;
        java.io.File file=mazeFile(url);
        int max=5*1024*1024;
        byte[] bytes=mazeRead(file,max,30L*86400000,scene);
        boolean cold=bytes==null;
        if(cold)bytes=poisk?pkImageBytes(url,max,scene):mazeDownload(url,max,scene);
        BitmapFactory.Options options=new BitmapFactory.Options();options.inJustDecodeBounds=true;
        BitmapFactory.decodeByteArray(bytes,0,bytes.length,options);
        int w=options.outWidth,h=options.outHeight;
        if(w<100||h<100||w>8192||h>8192||(tall?w>=h:w<=h))return null;
        options.inSampleSize=1;
        while(w/options.inSampleSize>(tall?768:1280)||h/options.inSampleSize>(tall?1152:800))options.inSampleSize*=2;
        options.inJustDecodeBounds=false;options.inPreferredConfig=Bitmap.Config.RGB_565;
        Bitmap result=BitmapFactory.decodeByteArray(bytes,0,bytes.length,options);
        if(result==null||!mazeCurrent(scene))return null;
        if(cold)mazeSave(file,bytes);
        posterMemory.put(url,result);
        return result;
    }
    private CoverResult resolveCover(MazeQuery q,boolean tall,int scene){
        boolean failed=false;
        if(!q.normalized.isEmpty()&&!q.kind.isEmpty()&&q.name.length()<=220){
            for(int source:new int[]{COVER_MAZE,COVER_PK}){
                if(!mazeCurrent(scene))break;
                boolean poisk=source==COVER_PK;
                if(poisk&&!pkEnabled())continue;
                if(!poisk&&(!mazeEnabled||!("series".equals(q.kind)||"show".equals(q.kind))))continue;
                try{
                    org.json.JSONObject info=poisk?pkLookup(q,tall,scene):mazeLookup(q,tall,scene);
                    if(info==null)continue;
                    String main=tall?"poster":poisk?"backdrop":"wide";
                    String small=poisk?main+"Small":tall?"small":"";
                    String original=info.optString(main);
                    for(String field:new String[]{main,small}){
                        String link=info.optString(field);
                        if(field.isEmpty()||link.isEmpty()||field.equals(small)&&link.equals(original))continue;
                        try{
                            Bitmap pixels=coverBitmap(link,tall,poisk,scene);
                            if(pixels!=null)return new CoverResult(pixels,source);
                            failed=true;
                        }catch(Exception badImage){failed=true;}
                    }
                }catch(Exception unavailable){failed=true;}
            }
        }
        return new CoverResult(null,failed?COVER_ERROR:COVER_NONE);
    }
    private void mazeCover(FrameLayout art,ImageView original,String title,String url,String meta,boolean tall){
        if((!mazeEnabled&&!pkEnabled())||title==null||url==null||title.length()>220)return;
        int scene=mazeScene;
        if(!mazeShow(url)&&!pkEnabled()){
            if(tall)recordCover(url,COVER_NONE);
            return;
        }
        ImageView layer=new ImageView(this){
            boolean requested;
            @Override protected void onDraw(android.graphics.Canvas canvas){
                super.onDraw(canvas);
                if(requested||!mazeCurrent(scene)||!isShown()||getDrawable()!=null)return;
                requested=true;
                requestCover(this,scene,title,url,meta,tall);
            }
        };
        if(tall)verticalTargets.put(url,new java.lang.ref.WeakReference<>(layer));
        layer.setScaleType(ImageView.ScaleType.CENTER_CROP);
        FrameLayout.LayoutParams copy=(FrameLayout.LayoutParams)original.getLayoutParams();
        original.setTag(layer);
        art.addView(layer,1,new FrameLayout.LayoutParams(copy.width,copy.height,copy.gravity));
    }
    private void requestCover(ImageView view,int scene,String title,String url,String meta,boolean tall){
        java.lang.ref.WeakReference<ImageView> ref=new java.lang.ref.WeakReference<>(view);
        mazePool.execute(()->{
            if(!mazeCurrent(scene)||ref.get()==null)return;
            CoverResult result=resolveCover(new MazeQuery(title,url,meta),tall,scene);
            runOnUiThread(()->{
                if(!mazeCurrent(scene)||isDestroyed())return;
                if(tall)recordCover(url,result.source);
                if(result.bitmap==null)return;
                ImageView layer=ref.get();
                if(layer!=null&&layer.isAttachedToWindow())layer.setImageBitmap(result.bitmap);
                rememberCover(url,result.bitmap);
            });
        });
    }
