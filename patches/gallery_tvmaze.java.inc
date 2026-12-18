    // Only series and TV shows are sent to TVmaze.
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
                resetCoverTotals();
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
        final String name,normalized,year,kind,channel;
        MazeQuery(String title){this(title,"","");}
        MazeQuery(String title,String url,String meta){
            kind=url.contains("/tv-show/")?"show":url.contains("/serials/")?"series":
                url.contains("/films/")?"movie":url.contains("/cartoon/")?"cartoon":"";
            String clean=title.trim().replaceFirst("(?iu)[\\s(\\[–—-]+(?:(?:выпуск|эфир)\\s+)?(?:от\\s+)?\\d{1,2}[./]\\d{1,2}[./]\\d{4}.*$","")
                .replaceFirst("(?iu)[\\s.,:(\\[–—-]+(?:\\d+(?:\\s*[-–—]\\s*\\d+)?(?:-?[яй])?\\s*(?:сезон|серия|выпуск|эпизод|серии)|(?:сезон|серия|выпуск|эпизод|серии)\\s*№?\\s*\\d+|s\\d+e\\d+).*","")
                .replaceFirst("(?iu)\\s+[-–—:]?\\s*(?:все серии|новый выпуск|последний выпуск)\\s*$","")
                .replaceFirst("[\\s:–—-]+$","").trim();
            java.util.regex.Matcher m=java.util.regex.Pattern.compile("\\s+[\\[(]((?:19|20)\\d{2})[)\\]]$").matcher(clean);
            java.util.regex.Matcher fromMeta=java.util.regex.Pattern.compile("^\\s*((?:19|20)\\d{2})(?:,|\\s*•|$)").matcher(meta);
            if(m.find()){year=m.group(1);clean=clean.substring(0,m.start()).trim();}
            else year=kind.equals("movie")&&fromMeta.find()?fromMeta.group(1):"";
            String station="";
            String info=" "+mazeNormalize(meta)+" ";
            for(String possible:new String[]{"первый канал","россия 1","нтв","стс","тнт","пятница","рен тв","тв 3","домашний"}){
                if(info.contains(" "+possible+" ")){station=possible;break;}
            }
            name=clean;normalized=mazeNormalize(name);channel=station;
        }
        String cacheId(){return kind+"|"+normalized+"|"+year+"|"+channel;}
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
        int best=-1;
        boolean tie=false;
        for(int i=0;i<results.length();i++){
            org.json.JSONObject item=results.optJSONObject(i);
            org.json.JSONObject show=item==null?null:item.optJSONObject("show");
            if(show==null||show.optInt("id",0)<1||"Adult".equalsIgnoreCase(show.optString("type")))continue;
            if(!q.accepts(show.optString("name"),show.optString("premiered")))continue;
            int score=0;
            if(!q.kind.isEmpty()){
                org.json.JSONObject channel=show.optJSONObject("network");
                if(channel==null)channel=show.optJSONObject("webChannel");
                org.json.JSONObject country=channel==null?null:channel.optJSONObject("country");
                if(q.kind.equals("show")){
                    if("Scripted".equals(show.optString("type")))continue;
                    if(country!=null&&"RU".equals(country.optString("code")))score+=3;
                    if("Russian".equals(show.optString("language")))score+=2;
                }
                if(channel!=null&&!q.channel.isEmpty()){
                    String station=mazeNormalize(channel.optString("name"));
                    if(q.channel.equals(station))score+=9;
                    else if(!station.isEmpty())continue;
                }
            }
            if(score>best){found=show;best=score;tie=false;}
            else if(score==best&&found.optInt("id")!=show.optInt("id"))tie=true;
        }
        return tie?null:found;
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
    private boolean mazeCurrent(int scene){return scene==mazeScene&&!mazePool.isShutdown();}
    private byte[] mazeDownload(String url,int limit,int scene) throws Exception {
        long now=android.os.SystemClock.elapsedRealtime();
        if(!mazeEnabled||now<mazeRetry)throw new java.io.InterruptedIOException();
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
            if(scene!=-1&&!mazeCurrent(scene))throw new java.io.InterruptedIOException();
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
    private org.json.JSONObject mazeLookup(MazeQuery q,boolean tall,int scene)throws Exception{
        java.io.File file=mazeFile("show3|"+q.cacheId());
        byte[] saved=mazeRead(file,4096,7L*86400000,scene);
        org.json.JSONObject info=null;
        if(saved!=null)try{info=new org.json.JSONObject(new String(saved,"UTF-8"));}catch(Exception ignored){}
        if(info==null){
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
        if(id>0&&!info.has("wide")&&(!tall||info.optString("poster").isEmpty())){
            String endpoint="https://api.tvmaze.com/shows/"+id+"/images";
            org.json.JSONArray images=new org.json.JSONArray(new String(mazeDownload(endpoint,1048576,scene),"UTF-8"));
            info.put("wide",mazeLandscape(images));
            for(int i=0;i<images.length()&&info.optString("poster").isEmpty();i++){
                org.json.JSONObject row=images.optJSONObject(i);
                if(row==null||!"poster".equals(row.optString("type")))continue;
                org.json.JSONObject sizes=row.optJSONObject("resolutions");
                org.json.JSONObject full=sizes==null?null:sizes.optJSONObject("original");
                if(full!=null)info.put("poster",mazeImageUrl(full.optString("url")));
            }
            mazeSave(file,info.toString().getBytes("UTF-8"));
        }
        return info;
    }
