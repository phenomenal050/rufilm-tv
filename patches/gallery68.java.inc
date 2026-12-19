    // Catalogue snapshots are independent of the WebView document and the player.
    private static final long CATALOG_TTL=10L*60*1000;
    private static final class CatalogSnapshot {
        final org.json.JSONArray items,pages;
        final long time=android.os.SystemClock.elapsedRealtime();
        int position;
        CatalogSnapshot(org.json.JSONArray i,org.json.JSONArray p,int pos){items=i;pages=p;position=pos;}
    }
    private final android.util.LruCache<String,CatalogSnapshot> catalogSnapshots=new android.util.LruCache<>(32);
    private String visibleCatalogKey="",restoredCatalogUrl="";
    private boolean forceCatalogRefresh;
    private String catalogKey(String url,int style,int page){return style+"|"+page+"|"+url;}
    private void rememberCatalogFocus(String target){
        CatalogSnapshot snapshot=catalogSnapshots.get(visibleCatalogKey);
        if(snapshot==null)return;
        for(int i=0;i<snapshot.items.length();i++){
            org.json.JSONObject row=snapshot.items.optJSONObject(i);
            if(row!=null&&target.equals(row.optString("url"))){snapshot.position=i;return;}
        }
    }
    private CatalogSnapshot catalogHit(String url,int style,int page){
        CatalogSnapshot hit=catalogSnapshots.get(catalogKey(url,style,page));
        return hit!=null&&android.os.SystemClock.elapsedRealtime()-hit.time<CATALOG_TTL?hit:null;
    }
    private void renderCatalogSnapshot(WebView view,String url,int page,CatalogSnapshot hit,int generation,boolean restoreFocus){
        galleryPages=hit.pages;currentGalleryPage=page;galleryLoadedStyle=galleryStyle;
        galleryCatalogPages.put(url,page);visibleCatalogKey=catalogKey(url,galleryStyle,page);
        galleryData=hit.items;galleryDataGeneration=generation;galleryHome=galleryIsHome(url);
        galleryPosition=restoreFocus?Math.min(Math.max(0,hit.position),hit.items.length()-1):0;
        nativeCatalogLayer.setVisibility(View.VISIBLE);view.setVisibility(View.INVISIBLE);
        displayGalleryPage();addNativeFilmPagination(hit.pages);stylePageStrip();
        nativeCatalogGrid.post(()->{
            if(generation!=nativeCatalogGeneration||!nativeCatalogLayer.isShown())return;
            sidebarResizeCatalogCards(nativeCatalogGrid.getWidth());
            if(!showingNewLayout()){
                if(restoreFocus&&galleryPosition<nativeCatalogGrid.getChildCount()&&galleryPosition>=0)
                    nativeCatalogGrid.getChildAt(galleryPosition).requestFocus();
                else focusClassicPage();
            }
        });
        loading.setText("● "+titleFor(url)+" "+hit.items.length());
    }
    private boolean restoreCatalogOnStart(WebView view,String url){
        if(forceCatalogRefresh){forceCatalogRefresh=false;return false;}
        Integer saved=galleryCatalogPages.get(url);
        int page=saved==null?1:saved;
        CatalogSnapshot hit=catalogSnapshots.get(catalogKey(url,galleryStyle,page));
        if(hit==null||android.os.SystemClock.elapsedRealtime()-hit.time>24L*60*60*1000)return false;
        inlinePageLoading=false;inlinePageBackward=false;
        restoredCatalogUrl=url;
        renderCatalogSnapshot(view,url,page,hit,nativeCatalogGeneration,true);
        return true;
    }
    private void prefetchCatalog(WebView view,String url,int generation){
        int next=adjacentPage(true),style=galleryStyle;
        if(next<=0||!prefs.getBoolean("gallery_prefetch",true)||catalogHit(url,style,next)!=null)return;
        galleryClock.postDelayed(()->{
            if(generation==nativeCatalogGeneration&&galleryStyle==style&&nativeCatalogLayer.isShown()&&
                java.util.Objects.equals(url,view.getUrl())&&!inlinePageLoading)
                loadNativeFilmsFromPage(view,next,true);
        },1100);
    }
    private boolean focusActiveCatalogTab(){
        if(nativeCatalogLayer==null||!nativeCatalogLayer.isShown()||tabs==null||active<0||active>=tabs.length)return false;
        View target=galleryStyle==4?tabs[active]:menuItems!=null?menuItems[active]:null;
        if(target==null||!target.isShown())return false;
        if(menuActions!=null)for(Button b:menuActions)if(b!=null&&b.hasFocus())return false;
        if(menuItems!=null)for(View v:menuItems)if(v!=null&&v.hasFocus())return false;
        return target.requestFocus();
    }
    private ImageView galleryListPreview;
    private void addListPreview(FrameLayout hero,int tx,int tw,int ty,int unit){
        int room=Math.max(0,ty-3*unit),width=Math.min(tw,room*16/9),height=width*9/16;
        if(width<unit*4||height<unit*3)return;
        galleryListPreview=new ImageView(this);
        galleryListPreview.setScaleType(ImageView.ScaleType.CENTER_CROP);
        galleryListPreview.setBackground(shape(0x18303030,12));galleryListPreview.setClipToOutline(true);
        galleryListPreview.setImportantForAccessibility(View.IMPORTANT_FOR_ACCESSIBILITY_NO);
        hero.addView(galleryListPreview,sceneBox(tx+(tw-width)/2,Math.max(unit,(ty-height)/2),width,height));
    }
    private void updateListPreview(Bitmap wide,ImageView source){
        if(galleryListPreview==null)return;
        if(wide==null&&source!=null&&source.getDrawable() instanceof android.graphics.drawable.BitmapDrawable)
            wide=((android.graphics.drawable.BitmapDrawable)source.getDrawable()).getBitmap();
        galleryListPreview.setImageBitmap(wide!=null&&wide.getWidth()>wide.getHeight()?wide:null);
    }
    private static boolean suitableArt(int w,int h,boolean tall){
        if(w<=0||h<=0||w>8192||h>8192)return false;
        float ratio=w/(float)h;
        return tall?w>=600&&h>=900&&ratio>=.59f&&ratio<=.75f:
            w>=1280&&h>=720&&ratio>=1.60f&&ratio<=1.96f;
    }
    private final Object galleryCacheLock=new Object();
    private long artCacheLimit(){return Math.max(128,Math.min(1024,prefs.getInt("gallery_cache_mb",256)))*1024L*1024L;}
    private long artCacheSize(){
        long size=0;
        java.io.File[] files=new java.io.File(getCacheDir(),"tvmaze-v1").listFiles();
        if(files!=null)for(java.io.File f:files)if(f.isFile())size+=f.length();
        return size;
    }
    private void trimArtCache(boolean clear){
        synchronized(galleryCacheLock){
            java.io.File[] files=new java.io.File(getCacheDir(),"tvmaze-v1").listFiles();
            if(files==null)return;
            java.util.Arrays.sort(files,(a,b)->Long.compare(a.lastModified(),b.lastModified()));
            long size=artCacheSize();int count=files.length;
            long limit=clear?0:artCacheLimit();
            for(java.io.File f:files){
                if(!clear&&size<=limit&&count<=4096)break;
                if(f.getName().endsWith(".tmp"))continue;
                long n=f.length();if(f.delete()){size-=n;count--;}
            }
        }
    }
    private void galleryCacheDialog(){
        String[] choices={"Размер кэша · "+prefs.getInt("gallery_cache_mb",256)+" МБ",
            "Предзагрузка страниц · "+(prefs.getBoolean("gallery_prefetch",true)?"вкл.":"выкл."),
            "Очистить кэш ("+(artCacheSize()/1048576)+" МБ)"};
        galleryDialog().setTitle("Производительность и кэш").setItems(choices,(d,i)->{
            if(i==0){
                final int[] sizes={128,256,512,1024};
                galleryDialog().setTitle("Максимальный размер").setItems(new String[]{"128 МБ","256 МБ","512 МБ","1 ГБ"},(x,k)->{
                    prefs.edit().putInt("gallery_cache_mb",sizes[k]).apply();
                    catalogImagePool.execute(()->trimArtCache(false));
                }).show();
            }else if(i==1){
                prefs.edit().putBoolean("gallery_prefetch",!prefs.getBoolean("gallery_prefetch",true)).apply();
            }else{
                posterMemory.evictAll();catalogSnapshots.evictAll();
                catalogImagePool.execute(()->{trimArtCache(true);runOnUiThread(()->Toast.makeText(this,"Кэш очищен",Toast.LENGTH_SHORT).show());});
            }
        }).setNegativeButton("Закрыть",null).show();
    }
    private Bitmap decodeSiteArt(byte[] bytes){
        BitmapFactory.Options options=new BitmapFactory.Options();options.inJustDecodeBounds=true;
        BitmapFactory.decodeByteArray(bytes,0,bytes.length,options);
        if(options.outWidth<1||options.outHeight<1||options.outWidth>8192||options.outHeight>8192)return null;
        options.inSampleSize=1;
        while(Math.max(options.outWidth,options.outHeight)/options.inSampleSize>1920)options.inSampleSize*=2;
        options.inJustDecodeBounds=false;options.inPreferredConfig=Bitmap.Config.RGB_565;
        return BitmapFactory.decodeByteArray(bytes,0,bytes.length,options);
    }
    // Additional search only for missing art. Wikimedia search is intentionally
    // conservative: exact title/format and public-domain or CC0 license.
    private long wikiNext,wikiPause;
    private static boolean wikiArtUrl(String value){
        return value!=null&&value.startsWith("https://upload.wikimedia.org/wikipedia/commons/")&&
            value.length()<1500&&!value.contains("?")&&!value.contains("#");
    }
    private byte[] wikiGet(String url,int limit,int scene)throws Exception{
        if(!url.startsWith("https://commons.wikimedia.org/w/api.php?")&&!wikiArtUrl(url))throw new java.io.IOException();
        javax.net.ssl.HttpsURLConnection c=(javax.net.ssl.HttpsURLConnection)new URL(url).openConnection();
        try{
            c.setInstanceFollowRedirects(false);c.setConnectTimeout(3500);c.setReadTimeout(4500);
            c.setRequestProperty("User-Agent","RuFilmTV-Gallery/4.3 (https://github.com/phenomenal050/rufilm-tv)");
            int code=c.getResponseCode();
            if(code==429||code==503)wikiPause=android.os.SystemClock.elapsedRealtime()+60000;
            if(code!=200||c.getContentLength()>limit)throw new java.io.IOException();
            try(InputStream in=c.getInputStream()){return mazeBytes(in,limit,scene);}
        }finally{c.disconnect();}
    }
    private String wikiMeta(org.json.JSONObject metadata,String field){
        org.json.JSONObject item=metadata==null?null:metadata.optJSONObject(field);
        return item==null?"":item.optString("value");
    }
    private Bitmap wikiCover(MazeQuery q,boolean tall,int scene)throws Exception{
        if(!mazeCurrent(scene)||q.normalized.length()<4||android.os.SystemClock.elapsedRealtime()<wikiPause)return null;
        java.io.File entry=mazeFile("commons68|"+q.cacheId()+"|"+tall);
        byte[] saved=mazeRead(entry,8192,7L*86400000,scene);
        String url="";
        if(saved!=null)url=new String(saved,"UTF-8");
        else{
            long delay=wikiNext-android.os.SystemClock.elapsedRealtime();
            if(delay>0)Thread.sleep(delay);
            if(!mazeCurrent(scene))return null;
            wikiNext=android.os.SystemClock.elapsedRealtime()+1100;
            String term="\""+q.name.replace("\"","")+"\" "+(tall?"poster":"backdrop OR still");
            String api="https://commons.wikimedia.org/w/api.php?action=query&generator=search&gsrnamespace=6&gsrlimit=12&gsrsearch="+Uri.encode(term)+
                "&prop=imageinfo&iiprop=url%7Csize%7Cextmetadata&iiurlwidth="+(tall?1200:1920)+"&format=json";
            org.json.JSONObject root=new org.json.JSONObject(new String(wikiGet(api,1048576,scene),"UTF-8"));
            org.json.JSONObject result=root.optJSONObject("query");
            org.json.JSONObject rows=result==null?null:result.optJSONObject("pages");
            int matches=0;
            if(rows!=null)for(java.util.Iterator<String> it=rows.keys();it.hasNext();){
                org.json.JSONObject row=rows.optJSONObject(it.next());
                if(row==null)continue;
                String name=mazeNormalize(row.optString("title").replaceFirst("(?i)^File:","").replaceFirst("\\.[^.]+$",""));
                String marker=tall?"poster":"backdrop";
                boolean exact=q.year.isEmpty()?(name.equals(q.normalized+" "+marker)||name.equals(q.normalized+" "+(tall?"постер":"кадр"))):
                    name.equals(q.normalized+" "+q.year+" "+marker);
                if(!exact)continue;
                org.json.JSONArray images=row.optJSONArray("imageinfo");
                org.json.JSONObject info=images==null?null:images.optJSONObject(0);
                if(info==null||!suitableArt(info.optInt("width"),info.optInt("height"),tall))continue;
                org.json.JSONObject meta=info.optJSONObject("extmetadata");
                String license=wikiMeta(meta,"LicenseShortName");
                if(!("Public domain".equalsIgnoreCase(license)||"CC0".equalsIgnoreCase(license)||"CC0 1.0".equalsIgnoreCase(license)))continue;
                String link=info.optString("thumburl",info.optString("url"));
                if(!wikiArtUrl(link))continue;
                matches++;url=link;
            }
            if(matches!=1)url="";
            mazeSave(entry,url.getBytes("UTF-8"));
        }
        if(!wikiArtUrl(url))return null;
        Bitmap hit=posterMemory.get("commons|"+url);
        if(hit!=null)return hit;
        java.io.File file=mazeFile("commons|"+url);
        byte[] data=mazeRead(file,8*1024*1024,30L*86400000,scene);
        boolean cold=data==null;
        if(cold)data=wikiGet(url,8*1024*1024,scene);
        return decodeCover("commons|"+url,data,tall,scene,cold,file);
    }
    private String bestTmdbArt(org.json.JSONArray images,boolean tall){
        if(images==null)return "";
        double best=-1;String path="";
        for(int i=0;i<images.length();i++){
            org.json.JSONObject image=images.optJSONObject(i);if(image==null)continue;
            int w=image.optInt("width"),h=image.optInt("height");
            if(!suitableArt(w,h,tall))continue;
            String candidate=tmdbImage(image.optString("file_path"),"original");
            if(candidate.isEmpty())continue;
            String lang=image.optString("iso_639_1");
            double score=(tall&&"ru".equals(lang)?30:!tall&&("null".equals(lang)||lang.isEmpty())?30:0)+
                Math.min(10,image.optDouble("vote_average",0))+Math.min(10,w/(tall?150d:300d));
            if(score>best){best=score;path=candidate;}
        }
        return path;
    }
    private String tmdbAlternative(org.json.JSONObject info,MazeQuery q,boolean tall,int scene)throws Exception{
        int id=info.optInt("id");String type=info.optString("type");
        if(id<=0||!("movie".equals(type)||"tv".equals(type))||!tmdbEnabled()||!mazeCurrent(scene))return "";
        java.io.File file=mazeFile("tmdb68images|"+type+"|"+id);
        byte[] saved=mazeRead(file,8192,7L*86400000,scene);
        org.json.JSONObject result;
        if(saved!=null)result=new org.json.JSONObject(new String(saved,"UTF-8"));
        else{
            org.json.JSONObject all=tmdbJson(type+"/"+id+"/images?include_image_language=ru,en,null",tmdbRead());
            result=new org.json.JSONObject().put("poster",bestTmdbArt(all.optJSONArray("posters"),true))
                .put("wide",bestTmdbArt(all.optJSONArray("backdrops"),false));
            mazeSave(file,result.toString().getBytes("UTF-8"));
        }
        return result.optString(tall?"poster":"wide");
    }
