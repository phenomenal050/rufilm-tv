    // Optional image provider. No shared API credentials or catalogue cookies.
    private static final int TMDB_FILE=4567;
    private volatile String tmdbMessage="";
    private int tmdbSetup;
    private volatile long tmdbRetry;
    private static final String TMDB_ALIAS="gallery.tmdb.credential.v2";
    private static final String TMDB_PREF="gallery_tmdb_device_v2";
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
        mark.setImageResource(R.drawable.rf_tmdb);mark.setBackgroundColor(0xff0d253f);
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
            if(index==0)chooseTmdbImport();
            else if(index==opts.length-1)tmdbAbout();
            else{
                tmdbSetup++;tmdbMessage="";tmdbRetry=0;
                prefs.edit().remove(TMDB_PREF).apply();
                keyCheckPool.execute(()->{
                    try{java.security.KeyStore store=java.security.KeyStore.getInstance("AndroidKeyStore");
                        store.load(null);store.deleteEntry(TMDB_ALIAS);}catch(Exception ignored){}
                });
                resetCoverTotals();saveGalleryOptions();
                Toast.makeText(this,"TMDB отключён. Ключ удалён.",Toast.LENGTH_SHORT).show();
            }
        }).show();
    }
    private void chooseTmdbImport(){
        galleryDialog().setTitle("TMDB · ключ или токен")
            .setItems(new String[]{"Импорт из файла .txt","Вставить из буфера","Ввести вручную"},(dialog,i)->{
                if(i==0){
                    Intent intent=new Intent(Intent.ACTION_OPEN_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("text/plain");
                    try{startActivityForResult(intent,TMDB_FILE);}
                    catch(android.content.ActivityNotFoundException absent){
                        try{startActivityForResult(new Intent(Intent.ACTION_GET_CONTENT).setType("text/plain"),TMDB_FILE);}
                        catch(android.content.ActivityNotFoundException none){
                            Toast.makeText(this,"Нет приложения для выбора файлов. Используйте вставку.",Toast.LENGTH_LONG).show();
                            tmdbInput("");
                        }
                    }
                }else if(i==1){
                    android.content.ClipboardManager mgr=(android.content.ClipboardManager)getSystemService(CLIPBOARD_SERVICE);
                    android.content.ClipData clip=mgr==null?null:mgr.getPrimaryClip();
                    CharSequence raw=clip==null||clip.getItemCount()==0?null:clip.getItemAt(0).getText();
                    String value=raw!=null&&raw.length()<=4200?tmdbClean(raw.toString()):"";
                    if(value.isEmpty())Toast.makeText(this,"В буфере нет подходящего ключа",Toast.LENGTH_SHORT).show();
                    tmdbInput(value);
                }else tmdbInput("");
            }).setNegativeButton("Назад",null).show();
    }
    private static String tmdbClean(String raw){
        if(raw==null||raw.length()>4200)return "";
        String s=raw.replaceFirst("^\uFEFF","").trim().replaceFirst("(?i)^Bearer[ ]+","");
        return s.length()<=4096&&(s.matches("[a-fA-F0-9]{32}")||
            s.matches("[A-Za-z0-9_-]{5,}[.][A-Za-z0-9_-]{5,}[.][A-Za-z0-9_-]{10,}"))?s:"";
    }
    private void importTmdbFile(Uri uri){
        if(uri==null||!"content".equals(uri.getScheme()))return;
        int ticket=++tmdbSetup;
        keyCheckPool.execute(()->{
            String raw="";
            try(InputStream in=getContentResolver().openInputStream(uri)){
                if(in!=null)raw=tmdbClean(new String(mazeBytes(in,4200,-1),"UTF-8"));
            }catch(Exception ignored){}
            final String value=raw;
            runOnUiThread(()->{
                if(isDestroyed()||isFinishing()||ticket!=tmdbSetup)return;
                if(value.isEmpty())Toast.makeText(this,"Нужен TXT с одним ключом или токеном",Toast.LENGTH_LONG).show();
                else tmdbInput(value);
            });
        });
    }
    private void tmdbInput(String value){
        EditText input=new EditText(this);
        input.setSingleLine(true);input.setSaveEnabled(false);
        input.setHint("API Read Access Token или API Key");
        input.setInputType(android.text.InputType.TYPE_CLASS_TEXT|android.text.InputType.TYPE_TEXT_VARIATION_PASSWORD|
            android.text.InputType.TYPE_TEXT_FLAG_NO_SUGGESTIONS);
        input.setTextColor(galleryInk);input.setText(value);
        input.setHintTextColor(muted);input.setBackground(styleSurface(true,false,controlRadius()));
        input.setPadding(dp(12),dp(10),dp(12),dp(10));
        if(android.os.Build.VERSION.SDK_INT>=26)input.setImportantForAutofill(View.IMPORTANT_FOR_AUTOFILL_NO);
        AlertDialog dialog=galleryDialog().setTitle("Подключить TMDB")
            .setMessage("Ключ из настроек API на themoviedb.org хранится на устройстве в зашифрованном виде. "+
                "Для подбора обложек TMDB получит названия из каталога. Если совпадения нет, останется исходное изображение.")
            .setView(input).setNegativeButton("Отмена",null).setPositiveButton("Проверить",null).show();
        if(dialog.getWindow()!=null)dialog.getWindow().addFlags(WindowManager.LayoutParams.FLAG_SECURE);
        dialog.setOnDismissListener(d->{tmdbSetup++;input.setText("");});
        Button check=dialog.getButton(AlertDialog.BUTTON_POSITIVE);
        if(!value.isEmpty()){input.setShowSoftInputOnFocus(false);check.requestFocus();}
        check.setOnClickListener(v->{
            String key=tmdbClean(input.getText().toString());
            if(key.isEmpty()){
                input.setError("Проверьте ключ или токен");return;
            }
            check.setEnabled(false);check.setText("Проверка…");
            int ticket=++tmdbSetup;
            keyCheckPool.execute(()->{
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
                    tmdbMessage="";tmdbRetry=0;
                    prefs.edit().putString(TMDB_PREF,result).apply();
                    dialog.dismiss();resetCoverTotals();saveGalleryOptions();
                    Toast.makeText(this,"TMDB подключён",Toast.LENGTH_SHORT).show();
                });
            });
        });
    }
    private byte[] tmdbGet(String url,String bearer,int limit) throws Exception {
        if(!url.startsWith("https://api.themoviedb.org/3/")&&
                (bearer!=null||!validTmdbImage(url)))throw new java.io.IOException();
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
    private static boolean validTmdbImage(String link){
        return link!=null&&link.matches("https://image[.]tmdb[.]org/t/p/(w342|w780|w1280|w500)/[A-Za-z0-9_-]{1,160}[.](jpg|png|webp)");
    }
    private static String tmdbImage(String path,String size){
        String link="https://image.tmdb.org/t/p/"+size+path;
        return validTmdbImage(link)?link:"";
    }
    private static org.json.JSONObject tmdbSelect(MazeQuery q,org.json.JSONArray rows,boolean movie){
        org.json.JSONObject found=null;
        int best=-1;
        boolean tie=false;
        for(int i=0;i<rows.length();i++){
            org.json.JSONObject row=rows.optJSONObject(i);
            if(row==null||row.optBoolean("adult",false)||row.optInt("id")<=0)continue;
            String date=row.optString(movie?"release_date":"first_air_date");
            String name=row.optString(movie?"title":"name"),original=row.optString(movie?"original_title":"original_name");
            if(!q.accepts(name,date)&&!q.accepts(original,date))continue;
            boolean animation=false;
            org.json.JSONArray genres=row.optJSONArray("genre_ids");
            if(genres!=null)for(int j=0;j<genres.length();j++)if(genres.optInt(j)==16)animation=true;
            if(q.kind.equals("cartoon")&&!animation)continue;
            int score="ru".equals(row.optString("original_language"))&&q.kind.equals("show")?3:0;
            if(q.accepts(name,date))score++;
            if(score>best){found=row;best=score;tie=false;}
            else if(score==best&&row.optInt("id")!=found.optInt("id"))tie=true;
        }
        return tie?null:found;
    }
    private org.json.JSONObject tmdbLookup(MazeQuery q,int scene)throws Exception{
        java.io.File file=mazeFile("tmdb65|"+q.cacheId());
        byte[] cached=mazeRead(file,12288,7L*86400000,scene);
        if(cached!=null)return new org.json.JSONObject(new String(cached,"UTF-8"));
        if(!tmdbEnabled()||!mazeCurrent(scene)||android.os.SystemClock.elapsedRealtime()<tmdbRetry)
            throw new java.io.InterruptedIOException();
        org.json.JSONObject match=null;
        try{
            String key=tmdbRead();
            boolean cartoon=q.kind.equals("cartoon");
            for(int pass=0;pass<(cartoon?2:1);pass++){
                boolean movie=q.kind.equals("movie")||cartoon&&pass==0;
                if(!tmdbEnabled()||!mazeCurrent(scene))throw new java.io.InterruptedIOException();
                String route="search/"+(movie?"movie":"tv")+"?language=ru-RU&include_adult=false&query="+Uri.encode(q.name);
                if(!q.year.isEmpty())route+=(movie?"&primary_release_year=":"&first_air_date_year=")+q.year;
                match=tmdbSelect(q,tmdbJson(route,key).getJSONArray("results"),movie);
                if(match!=null)break;
            }
            tmdbMessage="";
        }catch(java.net.ProtocolException denied){
            tmdbMessage="TMDB · проверьте ключ";
            tmdbRetry=android.os.SystemClock.elapsedRealtime()+900000;throw denied;
        }catch(Exception error){
            if(mazeCurrent(scene)){
                tmdbMessage="TMDB временно недоступен";
                tmdbRetry=Math.max(tmdbRetry,android.os.SystemClock.elapsedRealtime()+30000);
            }
            throw error;
        }
        org.json.JSONObject info=new org.json.JSONObject();
        if(match!=null){
            String poster=match.optString("poster_path"),background=match.optString("backdrop_path");
            info.put("poster",tmdbImage(poster,"w780")).put("posterSmall",tmdbImage(poster,"w342"))
                .put("backdrop",tmdbImage(background,"w1280")).put("backdropSmall",tmdbImage(background,"w780"));
        }
        if(mazeCurrent(scene)&&tmdbEnabled())mazeSave(file,info.toString().getBytes("UTF-8"));
        return info;
    }
