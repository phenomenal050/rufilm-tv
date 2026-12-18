    // Only show names from the TV and series categories are sent to the public TVmaze API.
    private volatile boolean mazeEnabled;
    private volatile int mazeScene;
    private final java.util.concurrent.ExecutorService mazePool=java.util.concurrent.Executors.newSingleThreadExecutor();
    private long mazeNextQuery,mazeRetry;
    private void mazeDialog(){
        galleryDialog().setTitle("Обложки TVmaze")
            .setMessage("Для сериалов и передач приложение ищет постеры и широкие кадры по названию. "+
                "Если подходящей картинки нет, остаётся обложка сайта.\n\nПри включении названия передаются TVmaze. "+
                "Изображения сохраняются в кеше устройства.\n\nИсточник данных — TVmaze · CC BY-SA")
            .setPositiveButton(mazeEnabled?"Отключить":"Включить",(d,i)->{
                mazeEnabled=!mazeEnabled;
                mazeScene++;
                prefs.edit().putBoolean("gallery_tvmaze",mazeEnabled).apply();
                saveGalleryOptions();
            }).setNegativeButton("Закрыть",null)
            .setNeutralButton("TVmaze.com",(d,i)->{
                try{startActivity(new Intent(Intent.ACTION_VIEW,Uri.parse("https://www.tvmaze.com/")));}
                catch(android.content.ActivityNotFoundException unavailable){
                    Toast.makeText(this,"www.tvmaze.com",Toast.LENGTH_LONG).show();
                }
            }).show();
    }
    private static String mazeNormalize(String value){
        return value.toLowerCase(java.util.Locale.ROOT).replace('ё','е').replaceAll("[^\\p{L}\\p{Nd}]+"," ").trim();
    }
    private static final class MazeQuery{
        final String name,normalized,year;
        MazeQuery(String title){
            String clean=title.trim().replaceFirst("(?iu)\\s+(?:от\\s+)?\\d{1,2}[./]\\d{1,2}[./]\\d{4}.*$","")
                .replaceFirst("(?iu)[\\s.,:(–—-]+(?:\\d+(?:-?[яй])?\\s*(?:сезон|серия|выпуск|эпизод)|(?:сезон|серия|выпуск|эпизод)\\s*№?\\s*\\d+).*","").trim();
            java.util.regex.Matcher m=java.util.regex.Pattern.compile("\\s+\\(((?:19|20)\\d{2})\\)$").matcher(clean);
            if(m.find()){year=m.group(1);clean=clean.substring(0,m.start()).trim();}
            else year="";
            name=clean;normalized=mazeNormalize(name);
        }
        boolean accepts(String candidate,String premiered){
            return !normalized.isEmpty()&&normalized.equals(mazeNormalize(candidate))&&
                (year.isEmpty()||premiered.startsWith(year+"-"));
        }
    }
    private static boolean mazeShow(String url){
        return url!=null&&(url.contains("/serials/")||url.contains("/tv-show/"));
    }
    private static String mazeImageUrl(String value){
        return value!=null&&value.matches("https://static\\.tvmaze\\.com/uploads/images/[a-z_]+/[0-9]+/[0-9]+\\.(jpg|jpeg|png|webp)")?value:"";
    }
    private static org.json.JSONObject mazeSelect(MazeQuery q,org.json.JSONArray results){
        org.json.JSONObject found=null;
        for(int i=0;i<results.length();i++){
            org.json.JSONObject item=results.optJSONObject(i);
            org.json.JSONObject show=item==null?null:item.optJSONObject("show");
            if(show==null||show.optInt("id",0)<1||"Adult".equalsIgnoreCase(show.optString("type")))continue;
            if(!q.accepts(show.optString("name"),show.optString("premiered")))continue;
            if(found!=null&&found.optInt("id")!=show.optInt("id"))return null;
            found=show;
        }
        return found;
    }
    private static String mazeLandscape(org.json.JSONArray images){
        String best="";
        double score=Double.NEGATIVE_INFINITY;
        for(int i=0;i<images.length();i++){
            org.json.JSONObject item=images.optJSONObject(i);
            if(item==null||!"background".equals(item.optString("type")))continue;
            org.json.JSONObject sizes=item.optJSONObject("resolutions");
            org.json.JSONObject full=sizes==null?null:sizes.optJSONObject("original");
            if(full==null)continue;
            int w=full.optInt("width"),h=full.optInt("height");
            String url=mazeImageUrl(full.optString("url"));
            if(url.isEmpty()||w<480||h<240||w<=h)continue;
            double quality=Math.min(1920,w)/1920.0-Math.abs((double)w/h-16.0/9);
            if(quality>score){score=quality;best=url;}
        }
        return best;
    }
    private boolean mazeCurrent(int scene){return mazeEnabled&&scene==mazeScene&&!mazePool.isShutdown();}
    private byte[] mazeDownload(String url,int limit,int scene) throws Exception {
        long now=android.os.SystemClock.elapsedRealtime();
        if(now<mazeRetry)throw new java.io.InterruptedIOException();
        if(url.startsWith("https://api.tvmaze.com/")){
            if(mazeNextQuery>now)Thread.sleep(mazeNextQuery-now);
            mazeNextQuery=android.os.SystemClock.elapsedRealtime()+550;
        }else if(mazeImageUrl(url).isEmpty())throw new java.io.IOException();
        if(!mazeCurrent(scene))throw new java.io.InterruptedIOException();
        javax.net.ssl.HttpsURLConnection c=(javax.net.ssl.HttpsURLConnection)new java.net.URL(url).openConnection();
        try{
            c.setRequestProperty("User-Agent","RuFilmTV-Gallery/4.3 Android TV");
            c.setConnectTimeout(3500);c.setReadTimeout(4500);c.setInstanceFollowRedirects(false);
            int status=c.getResponseCode();
            if(status==429)mazeRetry=android.os.SystemClock.elapsedRealtime()+30000;
            if(status!=200||c.getContentLength()>limit)throw new java.io.IOException();
            try(java.io.InputStream in=c.getInputStream()){return mazeBytes(in,limit,scene);}
        }finally{c.disconnect();}
    }
    private byte[] mazeBytes(java.io.InputStream in,int limit,int scene) throws java.io.IOException{
        java.io.ByteArrayOutputStream out=new java.io.ByteArrayOutputStream();
        byte[] buffer=new byte[8192];int n;
        while((n=in.read(buffer))!=-1){
            if(!mazeCurrent(scene))throw new java.io.InterruptedIOException();
            if(out.size()+n>limit)throw new java.io.IOException();
            out.write(buffer,0,n);
        }
        return out.toByteArray();
    }
    private java.io.File mazeFile(String key) throws Exception{
        java.io.File dir=new java.io.File(getCacheDir(),"tvmaze-v1");
        if(!dir.isDirectory())dir.mkdirs();
        byte[] digest=java.security.MessageDigest.getInstance("SHA-256").digest(key.getBytes("UTF-8"));
        return new java.io.File(dir,android.util.Base64.encodeToString(digest,11));
    }
    private int mazeWrites;
    private void mazeSave(java.io.File file,byte[] bytes){
        try{
            java.io.File temp=java.io.File.createTempFile("art",".tmp",file.getParentFile());
            try{
                try(java.io.FileOutputStream out=new java.io.FileOutputStream(temp)){out.write(bytes);}
                if(!temp.renameTo(file))return;
            }finally{temp.delete();}
            if(mazeWrites++%8!=0&&bytes.length<524288)return;
            java.io.File[] files=file.getParentFile().listFiles();
            if(files==null)return;
            long size=0;
            for(java.io.File f:files)size+=f.length();
            if(size<=32L*1024*1024&&files.length<=512)return;
            java.util.Arrays.sort(files,(a,b)->Long.compare(a.lastModified(),b.lastModified()));
            int count=files.length;
            for(java.io.File f:files){
                if(size<=26L*1024*1024&&count<=440)break;
                long n=f.length();if(f.delete()){size-=n;count--;}
            }
        }catch(Exception ignored){}
    }
    private byte[] mazeRead(java.io.File file,int max,long ttl,int scene){
        long age=System.currentTimeMillis()-file.lastModified();
        if(!file.isFile()||file.length()>max||age<0||age>ttl)return null;
        try(java.io.FileInputStream in=new java.io.FileInputStream(file)){return mazeBytes(in,max,scene);}
        catch(java.io.IOException ignored){return null;}
    }
    private String mazeLookup(MazeQuery q,boolean tall,int scene)throws Exception{
        java.io.File file=mazeFile("name|"+q.normalized+"|"+q.year);
        byte[] saved=mazeRead(file,4096,7L*86400000,scene);
        org.json.JSONObject info;
        if(saved!=null)info=new org.json.JSONObject(new String(saved,"UTF-8"));
        else{
            String endpoint="https://api.tvmaze.com/search/shows?q="+Uri.encode(q.name);
            org.json.JSONObject show=mazeSelect(q,new org.json.JSONArray(new String(mazeDownload(endpoint,1048576,scene),"UTF-8")));
            info=new org.json.JSONObject();
            if(show!=null){
                info.put("id",show.optInt("id"));
                org.json.JSONObject image=show.optJSONObject("image");
                if(image!=null){
                    info.put("poster",mazeImageUrl(image.optString("original")));
                    info.put("small",mazeImageUrl(image.optString("medium")));
                }
            }
            mazeSave(file,info.toString().getBytes("UTF-8"));
        }
        int id=info.optInt("id");
        if(id<1)return "";
        if(tall){
            String full=mazeImageUrl(info.optString("poster"));
            return full.isEmpty()?mazeImageUrl(info.optString("small")):full;
        }
        if(!info.has("wide")){
            String endpoint="https://api.tvmaze.com/shows/"+id+"/images";
            String wide=mazeLandscape(new org.json.JSONArray(new String(mazeDownload(endpoint,1048576,scene),"UTF-8")));
            info.put("wide",wide);
            mazeSave(file,info.toString().getBytes("UTF-8"));
        }
        return mazeImageUrl(info.optString("wide"));
    }
    private void mazeCover(FrameLayout art,ImageView original,String title,String url,boolean tall){
        if(!mazeEnabled||!mazeShow(url)||title==null||title.length()>220)return;
        MazeQuery q=new MazeQuery(title);
        if(q.normalized.isEmpty())return;
        int scene=mazeScene;
        // Draw the existing card immediately. Only visible cards schedule an enhancement.
        ImageView layer=new ImageView(this){
            boolean requested;
            @Override protected void onDraw(android.graphics.Canvas canvas){
                super.onDraw(canvas);
                if(requested||!mazeCurrent(scene)||!isShown())return;
                requested=true;
                java.lang.ref.WeakReference<ImageView> ref=new java.lang.ref.WeakReference<>(this);
                mazePool.execute(()->fetchMazeCover(ref,scene,q,tall));
            }
        };
        layer.setScaleType(ImageView.ScaleType.CENTER_CROP);
        FrameLayout.LayoutParams copy=(FrameLayout.LayoutParams)original.getLayoutParams();
        original.setTag(layer);
        art.addView(layer,1,new FrameLayout.LayoutParams(copy.width,copy.height,copy.gravity));
    }
    private void fetchMazeCover(java.lang.ref.WeakReference<ImageView> ref,int scene,MazeQuery q,boolean tall){
        if(!mazeCurrent(scene)||ref.get()==null)return;
        try{
            String url=mazeLookup(q,tall,scene);
            if(url.isEmpty()||!mazeCurrent(scene))return;
            Bitmap result=posterMemory.get(url);
            if(result==null){
                java.io.File file=mazeFile(url);
                int max=5*1024*1024;
                byte[] bytes=mazeRead(file,max,30L*86400000,scene);
                boolean cold=bytes==null;
                if(cold)bytes=mazeDownload(url,max,scene);
                BitmapFactory.Options options=new BitmapFactory.Options();options.inJustDecodeBounds=true;
                BitmapFactory.decodeByteArray(bytes,0,bytes.length,options);
                if(options.outWidth<1||options.outHeight<1||options.outWidth>8192||options.outHeight>8192||
                    (tall?options.outWidth>=options.outHeight:options.outHeight>=options.outWidth))return;
                options.inSampleSize=1;
                while(options.outWidth/options.inSampleSize>(tall?768:1280)||options.outHeight/options.inSampleSize>(tall?1152:800))
                    options.inSampleSize*=2;
                options.inJustDecodeBounds=false;options.inPreferredConfig=Bitmap.Config.RGB_565;
                result=BitmapFactory.decodeByteArray(bytes,0,bytes.length,options);
                if(result==null||!mazeCurrent(scene))return;
                if(cold)mazeSave(file,bytes);
                posterMemory.put(url,result);
            }
            final Bitmap bitmap=result;
            runOnUiThread(()->{
                ImageView layer=ref.get();
                if(!mazeCurrent(scene)||layer==null||!layer.isAttachedToWindow()||isDestroyed())return;
                layer.setImageBitmap(bitmap);
                if(chosenPoster!=null&&chosenPoster.getTag()==layer&&!tall)showBackdrop(chosenPoster);
            });
        }catch(java.io.InterruptedIOException cancelled){/* Original image stays visible. */}
        catch(Exception unavailable){
            if(mazeCurrent(scene))mazeRetry=Math.max(mazeRetry,android.os.SystemClock.elapsedRealtime()+2000);
        }
    }
