    // Optional image provider. No shared API credentials or catalogue cookies.
    private final java.util.concurrent.ExecutorService tmdbPool=java.util.concurrent.Executors.newSingleThreadExecutor();
    private volatile int tmdbScene;
    private int tmdbSetup;
    private volatile String tmdbCredential;
    private volatile long tmdbRetry;
    private static final String TMDB_ALIAS="gallery.tmdb.credential.v1";
    private static final String TMDB_PREF="gallery_tmdb_ciphertext";
    private boolean tmdbEnabled(){return prefs.contains(TMDB_PREF);}
    private javax.crypto.SecretKey tmdbSecret(boolean create) throws Exception {
        java.security.KeyStore store=java.security.KeyStore.getInstance("AndroidKeyStore");
        store.load(null);
        if(store.containsAlias(TMDB_ALIAS))return (javax.crypto.SecretKey)store.getKey(TMDB_ALIAS,null);
        if(!create)throw new java.security.KeyStoreException();
        javax.crypto.KeyGenerator gen=javax.crypto.KeyGenerator.getInstance("AES","AndroidKeyStore");
        gen.init(new android.security.keystore.KeyGenParameterSpec.Builder(TMDB_ALIAS,
                android.security.keystore.KeyProperties.PURPOSE_ENCRYPT|android.security.keystore.KeyProperties.PURPOSE_DECRYPT)
            .setBlockModes("GCM").setEncryptionPaddings("NoPadding").build());
        return gen.generateKey();
    }
    private String tmdbSeal(String value) throws Exception {
        javax.crypto.Cipher c=javax.crypto.Cipher.getInstance("AES/GCM/NoPadding");
        c.init(javax.crypto.Cipher.ENCRYPT_MODE,tmdbSecret(true));
        return android.util.Base64.encodeToString(c.getIV(),2)+"."+
            android.util.Base64.encodeToString(c.doFinal(value.getBytes("UTF-8")),2);
    }
    private String tmdbRead() throws Exception {
        String current=tmdbCredential;
        if(current!=null)return current;
        String[] parts=prefs.getString(TMDB_PREF,"").split("\\.");
        javax.crypto.Cipher c=javax.crypto.Cipher.getInstance("AES/GCM/NoPadding");
        c.init(javax.crypto.Cipher.DECRYPT_MODE,tmdbSecret(false),
            new javax.crypto.spec.GCMParameterSpec(128,android.util.Base64.decode(parts[0],2)));
        return new String(c.doFinal(android.util.Base64.decode(parts[1],2)),"UTF-8");
    }
    private void tmdbAbout(){
        LinearLayout box=new LinearLayout(this);
        box.setOrientation(LinearLayout.VERTICAL);
        box.setPadding(dp(24),dp(8),dp(24),dp(8));
        ImageView mark=new ImageView(this);
        mark.setImageResource(R.drawable.rf_tmdb);
        mark.setContentDescription("TMDB");
        box.addView(mark,new LinearLayout.LayoutParams(dp(90),dp(90)));
        box.addView(text("Источник изображений — The Movie Database\nhttps://www.themoviedb.org\n\n"+
            "This product uses the TMDB API but is not endorsed or certified by TMDB.",14,Color.WHITE,false));
        galleryDialog().setTitle("О приложении · RuFilmTV Gallery").setView(box).setPositiveButton("Закрыть",null).show();
    }
    private void tmdbDialog(){
        boolean enabled=tmdbEnabled();
        String[] opts=enabled?new String[]{"Заменить ключ","Отключить и удалить ключ","О приложении · TMDB"}:
            new String[]{"Подключить TMDB","О приложении · TMDB"};
        galleryDialog().setTitle("Обложки TMDB · "+(enabled?"вкл":"выкл")).setItems(opts,(d,index)->{
            if(index==0)tmdbInput();
            else if(index==opts.length-1)tmdbAbout();
            else{
                tmdbSetup++;tmdbScene++;tmdbCredential=null;
                prefs.edit().remove(TMDB_PREF).apply();
                tmdbPool.execute(()->{
                    try{java.security.KeyStore store=java.security.KeyStore.getInstance("AndroidKeyStore");
                        store.load(null);store.deleteEntry(TMDB_ALIAS);}catch(Exception ignored){}
                });
                saveGalleryOptions();
                Toast.makeText(this,"TMDB отключён. Ключ удалён.",Toast.LENGTH_SHORT).show();
            }
        }).show();
    }
    private void tmdbInput(){
        EditText input=new EditText(this);
        input.setSingleLine(true);input.setSaveEnabled(false);
        input.setHint("API Read Access Token или API Key");
        input.setInputType(android.text.InputType.TYPE_CLASS_TEXT|android.text.InputType.TYPE_TEXT_VARIATION_PASSWORD|
            android.text.InputType.TYPE_TEXT_FLAG_NO_SUGGESTIONS);
        input.setTextColor(Color.WHITE);
        if(android.os.Build.VERSION.SDK_INT>=26)input.setImportantForAutofill(View.IMPORTANT_FOR_AUTOFILL_NO);
        AlertDialog dialog=galleryDialog().setTitle("Подключить TMDB")
            .setMessage("Ключ из настроек API на themoviedb.org хранится на устройстве в зашифрованном виде. "+
                "Для подбора обложек TMDB получит названия из каталога. Если совпадения нет, останется исходное изображение.")
            .setView(input).setNegativeButton("Отмена",null).setPositiveButton("Проверить",null).show();
        if(dialog.getWindow()!=null)dialog.getWindow().addFlags(WindowManager.LayoutParams.FLAG_SECURE);
        dialog.setOnDismissListener(d->{tmdbSetup++;input.setText("");});
        Button check=dialog.getButton(AlertDialog.BUTTON_POSITIVE);
        check.setOnClickListener(v->{
            String key=input.getText().toString().trim().replaceFirst("(?i)^Bearer\\s+","");
            if(!key.matches("[A-Za-z0-9._~-]{20,4096}")){
                input.setError("Проверьте ключ или токен");return;
            }
            check.setEnabled(false);check.setText("Проверка…");
            int ticket=++tmdbSetup;
            tmdbPool.execute(()->{
                String sealed=null;
                String error="Нет ответа TMDB. Проверьте соединение.";
                try{
                    org.json.JSONObject auth=tmdbJson("authentication",key);
                    if(auth.optBoolean("success",false)){
                        error="Не удалось зашифровать ключ на устройстве.";
                        sealed=tmdbSeal(key);
                    }else error="TMDB отклонил ключ.";
                }catch(java.net.ProtocolException denied){error="TMDB отклонил ключ.";}
                catch(Exception ignored){}
                final String result=sealed,message=error;
                runOnUiThread(()->{
                    if(ticket!=tmdbSetup||!dialog.isShowing()||isDestroyed())return;
                    if(result==null){
                        check.setText("Повторить");check.setEnabled(true);input.setError(message);return;
                    }
                    tmdbCredential=key;tmdbRetry=0;
                    prefs.edit().putString(TMDB_PREF,result).apply();
                    dialog.dismiss();saveGalleryOptions();
                    Toast.makeText(this,"TMDB подключён",Toast.LENGTH_SHORT).show();
                });
            });
        });
    }
    private byte[] tmdbGet(String url,String bearer,int limit) throws Exception {
        javax.net.ssl.HttpsURLConnection c=(javax.net.ssl.HttpsURLConnection)new java.net.URL(url).openConnection();
        try{
            c.setConnectTimeout(3500);c.setReadTimeout(4500);c.setInstanceFollowRedirects(false);
            c.setUseCaches(false);
            if(bearer!=null)c.setRequestProperty("Authorization","Bearer "+bearer);
            int status=c.getResponseCode();
            if(status==401||status==403)throw new java.net.ProtocolException();
            if(status==429)tmdbRetry=android.os.SystemClock.elapsedRealtime()+60000;
            if(status!=200||c.getContentLength()>limit)throw new java.io.IOException();
            try(java.io.InputStream in=c.getInputStream();java.io.ByteArrayOutputStream out=new java.io.ByteArrayOutputStream()){
                byte[] buffer=new byte[8192];int n;
                while((n=in.read(buffer))!=-1){
                    if(out.size()+n>limit)throw new java.io.IOException();
                    out.write(buffer,0,n);
                }
                return out.toByteArray();
            }
        }finally{c.disconnect();}
    }
    private org.json.JSONObject tmdbJson(String route,String key) throws Exception {
        boolean legacy=key.matches("[a-fA-F0-9]{32}");
        String api="https://api.themoviedb.org/3/"+route;
        if(legacy)api+=(route.contains("?")?"&":"?")+"api_key="+key;
        return new org.json.JSONObject(new String(tmdbGet(api,legacy?null:key,524288),"UTF-8"));
    }
    private static String tmdbNormalize(String value){
        return value.toLowerCase(java.util.Locale.ROOT).replace('ё','е').replaceAll("[^\\p{L}\\p{Nd}]+"," ").trim();
    }
    private static final class CoverQuery {
        final String query,medium,year;
        CoverQuery(String title,String url,String meta){
            medium=url.contains("/films/")?"movie":url.contains("/serials/")||url.contains("/tv-show/")?"tv":"multi";
            String clean=title.replaceAll("(?iu)\\s+(?:от\\s+)?\\d{1,2}[./]\\d{1,2}[./]\\d{4}.*$","")
                .replaceAll("(?iu)\\s*[(,–— -]+(?:\\d+\\s*(?:сезон|серия|выпуск)|(?:сезон|серия|выпуск)\\s*\\d+).*","").trim();
            java.util.regex.Matcher suffix=java.util.regex.Pattern.compile("\\s+\\(((?:19|20)\\d{2})\\)$").matcher(clean);
            java.util.regex.Matcher first=java.util.regex.Pattern.compile("^\\s*((?:19|20)\\d{2})(?:\\s*[,•|]|$)").matcher(meta);
            if(suffix.find()){
                year=suffix.group(1);clean=clean.substring(0,suffix.start()).trim();
            }else year=medium.equals("movie")&&first.find()?first.group(1):"";
            query=clean;
        }
        boolean matches(String name,String original,String date){
            String q=tmdbNormalize(query);
            return !q.isEmpty() && (q.equals(tmdbNormalize(name))||q.equals(tmdbNormalize(original))) &&
                (year.isEmpty()||date.startsWith(year+"-"));
        }
    }
    private String tmdbMatch(CoverQuery q,boolean tall,String key) throws Exception {
        org.json.JSONArray results=tmdbJson("search/"+q.medium+"?language=ru-RU&include_adult=false&query="+
                android.net.Uri.encode(q.query),key).getJSONArray("results");
        int id=-1;String found="",kind="";
        for(int i=0;i<results.length();i++){
            org.json.JSONObject item=results.optJSONObject(i);
            if(item==null||item.optBoolean("adult",false))continue;
            String type=item.optString("media_type",q.medium);
            if(!"movie".equals(type)&&!"tv".equals(type))continue;
            String name="movie".equals(type)?"title":"name";
            if(!q.matches(item.optString(name),item.optString("original_"+name),
                item.optString("movie".equals(type)?"release_date":"first_air_date")))continue;
            int next=item.optInt("id",-1);
            if(next<=0)continue;
            if(id!=-1 && (next!=id||!kind.equals(type)))return "";
            kind=type;id=next;
            found=item.optString(tall?"poster_path":"backdrop_path","");
        }
        return found.matches("/[a-zA-Z0-9_-]{1,128}\\.(jpg|png)")?found:"";
    }
    private static final class CoverEntry{
        final String path;final long time=android.os.SystemClock.elapsedRealtime();
        CoverEntry(String path){this.path=path;}
    }
    private final android.util.LruCache<String,CoverEntry> coverMatches=new android.util.LruCache<>(400);
    // Requests are serialized and triggered only by cards drawn in the visible viewport.
    private void tmdbCover(FrameLayout art,ImageView original,String title,String url,String meta,boolean tall){
        if(!tmdbEnabled())return;
        CoverQuery q=new CoverQuery(title,url,meta);
        if(q.query.isEmpty()||q.query.length()>160)return;
        String identity=q.medium+"|"+tmdbNormalize(q.query)+"|"+q.year+"|"+tall;
        int scene=tmdbScene;
        ImageView layer=new ImageView(this){
            boolean requested;
            @Override protected void onDraw(android.graphics.Canvas canvas){
                super.onDraw(canvas);
                if(requested||scene!=tmdbScene||tmdbPool.isShutdown()||!isShown())return;
                requested=true;
                java.lang.ref.WeakReference<ImageView> ref=new java.lang.ref.WeakReference<>(this);
                tmdbPool.execute(()->fetchGalleryCover(ref,scene,identity,q,tall));
            }
        };
        layer.setScaleType(ImageView.ScaleType.CENTER_CROP);
        FrameLayout.LayoutParams copy=(FrameLayout.LayoutParams)original.getLayoutParams();
        layer.setLayoutParams(new FrameLayout.LayoutParams(copy.width,copy.height,copy.gravity));
        original.setTag(layer);
        art.addView(layer,1);
    }
    private void fetchGalleryCover(java.lang.ref.WeakReference<ImageView> ref,int scene,String identity,CoverQuery q,boolean tall){
        if(scene!=tmdbScene||ref.get()==null)return;
        try{
            long now=android.os.SystemClock.elapsedRealtime();
            CoverEntry entry=coverMatches.get(identity);
            if(entry==null||now-entry.time>3600000){
                if(now<tmdbRetry)return;
                String key=tmdbRead();
                if(scene!=tmdbScene)return;
                entry=new CoverEntry(tmdbMatch(q,tall,key));
                coverMatches.put(identity,entry);
            }
            if(entry.path.isEmpty()||scene!=tmdbScene)return;
            String imageUrl="https://image.tmdb.org/t/p/"+(tall?"w500":"w780")+entry.path;
            Bitmap result=posterMemory.get(imageUrl);
            if(result==null){
                if(android.os.SystemClock.elapsedRealtime()<tmdbRetry)return;
                byte[] bytes=tmdbGet(imageUrl,null,3145728);
                BitmapFactory.Options options=new BitmapFactory.Options();
                options.inJustDecodeBounds=true;
                BitmapFactory.decodeByteArray(bytes,0,bytes.length,options);
                if(options.outWidth<1||options.outHeight<1||options.outWidth>1024||options.outHeight>1536)return;
                options.inJustDecodeBounds=false;
                options.inPreferredConfig=Bitmap.Config.RGB_565;
                result=BitmapFactory.decodeByteArray(bytes,0,bytes.length,options);
                if(result==null||scene!=tmdbScene)return;
                posterMemory.put(imageUrl,result);
            }
            final Bitmap bitmap=result;
            runOnUiThread(()->{
                ImageView layer=ref.get();
                if(scene!=tmdbScene||layer==null||layer.getParent()==null||isDestroyed())return;
                layer.setImageBitmap(bitmap);
                if(chosenPoster!=null&&chosenPoster.getTag()==layer&&!tall)showBackdrop(chosenPoster);
            });
        }catch(Exception ignored){
            tmdbRetry=Math.max(tmdbRetry,android.os.SystemClock.elapsedRealtime()+15000);
        }
    }
