    private static final String PACK_URL="https://raw.githubusercontent.com/phenomenal050/rufilm-tv-updates/main/posters/";
    private static final String PACK_TOGGLE="gallery_rufilm_posters";
    private volatile java.util.Map<String,org.json.JSONObject> packIndex;
    private volatile boolean packUpdating;
    private boolean packEnabled(){return prefs.getBoolean(PACK_TOGGLE,true);}
    private static String packPath(String relative){
        return relative!=null&&relative.matches("v[1-9][0-9]{0,4}/[a-z0-9-]{1,80}\\.webp")?relative:"";
    }
    private java.util.Map<String,org.json.JSONObject> parsePack(byte[] data)throws Exception{
        org.json.JSONObject root=new org.json.JSONObject(new String(data,"UTF-8"));
        org.json.JSONArray rows=root.getJSONArray("shows");
        if(root.optInt("version")!=1||rows.length()<1||rows.length()>2000)throw new java.io.IOException();
        java.util.Map<String,org.json.JSONObject> result=new java.util.HashMap<>();
        for(int i=0;i<rows.length();i++){
            org.json.JSONObject row=rows.getJSONObject(i);
            if(packPath(row.optString("poster")).isEmpty()||packPath(row.optString("wide")).isEmpty())throw new java.io.IOException();
            org.json.JSONArray aliases=row.optJSONArray("aliases");
            for(int j=-1;j<(aliases==null?0:aliases.length());j++){
                String name=mazeNormalize(j<0?row.optString("name"):aliases.optString(j));
                if(name.isEmpty()||name.length()>220||result.containsKey(name)&&result.get(name)!=row)throw new java.io.IOException();
                result.put(name,row);
            }
        }
        return result;
    }
    private byte[] packedBytes(String file,int max,int scene)throws Exception{
        try(InputStream in=getAssets().open("posters/"+file)){return mazeBytes(in,max,scene);}
    }
    private java.io.File packFile(){return new java.io.File(getFilesDir(),"gallery-posters.json");}
    private java.util.Map<String,org.json.JSONObject> localPack()throws Exception{
        java.util.Map<String,org.json.JSONObject> result=packIndex;
        if(result!=null)return result;
        byte[] cached=mazeRead(packFile(),524288,Long.MAX_VALUE,-1);
        if(cached!=null)try{result=parsePack(cached);}catch(Exception ignored){}
        if(result==null)result=parsePack(packedBytes("catalog.json",524288,-1));
        synchronized(this){if(packIndex==null)packIndex=result;return packIndex;}
    }
    private byte[] packDownload(String relative,int limit,int scene)throws Exception{
        if(!packEnabled()||(!"catalog.json".equals(relative)&&packPath(relative).isEmpty()))throw new java.io.IOException();
        javax.net.ssl.HttpsURLConnection c=(javax.net.ssl.HttpsURLConnection)new URL(PACK_URL+relative).openConnection();
        try{
            c.setInstanceFollowRedirects(false);c.setUseCaches(false);c.setConnectTimeout(3500);c.setReadTimeout(5500);
            if(c.getResponseCode()!=200||c.getContentLength()>limit)throw new java.io.IOException();
            try(InputStream in=c.getInputStream()){return mazeBytes(in,limit,scene);}
        }finally{c.disconnect();}
    }
    private void updatePack(boolean manual){
        if(packUpdating||!packEnabled())return;
        long age=System.currentTimeMillis()-prefs.getLong("gallery_pack_check",0);
        if(!manual&&age>=0&&age<21600000L)return;
        packUpdating=true;
        packPool.execute(()->{
            String message="Обновление недоступно. Сохранена предыдущая коллекция.";
            boolean ok=false;
            try{
                byte[] data=packDownload("catalog.json",524288,-1);
                java.util.Map<String,org.json.JSONObject> fresh=parsePack(data);
                if(!packEnabled())throw new java.io.InterruptedIOException();
                android.util.AtomicFile file=new android.util.AtomicFile(packFile());
                java.io.FileOutputStream out=file.startWrite();
                try{out.write(data);file.finishWrite(out);}catch(Exception e){file.failWrite(out);throw e;}
                synchronized(this){packIndex=fresh;}
                prefs.edit().putLong("gallery_pack_check",System.currentTimeMillis()).apply();
                message="RuFilm Posters · передач в коллекции — "+new java.util.HashSet<>(fresh.values()).size();
                ok=true;
            }catch(Exception ignored){}
            final String notice=message;
            final boolean updated=ok;
            runOnUiThread(()->{
                packUpdating=false;
                if(isDestroyed()||!manual||!packEnabled())return;
                if(updated){resetCoverTotals();saveGalleryOptions();}
                Toast.makeText(this,notice,Toast.LENGTH_LONG).show();
            });
        });
    }
    private final java.util.concurrent.ExecutorService packPool=java.util.concurrent.Executors.newSingleThreadExecutor();
    private void packOptions(){
        galleryDialog().setTitle("RuFilm Posters")
            .setMessage("Восемь передач уже в приложении. Каталог обновляется при запуске раз в 6 часов. Новые постеры и фоны загружаются с GitHub по мере просмотра. Названия передач в GitHub не отправляются.")
            .setPositiveButton(packEnabled()?"Отключить":"Включить",(d,w)->{
                prefs.edit().putBoolean(PACK_TOGGLE,!packEnabled()).apply();
                resetCoverTotals();saveGalleryOptions();updatePack(false);
            }).setNeutralButton("Обновить сейчас",(d,w)->{
                if(packEnabled())updatePack(true);
                else Toast.makeText(this,"Сначала включите коллекцию",Toast.LENGTH_SHORT).show();
            }).setNegativeButton("Закрыть",null).show();
    }
    private Bitmap packBitmap(MazeQuery q,boolean tall,int scene)throws Exception{
        if(!packEnabled()||!q.kind.equals("show"))return null;
        org.json.JSONObject row=localPack().get(q.normalized);
        if(row==null)return null;
        String relative=packPath(row.optString(tall?"poster":"wide"));
        String key=PACK_URL+relative;
        Bitmap cached=posterMemory.get(key);if(cached!=null)return cached;
        int limit=5*1024*1024;
        byte[] bytes;
        boolean cold=false;
        java.io.File file=mazeFile(key);
        try{bytes=packedBytes(relative,limit,scene);}
        catch(java.io.FileNotFoundException missing){
            bytes=mazeRead(file,limit,90L*86400000,scene);
            if(bytes==null){cold=true;bytes=packDownload(relative,limit,scene);}
        }
        return decodeCover(key,bytes,tall,scene,cold,file);
    }
    private static final String MISSING_PREF="gallery_missing_v1";
    private final java.util.LinkedHashMap<String,String> missingPosters=new java.util.LinkedHashMap<>();
    private void loadMissing(){
        try{
            org.json.JSONArray list=new org.json.JSONArray(prefs.getString(MISSING_PREF,"[]"));
            for(int i=0;i<list.length();i++){
                org.json.JSONArray item=list.getJSONArray(i);
                missingPosters.put(item.getString(0),item.getString(1));
            }
        }catch(Exception ignored){}
    }
    private void noteMissing(MazeQuery q,int source){
        if(q.normalized.isEmpty()||q.kind.isEmpty()||source==COVER_ERROR)return;
        String key=q.cacheId();
        if(source==COVER_NONE){
            if(missingPosters.containsKey(key))return;
            String group=q.kind.equals("show")?"ТВ":q.kind.equals("movie")?"Фильм":q.kind.equals("series")?"Сериал":"Мультфильм";
            String text=group+" · "+q.name+(q.year.isEmpty()?"":" ("+q.year+")")+(q.channel.isEmpty()?"":" · "+q.channel.toUpperCase(java.util.Locale.ROOT));
            missingPosters.put(key,text);
            if(missingPosters.size()>300)missingPosters.remove(missingPosters.keySet().iterator().next());
        }else if(missingPosters.remove(key)==null)return;
        galleryClock.removeCallbacks(storeMissing);
        galleryClock.postDelayed(storeMissing,500);
    }
    private final Runnable storeMissing=()->{
        org.json.JSONArray list=new org.json.JSONArray();
        for(java.util.Map.Entry<String,String> row:missingPosters.entrySet())
            list.put(new org.json.JSONArray().put(row.getKey()).put(row.getValue()));
        prefs.edit().putString(MISSING_PREF,list.toString()).apply();
    };
    private void showMissing(){
        java.util.List<String> titles=new java.util.ArrayList<>(missingPosters.values());
        java.util.Collections.sort(titles);
        String list=android.text.TextUtils.join("\n",titles);
        AlertDialog.Builder dialog=galleryDialog().setTitle("Карточки без постеров · "+titles.size())
            .setMessage(titles.isEmpty()?"Пока список пуст. Проверьте страницу или откройте каталог с вертикальными карточками.":list)
            .setNegativeButton("Закрыть",null).setPositiveButton("Проверить постеры",(d,w)->showCoverCheck());
        if(!titles.isEmpty())dialog.setNeutralButton("Скопировать",(d,w)->{
            android.content.ClipboardManager clipboard=(android.content.ClipboardManager)getSystemService(CLIPBOARD_SERVICE);
            if(clipboard!=null)clipboard.setPrimaryClip(android.content.ClipData.newPlainText("RuFilm Posters",list));
        });
        dialog.show();
    }
