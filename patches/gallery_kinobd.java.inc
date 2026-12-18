    // KinoBD is opt-in and stays off until a known title and a portrait actually decode on this device.
    private static final String BD_ROOT="https://kinobd.net/";
    private volatile long bdNext,bdPause;
    private volatile String bdMessage="";
    private boolean bdEnabled(){return prefs.contains("gallery_bd_route");}
    private static boolean bdRoute(String route){
        return route!=null&&route.matches("api/films/search/(name|title|query|text|name_ru)\\?(query|q|name|value|search|title|text)=");
    }
    private static String bdSchema(org.json.JSONObject spec)throws Exception{
        org.json.JSONArray params=spec.getJSONObject("paths").getJSONObject("/api/films/search/{type}").getJSONObject("get").getJSONArray("parameters");
        String type="",field="";
        for(int i=0;i<params.length();i++){
            org.json.JSONObject p=params.getJSONObject(i);
            String key=p.optString("name");
            if("query".equals(p.optString("in"))&&key.matches("query|q|name|value|search|title|text"))field=key;
            if(!"type".equals(key))continue;
            org.json.JSONObject schema=p.optJSONObject("schema");if(schema==null)continue;
            org.json.JSONArray values=schema.optJSONArray("enum");
            if(values!=null)for(int j=0;j<values.length();j++){
                String value=values.optString(j);
                if(value.matches("name|title|query|text|name_ru")){type=value;break;}
            }
            if(type.isEmpty())type=p.optString("example",schema.optString("example"));
        }
        String route="api/films/search/"+type+"?"+field+"=";
        if(!bdRoute(route))throw new java.io.IOException();
        return route;
    }
    private byte[] bdGet(String relative,int scene)throws Exception{
        long now=android.os.SystemClock.elapsedRealtime();
        if(now<bdPause)throw new java.io.IOException();
        if(now<bdNext)Thread.sleep(bdNext-now);
        if(scene!=-1&&(!mazeCurrent(scene)||!bdEnabled()))throw new java.io.InterruptedIOException();
        bdNext=android.os.SystemClock.elapsedRealtime()+1100;
        javax.net.ssl.HttpsURLConnection c=(javax.net.ssl.HttpsURLConnection)new URL(BD_ROOT+relative).openConnection();
        try{
            c.setInstanceFollowRedirects(false);c.setConnectTimeout(3500);c.setReadTimeout(5000);
            c.setRequestProperty("Accept","application/json");
            if(c.getResponseCode()!=200)throw new java.io.IOException();
            try(InputStream in=c.getInputStream()){return mazeBytes(in,2097152,scene);}
        }catch(java.io.IOException e){
            if(!(e instanceof java.io.InterruptedIOException)||e instanceof java.net.SocketTimeoutException)
                bdPause=android.os.SystemClock.elapsedRealtime()+120000;
            throw e;
        }finally{c.disconnect();}
    }
    private static String bdImage(String url){
        if(url!=null&&url.matches("https://(www\\.|cdn\\.|img\\.)?kinobd\\.net/[A-Za-z0-9/_-]+\\.(webp|jpg|jpeg|png)"))return url;
        return pkImage(url);
    }
    private static String bdValue(org.json.JSONObject row,String... names){
        for(String key:names)if(!row.isNull(key)&&row.opt(key) instanceof String&&!row.optString(key).isEmpty())return row.optString(key);
        return "";
    }
    private org.json.JSONObject bdSearch(MazeQuery q,String route,int scene)throws Exception{
        if(!bdRoute(route))throw new java.io.IOException();
        String raw=new String(bdGet(route+Uri.encode(q.name),scene),"UTF-8");
        Object parsed=new org.json.JSONTokener(raw).nextValue();
        if(parsed instanceof org.json.JSONObject){
            org.json.JSONObject root=(org.json.JSONObject)parsed;
            parsed=root.opt("data");if(parsed==null)parsed=root.opt("items");
            if(parsed instanceof org.json.JSONObject)parsed=((org.json.JSONObject)parsed).opt("data");
        }
        if(!(parsed instanceof org.json.JSONArray))throw new java.io.IOException();
        org.json.JSONArray rows=(org.json.JSONArray)parsed,docs=new org.json.JSONArray();
        for(int i=0;i<rows.length();i++){
            org.json.JSONObject row=rows.optJSONObject(i);if(row==null)continue;
            String type=mazeNormalize(bdValue(row,"type","type_name","kind"));
            int kind=type.matches("tv show|show|тв шоу|телешоу")?6:type.matches("tv series|series|serial|сериал|мини сериал")?2:
                type.matches("cartoon|anime|мультфильм")?3:type.matches("film|movie|фильм")?1:0;
            if(kind==0&&row.has("is_series"))kind=row.optInt("is_series")==1||row.optBoolean("is_series")?2:1;
            if(kind==0)continue;
            docs.put(new org.json.JSONObject().put("id",row.optInt("id")).put("typeNumber",kind)
                .put("year",row.optInt("year")).put("name",bdValue(row,"name_ru","title_ru","name","title"))
                .put("alternativeName",bdValue(row,"name_original","name_en","original_title"))
                .put("poster",bdImage(bdValue(row,"poster_url","poster","posterUrl")))
                .put("wide",bdImage(bdValue(row,"backdrop_url","backdrop","cover_url"))));
        }
        org.json.JSONObject match=pkSelect(q,docs);
        return match==null?new org.json.JSONObject():match;
    }
    private org.json.JSONObject bdLookup(MazeQuery q,boolean tall,int scene)throws Exception{
        java.io.File file=mazeFile("bd1|"+q.cacheId());
        byte[] cached=mazeRead(file,12288,14L*86400000,scene);
        if(cached!=null)return new org.json.JSONObject(new String(cached,"UTF-8"));
        if(!tall)return null;
        try{
            org.json.JSONObject row=bdSearch(q,prefs.getString("gallery_bd_route",""),scene);
            if(mazeCurrent(scene)){bdMessage="";mazeSave(file,row.toString().getBytes("UTF-8"));}
            return row;
        }catch(Exception failure){
            if(mazeCurrent(scene))bdMessage="KinoBD временно недоступен";
            throw failure;
        }
    }
    private void bdSettings(){
        galleryDialog().setTitle("KinoBD · экспериментально")
            .setMessage("Без ключа. Проверка ищет сериал «Кухня» и загружает постер. Источник включится только после успешной проверки. При поиске сайт получит названия.")
            .setNegativeButton("Назад",null).setPositiveButton(bdEnabled()?"Отключить":"Проверить и включить",(d,w)->{
                if(bdEnabled()){
                    prefs.edit().remove("gallery_bd_route").apply();bdMessage="";resetCoverTotals();saveGalleryOptions();return;
                }
                Toast.makeText(this,"Проверяем KinoBD…",Toast.LENGTH_SHORT).show();
                keyCheckPool.execute(()->{
                    String tested=null;
                    try{
                        String route=bdSchema(new org.json.JSONObject(new String(bdGet("docs/api-docs.json",-1),"UTF-8")));
                        org.json.JSONObject result=bdSearch(new MazeQuery("Кухня (2012)","/serials/sample",""),route,-1);
                        String url=bdImage(result.optString("poster"));
                        if(!url.isEmpty()){
                            byte[] data=pkImageBytes(url,5242880,-1,COVER_BD);
                            BitmapFactory.Options opt=new BitmapFactory.Options();opt.inJustDecodeBounds=true;
                            BitmapFactory.decodeByteArray(data,0,data.length,opt);
                            if(opt.outWidth>=100&&opt.outHeight>opt.outWidth&&opt.outHeight<=8192){
                                opt.inSampleSize=16;opt.inJustDecodeBounds=false;
                                Bitmap bitmap=BitmapFactory.decodeByteArray(data,0,data.length,opt);
                                if(bitmap!=null){bitmap.recycle();tested=route;}
                            }
                        }
                    }catch(Exception ignored){}
                    final String route=tested;
                    runOnUiThread(()->{
                        if(isDestroyed())return;
                        if(route!=null){
                            prefs.edit().putString("gallery_bd_route",route).apply();
                            bdMessage="";resetCoverTotals();saveGalleryOptions();
                        }
                        Toast.makeText(this,route==null?"KinoBD не подтвердил поиск и постер. Источник выключен.":"KinoBD подключён",Toast.LENGTH_LONG).show();
                    });
                });
            }).show();
    }
