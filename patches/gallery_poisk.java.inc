    // The per-device API key only goes to the PoiskKino search endpoint, never to an image host.
    private static final String PK_ALIAS="gallery.poiskkino.v1",PK_PREF="gallery_poisk_key";
    private static final String PK_SEARCH="https://api.poiskkino.dev/v1.5/movie/search?page=1&limit=10&query=";
    private final java.util.concurrent.ExecutorService keyCheckPool=java.util.concurrent.Executors.newSingleThreadExecutor();
    private int keyTicket;
    private volatile long pkPause;
    private volatile String pkMessage="";
    private boolean pkEnabled(){return prefs.contains(PK_PREF);}
    private boolean pkWide(){return prefs.getBoolean("gallery_pk_wide",false);}
    private javax.crypto.SecretKey pkSecret(boolean create) throws Exception {
        java.security.KeyStore store=java.security.KeyStore.getInstance("AndroidKeyStore");
        store.load(null);
        if(store.containsAlias(PK_ALIAS))return (javax.crypto.SecretKey)store.getKey(PK_ALIAS,null);
        if(!create)throw new java.security.KeyStoreException();
        javax.crypto.KeyGenerator gen=javax.crypto.KeyGenerator.getInstance("AES","AndroidKeyStore");
        gen.init(new android.security.keystore.KeyGenParameterSpec.Builder(PK_ALIAS,
                android.security.keystore.KeyProperties.PURPOSE_ENCRYPT|android.security.keystore.KeyProperties.PURPOSE_DECRYPT)
            .setBlockModes("GCM").setEncryptionPaddings("NoPadding").build());
        return gen.generateKey();
    }
    private String pkSeal(String value) throws Exception {
        javax.crypto.Cipher c=javax.crypto.Cipher.getInstance("AES/GCM/NoPadding");
        c.init(javax.crypto.Cipher.ENCRYPT_MODE,pkSecret(true));
        return android.util.Base64.encodeToString(c.getIV(),2)+"."+
            android.util.Base64.encodeToString(c.doFinal(value.getBytes("UTF-8")),2);
    }
    private String pkRead() throws Exception {
        String[] parts=prefs.getString(PK_PREF,"").split("\\.");
        javax.crypto.Cipher c=javax.crypto.Cipher.getInstance("AES/GCM/NoPadding");
        c.init(javax.crypto.Cipher.DECRYPT_MODE,pkSecret(false),
            new javax.crypto.spec.GCMParameterSpec(128,android.util.Base64.decode(parts[0],2)));
        return new String(c.doFinal(android.util.Base64.decode(parts[1],2)),"UTF-8");
    }
    private void poiskSettings(){
        if(!pkEnabled()){poiskInput();return;}
        galleryDialog().setTitle("ПоискКино")
            .setItems(new String[]{"Искать также широкие фоны · "+(pkWide()?"вкл":"выкл"),
                "Заменить ключ","Отключить и удалить ключ"},(d,i)->{
                if(i==1){poiskInput();return;}
                if(i==0)prefs.edit().putBoolean("gallery_pk_wide",!pkWide()).apply();
                else{
                    keyTicket++;
                    prefs.edit().remove(PK_PREF).remove("gallery_pk_wide").apply();
                    keyCheckPool.execute(()->{
                        try{
                            java.security.KeyStore store=java.security.KeyStore.getInstance("AndroidKeyStore");
                            store.load(null);store.deleteEntry(PK_ALIAS);
                        }catch(Exception ignored){}
                    });
                    pkPause=0;pkMessage="";
                }
                resetCoverTotals();saveGalleryOptions();
            }).setNegativeButton("Назад",null).show();
    }
    private void poiskInput(){
        EditText input=new EditText(this);
        input.setSingleLine(true);input.setSaveEnabled(false);
        input.setInputType(android.text.InputType.TYPE_CLASS_TEXT|android.text.InputType.TYPE_TEXT_VARIATION_PASSWORD|
                android.text.InputType.TYPE_TEXT_FLAG_NO_SUGGESTIONS);
        input.setHint("Ключ API ПоискКино");
        input.setHintTextColor(muted);input.setTextColor(galleryInk);
        input.setBackground(styleSurface(true,false,controlRadius()));
        input.setPadding(dp(14),dp(12),dp(14),dp(12));
        if(android.os.Build.VERSION.SDK_INT>=26)input.setImportantForAutofill(View.IMPORTANT_FOR_AUTOFILL_NO);
        AlertDialog d=galleryDialog().setTitle("Подключить ПоискКино")
            .setMessage("Ключ выдаётся в личном кабинете poiskkino.dev. Он хранится на устройстве в зашифрованном виде. "+
                "ПоискКино получит названия для поиска постеров. Проверка использует один запрос.")
            .setView(input).setNegativeButton("Отмена",null).setPositiveButton("Проверить",null).show();
        if(d.getWindow()!=null)d.getWindow().addFlags(WindowManager.LayoutParams.FLAG_SECURE);
        d.setOnDismissListener(x->{keyTicket++;input.setText("");});
        Button check=d.getButton(AlertDialog.BUTTON_POSITIVE);
        check.setOnClickListener(v->{
            String key=input.getText().toString().trim();
            if(!key.matches("[!-~]{8,512}")){input.setError("Проверьте формат ключа");return;}
            check.setEnabled(false);check.setText("Проверка…");
            int ticket=++keyTicket;
            keyCheckPool.execute(()->{
                String error="Нет ответа ПоискКино",sealed=null;
                try{
                    pkSearch("Кухня",key,-1);
                    error="Не удалось сохранить ключ в защищённом хранилище";
                    sealed=pkSeal(key);
                }catch(PkFailure failed){error=failed.getMessage();}
                catch(Exception ignored){}
                final String result=sealed,message=error;
                runOnUiThread(()->{
                    if(isDestroyed()||ticket!=keyTicket||!d.isShowing())return;
                    if(result==null){check.setEnabled(true);check.setText("Повторить");input.setError(message);return;}
                    prefs.edit().putString(PK_PREF,result).apply();
                    pkPause=0;pkMessage="";
                    d.dismiss();resetCoverTotals();saveGalleryOptions();
                    Toast.makeText(this,"ПоискКино подключён",Toast.LENGTH_SHORT).show();
                });
            });
        });
    }
    private static final class PkFailure extends java.io.IOException {
        final int code;
        PkFailure(int status){
            super(status==401?"ПоискКино отклонил ключ":status==403?"ПоискКино · проверьте доступ и суточный лимит":
                status==429?"ПоискКино · пауза из-за частых запросов":"Ошибка ПоискКино · "+status);
            code=status;
        }
    }
    private org.json.JSONArray pkSearch(String name,String key,int scene) throws Exception{
        javax.net.ssl.HttpsURLConnection c=(javax.net.ssl.HttpsURLConnection)new java.net.URL(PK_SEARCH+Uri.encode(name)).openConnection();
        try{
            c.setInstanceFollowRedirects(false);c.setUseCaches(false);
            c.setConnectTimeout(4000);c.setReadTimeout(5500);
            c.setRequestProperty("Accept","application/json");
            c.setRequestProperty("X-API-KEY",key);
            if(scene!=-1&&(!mazeCurrent(scene)||!pkEnabled()))throw new java.io.InterruptedIOException();
            int status=c.getResponseCode();
            if(status!=200)throw new PkFailure(status);
            try(java.io.InputStream in=c.getInputStream()){
                return new org.json.JSONObject(new String(mazeBytes(in,1048576,scene),"UTF-8")).getJSONArray("docs");
            }
        }finally{c.disconnect();}
    }
    private static String pkImage(String value){
        if(value==null||value.length()>2048)return "";
        try{
            java.net.URI uri=new java.net.URI(value);
            String host=uri.getHost();
            if(!"https".equals(uri.getScheme())||host==null||uri.getUserInfo()!=null||uri.getPort()!=-1||
                uri.getFragment()!=null||uri.getPath().length()<2)return "";
            if(host.equals("avatars.mds.yandex.net")||host.equals("avatars.mds.yandex.ru")||host.equals("st.kp.yandex.net")||
                host.endsWith(".svc.cdn.yandex.net")||host.equals("image.openmoviedb.com")||host.equals("image.openmoviedb.net")||
                host.equals("poiskkino.dev")||host.endsWith(".poiskkino.dev")||host.equals("image.kinopoisk.ru"))return value;
        }catch(Exception ignored){}
        return "";
    }
    private static int pkScore(MazeQuery q,org.json.JSONObject doc){
        if(doc.optInt("id")<1||doc.optBoolean("adult",false))return -1;
        int type=doc.optInt("typeNumber");
        String kind=doc.optString("type");
        boolean show=type==6||"tv-show".equals(kind);
        boolean cartoon=type==3||type==4||type==5||"cartoon".equals(kind)||"animated-series".equals(kind)||"anime".equals(kind);
        boolean series=show||type==2||"tv-series".equals(kind)||doc.optBoolean("isSeries",false);
        if(q.kind.equals("movie")&&series||q.kind.equals("cartoon")&&!cartoon||
            (q.kind.equals("series")||q.kind.equals("show"))&&!series)return -1;
        if(!q.year.isEmpty()&&!q.year.equals(String.valueOf(doc.optInt("year"))))return -1;
        int score=q.normalized.equals(mazeNormalize(doc.optString("name")))?6:0;
        if(score==0){
            for(String field:new String[]{"enName","alternativeName"})
                if(!doc.isNull(field)&&q.normalized.equals(mazeNormalize(doc.optString(field))))score=4;
            org.json.JSONArray aliases=doc.optJSONArray("names");
            if(aliases!=null)for(int i=0;i<aliases.length();i++){
                org.json.JSONObject row=aliases.optJSONObject(i);
                if(row!=null&&q.normalized.equals(mazeNormalize(row.optString("name"))))score=4;
            }
            if(score==0)return -1;
        }
        if(q.kind.equals("show")&&show||q.kind.equals("series")&&!show)score+=4;
        if(q.kind.equals("show")){
            org.json.JSONArray countries=doc.optJSONArray("countries");
            if(countries!=null)for(int i=0;i<countries.length();i++){
                org.json.JSONObject row=countries.optJSONObject(i);
                if(row!=null&&"Россия".equals(row.optString("name"))){score+=2;break;}
            }
        }
        return score;
    }
    private static org.json.JSONObject pkSelect(MazeQuery q,org.json.JSONArray docs){
        org.json.JSONObject found=null;int best=-1;boolean tie=false;
        for(int i=0;i<docs.length();i++){
            org.json.JSONObject d=docs.optJSONObject(i);if(d==null)continue;
            int score=pkScore(q,d);
            if(score<0)continue;
            if(score>best){found=d;best=score;tie=false;}
            else if(score==best&&found.optInt("id")!=d.optInt("id"))tie=true;
        }
        return tie?null:found;
    }
    private org.json.JSONObject pkLookup(MazeQuery q,boolean tall,int scene) throws Exception{
        java.io.File file=mazeFile("poisk1|"+q.cacheId());
        byte[] saved=mazeRead(file,12288,14L*86400000,scene);
        if(saved!=null)try{return new org.json.JSONObject(new String(saved,"UTF-8"));}catch(Exception ignored){}
        if(!tall&&!pkWide())return null;
        if(!mazeCurrent(scene)||!pkEnabled()||android.os.SystemClock.elapsedRealtime()<pkPause)
            throw new java.io.InterruptedIOException();
        String key;
        try{key=pkRead();}catch(Exception unavailable){
            pkMessage="ПоискКино · введите ключ заново";throw unavailable;
        }
        org.json.JSONArray docs;
        try{
            docs=pkSearch(q.name,key,scene);
            if(mazeCurrent(scene))pkMessage="";
        }catch(PkFailure failure){
            if(mazeCurrent(scene)){
                pkMessage=failure.getMessage();
                long pause=failure.code==401?3600000:failure.code==403?900000:failure.code==429?60000:15000;
                pkPause=android.os.SystemClock.elapsedRealtime()+pause;
            }
            throw failure;
        }
        org.json.JSONObject match=pkSelect(q,docs);
        org.json.JSONObject info=new org.json.JSONObject();
        if(match!=null){
            info.put("id",match.optInt("id"));
            for(String field:new String[]{"poster","backdrop"}){
                org.json.JSONObject image=match.optJSONObject(field);
                if(image==null)continue;
                info.put(field,pkImage(image.optString("url")));
                info.put(field+"Small",pkImage(image.optString("previewUrl")));
            }
        }
        if(mazeCurrent(scene))mazeSave(file,info.toString().getBytes("UTF-8"));
        return info;
    }
